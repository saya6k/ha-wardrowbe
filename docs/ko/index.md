# Wardrowbe — Home Assistant 통합

> Home Assistant **2026.10.0** 이상이 필요합니다.

셀프호스팅 AI 옷장 관리자 [Wardrowbe](https://github.com/Anyesh/wardrowbe)용 Home Assistant 커스텀 컴포넌트. 옷장 분석, 아웃핏 수명주기, 알림 이력을 sensor·event 엔티티로 노출하고, 아웃핏/착용/세탁 액션을 서비스로 제공합니다.


## 기능

- **OIDC / SSO** — Wardrowbe가 지원하는 모든 프로바이더(PocketID, Authentik, Keycloak, Auth0 등)로 인증.
- **개발 모드** 인증 — SSO를 설정하지 않은 셀프호스터용.
- **다중 계정** — Wardrowbe 사용자(또는 Wardrowbe 인스턴스)마다 별도 config entry를 만들어 엔티티 셋을 분리.
- **120초**마다 폴링.

### 엔티티 (계정당)

| 플랫폼 | 엔티티 |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash` (세탁이 필요한 아이템과 세탁 방법; 완료 처리하면 세탁이 기록됨) |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### 서비스

모든 서비스는 `config_entry_id`를 받으므로 다중 계정 설정에서 어느 Wardrowbe 계정에 대해 동작할지 선택할 수 있습니다.

- `wardrowbe.suggest_outfit` — 새 아웃핏 추천 생성 (응답 변수로 아웃핏 반환). 선택 항목 `temperature`, `weather_condition`, `precipitation_chance`로 위치 기반 날씨를 수동 설정할 수 있음. `temperature`는 Wardrowbe에 설정한 온도 단위로 입력. 응답·이벤트·속성의 코디 날씨도 같은 단위이며 `weather.temperature_unit`에 표시됨.
- `wardrowbe.create_outfit_suggestion` — 직접 고른 아이템(`item_ids` + `occasion`)으로 아웃핏을 만들어 대기 중인 추천으로 저장. Wardrowbe 내장 AI가 꺼져 있어도 동작 (응답 변수로 아웃핏 반환).
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — `outfit_id` 선택적; 기본값은 해당 계정의 최신 pending 아웃핏.
- `wardrowbe.submit_feedback` — 평점, 착용 여부, 메모.
- `wardrowbe.log_wear` / `log_wash`.
- `wardrowbe.archive_item` / `restore_item`.
- `wardrowbe.add_item` — 사진으로 아이템 추가: `image_path`(`allowlist_external_dirs`에 있는 폴더의 JPEG, PNG, WebP, HEIC 파일) 또는 `image_url`(Home Assistant가 내려받음, 로컬 네트워크 주소는 `allowlist_external_urls`에 등록해야 함), 최대 20MB. 선택 항목 `type`, `name`, `brand`, `primary_color`, `notes`, `skip_ai`; 비운 값은 AI가 채움. 새 아이템을 응답으로 반환.
- `wardrowbe.test_notification`.

### 버스 이벤트

각 엔티티 이벤트는 Home Assistant 이벤트 버스에도 미러링됩니다 (엔티티에 `trigger: state` 대신 `trigger: event` 사용 가능):

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

모든 페이로드에 원본 `config_entry_id`가 포함됩니다.

## 설치

### HACS (권장)

1. **HACS** → **Wardrowbe** 검색
2. 설치.
3. Home Assistant 재시작.
4. **설정 → 기기 및 서비스 → 통합 추가 → Wardrowbe**.

### 수동

`custom_components/wardrowbe/`를 Home Assistant의 `config/custom_components/`에 복사 후 재시작.

### 로컬 개발

repo에는 Python 3.14 devcontainer가 포함되어 있어 이 체크아웃에 대해 Home Assistant를 실행합니다:

```sh
scripts/develop          # 통합을 symlink한 채 HA를 :8123에서 실행
scripts/test             # ruff + mypy + pytest
```

VS Code → "Reopen in Container"를 선택하면 `.devcontainer/devcontainer.json`이 적용되며 `scripts/setup`이 자동 실행됩니다. `scripts/test`는 추가 인자를 pytest로 그대로 전달하고(예: `scripts/test tests/test_config_flow.py`), 통합 로그는 DEBUG 레벨로 `config/home-assistant.log`에 기록됩니다.

## 구성

### OIDC

Wardrowbe는 **자체** OIDC 클라이언트(웹 클라이언트, 또는 설정된 경우 모바일 클라이언트)로 발급된 토큰만 받으므로, Home Assistant도 별도 클라이언트가 아니라 같은 클라이언트로 로그인합니다. 프로바이더에서 그 클라이언트의 redirect URI에 Home Assistant 주소를 한 번 추가하세요: `https://my.home-assistant.io/redirect/oauth`(`default_config`에 포함된 `my` 통합이 켜져 있는 기본 상태) 또는 그 외에는 `https://<your-ha-host>/auth/external/callback`. 설정 화면에 실제로 쓸 URI가 표시됩니다. 통합은 **confidential client**(client_id + client_secret)와 **public client**(client_id만 — code_challenge/code_verifier 자동 처리) 모두 지원합니다. PKCE는 시크릿 유무와 별개의 토글입니다: public client는 반드시 사용해야 하고, confidential client도 프로바이더가 시크릿과 PKCE를 함께 지원한다면 켤 수 있습니다.

통합 config flow에서:

1. Wardrowbe URL(예: `https://wardrowbe.example.com`) 입력 후 **OIDC / SSO** 선택.
2. 서버가 공개하면 **OIDC issuer URL**과 **client ID**가 `/api/v1/auth/config`에서 자동으로 채워집니다(공개 모바일 클라이언트 우선). public client라면 그대로 제출하고, confidential client라면 **client secret**을 입력하세요. **PKCE 사용**은 기본값 켜짐이며 시크릿을 비워두면 필수입니다. Scope 기본값은 `openid profile email offline_access`.
3. 프로바이더의 로그인 + consent 플로 완료.
4. 통합이 받은 `id_token`을 Wardrowbe JWT로 교환하여 둘 다 저장합니다. 토큰은 자동 갱신되며, 갱신 실패 시에만 재인증을 요청합니다.

### 개발 모드

1단계에서 **Development mode** 선택 후 로컬에서 로그인하는 `external_id`를 입력. dev auth 모드로 실행 중인 Wardrowbe 인스턴스에서만 동작.

### 다중 계정

계정마다 **통합 추가** 플로를 한 번씩 실행. 각 entry는 자체 device, sensor, event 엔티티를 만들고, 서비스 호출의 `config_entry_id` 선택지에 나타납니다. 이미 등록된 서버에 계정을 추가하면 기존 OIDC 클라이언트 설정을 그대로 불러오고, IdP 로그인 화면이 다시 표시되어 다른 사용자로 로그인할 수 있습니다.

### 재구성

기존 entry의 **Settings → Devices & Services → Wardrowbe → ⋮ → Reconfigure**에서 host, `verify_ssl`, 인증 모드, (OIDC의 경우) issuer/client ID/client secret/scope를 삭제 후 재등록 없이 변경할 수 있습니다. client secret을 비워두면 기존에 저장된 값이 유지되며, 원래 secret이 없던 entry에서만 PKCE로 전환됩니다.

## 자동화

#### 새 아웃핏 제안 시 알림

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

#### 매일 아침 아웃핏 제안 트리거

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
