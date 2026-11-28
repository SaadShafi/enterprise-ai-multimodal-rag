# Next steps: Multimodal RAG over PDFs, Tables and Images

The core of this project is implemented and tested (see [Features and API](features.md)).
These are the production upgrades planned next:

- [ ] Train on the full public dataset (Public annual reports and research PDFs) and publish metrics in the model card
- [ ] Target architecture at scale: Per-modality indexes with fused retrieval; answers cite page and region.
- [ ] Observability: OpenTelemetry traces, Grafana dashboards, load-test results
- [ ] Hardening: rate limiting, signed model artifacts, SBOM and signed releases
- [ ] Demo video and a hosted live demo

## Target stack

- Docling / Unstructured
- ColPali-style / CLIP embeddings
- Vision-capable LLM
- Qdrant
- LlamaIndex / LangGraph
- FastAPI
