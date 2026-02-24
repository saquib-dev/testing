# Autonomous Multilingual Customer Communication Agent

This repository provides a production-ready blueprint and executable Python prototype for an advanced AI agent that can:

- autonomously communicate with customers,
- proactively initiate voice calls,
- personalize responses,
- support multilingual interactions,
- integrate with CRM/ticketing systems,
- and run as a simple website for operations teams.

## Website features

The web console exposes exactly the requested flow:

1. Show a **list of customers**.
2. Let an operator press **Contact directly** for a customer.
3. The agent automatically selects the best reachable channel and performs outreach.

Routes:
- `GET /` — customer list page.
- `GET /customers` — customer list alias to avoid not-found confusion.
- `POST /contact` — triggers direct outreach for selected customer (returns clear 400 errors for unknown customers).

Run locally:

```bash
python app.py
```

Open `http://localhost:8000`.

## Capabilities

### 1) Autonomous communication orchestration
`AutonomousCommunicationAgent` coordinates the full lifecycle:

1. Receives customer context + interaction objective.
2. Generates a localized and personalized response.
3. Selects and executes a delivery channel (email, SMS, voice call), including automatic channel selection when none is explicitly requested.
4. Persists interaction history into CRM.
5. Opens/updates operational tickets for follow-up.

### 2) Voice call initiation
`VoiceCallChannel` includes an explicit `initiate_call(...)` capability and logs outbound call metadata (call ID, destination, opener script).

### 3) Professional personalization
Response composition uses customer names, objective, and topic to produce professional outreach wording, ensuring contextual and tailored communication.

### 4) Multilingual support
Built-in templates currently support:

- English (`en`)
- Spanish (`es`)
- French (`fr`)
- German (`de`)

Unknown language codes gracefully fall back to English.

Interaction requests validate supported urgency/channel values up front so bad input fails fast with clear errors.

### 5) Seamless system integration
The design uses connector interfaces:

- `CRMConnector`
- `TicketingConnector`

In-memory implementations are provided for local development and testing, while real adapters (Salesforce, Zendesk, HubSpot, custom APIs) can be implemented without modifying core orchestration logic.

## Repository layout

```text
agent/
  __init__.py
  channels.py      # Email/SMS/Voice channels (+ call initiation)
  core.py          # AutonomousCommunicationAgent orchestration
  integrations.py  # CRM/Ticketing interfaces + in-memory adapters
  language.py      # Multilingual template composer
  models.py        # Customer/request/interaction models
  web.py           # WSGI website controller
app.py             # Local website entrypoint
tests/
  test_agent.py
  test_web.py
```

## Quick start

### Run tests

```bash
python -m pytest -q
```
