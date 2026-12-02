# DiagramAI

DiagramAI turns a plain-English software description into an editable UML diagram. It combines Gemini for PlantUML authoring, Kroki for raster/vector rendering, and a small Flask application for a polished local workflow and saved history.

## What it solves

Writing a useful software diagram usually means translating a vague requirement into a precise representation and then learning a diagramming syntax. DiagramAI makes that first translation faster while keeping the output transparent: the generated PlantUML is always visible, editable, downloadable, and re-renderable.

## Features

- Generate use case, class, and sequence diagrams from a system description.
- Separate diagram-specific prompts for meaningful UML rather than generic syntax.
- Validate and clean LLM output before rendering; remote PlantUML includes are rejected.
- Render real PNG and SVG diagrams through Kroki, with bounded network timeouts.
- Retry renderer failures with at most **two** AI syntax-repair attempts.
- Edit, copy, download, and re-render PlantUML source.
- Export PNG, SVG, and `.puml` source; zoom, fit, and full-screen preview controls.
- SQLite-backed generation history, including reopen and delete.
- Ten editable system-description examples.
- Responsive dark developer-tool interface with useful empty, loading, and error states.

## Architecture

```text
Browser → Flask routes → validation / PlantUML service → Gemini
                  │                    │
                  │                    └→ Kroki renderer → PNG/SVG data URL → browser preview
                  └→ SQLAlchemy → SQLite history
```

Generation first validates the request, calls Gemini with the selected UML prompt, strips accidental Markdown fences, checks PlantUML markers and diagram shape, then asks Kroki to render it. On a renderer error, Gemini receives the source and a constrained repair request. This happens at most twice; the final source and useful failure message are returned for manual repair if it still cannot render.

## Stack

- Python 3, Flask, Flask Blueprints, Flask-SQLAlchemy, SQLite
- Official Google Gen AI Python SDK (Gemini)
- Kroki + PlantUML
- HTML, CSS, vanilla JavaScript, Fetch API
- Pytest, Gunicorn

## Project layout

```text
diagram-ai/
├── app/
│   ├── models/                 # SQLAlchemy Diagram model
│   ├── routes/                 # generation/render and history APIs
│   ├── services/               # LLM, prompts, validation, PlantUML, rendering
│   ├── static/                 # CSS and focused JS modules
│   └── templates/              # workspace and history pages
├── examples/system_descriptions.json
├── tests/
├── config.py
├── run.py
├── Procfile
└── requirements.txt
```

## Install and run

From this `diagram-ai` directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `GEMINI_API_KEY` in your environment (or load `.env` with your preferred shell/tool; this app deliberately does not commit or require a dotenv loader):

```sh
export GEMINI_API_KEY="your-key"
export GEMINI_MODEL="gemini-2.0-flash" # optional
python run.py
```

Open `http://127.0.0.1:5000`. The UI loads without a key, but generation clearly reports that Gemini must be configured.

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/diagrams/generate` | Generate, validate, render, and save a diagram |
| `POST` | `/api/diagrams/render` | Render manually edited PlantUML as PNG or SVG |
| `GET` | `/api/diagrams/examples` | Return the editable example systems |
| `GET` | `/api/diagrams/history` | List saved diagrams |
| `GET` | `/api/diagrams/history/<id>` | Load one saved diagram |
| `DELETE` | `/api/diagrams/history/<id>` | Delete a saved diagram |

Example generation body:

```json
{"description":"Customers browse products, pay, and track orders.","diagram_type":"use_case"}
```

## Tests

```sh
pytest -q
```

External Gemini and Kroki calls are mocked. The tests cover app startup, input validation, missing credentials, PlantUML sanitation/markers/includes, rendering errors, automatic correction and its two-attempt maximum, database save, and history operations.

## Deployment (Render)

The included `Procfile` starts Gunicorn:

```text
web: gunicorn --workers 2 --bind 0.0.0.0:$PORT run:app
```

Install `requirements.txt`, set `GEMINI_API_KEY` (and optionally `GEMINI_MODEL`, `SECRET_KEY`, and `DATABASE_URL`) in the host environment, then deploy from this directory. Render’s default filesystem is ephemeral: SQLite history will be lost across restarts unless the database is placed on a persistent disk. For durable multi-instance production use, configure a managed database through `DATABASE_URL`.

## Screenshots

Add workspace and history screenshots here for a portfolio presentation.

## Limitations

- Live generation requires a valid Gemini API key and network access to Gemini and Kroki.
- Generated diagrams are AI suggestions; review the editable source before treating it as authoritative design documentation.
- SVG is delivered as a download, rather than injected into the page, to avoid displaying untrusted SVG markup.
