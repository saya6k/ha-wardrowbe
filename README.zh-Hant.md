# Wardrowbe — Home Assistant 整合

> 需要 Home Assistant **2026.10.0** 或更新版本。

[![Built with Claude Code](https://img.shields.io/badge/Built%20with%20Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/code)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Python](https://img.shields.io/badge/Python%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/saya6k)

自架 AI 衣櫥管理工具 [Wardrowbe](https://github.com/Anyesh/wardrowbe) 的 Home Assistant 自訂元件。將衣櫥數據分析、穿搭生命週期與通知紀錄公開為感測器與事件實體，並將穿搭、穿著與洗滌動作公開為服務。


## 功能

- **OIDC / SSO** — 支援 Wardrowbe 相容的任意身分提供者（PocketID、Authentik、Keycloak、Auth0 等）。
- **開發模式**驗證 — 適用於尚未設定 SSO 的自架使用者。
- **多帳戶** — 每個 Wardrowbe 使用者（或每個 Wardrowbe 執行個體）各自為獨立的設定項目，擁有彼此隔離的實體集合。
- 每 **120 秒**輪詢一次。

### 實體（依帳戶）

| 平台 | 實體 |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash`（需要洗滌的單品及其洗滌說明；完成一項即標記為已洗） |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### 服務

所有服務皆接受 `config_entry_id`，讓多帳戶環境可以指定要操作的 Wardrowbe 帳戶。

- `wardrowbe.suggest_outfit` — 產生新的穿搭建議（將穿搭作為回應變數傳回）。選填參數 `temperature`、`weather_condition` 與 `precipitation_chance` 可覆蓋所在位置的天氣；`temperature` 採用 Wardrowbe 中設定的溫度單位。傳回的穿搭、事件與屬性中的天氣同樣使用該單位，並以 `weather.temperature_unit` 標示。
- `wardrowbe.create_outfit_suggestion` — 將你自行搭配的穿搭（`item_ids` + `occasion`）儲存為待處理建議；即使 Wardrowbe 內建 AI 已關閉也能使用（將穿搭作為回應變數傳回）。
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — 接受 / 拒絕 / 略過穿搭；`outfit_id` 為選填，預設套用至該帳戶最新的待處理穿搭。
- `wardrowbe.submit_feedback` — 為穿搭評分（評分、已穿過旗標、備註）。
- `wardrowbe.log_wear` / `log_wash` — 記錄穿著 / 標記為已洗。
- `wardrowbe.archive_item` / `restore_item` — 封存單品 / 還原單品。
- `wardrowbe.add_item` — 透過照片新增單品：`image_path`（位於 `allowlist_external_dirs` 所列資料夾中的 JPEG、PNG、WebP 或 HEIC 檔案）或 `image_url`（由 Home Assistant 下載；區域網路上的位址必須列於 `allowlist_external_urls` 中），上限 20 MB。選填 `type`、`name`、`brand`、`primary_color`、`notes` 與 `skip_ai`；留空欄位會由 AI 自動補齊。傳回新單品。
- `wardrowbe.test_notification` — 測試通知。

### 事件匯流排

每個實體事件都會鏡像至 Home Assistant 事件匯流排上（因此你可以對實體使用 `trigger: event` 而非 `trigger: state`）：

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

每個酬載都包含來源的 `config_entry_id`。

<!-- ha-marketplace:exclude-start -->
## 安裝

### HACS（推薦）

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=saya6k&repository=ha-wardrowbe&category=integration)

1. **HACS** → 搜尋 **Wardrowbe**
2. 安裝。
3. 重新啟動 Home Assistant。

### 手動

將 `custom_components/wardrowbe/` 複製到 Home Assistant 的 `config/custom_components/` 目錄並重新啟動。

### 本機開發

存放庫內建一個 Python 3.14 devcontainer，可直接針對此簽出版本執行 Home Assistant：

```sh
scripts/develop          # 以符號連結載入整合並在 :8123 啟動 HA
scripts/test             # ruff + mypy + pytest
```

在 VS Code 中選擇「Reopen in Container」即可載入 `.devcontainer/devcontainer.json` 並自動為你執行 `scripts/setup`。`scripts/test` 會將額外引數轉傳給 pytest（例如 `scripts/test tests/test_config_flow.py`），整合日誌會以 DEBUG 等級寫入 `config/home-assistant.log`。
<!-- ha-marketplace:exclude-end -->

## 設定

從 **設定 → 裝置與服務 → 新增整合 → Wardrowbe** 加入。

### OIDC

Wardrowbe 僅接受核發給**其自身** OIDC 用戶端（Web 用戶端，或已設定的行動版用戶端）的權杖登入，因此 Home Assistant 會透過同一個用戶端登入，而不是另建一個用戶端。請在你的身分提供者中為該用戶端新增一次 Home Assistant 的重新導向 URI：`https://my.home-assistant.io/redirect/oauth`（當 `my` 整合作為 `default_config` 的一部分啟用時為預設值），否則為 `https://<your-ha-host>/auth/external/callback`。設定流程會顯示要使用的確切 URI。此整合同時支援**機密用戶端**（client_id + client_secret）與**公開用戶端**（僅 client_id — 自動處理 code_challenge/code_verifier）。PKCE 是獨立於是否擁有密鑰的切換開關：公開用戶端必須使用它，而如果你的提供者支援在密鑰之外同時啟用 PKCE，機密用戶端也可以選擇開啟。

在整合設定流程中：

1. 輸入你的 Wardrowbe URL（例如 `https://wardrowbe.example.com`）並選擇 **OIDC / SSO**。
2. 當伺服器公開設定時，**OIDC issuer URL** 與**用戶端 ID** 會自動從 `/api/v1/auth/config` 填入（優先使用公開的行動版用戶端）。若是公開用戶端直接送出即可；若是機密用戶端，請輸入其**用戶端密鑰**。**使用 PKCE** 預設為開啟，且在密鑰留空時為必填。範圍預設為 `openid profile email offline_access`。
3. 完成提供者的登入與同意流程。
4. 此整合會將取得的 `id_token` 交換為 Wardrowbe JWT 並同時儲存兩者。權杖會自動重新整理；僅在重新整理失敗時才會提示重新驗證。

### 開發模式

在第一步選擇**開發模式**，並輸入你本機登入時使用的 `external_id`。僅適用於以開發驗證模式執行的 Wardrowbe 安裝。

### 多帳戶

為每個帳戶各自執行一次**新增整合**流程。每個項目都會建立專屬的裝置、感測器與事件實體，並顯示在服務呼叫的 `config_entry_id` 選擇器中。在已設定過的伺服器上新增另一個帳戶時，會重複使用其 OIDC 用戶端設定，並要求身分提供者顯示登入畫面，讓你能以不同使用者身分登入。

### 重新設定

在現有項目上開啟 **設定 → 裝置與服務 → Wardrowbe → ⋮ → 重新設定**，即可變更主機、`verify_ssl`、驗證模式，或（針對 OIDC）issuer/用戶端 ID/用戶端密鑰/範圍，無需移除後重新加入。將用戶端密鑰留空會保留原本已儲存的值；只有在該項目原本就沒有密鑰時才會切換為 PKCE。

### 語音助理 / LLM 工具

每個 Wardrowbe 帳戶都會註冊專屬的 LLM API —— **Wardrowbe — `<account title>`** —— 需要由你明確指派給對話代理，永遠不會自動啟用。在**設定 → 語音助理**中編輯代理，並從 LLM API 選擇器中選取它，即可為該代理提供 18 個工具，涵蓋建議穿搭（包含在 Wardrowbe 內建 AI 關閉時由代理自行搭配穿搭）、衣櫥統計、洗滌追蹤、透過照片新增單品，以及你已儲存的身體尺寸與尺碼。設有多個帳戶時，每個帳戶都會有各自可選的 API。如果你打算從外部 MCP 用戶端而非 HA 自身的對話代理操作 Wardrowbe，也可憑 HA 管理員存取權杖透過 `/api/mcp/wardrowbe__<entry_id>` 上的 MCP 連線存取。

## 自動化

#### 建議新穿搭時發送通知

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

或透過事件匯流排：

```yaml
trigger:
  - platform: event
    event_type: wardrowbe_outfit_suggested
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ trigger.event.data.name }}"
```

#### 每天早上觸發一次穿搭建議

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

## 授權條款

MIT.
