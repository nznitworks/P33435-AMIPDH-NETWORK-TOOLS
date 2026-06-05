# AGENTS.md - Network Health Checker Backend

## Purpose

This project is a FastAPI backend for namespace network diagnostics, with primary focus on outbound URL reachability.

Core objective:
- Verify whether workloads in a namespace can access targets outside the namespace.

## Scope

Primary capabilities:
- HTTP endpoint reachability checks
- Outbound egress checks for multiple URLs
- DNS A/AAAA resolution checks
- TCP host/port connectivity checks
- Liveness and readiness endpoints for orchestration

Out of scope:
- Frontend UI code
- Stateful persistence
- Authentication and user management

## Project Structure

- app/main.py: FastAPI app initialization
- app/api/router.py: API router wiring
- app/api/routes/health.py: liveness/readiness endpoints
- app/api/routes/network_checks.py: diagnostic endpoints
- app/services/network_checks.py: async check logic
- app/schemas/: request and response models
- tests/: API tests with pytest
- Dockerfile: container image build and runtime
- helm/: deployment manifests and values
- azure-pipelines/: Autobahn build and deploy pipelines

## API Contract

Base path: /api/v1

Endpoints:
- GET /health/live
- GET /health/ready
- POST /checks/http
- POST /checks/egress
- POST /checks/dns
- POST /checks/tcp

Behavior notes:
- HTTP and egress checks compare actual response status to expected_status.
- Egress endpoint returns per-URL results plus aggregate pass/fail counts.
- DNS supports A and AAAA records only.
- Validation errors must return 422.

## Engineering Rules

- Keep route handlers thin; place network logic in services.
- Preserve async I/O patterns in service functions.
- Preserve response model compatibility unless versioning is introduced.
- Keep strict input validation in Pydantic schemas.
- Favor deterministic tests that do not depend on public internet availability.

## Container Rules

- Keep non-root runtime user configuration.
- Keep exposed application port at 8080 unless Helm and pipeline are updated together.
- Keep dependency installation pinned through requirements.txt.
- Avoid adding unnecessary OS packages.

## Helm and Deployment Rules

- Keep health probe paths aligned with API routes.
- Keep service and container ports consistent with app settings.
- If image name/tag conventions change, update:
  - helm/values.yaml
  - azure-pipelines/shared-variables.yml
  - azure-pipelines/deploy-backend.yml

## Validation Checklist

Before merge:
1. pytest passes.
2. App starts with uvicorn.
3. helm lint passes.
4. helm template renders expected Deployment and Service.
5. README and AGENTS are synchronized with implemented behavior.

## Documentation Drift Policy

Use conditional update logic:
- Run doc impact check for each non-trivial change.
- Update only impacted documentation files.
- Update both AGENTS.md and README.md when architecture or runtime behavior changes.

## Ownership and Maintenance

When changing API behavior, schema, routing, runtime port, Docker startup command, Helm probes, or pipeline release/image names, update docs in the same change set.
