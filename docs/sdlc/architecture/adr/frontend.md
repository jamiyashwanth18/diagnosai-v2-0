<!-- sdlc:auto:start adr -->
# ADR-0001: Use React 19 for Frontend

Status: Accepted  
Date: 2026-12-21

## Context and Problem Statement

Which Frontend technology does the project use? Decided in architecture v1.

## Considered Options

- React 19
- Vue
- Svelte

## Decision Outcome

Chosen option: React 19, because Delivered as a TypeScript SPA built with Vite. One responsive codebase serves the patient timeline (phone-first, no sideways scroll), the clinician list and case summary, and the picker. Separate route trees per role keep risk content out of the patient bundle's screens.

## Consequences

Client-side routing means role separation is enforced on the server, not by hiding routes. The API guard is the real control.
<!-- sdlc:auto:end adr -->