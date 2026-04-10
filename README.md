# Transaction Monitoring Platform

A production-grade backend system that simulates real-world financial transaction processing with strong guarantees around consistency, concurrency, security, and reliability.

---

## Overview

This project implements a transaction processing platform that supports deposits, withdrawals, and transfers between accounts, along with reporting and asynchronous workflows.

The system is intentionally designed to reflect real backend engineering challenges rather than simple CRUD patterns, focusing on:

- consistency under concurrent access
- correctness of financial operations
- secure and scoped API access
- performance via caching
- asynchronous background processing
- production-style deployment

---

## Key Features

- Custom user and account domain modeling
- JWT-based authentication with ownership enforcement
- Deposit, withdrawal, and transfer operations
- Atomic balance updates using database transactions
- Row-level locking (`select_for_update`) for concurrency safety
- Reporting endpoints (account summary, breakdown, activity)
- Asynchronous report generation using Celery and Redis
- Cache layer with explicit invalidation on write operations
- Dockerized environment with PostgreSQL and Redis
- Gunicorn application server with Nginx reverse proxy
- Health check endpoint for system monitoring
- Swagger/OpenAPI documentation
- Pagination for scalable list endpoints
- Structured logging for observability
- Automated testing using pytest

---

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

---

## System Architecture

Client (Swagger / curl)
↓
Nginx (reverse proxy)
↓
Gunicorn (WSGI server)
↓
Django (API layer)
↓
┌───────────────┬───────────────┐
│ PostgreSQL    │ Redis         │
│ (data store)  │ (cache + queue)│
└───────────────┴───────────────┘
↓
Celery Worker
(async processing)

---

## Core Modules

- `accounts/` → user and account entities
- `transactions/` → balance-changing operations and business logic
- `reports/` → analytics and asynchronous report generation
- `core/` → shared utilities (responses, exceptions, health checks)
- `config/` → project configuration and Celery setup

---

## Engineering Highlights

### Concurrency Safety
Balance-changing operations are wrapped in `transaction.atomic()` and use row-level locking via `select_for_update()` to prevent race conditions and ensure correctness under concurrent access.

### Asynchronous Processing
Long-running operations such as report generation are delegated to Celery workers, keeping API responses fast and non-blocking.

### Performance Optimization
Frequently accessed endpoints (e.g., account summaries) are cached and explicitly invalidated when underlying data changes.

### Security
All endpoints are protected with JWT authentication. Ownership checks ensure users can only access their own resources.

### Observability
Structured logging is implemented for transaction events, enabling traceability and easier debugging in production-like environments.

---

## API Documentation

After running the project locally, API documentation is available at:

http://127.0.0.1:8000/api/docs/

Health check endpoint:

http://127.0.0.1:8000/health/

---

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

---

## Running the Project

### Docker (Recommended)

```bash
docker compose up --build -d
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py collectstatic --noinput


⸻

Local Development

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver


⸻

Running Tests

pytest transactions/tests/test_transactions.py -v


⸻

Example Workflow
	1.	Obtain a JWT token via /api/token/
	2.	Authorize requests using Bearer <token>
	3.	View or create accounts
	4.	Perform a deposit
	5.	Transfer funds between accounts
	6.	Retrieve account summary
	7.	Trigger asynchronous report generation
	8.	Check report status

⸻

What This Project Demonstrates
	•	Designing production-style backend systems
	•	Handling concurrency and data consistency in financial workflows
	•	Building secure, permission-aware APIs
	•	Integrating asynchronous processing with Celery
	•	Applying caching strategies correctly
	•	Structuring maintainable Django applications
	•	Working with containerized environments
	•	Writing testable and observable backend code

⸻

Future Improvements
	•	Monitoring and metrics (e.g., Prometheus, Grafana)
	•	CI/CD pipeline integration
	•	Rate limiting and API throttling
	•	Idempotency handling for financial operations
	•	Expanded test coverage

⸻

Summary

This project demonstrates how to design and implement a backend system that prioritizes correctness, reliability, performance, and security, reflecting real-world production requirements rather than simplified application patterns.

---

