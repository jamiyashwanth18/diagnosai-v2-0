<!-- sdlc:auto:start adr -->
# ADR-0003: Use PostgreSQL 16 for Database

Status: Accepted  
Date: 2026-12-21

## Context and Problem Statement

Which Database technology does the project use? Decided in architecture v1.

## Considered Options

- PostgreSQL 16
- MongoDB
- Amazon Aurora PostgreSQL

## Decision Outcome

Chosen option: PostgreSQL 16, because JSONB keeps the raw FHIR bundles and resources as-is for source traceability, and relational tables hold timeline, assessment and evidence with foreign-key guarantees that every evidence item has a source. No separate search or document store is needed.

## Consequences

A single-AZ dev instance has no HA, which is accepted under NFR-009.
<!-- sdlc:auto:end adr -->