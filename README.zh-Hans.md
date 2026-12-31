# Wardrowbe — Home Assistant 集成

> 需要 Home Assistant **2026.10.0** 或更高版本。

[![Built with Claude Code](https://img.shields.io/badge/Built%20with%20Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/code)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Python](https://img.shields.io/badge/Python%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/saya6k)

自托管 AI 衣橱管理工具 [Wardrowbe](https://github.com/Anyesh/wardrowbe) 的 Home Assistant 自定义组件。将衣橱数据分析、穿搭生命周期与通知历史以传感器和事件实体的形式呈现，并将穿搭、穿着和清洗操作公开为服务。


## 功能

- **OIDC / SSO** — 支持 Wardrowbe 兼容的任意认证提供商（PocketID、Authentik、Keycloak、Auth0 等）。
- **开发模式**认证 — 适用于未配置 SSO 的自托管用户。
- **多账户** — 每个 Wardrowbe 用户（或每个 Wardrowbe 实例）对应独立的配置条目，拥有彼此隔离的实体集合。
- 每 **120 秒**轮询一次。

### 实体（按账户）

| 平台 | 实体 |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash`（需要清洗的单品及其洗护说明；完成一项即标记已洗） |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### 服务

所有服务均接受 `config_entry_id`，以便多账户环境指定要操作的 Wardrowbe 账户。

- `wardrowbe.suggest_outfit` — 生成新的搭配推荐（将穿搭作为响应变量返回）。可选参数 `temperature`、`weather_condition` 和 `precipitation_chance` 用于覆盖所在位置的天气；`temperature` 使用 Wardrowbe 中设置的温度单位。返回的穿搭、事件和属性中的天气也使用同一单位，并以 `weather.temperature_unit` 标明。
- `wardrowbe.create_outfit_suggestion` — 将你自行组合的穿搭（`item_ids` + `occasion`）保存为待处理推荐；即使 Wardrowbe 内置 AI 已关闭也可使用（将穿搭作为响应变量返回）。
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — 采纳 / 拒绝 / 跳过穿搭；`outfit_id` 可选，默认作用于该账户最新的待处理穿搭。
- `wardrowbe.submit_feedback` — 评价穿搭（评分、已穿着标志、备注）。
- `wardrowbe.log_wear` / `log_wash` — 记录穿着 / 标记已洗。
- `wardrowbe.archive_item` / `restore_item` — 归档单品 / 恢复单品。
- `wardrowbe.add_item` — 通过照片添加单品：`image_path`（位于 `allowlist_external_dirs` 所列文件夹中的 JPEG、PNG、WebP 或 HEIC 文件）或 `image_url`（由 Home Assistant 下载；本地网络上的地址必须列在 `allowlist_external_urls` 中），最大 20 MB。可选 `type`、`name`、`brand`、`primary_color`、`notes` 和 `skip_ai`；留空字段将由 AI 自动补全。返回新单品。
- `wardrowbe.test_notification` — 测试通知。

### 事件总线

每个实体事件都会镜像到 Home Assistant 事件总线上（因此你可以在自动化中对实体使用 `trigger: event` 而非 `trigger: state`）：

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

每个载荷都包含来源的 `config_entry_id`。

<!-- ha-marketplace:exclude-start -->
## 安装

### HACS（推荐）

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=saya6k&repository=ha-wardrowbe&category=integration)

1. **HACS** → 搜索 **Wardrowbe**
2. 安装。
3. 重启 Home Assistant。

### 手动

将 `custom_components/wardrowbe/` 复制到 Home Assistant 的 `config/custom_components/` 目录并重启。

### 本地开发

仓库内置了一个 Python 3.14 devcontainer，可直接基于当前代码检出运行 Home Assistant：

```sh
scripts/develop          # 以软链接方式加载集成并在 :8123 启动 HA
scripts/test             # ruff + mypy + pytest
```

在 VS Code 中选择 "Reopen in Container" 即可加载 `.devcontainer/devcontainer.json` 并自动为你运行 `scripts/setup`。`scripts/test` 会将额外参数转发给 pytest（例如 `scripts/test tests/test_config_flow.py`），集成日志会以 DEBUG 级别输出到 `config/home-assistant.log`。
<!-- ha-marketplace:exclude-end -->

## 配置

前往 **设置 → 设备与服务 → 添加集成 → Wardrowbe** 进行添加。

### OIDC

Wardrowbe 仅接受签发给**其自身** OIDC 客户端（Web 客户端，或已配置的移动端客户端）的令牌登录，因此 Home Assistant 会通过同一个客户端登录，而不是单独创建一个客户端。请在你的身份提供商中为该客户端添加一次 Home Assistant 的重定向 URI：`https://my.home-assistant.io/redirect/oauth`（当 `my` 集成作为 `default_config` 的一部分启用时为默认值），否则为 `https://<your-ha-host>/auth/external/callback`。配置流程会显示需要使用的确切 URI。该集成同时支持**机密客户端**（client_id + client_secret）和**公共客户端**（仅 client_id — 自动处理 code_challenge/code_verifier）。PKCE 是独立于是否拥有密钥的开关：公共客户端必须使用它，而如果你的提供商支持在密钥之外同时启用 PKCE，机密客户端也可以选择开启。

在集成配置流程中：

1. 输入你的 Wardrowbe URL（例如 `https://wardrowbe.example.com`）并选择 **OIDC / SSO**。
2. 当服务器公开相关配置时，**OIDC issuer URL** 和**客户端 ID** 会自动从 `/api/v1/auth/config` 填入（优先使用公共移动端客户端）。对于公共客户端直接提交即可；对于机密客户端，请输入其**客户端密钥**。**使用 PKCE** 默认开启，如果密钥留空则为必选项。作用域默认为 `openid profile email offline_access`。
3. 完成提供商的登录与授权确认流程。
4. 该集成会将得到的 `id_token` 兑换为 Wardrowbe JWT 并同时保存两者。令牌会自动刷新；仅在刷新失败时才会提示重新认证。

### 开发模式

在第一步中选择 **开发模式**，然后输入你本地登录所用的 `external_id`。仅适用于以开发认证模式运行的 Wardrowbe 实例。

### 多账户

为每个账户分别运行一次**添加集成**流程。每个条目都会创建各自的设备、传感器和事件实体，并出现在服务调用的 `config_entry_id` 选择器中。在已配置过的服务器上继续添加账户时，会复用其 OIDC 客户端设置，并要求身份提供商显示登录页面，以便你切换为其他用户登录。

### 重新配置

在现有条目上打开 **设置 → 设备与服务 → Wardrowbe → ⋮ → 重新配置**，即可修改主机、`verify_ssl`、认证模式，或（针对 OIDC）issuer/客户端 ID/客户端密钥/作用域，无需删除后重新添加。将客户端密钥留空会保留原先已保存的值；只有当该条目原本没有密钥时才会切换为 PKCE。

### 语音助手 / LLM 工具

每个 Wardrowbe 账户都会注册其专属的 LLM API —— **Wardrowbe — `<account title>`** —— 需要你手动关联到对话代理，永远不会自动启用。在**设置 → 语音助手**中编辑一个代理，并从 LLM API 选择器中选中它，即可为该代理提供 18 个工具，涵盖穿搭推荐（包括在 Wardrowbe 内置 AI 关闭时由代理自行组合穿搭）、衣橱统计、清洗追踪、通过照片添加单品，以及你保存的身材尺寸与尺码。在多账户场景下，每个账户都有各自可选的 API。如果你打算从外部 MCP 客户端而非 HA 自身的对话代理驱动 Wardrowbe，也可以凭 HA 管理员访问令牌通过 `/api/mcp/wardrowbe__<entry_id>` 上的 MCP 进行访问。

## 自动化

#### 推荐新穿搭时发送通知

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

或通过事件总线：

```yaml
trigger:
  - platform: event
    event_type: wardrowbe_outfit_suggested
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ trigger.event.data.name }}"
```

#### 每天早上触发一次穿搭推荐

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

## 许可证

MIT.
