# Wardrowbe — integrazione Home Assistant

> Richiede Home Assistant **2026.10.0** o successivo.

[![Built with Claude Code](https://img.shields.io/badge/Built%20with%20Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/code)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Python](https://img.shields.io/badge/Python%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/saya6k)

Un componente personalizzato di Home Assistant per [Wardrowbe](https://github.com/Anyesh/wardrowbe), il gestore di guardaroba self-hosted basato su IA. Espone analisi del guardaroba, ciclo di vita dell'outfit e cronologia delle notifiche come sensori ed entità evento, ed espone azioni per outfit, utilizzi e lavaggi come servizi.


## Funzionalità

- Autenticazione **OIDC / SSO** con qualsiasi provider supportato da Wardrowbe (PocketID, Authentik, Keycloak, Auth0, …).
- Autenticazione in **Modalità sviluppo** per chi effettua self-hosting senza aver configurato SSO.
- **Account multipli** — ogni utente Wardrowbe (o ogni installazione Wardrowbe) è una propria voce di configurazione, con un set di entità isolato.
- Polling ogni **120 secondi**.

### Entità (per account)

| Piattaforma | Entità |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash` (capi da lavare con le relative istruzioni di lavaggio; completarne uno lo segna come lavato) |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### Servizi

Tutti i servizi accettano un `config_entry_id` in modo che nelle configurazioni multi-account si possa scegliere su quale account Wardrowbe agire.

- `wardrowbe.suggest_outfit` — genera un nuovo suggerimento di outfit (restituisce l'outfit come variabile di risposta). I parametri facoltativi `temperature`, `weather_condition` e `precipitation_chance` sovrascrivono il meteo della tua posizione; `temperature` è espressa nell'unità di temperatura impostata in Wardrowbe. Anche il meteo negli outfit restituiti, negli eventi e negli attributi usa la stessa unità, indicata da `weather.temperature_unit`.
- `wardrowbe.create_outfit_suggestion` — salva un outfit composto da te (`item_ids` + `occasion`) come suggerimento in attesa; funziona anche quando l'IA interna di Wardrowbe è disattivata (restituisce l'outfit come variabile di risposta).
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — `outfit_id` facoltativo; in mancanza usa l'ultimo outfit in attesa su quell'account.
- `wardrowbe.submit_feedback` — valutazione, indicatore indossato, note.
- `wardrowbe.log_wear` / `log_wash` — Registra utilizzo / Segna come lavato.
- `wardrowbe.archive_item` / `restore_item` — Archivia capo / Ripristina capo.
- `wardrowbe.add_item` — aggiunge un capo da una foto: `image_path` (un file JPEG, PNG, WebP o HEIC in una cartella elencata in `allowlist_external_dirs`) o `image_url` (scaricato da Home Assistant; un indirizzo nella rete locale deve essere elencato in `allowlist_external_urls`), fino a 20 MB. I parametri `type`, `name`, `brand`, `primary_color`, `notes` e `skip_ai` sono facoltativi; l'IA compila ciò che lasci vuoto. Restituisce il nuovo capo.
- `wardrowbe.test_notification` — Notifica di test.

### Eventi sul bus

Ogni evento di entità viene replicato sul bus di eventi di Home Assistant (così puoi usare `trigger: event` invece di `trigger: state` sull'entità):

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

Ogni payload include il `config_entry_id` di origine.

<!-- ha-marketplace:exclude-start -->
## Installazione

### HACS (consigliata)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=saya6k&repository=ha-wardrowbe&category=integration)

1. **HACS** → cerca **Wardrowbe**
2. Installalo.
3. Riavvia Home Assistant.

### Manuale

Copia `custom_components/wardrowbe/` nella directory `config/custom_components/` di Home Assistant e riavvia.

### Sviluppo locale

Il repository include un devcontainer Python 3.14 che esegue Home Assistant su questo checkout:

```sh
scripts/develop          # HA on :8123 with the integration symlinked in
scripts/test             # ruff + mypy + pytest
```

VS Code → "Reopen in Container" utilizza `.devcontainer/devcontainer.json` ed esegue `scripts/setup` automaticamente. `scripts/test` inoltra eventuali argomenti extra a pytest (ad es. `scripts/test tests/test_config_flow.py`) e l'integrazione scrive i log in `config/home-assistant.log` a livello DEBUG.
<!-- ha-marketplace:exclude-end -->

## Configurazione

Aggiungila da **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Wardrowbe**.

### OIDC

Wardrowbe accetta solo accessi il cui token è stato rilasciato al **proprio** client OIDC (il proprio client web o, se configurato, il proprio client mobile), quindi Home Assistant accede tramite lo stesso client anziché uno separato. Nel tuo provider, aggiungi una volta l'URI di reindirizzamento di Home Assistant a quel client: `https://my.home-assistant.io/redirect/oauth` (predefinito quando l'integrazione `my` è abilitata tramite `default_config`) oppure `https://<your-ha-host>/auth/external/callback` in caso contrario. Il flusso di configurazione mostra l'URI esatto da usare. L'integrazione supporta sia **client riservati** (client_id + client_secret) sia **client pubblici** (solo client_id — code_challenge/code_verifier gestiti automaticamente). PKCE è un'opzione separata rispetto alla presenza di un secret: un client pubblico deve usarlo, ma anche un client riservato può attivarlo se il provider supporta PKCE insieme a un secret.

Nel flusso di configurazione dell'integrazione:

1. Inserisci l'URL di Wardrowbe (ad es. `https://wardrowbe.example.com`) e scegli **OIDC / SSO**.
2. L'**URL dell'issuer OIDC** e l'**ID client** vengono compilati da `/api/v1/auth/config` quando il server li pubblica (preferisce il client mobile pubblico). Per un client pubblico è sufficiente inviare; per un client riservato inserisci il suo **Secret client**. **Usa PKCE** è attivo per impostazione predefinita ed è obbligatorio se il secret è vuoto. Gli ambiti predefiniti sono `openid profile email offline_access`.
3. Completa il flusso di accesso e consenso del provider.
4. L'integrazione scambia l'`id_token` ottenuto con un JWT di Wardrowbe e salva entrambi. I token si aggiornano automaticamente; la riautenticazione viene richiesta solo se l'aggiornamento non riesce.

### Modalità sviluppo

Scegli **Modalità sviluppo** al passaggio 1 e inserisci l'`external_id` con cui accedi localmente. Funziona solo con installazioni Wardrowbe in modalità di autenticazione di sviluppo.

### Account multipli

Esegui il flusso **Aggiungi integrazione** una volta per ogni account. Ogni voce crea il proprio dispositivo, i propri sensori, le entità evento e compare nel selettore `config_entry_id` per le chiamate ai servizi. Aggiungere un altro account su un server già configurato riutilizza le sue impostazioni del client OIDC e chiede al provider di identità di mostrare la schermata di accesso, così puoi accedere con un utente diverso.

### Riconfigurazione

Apri **Impostazioni → Dispositivi e servizi → Wardrowbe → ⋮ → Riconfigura** su una voce esistente per modificarne host, `verify_ssl`, modalità di autenticazione o (per OIDC) issuer / ID client / secret client / ambiti — senza doverla rimuovere e aggiungere di nuovo. Lasciando il secret client vuoto viene mantenuto quello già salvato; passa a PKCE solo se la voce non aveva un secret fin dall'inizio.

### Assistente vocale / Strumenti LLM

Ogni account Wardrowbe registra una propria API LLM — **Wardrowbe — `<account title>`** — che colleghi esplicitamente a un agente di conversazione; non viene mai attivata automaticamente. In **Impostazioni → Assistenti vocali**, modifica un agente e selezionala dal selettore API LLM per fornire a quell'agente diciotto strumenti che coprono suggerimenti di outfit (inclusa la composizione autonoma di outfit quando l'IA interna di Wardrowbe è disattivata), statistiche del guardaroba, tracciamento dei lavaggi, aggiunta di capi da una foto e le tue misure corporee e taglie salvate. Con più account, ciascuno ottiene la propria API selezionabile. È inoltre raggiungibile tramite MCP all'indirizzo `/api/mcp/wardrowbe__<entry_id>` con un token di accesso amministratore di HA, se controlli Wardrowbe da un client MCP esterno anziché dagli agenti di conversazione di HA.

## Automazioni

#### Notifica quando viene suggerito un nuovo outfit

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

Oppure tramite il bus:

```yaml
trigger:
  - platform: event
    event_type: wardrowbe_outfit_suggested
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ trigger.event.data.name }}"
```

#### Attiva un suggerimento ogni mattina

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

## Licenza

MIT.
