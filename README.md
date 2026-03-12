# Helmsman

> **Self-Healing Multi-Tenant Deployment Platform**

Helmsman is a lightweight, architecture-focused deployment orchestration engine designed to manage multi-tenant application rollouts with precision. It features built-in canary rollouts, feature flags, automated health-gate promotion, and instant rollback on failure.

---

## 🚀 Key Features

- **Multi-Tenant Isolation**: Scoped deployments via Kubernetes namespaces and JWT-based API security.
- **Canary Rollouts**: Percentage-based traffic shifting with configurable health windows.
- **Automated Rollback**: Real-time integration with Prometheus to detect regressions and trigger instant reverts.
- **Distributed Task Architecture**: Redis-backed async workers for reliable, scheduled, and prioritized deployment tasks.
- **Immutable Audit Trail**: Guaranteed traceability of every deployment and configuration change.

## 🛠️ Tech Stack

- **Core**: Python (FastAPI), Celery, SQLAlchemy
- **Infrastructure**: Kubernetes (EKS), Helm, Terraform
- **Data Layer**: PostgreSQL, Redis
- **Observability**: Prometheus, Grafana

## 🏗️ System Architecture

Helmsman is built on a distributed control plane:
1. **API Gateway**: REST entry point for tenants and deployment triggers.
2. **Rollout Scheduler**: Manages deployment timing and promotion logic.
3. **Execution Layer**: Celery workers performing actual Helm operations and health polling.
4. **Heartbeat Monitor**: Evaluates service health (P99 latency, error rates) during canary windows.

---

## 🚦 Getting Started (Phase 1)

### Prerequisites
- Docker & Docker Compose
- Python 3.10+

### Setup
1. **Spin up local infra**:
   ```bash
   docker-compose up -d
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the API**:
   ```bash
   uvicorn main:app --reload
   ```
4. **Access Docs**: Navigate to `http://localhost:8000/docs` to see the interactive Swagger UI.

---
