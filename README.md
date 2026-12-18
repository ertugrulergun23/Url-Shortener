# Linkly — Scalable URL Shortener & Click Analytics

Linkly is a high-performance URL shortener and click-analytics platform built with **FastAPI**, **PostgreSQL**, **Redis (Cache + Streams)**, **Docker**, **Kubernetes**, and **Terraform**.

Designed for high-traffic scenarios (such as e-commerce flash sales and marketing campaigns), Linkly separates the latency-critical redirect path from the write-heavy analytics pipeline into **two independent, layered-architecture services** so that **analytics processing never slows down or breaks link redirects**.

---

## Architecture Overview

Linkly is structured as two standalone, layered-architecture applications (`api` -> `core` -> `crud`/`db`), each owning its own PostgreSQL database. Neither service depends on the other to continue operating—the only connection between them is asynchronous click-event counting and user synchronization via **Redis Streams**:

1. **App Service (`app/`)**
   - Handles user registration, authentication (JWT + `bcrypt`), and link CRUD operations.
   - Serves `302` redirects from Redis cache (24-hour TTL) with PostgreSQL fallback.
   - Publishes click events (`analytics` stream) and user sync events (`user` stream) to Redis Streams asynchronously.

2. **Analytics Service (`analytic/`)**
   - Runs background consumer-group workers (via FastAPI `lifespan`) reading from Redis Streams (`analytics_group` and `user_group`).
   - Persists click counts per alias and synchronized user records in its own PostgreSQL database.
   - Exposes authenticated endpoints for link owners to inspect or delete their link analytics.

### Diagrams

| Context Diagram | Container Diagram |
| :---: | :---: |
| ![Linkly Context Diagram](./images/linkly_context.drawio.png) | ![Linkly Container Diagram](./images/LinklyContainer.jpg) |

For detailed use cases, quality attributes, component breakdowns, and Architecture Decision Records (ADR-001 to ADR-005), see [Software_Architecture_Document.md](./Software_Architecture_Document.md).

---

## Tech Stack

- **Backend Framework:** Python 3.12, FastAPI, Pydantic, Uvicorn
- **ORM & Migrations:** SQLModel, SQLAlchemy, Alembic, `psycopg` (PostgreSQL)
- **Cache & Event Streaming:** Redis 7 (Key-Value Cache & Redis Streams)
- **Authentication:** PyJWT (`HS256`), `bcrypt`
- **Containerization:** Docker, Docker Compose
- **Orchestration & IaC:** Kubernetes (Deployments, StatefulSets, HPA), Terraform (AWS VPC, ECS, RDS, ElastiCache, ALB, ECR, SQS, Route53/DNS, Secrets Manager)

---

## Project Structure

```text
url-shortener/
├── app/                         # App Service (redirects, link & user management)
│   ├── JWT/                     # JWT token generation & verification
│   ├── api/                     # FastAPI routers, dependencies, Pydantic schemas
│   ├── core/                    # Business logic (link & user services)
│   ├── crud/                    # Database CRUD operations
│   ├── db/                      # SQLAlchemy engine & Alembic migrations
│   ├── models/                  # SQLModel tables (users, links)
│   ├── redis_client/            # Redis cache & stream producers
│   ├── main.py                  # FastAPI entrypoint
│   └── requirements.txt
├── analytic/                    # Analytics Service (click tracking & reporting)
│   ├── JWT/                     # JWT token generation & verification
│   ├── api/                     # FastAPI routers, dependencies, Pydantic schemas
│   ├── core/                    # Stream event handlers & analytics services
│   ├── crud/                    # Database CRUD operations
│   ├── db/                      # SQLAlchemy engine & Alembic migrations
│   ├── models/                  # SQLModel tables (users, analytics)
│   ├── redis_client/            # Redis Streams consumer-group workers
│   ├── main.py                  # FastAPI entrypoint with lifespan workers
│   └── requirements.txt
├── k8s/                         # Kubernetes manifests (app, analytic, DBs, Redis, HPA)
├── terraform/                   # AWS Terraform infrastructure definitions
├── images/                      # Architecture diagrams
├── Dockerfile.app               # Container image for App Service
├── Dockerfile.analytic          # Container image for Analytics Service
├── docker-compose.yaml          # Local multi-container stack
└── Software_Architecture_Document.md
```

