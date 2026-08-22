# Enterprise Approval System

REST API untuk manajemen pengajuan dan persetujuan di perusahaan.

## Stack

- **Python 3.12** + **Flask 3.0**
- **PostgreSQL 16** — database utama
- **Redis 7** — cache & message broker
- **Celery** — async task (notifikasi email)
- **JWT** — authentication
- **Docker** — containerization

## Struktur Project

```
enterprise-approval/
├── app/
│   ├── core/               # Extensions, base model, response helpers
│   ├── auth/               # Login, register, logout, JWT
│   ├── users/              # User management, role assignment
│   ├── requests/           # Pengajuan CRUD
│   ├── approvals/          # Approval actions
│   ├── workflows/          # Workflow engine
│   ├── notifications/      # Email notifications (Celery tasks)
│   └── audit/              # Audit log
├── tests/
│   ├── unit/
│   └── integration/
├── migrations/             # Alembic migrations
├── config.py
├── run.py
├── celery_app.py
├── Dockerfile
└── docker-compose.yml
```

## Cara Jalankan

### Dengan Docker (recommended)

```bash
cp .env.example .env
# Edit .env sesuai kebutuhan

docker-compose up --build
```

App berjalan di: http://localhost:5000

### Manual (tanpa Docker)

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env

flask db upgrade
python run.py
```

## API Endpoints

```
GET  /health                          Health check

POST /api/v1/auth/login               Login
POST /api/v1/auth/register            Register
POST /api/v1/auth/logout              Logout
POST /api/v1/auth/refresh             Refresh token

GET  /api/v1/users                    List users (admin)
GET  /api/v1/users/{id}               Detail user

GET  /api/v1/requests                 List pengajuan
POST /api/v1/requests                 Buat pengajuan
GET  /api/v1/requests/{id}            Detail pengajuan
PUT  /api/v1/requests/{id}            Edit pengajuan
DEL  /api/v1/requests/{id}            Cancel pengajuan

POST /api/v1/requests/{id}/approve    Approve
POST /api/v1/requests/{id}/reject     Reject

GET  /api/v1/audit-logs               Audit log
GET  /api/v1/dashboard                Statistik dashboard
```

## Approval Workflow

```
Draft → Submitted → Manager Approval → Finance Approval → Approved
                                    ↘                   ↘
                                    Rejected            Rejected
```

## Testing

```bash
pytest
pytest --cov=app --cov-report=html  # dengan coverage report
```

## Roadmap

- [x] Phase 1: Flask + PostgreSQL + Docker setup
- [ ] Phase 2: Login + JWT
- [ ] Phase 3: User + Role (RBAC)
- [ ] Phase 4: Request CRUD
- [ ] Phase 5: Approval actions
- [ ] Phase 6: Workflow engine
- [ ] Phase 7: Audit log
- [ ] Phase 8: Email notifications (Celery)
- [ ] Phase 9: Testing (unit + integration)
- [ ] Phase 10: Docker + GitHub Actions CI/CD
