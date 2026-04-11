# Deployment Guide — F1-Strategy-Sim

Instructions for deploying the backend, frontend, database, and ML models to a production environment.

---

## Deployment Overview

```
GitHub (main branch)
    │
    ▼ GitHub Actions CI/CD
    ├── Run tests (pytest + npm test)
    ├── Build Docker images
    └── Push to container registry
            │
            ▼
    Cloud Provider (AWS / GCP / Azure)
    ├── Backend   → Container service (ECS / Cloud Run / ACI)
    ├── Frontend  → Static CDN (S3+CloudFront / Firebase Hosting / Vercel)
    ├── Database  → Managed PostgreSQL (RDS / Cloud SQL / Azure Database)
    └── ML Models → Object storage (S3 / GCS) + loaded at container startup
```

---

## Step 1 — Configure Production Environment Variables

Never commit production secrets to git. Set these as environment variables in your cloud provider's secret manager or CI/CD pipeline.

Required variables:

```env
DATABASE_URL=postgresql://user:password@prod-db-host:5432/f1_strategy
SECRET_KEY=<strong-random-string>
ENVIRONMENT=production
DEBUG=false
FASTF1_CACHE_DIR=/tmp/fastf1_cache
ALLOWED_ORIGINS=https://f1-strategy-sim.com
ML_MODELS_DIR=/app/ml_models/trained_models
```

---

## Step 2 — Docker Images

### Backend Dockerfile (reference)

Located at `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY ml_models/trained_models/ ./ml_models/trained_models/

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile (reference)

Located at `frontend/Dockerfile`:

```dockerfile
FROM node:18-alpine AS builder
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/build /usr/share/nginx/html
COPY config/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

### Build and push images

```bash
# Backend
docker build -t f1-strategy-backend:latest -f backend/Dockerfile .
docker tag f1-strategy-backend:latest <registry>/f1-strategy-backend:latest
docker push <registry>/f1-strategy-backend:latest

# Frontend
docker build -t f1-strategy-frontend:latest -f frontend/Dockerfile .
docker tag f1-strategy-frontend:latest <registry>/f1-strategy-frontend:latest
docker push <registry>/f1-strategy-frontend:latest
```

---

## Step 3 — Database

### 3a. Provision managed PostgreSQL

Use a managed service (AWS RDS, Google Cloud SQL, etc.) with:
- PostgreSQL 15+
- At least 2 vCPUs, 4 GB RAM for production
- Automated daily backups enabled
- SSL connections enforced

### 3b. Run migrations on first deploy

```bash
DATABASE_URL=<prod_url> alembic upgrade head
```

### 3c. Load seed data

```bash
psql $DATABASE_URL -f database/seed_data.sql
```

### 3d. Fetch initial F1 data

```bash
DATABASE_URL=<prod_url> python scripts/fetch_data.py --years 2022 2023 2024
```

> Run this as a one-time job on a container instance, not on the web server.

---

## Step 4 — ML Model Artifacts

Trained models must be available inside the backend container at startup.

**Option A — Bake into image (simpler)**
Include `ml_models/trained_models/` in the Docker build context (shown in Step 2 Dockerfile).

**Option B — Object storage (recommended for large models)**
1. Upload artifacts:
   ```bash
   aws s3 cp ml_models/trained_models/ s3://f1-strategy-models/ --recursive
   ```
2. Download at container startup via an entrypoint script:
   ```bash
   aws s3 sync s3://f1-strategy-models/ /app/ml_models/trained_models/
   uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
   ```

---

## Step 5 — CI/CD with GitHub Actions

### CI pipeline (`.github/workflows/ci.yml`)

Runs on every push and pull request to `main`:

1. Checkout code
2. Set up Python 3.11 and Node 18
3. Install backend dependencies (`pip install -r requirements.txt`)
4. Run backend tests (`pytest backend/tests/ -v`)
5. Install frontend dependencies (`npm ci`)
6. Run frontend tests (`npm test -- --watchAll=false`)
7. Build frontend (`npm run build`)

### CD pipeline (`.github/workflows/cd.yml`)

Runs on merge to `main`:

1. Build Docker images
2. Push to container registry
3. Deploy backend container to cloud service
4. Deploy frontend build to CDN
5. Run `alembic upgrade head` via a migration job

---

## Step 6 — Nginx Configuration

`config/nginx.conf` — reverse proxy for the backend, serves the frontend:

```nginx
server {
    listen 80;
    server_name f1-strategy-sim.com;

    # Frontend static files
    location / {
        root /usr/share/nginx/html;
        try_files $uri /index.html;
    }

    # Backend API proxy
    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Scheduled Data Sync

Set up a cron job (or cloud scheduler) to keep F1 data up to date:

```cron
# Every Monday at 03:00 UTC — fetch latest race weekend data
0 3 * * 1 python /app/scripts/fetch_data.py --years 2024
```

With GitHub Actions:
```yaml
on:
  schedule:
    - cron: '0 3 * * 1'
```

---

## Health Checks

| Endpoint | Expected Response |
|----------|-----------------|
| `GET /health` | `{"status": "ok", "db": "connected", "models": "loaded"}` |
| `GET /api/v1/` | `{"version": "1.0.0"}` |

Configure your load balancer or container orchestrator to hit `/health` every 30 seconds.

---

## Rollback

If a deployment introduces a regression:

1. Redeploy the previous container image tag from the registry
2. If schema changes were applied: `alembic downgrade -1`
3. If model artifacts changed: restore previous `.pkl` from object storage

---

## Monitoring Checklist

- [ ] Application logs streamed to centralized log service (CloudWatch / GCP Logging)
- [ ] Database connection pool metrics monitored
- [ ] API response time p95 < 500 ms
- [ ] ML model prediction latency p95 < 200 ms
- [ ] Alerting on 5xx error rate > 1%
- [ ] Database backup verified restorable
