# Transaction Monitoring Platform

A production-style backend platform built with Django and Django REST Framework for secure transaction processing, reporting, and asynchronous background workflows.

## Features

- Custom user and account model
- JWT authentication and ownership-based access control
- Deposit, withdrawal, and transfer APIs
- Transaction-safe balance updates using database transactions
- Row-level locking with `select_for_update` for concurrency safety
- Reporting APIs for account summaries, transaction breakdowns, and recent activity
- Asynchronous report generation using Celery and Redis
- Cached summary endpoint with invalidation on write operations
- Dockerized development stack with PostgreSQL, Redis, web, and worker services
- Gunicorn + Nginx production-style serving
- Automated API tests using pytest

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- Redis
- Celery
- Gunicorn
- Nginx
- Docker Compose
- Pytest

## Core Architecture

- `accounts/` → users and account entities
- `transactions/` → transaction logic and money movement APIs
- `reports/` → reporting APIs and async report generation
- `core/` → shared response and exception utilities
- `config/` → project settings and Celery configuration

## Key Engineering Highlights

### Concurrency Safety
Transfers and balance-changing operations are wrapped in `transaction.atomic()` and use row-level locking via `select_for_update()` to avoid race conditions.

### Asynchronous Processing
Long-running report generation is delegated to Celery workers using Redis as the broker and result backend.

### Performance
Account summary responses are cached and invalidated when related balance-changing operations occur.

### Security
All main APIs are protected with JWT authentication, and account-level ownership checks ensure users can only access their own resources.

## Example API Endpoints

- `POST /api/token/`
- `GET /api/accounts/`
- `POST /api/transactions/deposit/`
- `POST /api/transactions/withdraw/`
- `POST /api/transactions/transfer/`
- `GET /api/reports/accounts/<id>/summary/`
- `GET /api/reports/accounts/<id>/breakdown/`
- `GET /api/reports/accounts/<id>/recent-activity/`
- `POST /api/reports/accounts/<id>/generate/`
- `GET /api/reports/<id>/`

## Running Locally

### Non-Docker
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

Docker

docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py collectstatic --noinput

Running Tests

pytest transactions/tests/test_transactions.py -v

