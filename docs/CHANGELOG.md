# Changelog

## 2.1.0 — 2026-12-26

### 시즌 7 반영 & doublexp.net 수집 장애 수정

- **시즌 7** — 기본 시즌 `s7`, 시즌 색상/라벨 추가. 데이터에 `s7`이 없으면 가장 최신 시즌을 표시
- **신규 경고** — High Gravity, Unidentified Warning, 누락돼 있던 Core Corruption 번역(KR/EN/CN) 및 Watchlist 항목 추가
- **오버클럭** — 시즌 7 보조무기 오버클럭 22개 추가 (160→182개). 효과 수치는 커뮤니티 데이터 기준
- **데이터 상태** — 다운로드에 성공해도 현재 슬롯이 없으면 "오래된 데이터"로 표시, 홈 위젯은 현재 슬롯만 사용

### 데이터 수집

- **`doublexp_client.py`** (신규) — 서버가 중간 인증서를 누락해도 certifi 루트까지 검증한 뒤 체인을 보완
- **`fetch_daily_missions.py`** — 수집 실패 시 종료 코드 1, 일부만 실패하면 기존 슬롯 유지, 시즌 7 누락 경고
- **`update_data.yml`** — 수집 실패를 성공으로 표시하던 문제 수정

---

## 2.0.1 — 2026-03-16

### 오버클럭 데이터 수정 & UI 개선

- **오버클럭 데이터 수정** — 누락된 오버클럭 추가 (159→160개), 등급(tier) 오류 수정, 효과 설명 갱신 (Wiki 기반 재검증)
- **오버클럭 아이콘 프레임** — Clean/Balanced/Unstable 등급별 프레임 이미지를 오버클럭 아이콘에 오버레이 표시
- **웹 알림 타이밍 정렬** — 30분 주기 체크를 정각(00분)/반(30분)에 맞춰 동기화, 알림 정확도 향상
- **업데이트 다이얼로그 개선** — 강제 업데이트 시 GitHub Releases 카드 UI로 변경 (버전 정보 + 다운로드 링크)
- **대규모 컴포넌트 분리** — Deep Dive 탭을 3개 위젯으로 분해, 서비스 공통 로직을 mixin으로 추출

### 코드 변경

- **`overclock_data.dart`** — Scorching Tide, Crystal Nucleation, Combustive Goo Mix, Pump Action 등 오버클럭 추가/수정, 아이콘 링크 수정
- **`asset_helper.dart`** — `getOverclockFrame()` 메서드 추가 (등급별 프레임 경로 반환)
- **`overclock_detail_modal.dart`** — 오버클럭 아이콘에 등급 프레임 오버레이 적용
- **`overclock_character_screen.dart`** — 프레임 UI 반영
- **`web_notification_service.dart`** — 타이머를 정각/반 기준 정렬 로직으로 교체
- **`update_dialog.dart`** — 강제 업데이트 UI를 GitHub Releases 카드로 재설계
- **`base_data_service.dart`** (신규) — `ListenerMixin`, `NetworkFetchMixin`, `CacheManagementMixin` 공통 mixin
- **`deep_dive_card.dart`** (신규) — Deep Dive 카드 위젯 분리
- **`deep_dive_detail_dialog.dart`** (신규) — Deep Dive 상세 다이얼로그 분리
- **`deep_dive_stage_row.dart`** (신규) — Deep Dive 스테이지 행 위젯 분리
- **`deep_dives_tab.dart`** — 938줄 → 경량화 (위젯을 별도 파일로 분리)
- **`deep_dive_service.dart` / `mission_service.dart`** — `base_data_service.dart` mixin 적용
- **`settings_screen.dart`** — 설정 항목 추가

---

## 2.0.0 — 2026-03-15

### 오버클럭 수집 트래커

- **오버클럭 트래커** — 4클래스 × 24무기 × 159개 오버클럭 체크리스트
- **수집 진행률** — 캐릭터별 및 전체 진행률 표시
- **무기별 아코디언 UI** — Clean/Balanced/Unstable 등급 표시
- **오버클럭 상세 모달** — 효과 설명 및 수집 토글
- **로컬 저장** — 수집 상태 앱 재시작 후에도 유지
- **로드아웃 동기화 예고** — 인게임 모드 연동 준비중
- **Wiki 기반 에셋** — 무기/오버클럭 아이콘 (WebP)

