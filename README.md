# Multimodal RAG over PDFs, Tables and Images

[![Java CI](https://github.com/SaadShafi/enterprise-ai-multimodal-rag/actions/workflows/java-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-multimodal-rag/actions/workflows/java-ci.yml) [![Python CI](https://github.com/SaadShafi/enterprise-ai-multimodal-rag/actions/workflows/python-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-multimodal-rag/actions/workflows/python-ci.yml) [![CodeQL](https://github.com/SaadShafi/enterprise-ai-multimodal-rag/actions/workflows/codeql.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-multimodal-rag/actions/workflows/codeql.yml) ![License](https://img.shields.io/badge/license-Apache--2.0-blue) ![Java](https://img.shields.io/badge/Java-21-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue)

> **Project 13 of 16** in [**Enterprise AI Lab**](https://github.com/SaadShafi/enterprise-ai-lab): open-source, production-grade AI in Java + Python.
> Category: **RAG** - Lead language: **Python**

RAG that understands tables, charts and images in documents and cites the page and region of every answer.

## What's implemented

### Python multimodal engine (`multimodal/`)
- **Layout-aware document model**: pages that contain text blocks, tables and figures, each with a bounding-box region so answers can point to exactly where the evidence is
- **Parsers**:
  - Docling-style JSON layout, as produced by PDF and vision parsers
  - Annotated Markdown with page markers, pipe tables and image captions, for documents authored as text
- **Per-modality indexes**: text passages, **table rows** (every row is indexed with its column headers, for example "Revenue 2025 = 48.2") and figures (caption plus alt text)
- **Fused retrieval**: BM25 per modality combined with Reciprocal Rank Fusion
- **Table question answering**: picks the best table, then the row and column that match the question, and returns the **exact cell value**
- **Citations with location**: `[doc p.3 table:T2 row:Net profit]` or `[doc p.2 figure:F1]`
- **Evaluation**: a golden set covering text, table and figure questions, plus out-of-scope refusals

### Java enterprise layer
- **Upload validation before parsing**: file type is checked by **magic bytes** (PDF, PNG, JPEG), not by extension, along with size limits and file-name sanitisation (no path traversal). Untrusted files are rejected before any parser sees them
- **Document registry** with an owner and role-based visibility

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/v1/multimodal/ask` | Python | Answer across text, tables and figures, with located citations |
| GET | `/v1/multimodal/evaluation` | Python | Golden-set accuracy by modality |
| POST | `/api/v1/documents/validate` | Java | Validate an upload (type, size, name) |


## Architecture

```mermaid
flowchart LR
    client["Client / upstream system"] -->|HTTPS + OAuth2 JWT| api
    subgraph java["Java 21 - Spring Boot (hexagonal)"]
        api["REST adapter<br/>/api/v1/questions"] --> uc["Use case<br/>MultimodalService"]
        uc --> policy["RiskPolicy<br/>(domain)"]
        uc --> audit["Audit adapter<br/>(masked)"]
        uc --> mlc["ML client adapter<br/>circuit breaker"]
    end
    subgraph py["Python 3.12 - FastAPI (clean architecture)"]
        ep["/v1/predict<br/>service token"] --> svc["PredictionService"] --> strat["ModelStrategy<br/>baseline, then trained model"]
    end
    mlc -->|REST, X-Service-Token| ep
```

| | Java (enterprise) | Python (AI) |
| --- | --- | --- |
| Role | API gateway<br/>Document management and access control | Parsing of tables, charts and images<br/>Multimodal embeddings and vision-language answering |
| Framework | Spring Boot 3, Java 21 | FastAPI, Python 3.12 |
| Architecture | Hexagonal (ports and adapters), enforced by ArchUnit | Clean architecture |

**Target stack:** Docling / Unstructured, ColPali-style / CLIP embeddings, Vision-capable LLM, Qdrant, LlamaIndex / LangGraph, FastAPI

**Design patterns:** Strategy (per-modality parsers), Composite (document tree), Adapter, Pipeline

**System design:** Per-modality indexes with fused retrieval; answers cite page and region.

**Big data:** Not needed.

## Quick start

```bash
git clone https://github.com/SaadShafi/enterprise-ai-multimodal-rag.git && cd enterprise-ai-multimodal-rag

# Python model service
cd python && uv sync && uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn multimodalrag.main:app --reload   # http://localhost:8000/docs

# Java enterprise service (new terminal)
cd java && ./gradlew test bootRun                                  # http://localhost:8080

# Or the whole stack
cp .env.example .env && docker compose up --build
```

## Security

Security is a prerequisite here, not an afterthought:

- OAuth2/OIDC JWT with the `ai.analyze` scope, deny-by-default authorisation
- Validation at every boundary, request size limits, no internal errors leaked
- Service-to-service token (constant-time check); the service refuses to start without secrets outside dev
- Fail-safe circuit breaker: a model outage routes cases to manual review, never auto-approves
- Masked identifiers in the audit trail; non-root, minimal container images
- CodeQL, Dependabot, dependency review and pip-audit on every change

Project focus: Sandboxed parsing of untrusted files; File size and type limits.
See the [threat model](docs/security/threat-model.md) and [SECURITY.md](SECURITY.md).

## Tutorial

A step-by-step tutorial lives in [`docs/`](docs/index.md) (MkDocs Material):
[setup](docs/tutorial/01-setup.md) - [architecture](docs/tutorial/02-architecture.md) -
[Python service](docs/tutorial/03-python-model-service.md) - [Java service](docs/tutorial/04-java-service.md) -
[security](docs/tutorial/05-security.md) - [deploy and extend](docs/tutorial/06-deploy-and-extend.md)

```bash
pip install mkdocs-material && mkdocs serve   # http://localhost:8000
```

## Repository layout

```text
java/      Spring Boot service (domain, application, adapter, config)
python/    FastAPI model service (domain, application, adapters)
docs/      Tutorial, system design, ADRs, threat model, model card, roadmap
.github/   CI (Java, Python, CodeQL, docs, dependency review), Dependabot, templates
```

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[Apache License 2.0](LICENSE). Built by [Muhammad Saad Shafi](https://saadshafi.com) as part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab).
