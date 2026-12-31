# Wardrowbe — intégration Home Assistant

> Nécessite Home Assistant **2026.10.0** ou ultérieur.

[![Built with Claude Code](https://img.shields.io/badge/Built%20with%20Claude%20Code-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/code)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-41BDF5?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![HACS](https://img.shields.io/badge/HACS-Default-41BDF5?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Python](https://img.shields.io/badge/Python%203.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/saya6k)

Une intégration personnalisée Home Assistant pour [Wardrowbe](https://github.com/Anyesh/wardrowbe), le gestionnaire de garde-robe auto-hébergé propulsé par l'IA. Elle expose les statistiques de la garde-robe, le cycle de vie des tenues et l'historique des notifications sous forme de capteurs et d'entités d'événement, et fournit des services pour les actions liées aux tenues, au port et au lavage.


## Fonctionnalités

- Authentification **OIDC / SSO** auprès de tout fournisseur pris en charge par Wardrowbe (PocketID, Authentik, Keycloak, Auth0, …).
- Authentification en **Mode développement** pour les utilisateurs auto-hébergés qui n'ont pas configuré le SSO.
- **Comptes multiples** — chaque utilisateur Wardrowbe (ou chaque instance Wardrowbe) dispose de sa propre entrée de configuration, avec un ensemble d'entités isolé.
- Interrogation toutes les **120 secondes**.

### Entités (par compte)

| Plateforme | Entités |
|---|---|
| `sensor` | `total_items`, `items_ready`, `items_processing`, `items_archived`, `total_outfits`, `outfits_this_week`, `outfits_this_month`, `acceptance_rate`, `average_rating`, `total_wears`, `most_worn_item`, `top_color`, `last_outfit_status`, `notifications_last_24h` |
| `binary_sensor` | `api_healthy`, `has_pending_outfit` |
| `todo` | `to_wash` (articles à laver avec leurs instructions d'entretien ; en cocher un le marque comme lavé) |
| `event` | `outfit` (suggested / accepted / rejected / skipped / feedback_submitted), `notification` (sent / failed), `wear` (logged), `wash` (logged) |

### Services

Tous les services acceptent un paramètre `config_entry_id` afin que les configurations multi-comptes puissent choisir sur quel compte Wardrowbe agir.

- `wardrowbe.suggest_outfit` — génère une nouvelle suggestion de tenue (renvoie la tenue dans une variable de réponse). Les options `temperature`, `weather_condition` et `precipitation_chance` remplacent la météo locale ; `temperature` est exprimée dans l'unité de température définie dans Wardrowbe. La météo dans les tenues renvoyées, les événements et les attributs utilise également cette unité, indiquée par `weather.temperature_unit`.
- `wardrowbe.create_outfit_suggestion` — enregistre une tenue que vous avez composée (`item_ids` + `occasion`) comme suggestion en attente ; fonctionne même lorsque l'IA interne de Wardrowbe est désactivée (renvoie la tenue dans une variable de réponse).
- `wardrowbe.accept_outfit` / `reject_outfit` / `skip_outfit` — `outfit_id` facultatif ; utilise par défaut la dernière tenue en attente sur ce compte.
- `wardrowbe.submit_feedback` — note, indicateur de port, notes.
- `wardrowbe.log_wear` / `log_wash` — Noter un port / Marquer comme lavé.
- `wardrowbe.archive_item` / `restore_item` — Archiver l'article / Restaurer l'article.
- `wardrowbe.add_item` — ajoute un article à partir d'une photo : `image_path` (un fichier JPEG, PNG, WebP ou HEIC dans un dossier listé dans `allowlist_external_dirs`) ou `image_url` (téléchargé par Home Assistant ; une adresse sur votre réseau local doit figurer dans `allowlist_external_urls`), 20 Mo maximum. Les champs `type`, `name`, `brand`, `primary_color`, `notes` et `skip_ai` sont facultatifs ; l'IA complète ce que vous laissez vide. Renvoie le nouvel article.
- `wardrowbe.test_notification` — Notification de test.

### Événements du bus

Chaque événement d'entité est répercuté sur le bus d'événements de Home Assistant (vous pouvez donc utiliser `trigger: event` au lieu de `trigger: state` sur l'entité) :

`wardrowbe_outfit_suggested`, `wardrowbe_outfit_accepted`, `wardrowbe_outfit_rejected`, `wardrowbe_outfit_skipped`, `wardrowbe_outfit_feedback_submitted`, `wardrowbe_notification_sent`, `wardrowbe_notification_failed`, `wardrowbe_wear_logged`, `wardrowbe_wash_logged`.

Chaque charge utile inclut l'identifiant d'origine `config_entry_id`.

<!-- ha-marketplace:exclude-start -->
## Installation

### HACS (recommandé)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=saya6k&repository=ha-wardrowbe&category=integration)

1. **HACS** → recherchez **Wardrowbe**
2. Installez-le.
3. Redémarrez Home Assistant.

### Manuelle

Copiez `custom_components/wardrowbe/` dans votre dossier `config/custom_components/` de Home Assistant et redémarrez.

### Développement local

Le dépôt inclut un devcontainer Python 3.14 qui exécute Home Assistant avec cette copie de travail :

```sh
scripts/develop          # HA on :8123 with the integration symlinked in
scripts/test             # ruff + mypy + pytest
```

VS Code → « Reopen in Container » utilise `.devcontainer/devcontainer.json` et exécute `scripts/setup` pour vous. `scripts/test` transmet les arguments supplémentaires à pytest (par ex. `scripts/test tests/test_config_flow.py`), et l'intégration enregistre ses journaux dans `config/home-assistant.log` au niveau DEBUG.
<!-- ha-marketplace:exclude-end -->

## Configuration

Ajoutez-la depuis **Paramètres → Appareils et services → Ajouter une intégration → Wardrowbe**.

### OIDC

Wardrowbe n'accepte que les connexions dont le jeton a été délivré à **son propre** client OIDC (son client web ou, s'il est configuré, son client mobile) : Home Assistant se connecte donc via ce même client plutôt que via un client distinct. Dans votre fournisseur d'identité, ajoutez une fois l'URI de redirection de Home Assistant à ce client : `https://my.home-assistant.io/redirect/oauth` (par défaut lorsque l'intégration `my` est activée via `default_config`) ou `https://<your-ha-host>/auth/external/callback` sinon. Le flux de configuration affiche l'URI exacte à utiliser. L'intégration prend en charge aussi bien les **clients confidentiels** (client_id + client_secret) que les **clients publics** (client_id uniquement — code_challenge/code_verifier gérés automatiquement). PKCE est un réglage distinct de la présence d'un secret : un client public doit l'utiliser, mais un client confidentiel peut également l'activer si votre fournisseur prend en charge PKCE avec un secret.

Dans le flux de configuration de l'intégration :

1. Saisissez l'URL de votre instance Wardrowbe (par ex. `https://wardrowbe.example.com`) et choisissez **OIDC / SSO**.
2. L'**URL de l'émetteur OIDC** et l'**ID client** sont préremplis depuis `/api/v1/auth/config` lorsque le serveur les publie (il privilégie le client mobile public). Pour un client public, validez simplement ; pour un client confidentiel, saisissez son **Secret client**. **Utiliser PKCE** est activé par défaut et obligatoire si le secret est vide. Les portées par défaut sont `openid profile email offline_access`.
3. Terminez le processus de connexion et de consentement du fournisseur.
4. L'intégration échange l'`id_token` obtenu contre un JWT Wardrowbe et enregistre les deux. Les jetons sont rafraîchis automatiquement ; une réauthentification n'est demandée qu'en cas d'échec du rafraîchissement.

### Mode développement

Choisissez **Mode développement** à l'étape 1 et saisissez l'`external_id` avec lequel vous vous connectez localement. Ne fonctionne qu'avec les installations Wardrowbe en mode d'authentification de développement.

### Comptes multiples

Exécutez le flux **Ajouter une intégration** une fois par compte. Chaque entrée crée son propre appareil, ses capteurs, ses entités d'événement, et apparaît dans le sélecteur `config_entry_id` pour les appels de service. L'ajout d'un autre compte sur un serveur déjà configuré réutilise ses paramètres de client OIDC et demande au fournisseur d'identité d'afficher son écran de connexion afin que vous puissiez vous connecter avec un autre utilisateur.

### Reconfigurer

Ouvrez **Paramètres → Appareils et services → Wardrowbe → ⋮ → Reconfigurer** sur une entrée existante pour modifier son hôte, `verify_ssl`, le mode d'authentification ou (pour OIDC) l'émetteur / l'ID client / le secret client / les portées — sans avoir à supprimer puis réajouter l'entrée. Laisser le secret client vide conserve la valeur déjà enregistrée ; l'intégration ne passe à PKCE que si l'entrée n'avait pas de secret au départ.

### Assistant vocal / Outils LLM

Chaque compte Wardrowbe enregistre sa propre API LLM — **Wardrowbe — `<account title>`** — que vous associez explicitement à un agent de conversation ; elle n'est jamais activée automatiquement. Dans **Paramètres → Assistants vocaux**, modifiez un agent et sélectionnez-la dans le sélecteur d'API LLM pour donner à cet agent dix-huit outils couvrant les suggestions de tenues (y compris la composition de tenues lui-même lorsque l'IA interne de Wardrowbe est désactivée), les statistiques de la garde-robe, le suivi du lavage, l'ajout d'articles à partir d'une photo ainsi que vos mensurations et tailles enregistrées. Avec plusieurs comptes, chacun obtient sa propre API sélectionnable. Elle est également accessible via MCP à l'adresse `/api/mcp/wardrowbe__<entry_id>` avec un jeton d'accès administrateur Home Assistant, si vous pilotez Wardrowbe depuis un client MCP externe plutôt que depuis les agents de conversation de HA.

## Automatisations

#### Notifier lorsqu'une nouvelle tenue est suggérée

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

Ou via le bus :

```yaml
trigger:
  - platform: event
    event_type: wardrowbe_outfit_suggested
action:
  - service: notify.mobile_app_phone
    data:
      message: "{{ trigger.event.data.name }}"
```

#### Déclencher une suggestion chaque matin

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

## Licence

MIT.
