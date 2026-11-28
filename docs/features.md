# Features and API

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