---

## 1.6.2 — 2026-03-14

### Deep Dive 상세 모달 & UI 개선

- **스테이지 상세 모달** — Deep Dive 스테이지 행 탭 시 상세 다이얼로그 표시 (바이옴 배경 이미지, 미션 아이콘, 보조 목표, 길이/복잡도, 경고 목록)
- **"모레 일정" 구분선** — 하이라이트 탭에서 모레(Day After Tomorrow) 시간대를 별도 구분선으로 표시
- **알림 문구 명확화** — "PC에서만 알림 가능" → "웹 알림은 PC, 모바일은 Android APK" 로 오해 소지 제거
- **신규 Deep Dive 목표 번역** — `Mine Morkite`(모르카이트 채굴), `Get Alien Eggs`(외계 알 수집) 3개 언어 추가
- **JetBoots 조작성 개선** — 중력(3.24→2.916) 및 상승력(0.96→0.864) 10% 완화로 부드러운 조작감

### 코드 변경

- **`deep_dives_tab.dart`** — `_StageRow`에 biome 전달, `_showStageDetailModal()` 및 `_StageDetailDialog` 위젯 신규 추가
- **`highlights_tab.dart`** — `isDayAfterTomorrow` 플래그 추가, `_TomorrowDivider`에 모레 라벨 분기
- **`strings.dart`** — `day_after_tomorrow`, `Mine Morkite`, `Get Alien Eggs` 키 추가 (KR/EN/CN), `notif_web_note` 문구 수정
- **`pwa_install_guide.dart`** — Android/iOS PWA 알림 안내 및 footer 문구에 APK 대안 명시
- **`jet_boots_game.dart`** — 중력 상수 3.24→2.916, 점프 속도 -0.96→-0.864

---

## 1.6.1 — 2026-03-13

### Deep Dive 데이터 갱신 안정성 개선

- **데이터 출처 기록** — Deep Dive JSON에 `thursday` 필드 추가, 데이터가 어느 주의 것인지 자체 증명 (cache poisoning 근본 해결)
- **주간 리셋 감지 수정** — 메모리/로컬 캐시가 주(week) 변경을 정확히 감지하도록 수정 (기존: 구 데이터를 이번 주 것으로 오인)
- **갱신 배너 정확도 향상** — `isDataStale` 판정을 데이터 내용 기반으로 변경, 조기 게시된 미래 데이터는 stale 미표시
- **수집 타이밍 최적화** — 목요일 cron 11:00→11:01 UTC (doublexp.net 게시 시점 11:00:30 대응)
- **중복 감지 호환** — 기존 파일에 `thursday` 필드 없을 시 1회 재저장으로 자동 마이그레이션

### 코드 변경

- **`fetch_daily_missions.py`** — `data["thursday"]` 필드 추가, `existing_has_thursday` 마이그레이션 로직
- **`deep_dive_service.dart`** — `_cachedThursdayKey` → `_dataThursdayKey` (데이터 기반), `_extractThursdayKey()` 추가, `_loadFromCache` → `_loadCacheBody` (raw body 반환), `_saveToCache`에서 `thu` 파라미터 제거, 비교 연산자 `!=` → `<` (사전순 날짜 비교)
- **`deep_dives_tab.dart`** — 불필요한 자동 갱신 루프 제거
- **`update_data.yml`** — 첫 번째 목요일 cron `11:00` → `11:01` UTC

---

## 1.6.0 — 2026-03-10

### PWA Pivot & Web Notifications

- **PWA 전면 전환** — Android/iOS 앱 스토어 배포를 철회하고, 모든 플랫폼(Android/iOS/PC)에서 PWA로 설치 가능하도록 전환
- **웹 알림 지원** — PC 브라우저에서 Web Notification API를 통한 Double XP 미션 알림 (Service Worker 기반)
- **커스텀 Service Worker** — 알림 전용 `sw.js` 신규 작성 (push, notificationclick, postMessage 핸들링)
- **도움말 버튼** — AppBar에 (?) 도움말 버튼 추가, 플랫폼별(Android/iOS/PC) PWA 설치 가이드 다이얼로그 제공
- **APK 다운로드 안내** — 도움말 내 GitHub Releases 링크를 통한 APK 다운로드 카드 추가 (풀 알림 + 위젯 기능)
- **알림 안내 개선** — 플랫폼별 알림 지원 현황을 명확히 구분 (Android APK=백그라운드 푸시, PC=브라우저 알림, 모바일 PWA=미지원)
- **알림 설정 UI 변경** — 웹에서도 알림 설정 섹션 접근 가능하도록 변경 (기존: 웹 비활성화 → 현재: 플랫폼 안내 배너로 교체)

