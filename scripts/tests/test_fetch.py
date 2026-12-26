"""실행: python -m unittest discover -s scripts/tests"""

import datetime as dt
import http.server
import json
import os
import ssl
import sys
import tempfile
import threading
import unittest
from unittest import mock

import requests
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import AuthorityInformationAccessOID, ExtendedKeyUsageOID, NameOID

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import doublexp_client
import fetch_daily_missions as fetch

NOW = dt.datetime.now(dt.timezone.utc)


def make_cert(cn, issuer=None, ca=True, aia=None, host="localhost"):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])
    issuer_cert, issuer_key = issuer or (None, key)
    builder = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(issuer_cert.subject if issuer_cert else name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(NOW - dt.timedelta(days=1))
        .not_valid_after(NOW + dt.timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=ca, path_length=None), critical=True)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), False)
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_key.public_key()), False
        )
        .add_extension(
            x509.KeyUsage(not ca, False, False, False, False, ca, ca, False, False), True
        )
    )
    if not ca:
        builder = builder.add_extension(
            x509.SubjectAlternativeName([x509.DNSName(host)]), False
        ).add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), False)
    if aia:
        builder = builder.add_extension(
            x509.AuthorityInformationAccess([
                x509.AccessDescription(
                    AuthorityInformationAccessOID.CA_ISSUERS, x509.UniformResourceIdentifier(aia)
                )
            ]),
            False,
        )
    return builder.sign(issuer_key, hashes.SHA256()), key


def pem(cert):
    return cert.public_bytes(serialization.Encoding.PEM)


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(self.server.body)

    def log_message(self, *args):
        pass


class IncompleteChainTest(unittest.TestCase):
    def serve(self, body, context=None):
        server = http.server.ThreadingHTTPServer(("localhost", 0), Handler)
        server.body = body
        if context:
            server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server.server_address[1]

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        env = mock.patch.dict(os.environ, {"NO_PROXY": "localhost", "no_proxy": "localhost"})
        env.start()
        self.addCleanup(env.stop)
        for name in ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSL_CERT_FILE"):
            os.environ.pop(name, None)

    def start(self, host="localhost", trust_root=True):
        """중간 인증서를 빠뜨린 HTTPS 서버를 띄우고 포트를 반환."""
        root = make_cert("Test Root")
        inter = make_cert("Test Intermediate", root)
        aia_port = self.serve(inter[0].public_bytes(serialization.Encoding.DER))
        leaf, key = make_cert(
            "leaf", inter, ca=False, aia=f"http://localhost:{aia_port}/i.der", host=host
        )
        chain = os.path.join(self.dir, "leaf.pem")
        with open(chain, "wb") as f:
            f.write(pem(leaf) + key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption(),
            ))
        roots = os.path.join(self.dir, "roots.pem")
        with open(roots, "wb") as f:
            f.write(pem(root[0] if trust_root else make_cert("Other Root")[0]))
        where = mock.patch("certifi.where", return_value=roots)
        where.start()
        self.addCleanup(where.stop)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(chain)
        client = doublexp_client.DoubleXpClient()
        client._session.verify = roots
        return client, self.serve(b"ok", context)

    def test_missing_intermediate_is_completed(self):
        client, port = self.start()
        url = f"https://localhost:{port}/"
        with self.assertRaises(requests.exceptions.SSLError):
            client._session.get(url)
        self.assertEqual(client.get(url).text, "ok")
        self.assertEqual(client.get(url).text, "ok")

    def test_untrusted_root_is_rejected(self):
        client, port = self.start(trust_root=False)
        with self.assertRaises(requests.exceptions.SSLError):
            client.get(f"https://localhost:{port}/")

    def test_wrong_hostname_is_rejected(self):
        client, port = self.start(host="evil.test")
        with self.assertRaises(requests.exceptions.SSLError):
            client.get(f"https://localhost:{port}/")


class FakeResponse:
    def __init__(self, status, body=None):
        self.status_code = status
        self._body = body

    def json(self):
        return self._body


def raw_day(date, seasons=("s7",)):
    return {
        f"{date}T00:00:00Z": {"Biomes": {"Salt Pits": [{
            "PrimaryObjective": "Egg Hunt", "SecondaryObjective": "Fossils", "CodeName": "X",
            "Length": "2", "Complexity": "1", "MissionMutator": "Double XP",
            "MissionWarnings": ["High Gravity"], "included_in": list(seasons),
        }]}},
        "ver": 5,
    }


class FetchBulkTest(unittest.TestCase):
    def setUp(self):
        now = dt.datetime.now(dt.timezone.utc)
        self.today = now.strftime("%Y-%m-%d")
        self.tomorrow = (now + dt.timedelta(days=1)).strftime("%Y-%m-%d")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = os.path.join(tmp.name, "daily.json")

    def run_with(self, responses):
        def get(url, **_):
            r = responses[url.rsplit("/", 1)[1][:10]]
            if isinstance(r, Exception):
                raise r
            return r
        with mock.patch.object(fetch.client, "get", side_effect=get), \
                mock.patch.object(fetch, "_mission_path", return_value=self.path):
            return fetch.fetch_bulk_data()

    def saved(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def test_success(self):
        self.assertTrue(self.run_with({
            self.today: FakeResponse(200, raw_day(self.today)),
            self.tomorrow: FakeResponse(200, raw_day(self.tomorrow)),
        }))
        mission = self.saved()[f"{self.today}T00:00:00Z"][0]
        self.assertEqual((mission["bf"], mission["df"]), ("Double XP", "High Gravity"))
        self.assertEqual(len(self.saved()), 2)

    def test_total_failure_is_reported_and_keeps_file(self):
        with open(self.path, "w") as f:
            f.write('{"old": []}')
        error = requests.exceptions.ConnectionError("down")
        self.assertFalse(self.run_with({self.today: error, self.tomorrow: FakeResponse(502)}))
        self.assertEqual(self.saved(), {"old": []})

    def test_partial_failure_keeps_existing_slots(self):
        with open(self.path, "w") as f:
            json.dump({"2020-01-01T00:00:00Z": [], f"{self.tomorrow}T00:00:00Z": [{"cn": "keep"}]}, f)
        self.assertTrue(self.run_with({
            self.today: FakeResponse(200, raw_day(self.today)),
            self.tomorrow: FakeResponse(502),
        }))
        saved = self.saved()
        self.assertEqual(saved[f"{self.tomorrow}T00:00:00Z"], [{"cn": "keep"}])
        self.assertNotIn("2020-01-01T00:00:00Z", saved)

    def test_season7_detection(self):
        old = fetch.compact_missions(raw_day("2026-12-06", ("s0", "s6")))
        self.assertTrue(fetch.lacks_season7(old))
        self.assertFalse(fetch.lacks_season7(fetch.compact_missions(raw_day("2026-12-06"))))


if __name__ == "__main__":
    unittest.main()
