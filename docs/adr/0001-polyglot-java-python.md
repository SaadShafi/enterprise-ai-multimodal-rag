# ADR 0001: Java for the enterprise service, Python for models

**Status:** Accepted

## Context

Multimodal RAG over PDFs, Tables and Images needs both state-of-the-art ML tooling and enterprise-grade integration,
security and operability.

## Decision

Python owns training, evaluation and inference (Parsing of tables, charts and images, Multimodal embeddings and vision-language answering).
Java owns the public API, security, workflows and integration (API gateway, Document management and access control).
They communicate over a versioned HTTP contract (`POST /v1/predict`) and, where
streaming is needed, Kafka events with a schema registry. Lead language for this project:
**Python**.

## Consequences

- Each side uses its strongest ecosystem; no logic is written twice.
- The contract must be versioned and tested on both sides.
- Two build toolchains in CI (Gradle and uv).