### README 대규모 개편

- **PWA 링크 추가** — 상단에 브라우저에서 바로 사용 가능한 링크 배치
- **플랫폼 지원 테이블 개편** — 4열 구조(플랫폼/지원/알림/비고)로 확장, 알림 지원 여부 명확히 표기
- **알림 섹션 개편** — 플랫폼별 동작 방식 테이블 추가 (AlarmManager / Web Notification API / 미지원)
- **Discord 연락처 카드** — 프로필 사진 + DM 버튼이 포함된 별도 섹션
- **Ko-fi 후원 섹션** — 독립 섹션으로 분리 (뱃지만 제공, 모순되는 문구 제거)
- **개발자 카드 SNS 추가** — Steam · Twitter · Reddit 링크
- **면책 조항 수정** — 비상업성 문구와 후원 섹션 간 모순 해소
- **3개 언어 동시 반영** — README.md / README.ko.md / README.zh.md 동일 구조 유지

### 코드 변경

- **`web_notification_service.dart`** (신규) — Web Notification API 서비스, 30분 주기 폴링, Service Worker postMessage 연동
- **`notification_shared.dart`** (신규) — 알림 공통 코드 분리 (boscoMessages, toSlot, formatTimeKey), 웹 빌드 시 `dart:io` 의존성 제거
- **`pwa_install_guide.dart`** (신규) — PWA 설치 가이드 다이얼로그 위젯 (플랫폼별 아코디언 카드, 알림 지원 배너, APK 다운로드 카드)
- **`sw.js`** (신규) — 커스텀 Service Worker (스마트 캐싱 + 알림 + installability). CanvasKit/에셋은 cache-first, 앱 코드는 network-first, API는 network-only. 배포 시 CI가 버전을 자동 주입하여 캐시 갱신
- **`notification_service.dart`** — 공통 코드를 `notification_shared.dart`로 분리
- **`notification_settings_section.dart`** — 웹 플랫폼 비활성화 제거, 안내 배너로 교체
- **`platform_init_stub.dart` / `notification_helpers_stub.dart`** — no-op에서 WebNotificationService 연동으로 변경
- **`main_screen.dart`** — 도움말 버튼 추가
- **`strings.dart`** — `notif_web_note`, `pwa_guide_*`, `watchlist_android_only` 등 신규 문자열 추가
- **`constants.dart`** — `githubReleasesUrl` 추가
- **`web/index.html`** — Service Worker 등록 스크립트 교체 (업데이트 감지 포함)
- **`web/manifest.json`** — Play Store `related_applications` 제거
- **`deploy_web.yml` / `ci.yml`** — PWA 전환 관련 주석 업데이트
- **`pubspec.yaml`** — 버전 `1.5.0+5` → `1.6.0+6`
- **`version.json`** — 최신 버전 + changelog 업데이트, `store_url` → GitHub Releases

---

## 1.5.0

- 미니게임 3종 개선 (보스 특수능력, Nitra/수류탄, Hazard Level, Pit Jaw, 무기 해금)
- 위젯 정상화 (테스트중)
- 미션 워치리스트 추가
- Deep Dive 버그 수정

---

## 1.4.0

- Deep Dive & Elite Deep Dive 정보 추가
- Trivia 시스템
- 오프라인 캐시

---

## 1.3.0

- BOSCO 푸시 알림 (Android)
- 알림 커스터마이징 (요일, 시간, 미션 타입)

---

## 1.2.0

- 3개 언어 지원 (한국어, English, 中文)
- UI/UX 개선

---

## 1.1.0

- 실시간 미션 트래커
- Double XP / Gold Rush 하이라이트

---

## 1.0.0

- 초기 릴리스
