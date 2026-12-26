"""doublexp.net 전용 HTTP 클라이언트.

서버가 중간 인증서를 빠뜨리고 보내면 브라우저는 AIA로 보완해 접속하지만
requests는 CERTIFICATE_VERIFY_FAILED로 실패한다. 이 모듈은 그 보완을 대신한다.

검증을 끄지 않는다(verify=False 금지). AIA로 받은 인증서는 certifi 루트까지의
체인·호스트명·유효기간 검증을 모두 통과한 경우에만 사용한다.
"""

import datetime as dt
import os
import socket
import ssl
import tempfile
from urllib.parse import urlsplit

import certifi
import requests
from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding, pkcs7
from cryptography.x509.oid import AuthorityInformationAccessOID
from cryptography.x509.verification import PolicyBuilder, Store, VerificationError
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://doublexp.net"
MAX_CHAIN_DEPTH = 4


def _peer_leaf(host, port, timeout):
    """서버 인증서만 읽는다. 이 연결로는 어떤 데이터도 주고받지 않는다."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    with socket.create_connection((host, port), timeout=timeout) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as tls:
            return x509.load_der_x509_certificate(tls.getpeercert(binary_form=True))


def _issuer_urls(cert):
    try:
        aia = cert.extensions.get_extension_for_class(x509.AuthorityInformationAccess).value
    except x509.ExtensionNotFound:
        return []
    return [
        d.access_location.value
        for d in aia
        if d.access_method == AuthorityInformationAccessOID.CA_ISSUERS
        and isinstance(d.access_location, x509.UniformResourceIdentifier)
        and d.access_location.value.startswith("http://")
    ]


def _parse_certs(raw):
    if b"-----BEGIN CERTIFICATE-----" in raw:
        return x509.load_pem_x509_certificates(raw)
    try:
        return [x509.load_der_x509_certificate(raw)]
    except ValueError:
        return pkcs7.load_der_pkcs7_certificates(raw)


def find_intermediates(host, port=443, timeout=15, roots_path=None):
    """검증을 통과한 중간 인증서 목록을 반환한다. 실패 시 VerificationError."""
    with open(roots_path or certifi.where(), "rb") as f:
        roots = x509.load_pem_x509_certificates(f.read())
    leaf = _peer_leaf(host, port, timeout)
    verifier = (
        PolicyBuilder()
        .store(Store(roots))
        .time(dt.datetime.now(dt.timezone.utc))
        .build_server_verifier(x509.DNSName(host))
    )

    found = []
    current = leaf
    last_error = VerificationError("AIA에서 발급자 인증서를 찾지 못함")
    for _ in range(MAX_CHAIN_DEPTH):
        issuer = None
        for url in _issuer_urls(current):
            res = requests.get(url, timeout=timeout)
            res.raise_for_status()
            certs = _parse_certs(res.content)
            issuer = next((c for c in certs if c.subject == current.issuer), None)
            if issuer:
                break
        if issuer is None:
            break
        found.append(issuer)
        try:
            chain = verifier.verify(leaf, found)
            return chain[1:-1]  # leaf와 루트 제외
        except VerificationError as e:
            last_error = e
        current = issuer
    raise last_error


class DoubleXpClient:
    def __init__(self):
        self._session = requests.Session()
        retry = Retry(
            total=3,
            other=0,  # TLS 검증 실패는 재시도해도 같으므로 바로 체인 보완으로 넘어간다
            backoff_factor=2,
            status_forcelist=(500, 502, 503, 504),
            allowed_methods=("GET", "HEAD"),
            raise_on_status=False,
        )
        self._session.mount("https://", HTTPAdapter(max_retries=retry))
        self._bundle_dir = None

    def get(self, url, **kwargs):
        return self._request("GET", url, **kwargs)

    def head(self, url, **kwargs):
        return self._request("HEAD", url, **kwargs)

    def _request(self, method, url, **kwargs):
        try:
            return self._session.request(method, url, **kwargs)
        except requests.exceptions.SSLError as e:
            if self._bundle_dir is not None:
                raise  # 이미 보완한 체인으로도 실패
            parts = urlsplit(url)
            print(f"⚠️ TLS 검증 실패, 누락된 중간 인증서 확인: {e}")
            try:
                extra = find_intermediates(parts.hostname, parts.port or 443)
            except Exception as chain_error:
                print(f"❌ 인증서 체인을 신뢰할 수 없음: {chain_error}")
                raise e from chain_error
            self._session.verify = self._write_bundle(extra)
            print(f"🔐 검증된 중간 인증서 {len(extra)}개로 체인 보완")
            return self._session.request(method, url, **kwargs)

    def _write_bundle(self, extra):
        self._bundle_dir = tempfile.TemporaryDirectory(prefix="doublexp-ca-")
        path = os.path.join(self._bundle_dir.name, "bundle.pem")
        with open(certifi.where(), "rb") as src, open(path, "wb") as dst:
            dst.write(src.read())
            for cert in extra:
                dst.write(b"\n" + cert.public_bytes(Encoding.PEM))
        return path
