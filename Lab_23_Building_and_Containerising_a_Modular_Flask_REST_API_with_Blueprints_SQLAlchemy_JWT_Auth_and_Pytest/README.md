# Lab 23 — Building and Containerising a Modular Flask REST API

## 1. Project Overview

This project implements an Inventory Management REST API for spare hardware.

The application uses a modular Flask architecture with:
- Flask Application Factory
- Flask Blueprints
- SQLAlchemy ORM
- Alembic database migrations
- Marshmallow request validation
- JWT authentication
- Role-Based Access Control (RBAC)
- Pytest automated testing
- Gunicorn production server
- Docker containerisation
- Docker Compose orchestration
- PostgreSQL 16 database
- Nginx reverse proxy

## 2. Architecture

Client → Nginx → Flask API (Gunicorn) → PostgreSQL

Services:
- Nginx: External HTTP entry point on port 8080.
- Flask API: Internal port 8000.
- PostgreSQL: Internal port 5432.
- Docker Compose: Service orchestration and health checks.

Only Nginx publishes a host port. API and database ports remain internal to the Docker network.

## 3. Technologies

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| API framework | Flask 3.0.3 |
| ORM | Flask-SQLAlchemy |
| Migrations | Flask-Migrate / Alembic |
| Validation | Marshmallow |
| Authentication | Flask-JWT-Extended |
| Testing | Pytest |
| Production server | Gunicorn |
| Database | PostgreSQL 16 |
| Reverse proxy | Nginx |
| Containerisation | Docker |
| Orchestration | Docker Compose |

## 4. Project Structure

```text
Lab_23/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── schemas.py
│   ├── extensions.py
│   ├── auth/
│   ├── items/
│   └── ...
├── migrations/
│   └── versions/
├── tests/
│   ├── conftest.py
│   ├── test_health.py
│   ├── test_auth.py
│   └── test_items.py
├── nginx/
│   └── default.conf
├── evidence/
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── entrypoint.sh
├── requirements.txt
├── requirements-dev.txt
├── pytest.ini
└── wsgi.py
```

## 5. Local Setup

Create and activate the virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

Configure environment variables using a private `.env` file.

Required settings include:

```text
SECRET_KEY=<your-secret>
JWT_SECRET_KEY=<your-jwt-secret>
DATABASE_URL=<your-database-url>
POSTGRES_USER=<your-database-user>
POSTGRES_PASSWORD=<your-database-password>
POSTGRES_DB=<your-database-name>
```

Never commit `.env` or real credentials.

## 6. Database Migrations

Apply migrations:

```bash
export FLASK_APP=wsgi:app
flask db upgrade
```

Create a migration:

```bash
flask db migrate -m "describe schema change"
flask db upgrade
```

Inspect migration history:

```bash
flask db history
```

### Schema Evolution

The final schema includes an optional `location` field on inventory items.

- Database type: VARCHAR(64)
- Nullable: Yes
- API validation: Maximum 64 characters
- Existing records remain valid with a null location.

Migration revision:

`5448af3d0dfd`

The migration was tested with SQLite upgrade, downgrade and re-upgrade, then applied to the live PostgreSQL database.

## 7. API Features

### Health

```text
GET /health
```

Checks API and database health.

### Authentication

```text
POST /api/v1/auth/register
POST /api/v1/auth/login
GET  /api/v1/auth/me
```

Authentication uses JWT bearer tokens.

### Inventory

```text
GET    /api/v1/items
POST   /api/v1/items
GET    /api/v1/items/<id>
PATCH  /api/v1/items/<id>
DELETE /api/v1/items/<id>
```

Inventory features:
- Create, read, update and delete items.
- Pagination.
- Duplicate-item conflict handling.
- Marshmallow input validation.
- Optional hardware location.
- Admin-only deletion.

### Example Item

```json
{
  "name": "wd-8tb-hdd",
  "quantity": 2,
  "price": 150,
  "location": "rack-A3"
}
```

## 8. HTTP Error Handling

The API provides structured JSON errors for common failure conditions:

| HTTP status | Meaning |
|---|---|
| 401 | Authentication required |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 405 | Method not allowed |
| 409 | Duplicate/conflicting resource |
| 415 | Unsupported media type |
| 422 | Validation failure |

## 9. Automated Tests

Run all tests:

```bash
python -m pytest
```

Additional checks:

```bash
python -m compileall -q app tests
pip check
```

Final result: **16 tests passed**.

Tests cover authentication, permissions, CRUD operations, validation, health checks, error handling and location-field regression.

## 10. Docker Deployment

Build the image:

```bash
docker build -t inventory-api:1.1 .
```

Start the stack:

```bash
docker compose up -d --build
```

Check services:

```bash
docker compose ps
```

View API logs:

```bash
docker compose logs api
```

View Nginx logs:

```bash
docker compose logs nginx
```

Check application health:

```bash
curl http://localhost:8080/health
```

Check Nginx health:

```bash
curl http://localhost:8080/nginx-health
```

## 11. Security Measures

- Non-root application user (UID 10001).
- Production Gunicorn server.
- JWT authentication.
- Role-based access control.
- Password hashing.
- Environment-based secrets.
- Database not published to the host.
- API not published directly to the host.
- Nginx reverse proxy.
- Docker health checks.
- Input validation.
- Structured error responses.
- `.gitignore` and `.dockerignore` protections.

## 12. Nginx DNS Resilience

The Nginx configuration uses Docker's internal DNS resolver:

```nginx
resolver 127.0.0.11 valid=10s ipv6=off;
```

The upstream is resolved dynamically using a variable in `proxy_pass`.

This helps prevent stale container IP addresses after service recreation.

## 13. Outage and Recovery Testing

The API was intentionally stopped to test reverse-proxy behaviour.

Observed:
- API became unavailable.
- Nginx remained running.
- Nginx health endpoint continued responding.
- Upstream connection errors were logged.
- API was restarted and returned healthy.
- Dynamic DNS resolution was configured and verified.

## 14. Database Backup

A PostgreSQL backup was created before the live schema migration:

```text
/tmp/inventory-pre-location.sql
```

The backup is outside the Git repository.

## 15. Evidence

Task evidence is stored in the `evidence/` directory.

Evidence includes:
- Project scaffold and health checks.
- SQLAlchemy models and migrations.
- Marshmallow schemas and CRUD operations.
- JWT authentication and RBAC.
- Pytest results.
- Gunicorn and Docker security.
- PostgreSQL, Compose and Nginx deployment.
- Live schema evolution and outage recovery.

## 16. Final Verification

| Check | Result |
|---|---|
| Pytest | 16 passed |
| Python compilation | Passed |
| pip check | No broken requirements |
| Docker Compose configuration | Passed |
| PostgreSQL migration | Applied |
| Location API roundtrip | Passed |
| Existing inventory records | Preserved |
| API health | Healthy |
| Database health | Healthy |
| Nginx health | Healthy |
| Outage recovery | Verified |
| DNS resilience | Configured |

## 17. Conclusion

The project demonstrates a modular, authenticated and containerised Flask REST API with PostgreSQL persistence, automated tests, production Gunicorn deployment, Nginx reverse proxying and controlled database schema evolution.

The final deployment successfully supports inventory location data while preserving existing records and maintaining service health.
