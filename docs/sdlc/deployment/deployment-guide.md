# Deployment Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start how-it-deploys -->
Pushes to `main` run `.github/workflows/deploy.yml`, which builds the API image (if there is a backend) and deploys the SPA to AWS Amplify. Commits touching only `docs/sdlc/**` don't deploy. Deployments can also be started from the platform's Deployment tab.
<!-- sdlc:auto:end how-it-deploys -->

<!-- sdlc:auto:start environments -->
| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| spa_hosting | Amazon S3 + Amazon CloudFront (SPA origin only) | Static React 19 build, VITE_API_BASE_URL set at build | Managed CDN | dev |
| api_service | AWS App Runner (separate API origin) | Container: Python 3.12, FastAPI 0.115 under uvicorn, seed persona files baked into the image | 1 instance min, 2 max | dev |
| loader_task | AWS App Runner one-off command or ECS run-task using the same image | python -m app.loader load-all, run after migrations at deploy time | Single run per deploy | dev |
| database | Amazon RDS for PostgreSQL 16 (db.t4g.micro, single-AZ, storage encrypted with KMS, TLS required) | PostgreSQL 16 | Single instance, no HA (NFR-009) | dev |
| secrets_and_logs | AWS Secrets Manager + Amazon CloudWatch Logs + AWS CloudTrail | Database credentials as <database-password>, injected at runtime, plus API and audit logs | Managed | dev |
<!-- sdlc:auto:end environments -->

<!-- sdlc:auto:start live -->
**Frontend URL:** https://pd7fa4fe62838.d3j61xaup4zgrx.amplifyapp.com

**Backend URL:** https://52-10-201-164.sslip.io/apps/d7fa4fe62838/

**Database:** PostgreSQL · app

**Version:** 338c02de8b12

**Commit:** `338c02d`

**Finished:** 2026-12-21
<!-- sdlc:auto:end live -->

<!-- sdlc:auto:start topology -->
```mermaid
graph LR
  n_spa_hosting["spa_hosting<br/>Amazon S3 + Amazon CloudFront (SPA origin only)"]
  n_api_service["api_service<br/>AWS App Runner (separate API origin)"]
  n_loader_task["loader_task<br/>AWS App Runner one-off command or ECS run-task using the same image"]
  n_database["database<br/>Amazon RDS for PostgreSQL 16 (db.t4g.micro, single-AZ, storage encrypted with KMS, TLS required)"]
  n_secrets_and_logs["secrets_and_logs<br/>AWS Secrets Manager + Amazon CloudWatch Logs + AWS CloudTrail"]
  n_spa_hosting -->|"HTTPS (CORS, Bearer token)"| n_api_service
  n_api_service -->|"PostgreSQL over TLS within the VPC"| n_database
  n_loader_task -->|"PostgreSQL over TLS within the VPC"| n_database
  n_api_service -->|"HTTPS (AWS SDK)"| n_secrets_and_logs
```
<!-- sdlc:auto:end topology -->
