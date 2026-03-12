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

```mermaid
graph TB
    subgraph "User Layer"
        CLI["CLI / Web UI"]
        API["REST API (FastAPI)"]
    end

    subgraph "Control Plane"
        TR["Tenant Registry"]
        FF["Feature Flag Engine"]
        RS["Rollout Scheduler"]
        AL["Audit Logger"]
    end

    subgraph "Data Layer"
        PG["Postgres"]
        RD["Redis"]
    end

    subgraph "Execution Layer"
        CW["Celery Workers"]
        HB["Heartbeat Monitor"]
    end

    subgraph "Target Infrastructure"
        K8S["EKS Cluster"]
        HELM["Helm Releases"]
    end

    CLI --> API
    API --> TR
    API --> FF
    API --> RS
    RS --> RD
    RD --> CW
    CW --> K8S
    CW --> HELM
    CW --> HB
    HB --> CW
    CW --> AL
    AL --> PG
```

---

## 🚦 Getting Started (Phase 1)

### Prerequisites
- Docker & Docker Compose

### Fast Setup
1. **Launch the entire stack**:
   ```bash
   docker-compose up --build
   ```
2. **Access the API**:
   Navigate to `http://localhost:8000/docs` to see the live Swagger UI.
3. **Verify Worker**:
   Check the `worker` logs in your terminal to see the Celery consumer ready for deployment tasks.

---

*This project demonstrate architectural thinking in distributed systems and infrastructure automation.*
