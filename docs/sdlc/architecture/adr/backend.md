<!-- sdlc:auto:start adr -->
# ADR-0002: Use FastAPI 0.115 for Backend

Status: Accepted  
Date: 2026-12-21

## Context and Problem Statement

Which Backend technology does the project use? Decided in architecture v1.

## Considered Options

- FastAPI 0.115
- Express
- Spring Boot

## Decision Outcome

Chosen option: FastAPI 0.115, because The loader, extractor and the pure-Python condition pack run in the same process family as the API. Separate Pydantic response models for patient and clinician make the 'no risk on the patient side' rule structural.

## Consequences

The rules engine and the API share a deploy unit, which is simpler for a demo. The condition pack is a separate package boundary so it can be split out later.
<!-- sdlc:auto:end adr -->