# Enterprise Approval

A Flask based approval workflow system for internal requests. It covers
users and authentication, approval requests, multi step workflows, an audit
trail, notifications, and a dashboard, with Celery for background work and
Docker Compose for local runs.

## Features

- Authentication and user management (`app/auth`, `app/users`)
- Approval requests and workflow steps (`app/requests`, `app/approvals`,
  `app/workflows`)
- Audit trail for approval decisions (`app/audit`)
- Notifications for pending and decided requests (`app/notifications`)
- Dashboard and health endpoint (`app/dashboard`, `app/health.py`)
- Database migrations (`migrations`) and background tasks (`celery_app.py`)

## Quick start

Copy the example environment file and fill in your own local values. Never
commit a real `.env` file.

```bash
cp .env.example .env
docker compose up --build
```

Or run it directly with Python:

```bash
python -m venv .venv
pip install -r requirements.txt
python run.py
```

The API listens on http://localhost:5000 once it is running.

## Tests

```bash
python -m pytest -q
```

The test environment file `.env.test` must only ever contain dummy values.
`tests/test_env_examples_are_dummy.py` enforces that in CI: any secret,
password, token, or key value in `.env.test` or `.env.example` has to look
like a placeholder, not a real credential.

## Project layout

```text
app/            application package, one module per concern
migrations/     database migrations
tests/          unit and integration tests
config.py       configuration loaded from environment variables
celery_app.py   background task worker entry point
run.py          local development entry point
```

## License

MIT. See [LICENSE](LICENSE).