---

## Getting Started (Local with Docker Compose)

### 1. Prerequisites

- [Docker](https://www.docker.com/) & Docker Compose

### 2. Environment Variables

Both services read database credentials and the JWT signing secret from environment variables (or a `.env` file via `python-dotenv`):

| Variable | Description | Example (App) | Example (Analytic) |
| :--- | :--- | :--- | :--- |
| `DB_NAME` | PostgreSQL database name | `app_db` | `analytic_db` |
| `DB_USER` | PostgreSQL username | `app_user` | `analytic_user` |
| `DB_PASSWORD` | PostgreSQL password | `app_pass` | `analytic_pass` |
| `DB_HOST` | PostgreSQL host | `app-db` | `analytic-db` |
| `SECRET_KEY` | Secret key for HS256 JWT signing | `your-secret-key` | `your-secret-key` |

> **Note:**  Redis is configured to connect to host `redis` on port `6379`.

### 3. Start the Stack

```bash
docker compose up --build -d
```

Services will be available at:
- **App Service:** `http://localhost:8000` (Swagger UI: `http://localhost:8000/docs`)
- **Analytics Service:** `http://localhost:8001` (Swagger UI: `http://localhost:8001/docs`)
- **App PostgreSQL:** `localhost:5434`
- **Analytics PostgreSQL:** `localhost:5433`

### 4. Run Database Migrations

Run Alembic migrations inside each service container (or against the respective database):

```bash
docker compose exec app alembic -c app/alembic.ini upgrade head
docker compose exec analytic alembic -c analytic/alembic.ini upgrade head
```

---

## API Endpoints

### App Service (`http://localhost:8000`)

#### User (`/user`)
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/user/create` | No | Register a new user and return a JWT |
| `POST` | `/user/login` | No | Authenticate user and return a JWT |
| `POST` | `/user/update` | Bearer | Update username and/or password |
| `DELETE` | `/user/delete` | Bearer | Delete the authenticated user |

#### Link (`/link`)
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/link/{alias}` | No | Redirect (`302`) to target URL and emit a click event |
| `POST` | `/link/create` | Bearer | Create a short link with an alias |
| `POST` | `/link/update` | Bearer | Update target URL or alias for an owned link |
| `DELETE` | `/link/delete` | Bearer | Delete an owned link and invalidate cache |

### Analytics Service (`http://localhost:8001`)

#### User (`/user`)
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/user/login` | No | Authenticate against synced users and return a JWT |

#### Analytic (`/analytic`)
| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/analytic/my-links` | Bearer | List click analytics for all links owned by the user |
| `GET` | `/analytic/{alias}` | Bearer | Get click analytics for a specific owned alias |
| `DELETE` | `/analytic/delete/{alias}` | Bearer | Delete analytics record for an owned alias |

---

## Deployment

### Kubernetes (`k8s/`)

Manifests are provided for deploying the stack into the `url-shortener` namespace, including:
- `k8s/namespace.yaml`
- `k8s/app/` & `k8s/analytic/` (Deployments, Services, and an HPA scaling `app` from 3 to 10 replicas at 70% CPU utilization)
- `k8s/app-db/` & `k8s/analytic-db/` (PostgreSQL StatefulSets and Services)
- `k8s/redis/` (Redis Deployment, PVC, and Service)

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/redis/
kubectl apply -f k8s/app-db/
kubectl apply -f k8s/analytic-db/
kubectl apply -f k8s/app/
kubectl apply -f k8s/analytic/
```

### Terraform (`terraform/`)

AWS infrastructure definitions are located in `terraform/` (VPC, ECS, RDS, ElastiCache, SQS, ALB, DNS, ECR, Secrets Manager, and Security Groups).

1. Copy the example variables file and customize it:
   ```bash
   cd terraform
   cp terraform.tfvars.example terraform.tfvars
   ```
2. Initialize and apply:
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```
