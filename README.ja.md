# Wardrowbe — Home Assistant 統合

> Home Assistant **2026.10.0** 以降が必要です。

[![Built with Claude Code](https://img.shields.io/badge/Built%20with%20Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/code)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Python](https://img.shields.io/badge/Python%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/saya6k)

セルフホスト型の AI ワードローブ管理アプリ [Wardrowbe](https://github.com/Anyesh/wardrowbe) 向けの Home Assistant カスタムコンポーネントです。ワードローブの統計分析、コーデのライフサイクル、通知履歴をセンサーやイベントエンティティとして公開し、コーデ・着用・洗濯のアクションをサービスとして提供します。


## 機能

- **OIDC / SSO** — Wardrowbe がサポートするあらゆるプロバイダー（PocketID、Authentik、Keycloak、Auth0 など）での認証に対応。
- **開発モード** 認証 — SSO を構成していないセルフホスター向け。
- **複数アカウント** — Wardrowbe のユーザー（または Wardrowbe インスタンス）ごとに独立した設定エントリを作成し、分離されたエンティティセットを提供。
- **120 秒**ごとにポーリング。

### エンティティ（アカウントごと）

| プラットフォーム | エンティティ |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash`（洗濯が必要なアイテムとお手入れ方法。完了にすると洗濯済みにする記録が行われます） |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### サービス

すべてのサービスは `config_entry_id` を受け取るため、複数アカウント構成でも操作対象の Wardrowbe アカウントを選択できます。

- `wardrowbe.suggest_outfit` — 新しいコーディネート提案を作成します（コーデをレスポンス変数として返します）。任意の `temperature`、`weather_condition`、`precipitation_chance` で現在地の天気を上書きできます。`temperature` は Wardrowbe で設定した温度単位に従います。返されるコーデ・イベント・属性内の天気も同じ単位になり、`weather.temperature_unit` で示されます。
- `wardrowbe.create_outfit_suggestion` — 自分で組み合わせたコーデ（`item_ids` + `occasion`）を保留中の提案として保存します。Wardrowbe の内蔵 AI が無効でも動作します（コーデをレスポンス変数として返します）。
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — コーデを承認 / 却下 / スキップします。`outfit_id` は任意で、省略時はそのアカウントの最新の保留中コーデが対象になります。
- `wardrowbe.submit_feedback` — コーデを評価します（評価、着用済みフラグ、メモ）。
- `wardrowbe.log_wear` / `log_wash` — 着用を記録 / 洗濯済みにする。
- `wardrowbe.archive_item` / `restore_item` — アイテムをアーカイブ / アイテムを復元。
- `wardrowbe.add_item` — 写真からアイテムを追加：`image_path`（`allowlist_external_dirs` に含まれるフォルダー内の JPEG、PNG、WebP、または HEIC ファイル）または `image_url`（Home Assistant がダウンロードします。ローカルネットワーク上のアドレスは `allowlist_external_urls` に登録されている必要があります）、最大 20 MB。任意の `type`、`name`、`brand`、`primary_color`、`notes`、`skip_ai` を指定でき、空欄の項目は AI が補完します。新しいアイテムを返します。
- `wardrowbe.test_notification` — テスト通知。

### バスイベント

各エンティティのイベントは Home Assistant のイベントバスにもミラーリングされます（エンティティの `trigger: state` の代わりに `trigger: event` を使用可能）：

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

すべてのペイロードに発生元の `config_entry_id` が含まれます。

<!-- ha-marketplace:exclude-start -->
## インストール

### HACS（推奨）

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=saya6k&repository=ha-wardrowbe&category=integration)

1. **HACS** → **Wardrowbe** を検索
2. インストールします。
3. Home Assistant を再起動します。

### 手動

`custom_components/wardrowbe/` を Home Assistant の `config/custom_components/` ディレクトリにコピーして再起動します。

### ローカル開発

リポジトリには、このチェックアウトに対して Home Assistant を実行する Python 3.14 devcontainer が含まれています：

```sh
scripts/develop          # 統合を symlink した状態で HA を :8123 で起動
scripts/test             # ruff + mypy + pytest
```

VS Code → "Reopen in Container" を選択すると `.devcontainer/devcontainer.json` が読み込まれ、`scripts/setup` が自動的に実行されます。`scripts/test` は追加の引数を pytest に転送し（例：`scripts/test tests/test_config_flow.py`）、統合のログは DEBUG レベルで `config/home-assistant.log` に出力されます。
<!-- ha-marketplace:exclude-end -->

## 設定

**設定 → デバイスとサービス → 統合を追加 → Wardrowbe** から追加します。

### OIDC

Wardrowbe は**自身の** OIDC クライアント（Web クライアント、または設定されている場合はモバイルクライアント）に対して発行されたトークンでのサインインのみを受け付けるため、Home Assistant も別のクライアントではなく同じクライアント経由でサインインします。プロバイダー側で、そのクライアントのリダイレクト URI に Home Assistant のアドレスを一度だけ追加してください：`https://my.home-assistant.io/redirect/oauth`（`default_config` の一部として `my` 統合が有効な場合のデフォルト）またはそれ以外の場合は `https://<your-ha-host>/auth/external/callback` です。設定フローに実際に使用する正確な URI が表示されます。統合は **confidential クライアント**（client_id + client_secret）と **パブリッククライアント**（client_id のみ — code_challenge/code_verifier を自動処理）の両方をサポートしています。PKCE はシークレットの有無とは独立したトグルです。パブリッククライアントでは使用が必須ですが、プロバイダーがシークレットと PKCE の併用に対応している場合は confidential クライアントでも有効にできます。

統合の設定フローで：

1. Wardrowbe の URL（例：`https://wardrowbe.example.com`）を入力し、**OIDC / SSO** を選択します。
2. サーバーが公開している場合、**OIDC issuer URL** と **クライアント ID** は `/api/v1/auth/config` から自動入力されます（パブリックなモバイルクライアントを優先）。パブリッククライアントならそのまま送信し、confidential クライアントなら**クライアントシークレット**を入力してください。**PKCE を使用** はデフォルトでオンになっており、シークレットが空欄の場合は必須です。スコープのデフォルトは `openid profile email offline_access` です。
3. プロバイダーのログインと同意フローを完了します。
4. 統合は取得した `id_token` を Wardrowbe JWT と交換し、両方を保存します。トークンは自動的に更新され、更新に失敗した場合のみ再認証を求めます。

### 開発モード

ステップ 1 で **開発モード** を選択し、ローカルでログインする際に使用する `external_id` を入力します。開発用認証モードで動作している Wardrowbe インスタンスでのみ利用できます。

### 複数アカウント

アカウントごとに**統合を追加**フローを 1 回ずつ実行します。各エントリが独自のデバイス、センサー、イベントエンティティを作成し、サービス呼び出しの `config_entry_id` セレクターに表示されます。すでに設定済みのサーバーに別のアカウントを追加すると、既存の OIDC クライアント設定が再利用され、ID プロバイダーにログイン画面の表示が要求されるため、別のユーザーとしてサインインできます。

### 再構成

既存のエントリで **設定 → デバイスとサービス → Wardrowbe → ⋮ → 再構成** を開くと、削除して追加し直すことなくホスト、`verify_ssl`、認証モード、または（OIDC の場合）issuer・クライアント ID・クライアントシークレット・スコープを変更できます。クライアントシークレットを空欄のままにすると保存済みの値が保持され、もともとシークレットがなかったエントリの場合のみ PKCE に切り替わります。

### 音声アシスタント / LLM ツール

各 Wardrowbe アカウントは、会話エージェントに明示的に割り当てる専用の LLM API（**Wardrowbe — `<account title>`**）を登録します。これが自動で有効化されることはありません。**設定 → 音声アシスタント** でエージェントを編集し、LLM API セレクターから選択すると、コーディネート提案（Wardrowbe の内蔵 AI がオフのときにエージェント自身でコーデを組む機能を含む）、ワードローブの統計、洗濯の追跡、写真からのアイテム追加、保存された身体測定値やサイズを扱う 18 個のツールをエージェントに付与できます。複数アカウントがある場合は、それぞれに選択可能な API が用意されます。HA 自身の会話エージェントではなく外部の MCP クライアントから Wardrowbe を操作したい場合は、HA 管理者アクセストークンを用いて `/api/mcp/wardrowbe__<entry_id>` の MCP 経由でもアクセスできます。

## オートメーション

#### 新しいコーデが提案されたときに通知する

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

またはイベントバス経由で：

```yaml
trigger:
  - platform: event
    event_type: wardrowbe_outfit_suggested
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ trigger.event.data.name }}"
```

#### 毎朝コーディネート提案をトリガーする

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

## ライセンス

MIT.
