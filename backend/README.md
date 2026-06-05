# Network Health Checker Backend

FastAPI backend to validate outbound connectivity from a namespace to internal or external targets.

The service runs HTTP, DNS, TCP, and multi-URL egress checks and exposes probe endpoints for Kubernetes/OpenShift health monitoring.

## What This Service Does

- Confirms whether pods can access URLs outside the namespace.
- Validates DNS record resolution (A and AAAA).
- Validates TCP connectivity to host and port.
- Returns structured responses suitable for automation and dashboards.

## API Overview

Base path: /api/v1

### Health Endpoints

- GET /health/live
- GET /health/ready

Response shape:

```json
{
  "status": "UP"
}
```

### Check Endpoints

- POST /checks/http
- POST /checks/egress
- POST /checks/dns
- POST /checks/tcp

#### HTTP check example

```json
{
  "url": "https://example.com",
  "timeout_seconds": 5,
  "expected_status": 200
}
```

#### Egress check example

```json
{
  "urls": [
    "https://example.com",
    "https://api.github.com"
  ],
  "timeout_seconds": 5,
  "expected_status": 200
}
```

#### DNS check example

```json
{
  "hostname": "example.com",
  "record_type": "A"
}
```

#### TCP check example

```json
{
  "host": "example.com",
  "port": 443,
  "timeout_seconds": 5
}
```

## Local Development

### Prerequisites

- Python 3.11
- pip

### Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Install test dependencies when running tests locally:

```bash
pip install -r requirements-dev.txt
```

### Run the app

```bash
python3.11 -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

### Run tests

```bash
pytest -q
```

## Configuration

Environment variables can be set directly or via .env.

See .env.example:

- APP_NAME
- APP_VERSION
- API_PREFIX
- ENVIRONMENT
- DEFAULT_TIMEOUT_SECONDS

## Container

Dockerfile uses ING base image and runs as non-root user.

Build:

```bash
docker build -t network-check-backend:local .
```

Run:

```bash
docker run --rm -p 8080:8080 network-check-backend:local
```

## Helm Deployment

Chart path: helm/

Key defaults in helm/values.yaml:

- imageName: network-check-backend
- applicationPort: 8080
- service.port: 80
- liveness: /api/v1/health/live
- readiness: /api/v1/health/ready

Validate chart:

```bash
helm lint helm/
helm template network-check-backend helm/
```

Deploy example:

```bash
helm upgrade --install network-check-backend helm/
```

## Azure Pipelines

Autobahn templates are used for build and deploy.

Primary files:

- azure-pipelines/build.yml
- azure-pipelines/deploy-backend.yml
- azure-pipelines/shared-variables.yml

Pipeline builds Docker image plus Helm artifact and deploys release name network-check-backend.

## Notes

- Egress checks run from inside the deployed pod, so results reflect namespace network policies, DNS, proxy, and firewall behavior.
- Expected status matching is strict by design; non-matching status is reported as failed check.
