<!-- sdlc:auto:start adr -->
# ADR-0004: Use AWS for Cloud

Status: Accepted  
Date: 2026-12-21

## Context and Problem Statement

Which Cloud technology does the project use? Decided in architecture v1.

## Considered Options

- AWS
- Azure
- Google Cloud

## Decision Outcome

Chosen option: AWS, because Uses App Runner for the API, S3 + CloudFront for the SPA and RDS for PostgreSQL 16. These are HIPAA-eligible services with KMS encryption and CloudTrail and CloudWatch logging, so a later SOC 2/HITRUST effort stays open within the $500 budget.

## Consequences

App Runner is less configurable than ECS, but it is enough for demo scale and cheaper to operate.
<!-- sdlc:auto:end adr -->