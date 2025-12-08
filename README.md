# Point of Sale Backend (FastAPI)

FastAPI + SQLAlchemy backend for a food & beverage point-of-sale platform. It delivers REST APIs for employee and role management, customer handling, inventory and catalog tracking (products, categories, price lists), order processing with sessions/order lines, and loyalty/program modules. PostgreSQL backs persistence with Alembic-managed migrations, JWT-based auth/roles gate protected routes, and email workflows (activation/reset) via FastAPI-Mail templates (`app/templates/`).


## Entity Relationship Diagram
![Point of Sale ERD](docs/erd.png)


## Project Structure
```
backend/
├── app/                          # Application package
│   ├── core/                     # Pydantic settings and app config
│   ├── routes/                   # API routers (v1: auth, employees, catalog, orders, sessions)
│   ├── models/                   # SQLAlchemy models
│   ├── schemas/                  # Pydantic request/response models
│   ├── crud/                     # DB/data access and business logic helpers
│   ├── dependencies/             # FastAPI dependencies (DB, auth, roles, pagination)
│   ├── utils/                    # Helpers: auth, hashing, pagination params, error handling
│   ├── services/                 # Cross-cutting services (email sending)
│   ├── db/                       # SQLAlchemy Base and session/engine setup
│   ├── templates/                # Email templates for activation/reset flows
│   ├── static/                   # Static assets placeholder
│   └── main.py                   # FastAPI app factory, CORS, router registration, root endpoint
├── alembic/                      # Alembic migrations (env and versions)
├── alembic.ini                   # Alembic configuration
├── .env                          # Stores environment variables
├── .pre-commit-config.yaml       # Defines the pre-commit hooks 
├── requirements.txt              # Python dependencies
├── setup.cfg                     # Linting/config for flake8
└── README.md

```

## Requirements
- Python 3.11+ (recommend matching your local toolchain)
- PostgreSQL

## Environment
Configuration is loaded from `.env` (see `app/core/config.py`). Create `.env` in the project root with values similar to:
```env
PROJECT_NAME=Point_Of_Sale
PROJECT_VERSION=1.0.0

POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_DB=pos_db

SECRET_KEY=change-me
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USERNAME=user@example.com
EMAIL_PASSWORD=yourpassword
EMAIL_FROM=user@example.com

FRONTEND_URL=http://127.0.0.1:8000
```

## Database & Migrations
Migrations use Alembic and the same DSN as the app (from `.env`):
```bash
# Initialize DB schema
alembic upgrade head

# Create a new migration after model changes
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Running the API (Debug)
This project runs in debug/development mode. Make sure `.env` is present:

- **VS Code (recommended):** Use the provided `.vscode/launch.json`.
  1) Open the repo in VS Code.
  2) Create & select the virtualenv, then install deps:
     ```bash
     python -m venv .venv
     .venv\Scripts\activate        # Windows PowerShell
     # source .venv/bin/activate   # macOS/Linux
     pip install -r requirements.txt
     ```
  3) Click “Run and Debug” → choose `Python Debugger: FastAPI` → press **Start Debugging** (F5). This launches `uvicorn app.main:app --reload`.


Swagger/OpenAPI docs: `http://127.0.0.1:8000/docs`. (Production settings are not configured in this repo.)

## Authentication & Authorization
- OAuth2 password flow with JWTs (`/auth/token`, refresh via `/auth/refresh_token`).
- Access tokens validated via dependency `get_current_user`; blacklisted tokens stored in DB.
- Role-based access enforced with `dependencies.role_checker` (e.g., Superuser/Admin/Vendor guards on resource routes).

## Linting
flake8 configuration lives in `setup.cfg`:
```bash
flake8
```

## Deployment Notes
- Ensure PostgreSQL is reachable with the provided credentials.
- Set a strong `SECRET_KEY` and rotate tokens if compromised.
- Configure email credentials appropriate to your SMTP provider; templates render from `app/templates/`.


