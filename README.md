# Transaction Monitoring Platform

A production-style backend system built with Django and Django REST Framework, designed to simulate real-world financial transaction processing with strong guarantees around consistency, concurrency, and reliability.

---

## Overview

This project implements a secure transaction processing platform that supports deposits, withdrawals, and transfers between accounts, along with reporting and asynchronous processing.

The system is designed with production-level backend concerns in mind, including:
- data consistency under concurrent operations
- secure API design
- performance optimization via caching
- asynchronous task handling
- containerized deployment

---

## Key Features

- Custom user and account models
- JWT authentication with ownership-based access control
- Deposit, withdrawal, and transfer APIs
- Atomic balance updates using database transactions
- Row-level locking (`select_for_update`) for concurrency safety
- Reporting endpoints (summary, breakdown, recent activity)
- Asynchronous report generation using Celery + Redis
- Cache layer with explicit invalidation on write operations
- Dockerized environment with PostgreSQL, Redis, web, and worker services
- Gunicorn + Nginx production-style serving
- Health check endpoint for service monitoring
- Swagger/OpenAPI documentation for API exploration
- Pagination support for list endpoints
- Structured logging for observability
- Automated tests using pytest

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

- `accounts/` → user and account domain
- `transactions/` → transaction processing and balance updates
- `reports/` → analytics and asynchronous reporting
- `core/` → shared utilities (responses, exceptions, health check)
- `config/` → project configuration and Celery setup

---

## Engineering Highlights

### Concurrency Safety
Balance-changing operations are wrapped in `transaction.atomic()` and use row-level locking via `select_for_update()` to ensure correctness under concurrent access.

### Asynchronous Processing
Long-running report generation is offloaded to Celery workers, allowing API responses to remain fast while background processing handles heavier workloads.

### Performance Optimization
Frequently accessed endpoints (such as account summaries) are cached and explicitly invalidated on state-changing operations.

### Security
All APIs are protected with JWT authentication. Ownership checks ensure users can only access their own accounts and transactions.

### Observability
Structured logging is implemented for transaction events, enabling traceability and easier debugging in production-like environments.

---

## API Documentation

Interactive API documentation is available via Swagger:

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

Example Workflow (Demo)
	1.	Obtain JWT token via /api/token/
	2.	Authorize requests using Bearer <token>
	3.	Create or view accounts
	4.	Perform a deposit
	5.	Transfer funds between accounts
	6.	Retrieve account summary
	7.	Trigger asynchronous report generation
	8.	Check report status

⸻

What This Project Demonstrates
	•	Building production-style backend systems (not just CRUD)
	•	Handling concurrency and consistency in financial-like operations
	•	Designing secure and scalable APIs
	•	Integrating asynchronous processing
	•	Applying caching strategies correctly
	•	Structuring applications for maintainability
	•	Working with containerized environments
	•	Writing testable and observable backend code

⸻

Future Improvements
	•	Enhanced monitoring and metrics (e.g., Prometheus, Grafana)
	•	CI/CD pipeline integration
	•	Rate limiting and API throttling
	•	Idempotency handling for financial operations
	•	More comprehensive test coverage

⸻

Summary

This project focuses on practical backend engineering concerns such as reliability, consistency, performance, and security, and demonstrates how to design and implement a system that reflects real-world production requirements.

---

