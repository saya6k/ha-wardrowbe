# Wardrowbe — Home Assistant 통합

> Home Assistant **2026.10.0** 이상이 필요합니다.

[![Built with Claude Code](https://img.shields.io/badge/Built%20with%20Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/code)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Python](https://img.shields.io/badge/Python%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/saya6k)

셀프호스팅 AI 옷장 관리자 [Wardrowbe](https://github.com/Anyesh/wardrowbe)용 Home Assistant 커스텀 컴포넌트입니다. 옷장 분석, 코디 수명주기, 알림 이력을 센서와 이벤트 엔티티로 노출하고, 코디/착용/세탁 액션을 서비스로 제공합니다.


## 기능

- **OIDC / SSO** — Wardrowbe가 지원하는 모든 프로바이더(PocketID, Authentik, Keycloak, Auth0 등)로 인증합니다.
- **개발 모드** 인증 — SSO를 설정하지 않은 셀프호스터를 위한 인증 방식입니다.
- **다중 계정** — 각 Wardrowbe 사용자(또는 각 Wardrowbe 인스턴스)마다 별도의 config entry가 생성되어 독립된 엔티티 셋을 갖습니다.
- **120초**마다 폴링합니다.

### 엔티티 (계정당)

| 플랫폼 | 엔티티 |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash` (세탁할 아이템 및 세탁 안내; 완료 처리하면 세탁 완료 표시가 기록됨) |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### 서비스

모든 서비스는 `config_entry_id`를 받으므로 다중 계정 환경에서 동작할 Wardrowbe 계정을 선택할 수 있습니다.

- `wardrowbe.suggest_outfit` — 새 코디 추천을 생성합니다(코디를 응답 변수로 반환). 선택 항목인 `temperature`, `weather_condition`, `precipitation_chance`로 현재 위치의 날씨를 덮어쓸 수 있으며, `temperature`는 Wardrowbe에 설정된 온도 단위를 따릅니다. 반환되는 코디, 이벤트 및 속성의 날씨 역시 같은 단위를 사용하며 `weather.temperature_unit`으로 표시됩니다.
- `wardrowbe.create_outfit_suggestion` — 직접 구성한 코디(`item_ids` + `occasion`)를 대기 중인 추천으로 저장합니다. Wardrowbe 내장 AI가 꺼져 있어도 동작합니다(코디를 응답 변수로 반환).
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — 코디 수락 / 거절 / 건너뛰기. `outfit_id`는 선택 사항이며, 비워 두면 해당 계정의 가장 최근 대기 중인 코디에 적용됩니다.
- `wardrowbe.submit_feedback` — 코디 평가하기(평점, 착용함 여부, 메모).
- `wardrowbe.log_wear` / `log_wash` — 착용 기록 / 세탁 완료 표시.
- `wardrowbe.archive_item` / `restore_item` — 아이템 보관 / 아이템 복원.
- `wardrowbe.add_item` — 사진으로 아이템 추가: `image_path`(`allowlist_external_dirs`에 등록된 폴더 내 JPEG, PNG, WebP 또는 HEIC 파일) 또는 `image_url`(Home Assistant가 다운로드하며, 로컬 네트워크 주소는 `allowlist_external_urls`에 등록되어야 함), 최대 20 MB. 선택 항목 `type`, `name`, `brand`, `primary_color`, `notes`, `skip_ai`를 지원하며 비워 둔 값은 AI가 채웁니다. 새 아이템을 반환합니다.
- `wardrowbe.test_notification` — 알림 테스트.

### 버스 이벤트

각 엔티티 이벤트는 Home Assistant 이벤트 버스에도 미러링됩니다(엔티티에 `trigger: state` 대신 `trigger: event` 사용 가능):

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

모든 페이로드에 원본 `config_entry_id`가 포함됩니다.

<!-- ha-marketplace:exclude-start -->
## 설치

### HACS (권장)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=saya6k&repository=ha-wardrowbe&category=integration)

1. **HACS** → **Wardrowbe** 검색
2. 설치합니다.
3. Home Assistant를 재시작합니다.

### 수동

`custom_components/wardrowbe/`를 Home Assistant의 `config/custom_components/` 디렉터리에 복사하고 재시작합니다.

### 로컬 개발

저장소에는 이 체크아웃에 대해 Home Assistant를 실행하는 Python 3.14 devcontainer가 포함되어 있습니다:

```sh
scripts/develop          # 통합을 symlink한 채 HA를 :8123에서 실행
scripts/test             # ruff + mypy + pytest
```

VS Code → "Reopen in Container"를 선택하면 `.devcontainer/devcontainer.json`이 적용되고 `scripts/setup`이 자동으로 실행됩니다. `scripts/test`는 추가 인자를 pytest로 전달하며(예: `scripts/test tests/test_config_flow.py`), 통합 로그는 DEBUG 레벨로 `config/home-assistant.log`에 기록됩니다.
<!-- ha-marketplace:exclude-end -->

## 구성

**설정 → 기기 및 서비스 → 통합 추가 → Wardrowbe**에서 추가하세요.

### OIDC

Wardrowbe는 **자체** OIDC 클라이언트(웹 클라이언트 또는 설정된 경우 모바일 클라이언트)로 발급된 토큰으로의 로그인만 허용하므로, Home Assistant도 별도 클라이언트가 아니라 같은 클라이언트로 로그인합니다. 프로바이더에서 해당 클라이언트의 redirect URI에 Home Assistant의 주소를 한 번 추가하세요: `https://my.home-assistant.io/redirect/oauth`(`default_config`의 일부로 `my` 통합이 활성화된 경우 기본값) 또는 그 외에는 `https://<your-ha-host>/auth/external/callback`입니다. 설정 흐름에서 사용할 정확한 URI를 보여줍니다. 통합은 **confidential client**(client_id + client_secret)와 **public client**(client_id만 — code_challenge/code_verifier 자동 처리)를 모두 지원합니다. PKCE는 시크릿 보유 여부와 별개의 토글입니다. public client는 반드시 사용해야 하지만, 프로바이더가 시크릿과 PKCE를 함께 지원한다면 confidential client도 PKCE를 선택해 사용할 수 있습니다.

통합 구성 흐름에서:

1. Wardrowbe URL(예: `https://wardrowbe.example.com`)을 입력하고 **OIDC / SSO**를 선택합니다.
2. 서버가 공개하면 **OIDC issuer URL**과 **클라이언트 ID**가 `/api/v1/auth/config`에서 자동으로 채워집니다(공개 모바일 클라이언트 우선). public client라면 그대로 제출하고, confidential client라면 **클라이언트 시크릿**을 입력하세요. **PKCE 사용**은 기본으로 켜져 있으며 시크릿이 비어 있으면 필수입니다. Scopes 기본값은 `openid profile email offline_access`입니다.
3. 프로바이더의 로그인 + 동의(consent) 흐름을 완료합니다.
4. 통합은 반환된 `id_token`을 Wardrowbe JWT로 교환하여 둘 다 저장합니다. 토큰은 자동으로 갱신되며, 갱신에 실패한 경우에만 재인증을 요청합니다.

### 개발 모드

1단계에서 **개발 모드**를 선택하고 로컬에서 로그인할 때 쓰는 `external_id`를 입력하세요. dev auth 모드로 실행 중인 Wardrowbe 설치본에서만 동작합니다.

### 다중 계정

계정마다 **통합 추가** 흐름을 한 번씩 실행하세요. 각 항목은 자체 기기, 센서, 이벤트 엔티티를 생성하며 서비스 호출의 `config_entry_id` 선택기에 표시됩니다. 이미 구성된 서버에 계정을 하나 더 추가하면 기존 OIDC 클라이언트 설정을 재사용하고 IdP에 로그인 화면을 요청하므로 다른 사용자로 로그인할 수 있습니다.

### 재구성

기존 항목에서 **설정 → 기기 및 서비스 → Wardrowbe → ⋮ → 재구성**을 열면 삭제 후 다시 추가할 필요 없이 호스트, `verify_ssl`, 인증 모드 또는 (OIDC의 경우) issuer/클라이언트 ID/클라이언트 시크릿/scopes를 변경할 수 있습니다. 클라이언트 시크릿을 비워 두면 기존에 저장된 값이 유지되며, 원래 시크릿이 없던 항목에서만 PKCE로 전환됩니다.

### 음성 어시스턴트 / LLM 도구

각 Wardrowbe 계정은 대화 에이전트에 명시적으로 연결하는 자체 LLM API(**Wardrowbe — `<account title>`**)를 등록하며, 자동으로 활성화되지는 않습니다. **설정 → 음성 어시스턴트**에서 에이전트를 편집하고 LLM API 선택기에서 이를 고르면, 코디 추천(Wardrowbe 내장 AI가 꺼져 있을 때 에이전트가 직접 코디를 구성하는 기능 포함), 옷장 통계, 세탁 추적, 사진으로 아이템 추가, 저장된 신체 치수 및 사이즈를 다루는 18개 도구를 에이전트에 제공할 수 있습니다. 다중 계정 환경에서는 각 계정마다 선택 가능한 고유 API가 제공됩니다. HA 자체 대화 에이전트 대신 외부 MCP 클라이언트에서 Wardrowbe를 제어하려는 경우, HA 관리자 액세스 토큰을 사용해 `/api/mcp/wardrowbe__<entry_id>`의 MCP로도 접근할 수 있습니다.

## 자동화

#### 새 코디가 추천될 때 알림 보내기

```yaml
trigger:
  - platform: state
    entity_id: event.wardrowbe_test_user_outfit_lifecycle
    attribute: event_type
    to: suggested
action:
  - service: notify.mobile_app_phone
    data:
      title: New outfit ready
      message: "{{ trigger.to_state.attributes.name }}"
```

또는 버스를 통해:

```yaml
trigger:
  - platform: event
    event_type: wardrowbe_outfit_suggested
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ trigger.event.data.name }}"
```

#### 매일 아침 코디 추천 트리거하기

```yaml
trigger:
  - platform: time
    at: "07:00:00"
action:
  - service: wardrowbe.suggest_outfit
    data:
      config_entry_id: <your-entry-id>
      occasion: work
    response_variable: suggestion
  - service: notify.mobile_app_phone
    data:
      message: "Today's outfit: {{ suggestion.name }}"
```

## 라이선스

MIT.
