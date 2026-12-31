# Wardrowbe — Home-Assistant-Integration

> Erfordert Home Assistant **2026.10.0** oder neuer.

[![Built with Claude Code](https://img.shields.io/badge/Built%20with%20Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/code)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Python](https://img.shields.io/badge/Python%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/saya6k)

Eine benutzerdefinierte Home-Assistant-Komponente für [Wardrowbe](https://github.com/Anyesh/wardrowbe), den selbst gehosteten KI-gestützten Garderoben-Manager. Stellt Garderoben-Analysen, den Outfit-Verlauf und den Benachrichtigungsverlauf als Sensoren und Ereignis-Entitäten bereit und bietet Outfit-, Trage- und Waschaktionen als Dienste an.


## Funktionen

- **OIDC / SSO**-Authentifizierung gegen jeden von Wardrowbe unterstützten Anbieter (PocketID, Authentik, Keycloak, Auth0, …).
- Authentifizierung im **Entwicklungsmodus** für Self-Hoster ohne eingerichtetes SSO.
- **Mehrere Konten** — jeder Wardrowbe-Benutzer (oder jede Wardrowbe-Instanz) erhält einen eigenen Konfigurationseintrag mit getrenntem Entitätssatz.
- Abruf alle **120 Sekunden**.

### Entitäten (pro Konto)

| Plattform | Entitäten |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash` (zu waschende Stücke mit ihren Pflegehinweisen; das Abschließen eines Eintrags markiert das Stück als gewaschen) |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### Dienste

Alle Dienste akzeptieren eine `config_entry_id`, sodass bei Setups mit mehreren Konten ausgewählt werden kann, auf welches Wardrowbe-Konto sich die Aktion bezieht.

- `wardrowbe.suggest_outfit` — erstellt einen neuen Outfit-Vorschlag (gibt das Outfit als Antwortvariable zurück). Die optionalen Felder `temperature`, `weather_condition` und `precipitation_chance` überschreiben das Wetter an deinem Standort; `temperature` wird in der in Wardrowbe eingestellten Temperatureinheit angegeben. Auch das Wetter in zurückgegebenen Outfits, Ereignissen und Attributen nutzt diese Einheit, gekennzeichnet durch `weather.temperature_unit`.
- `wardrowbe.create_outfit_suggestion` — speichert ein selbst zusammengestelltes Outfit (`item_ids` + `occasion`) als ausstehenden Vorschlag; funktioniert auch, wenn die interne KI von Wardrowbe deaktiviert ist (gibt das Outfit als Antwortvariable zurück).
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — `outfit_id` ist optional; ohne Angabe wird das neueste ausstehende Outfit des Kontos verwendet.
- `wardrowbe.submit_feedback` — Bewertung, ob getragen, Notizen.
- `wardrowbe.log_wear` / `log_wash` — Tragen erfassen / Als gewaschen markieren.
- `wardrowbe.archive_item` / `restore_item` — Stück archivieren / Stück wiederherstellen.
- `wardrowbe.add_item` — fügt ein Stück aus einem Foto hinzu: `image_path` (eine JPEG-, PNG-, WebP- oder HEIC-Datei in einem Ordner unter `allowlist_external_dirs`) oder `image_url` (wird von Home Assistant heruntergeladen; eine Adresse im lokalen Netzwerk muss in `allowlist_external_urls` stehen), höchstens 20 MB. Optional `type`, `name`, `brand`, `primary_color`, `notes` und `skip_ai`; fehlende Angaben ergänzt die KI. Gibt das neue Stück zurück.
- `wardrowbe.test_notification` — Testbenachrichtigung.

### Bus-Ereignisse

Jedes Entitäts-Ereignis wird auf dem Home-Assistant-Event-Bus gespiegelt (sodass du `trigger: event` statt `trigger: state` auf der Entität verwenden kannst):

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

Jede Payload enthält die zugehörige `config_entry_id`.

<!-- ha-marketplace:exclude-start -->
## Installation

### HACS (empfohlen)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=saya6k&repository=ha-wardrowbe&category=integration)

1. **HACS** → nach **Wardrowbe** suchen
2. Installieren.
3. Home Assistant neu starten.

### Manuell

Kopiere `custom_components/wardrowbe/` in dein Home-Assistant-Verzeichnis `config/custom_components/` und starte neu.

### Lokale Entwicklung

Das Repository enthält einen Python-3.14-Devcontainer, der Home Assistant mit diesem Checkout ausführt:

```sh
scripts/develop          # HA on :8123 with the integration symlinked in
scripts/test             # ruff + mypy + pytest
```

VS Code → „Reopen in Container“ verwendet `.devcontainer/devcontainer.json` und führt `scripts/setup` automatisch aus. `scripts/test` leitet zusätzliche Argumente an pytest weiter (z. B. `scripts/test tests/test_config_flow.py`), und die Integration protokolliert auf DEBUG-Ebene in `config/home-assistant.log`.
<!-- ha-marketplace:exclude-end -->

## Konfiguration

Füge die Integration über **Einstellungen → Geräte & Dienste → Integration hinzufügen → Wardrowbe** hinzu.

### OIDC

Wardrowbe akzeptiert nur Anmeldungen, deren Token für **seinen eigenen** OIDC-Client ausgestellt wurde (seinen Web-Client oder, falls konfiguriert, seinen mobilen Client); Home Assistant meldet sich daher über denselben Client an und nicht über einen separaten. Füge bei deinem Anbieter einmalig die Weiterleitungs-URI von Home Assistant zu diesem Client hinzu: `https://my.home-assistant.io/redirect/oauth` (Standard, wenn die `my`-Integration über `default_config` aktiviert ist) oder andernfalls `https://<your-ha-host>/auth/external/callback`. Der Konfigurationsfluss zeigt genau die zu verwendende URI an. Die Integration unterstützt sowohl **vertrauliche Clients** (client_id + client_secret) als auch **öffentliche Clients** (nur client_id — code_challenge/code_verifier werden automatisch behandelt). PKCE ist ein separates Kontrollkästchen unabhängig vom Secret: Ein öffentlicher Client muss PKCE verwenden, aber auch ein vertraulicher Client kann es aktivieren, wenn dein Anbieter PKCE zusammen mit einem Secret unterstützt.

Im Konfigurationsfluss der Integration:

1. Gib deine Wardrowbe-URL ein (z. B. `https://wardrowbe.example.com`) und wähle **OIDC / SSO**.
2. Die **OIDC-Issuer-URL** und die **Client-ID** werden automatisch aus `/api/v1/auth/config` übernommen, sofern der Server sie veröffentlicht (bevorzugt wird der öffentliche mobile Client). Bei einem öffentlichen Client einfach absenden; bei einem vertraulichen Client das **Client-Secret** eingeben. **PKCE verwenden** ist standardmäßig aktiviert und erforderlich, wenn das Secret leer bleibt. Als Scopes ist standardmäßig `openid profile email offline_access` eingetragen.
3. Schließe den Anmelde- und Einwilligungsfluss des Anbieters ab.
4. Die Integration tauscht das erhaltene `id_token` gegen ein Wardrowbe-JWT ein und speichert beides. Tokens werden automatisch aktualisiert; eine erneute Anmeldung wird nur angefordert, wenn die Aktualisierung fehlschlägt.

### Entwicklungsmodus

Wähle in Schritt 1 **Entwicklungsmodus** und gib die `external_id` ein, mit der du dich lokal anmeldest. Funktioniert nur mit Wardrowbe-Installationen im Entwicklungs-Anmeldemodus.

### Mehrere Konten

Führe den Fluss **Integration hinzufügen** einmal pro Konto aus. Jeder Eintrag erstellt ein eigenes Gerät, eigene Sensoren und Ereignis-Entitäten und erscheint in der Auswahl für `config_entry_id` bei Dienstaufrufen. Wenn du ein weiteres Konto auf einem bereits eingerichteten Server hinzufügst, werden dessen OIDC-Client-Einstellungen wiederverwendet und der Identitätsanbieter wird aufgefordert, seinen Anmeldebildschirm anzuzeigen, damit du dich als anderer Benutzer anmelden kannst.

### Neu konfigurieren

Öffne **Einstellungen → Geräte & Dienste → Wardrowbe → ⋮ → Neu konfigurieren** bei einem vorhandenen Eintrag, um Host, `verify_ssl`, Anmeldemodus oder (bei OIDC) Issuer/Client-ID/Client-Secret/Scopes zu ändern — ohne den Eintrag zu entfernen und neu hinzuzufügen. Wenn du das Client-Secret leer lässt, bleibt der bereits gespeicherte Wert erhalten; auf PKCE wird nur umgestellt, wenn der Eintrag von Anfang an kein Secret hatte.

### Sprachassistent / LLM-Werkzeuge

Jedes Wardrowbe-Konto registriert eine eigene LLM-API — **Wardrowbe — `<account title>`** — die du explizit einem Konversationsagenten zuweist; sie wird niemals automatisch aktiviert. Bearbeite unter **Einstellungen → Sprachassistenten** einen Agenten und wähle sie im Auswahlfeld für die LLM-API aus, um diesem Agenten achtzehn Werkzeuge bereitzustellen: für Outfit-Vorschläge (einschließlich eigener Outfit-Zusammenstellung, wenn die interne KI von Wardrowbe deaktiviert ist), Garderoben-Statistiken, Waschverfolgung, das Hinzufügen von Stücken aus einem Foto sowie deine gespeicherten Körpermaße und Konfektionsgrößen. Bei mehreren Konten erhält jedes eine eigene auswählbare API. Alternativ ist sie über MCP unter `/api/mcp/wardrowbe__<entry_id>` mit einem Home-Assistant-Admin-Zugriffstoken erreichbar, falls du Wardrowbe über einen externen MCP-Client statt über die eigenen Konversationsagenten von HA steuerst.

## Automatisierungen

#### Benachrichtigung bei einem neuen Outfit-Vorschlag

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

Oder über den Event-Bus:

```yaml
trigger:
  - platform: event
    event_type: wardrowbe_outfit_suggested
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ trigger.event.data.name }}"
```

#### Jeden Morgen einen Vorschlag auslösen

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

## Lizenz

MIT.
