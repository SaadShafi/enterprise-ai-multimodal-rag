"""Layout-aware document model and parsers (Docling-style JSON and annotated Markdown)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

Region = tuple[float, float, float, float]


@dataclass(frozen=True)
class TextBlock:
    page: int
    text: str
    region: Region = (0.0, 0.0, 1.0, 1.0)


@dataclass(frozen=True)
class Table:
    page: int
    table_id: str
    caption: str
    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    region: Region = (0.0, 0.0, 1.0, 1.0)


@dataclass(frozen=True)
class Figure:
    page: int
    figure_id: str
    caption: str
    region: Region = (0.0, 0.0, 1.0, 1.0)


@dataclass
class Document:
    doc_id: str
    texts: list[TextBlock] = field(default_factory=list)
    tables: list[Table] = field(default_factory=list)
    figures: list[Figure] = field(default_factory=list)


def from_layout_json(doc_id: str, layout: dict[str, Any]) -> Document:
    """Parse a Docling-style layout: {"pages": [{"number": n, "elements": [...]}]}."""
    doc = Document(doc_id)
    for page in layout.get("pages", []):
        number = int(page["number"])
        for el in page.get("elements", []):
            bbox = [float(v) for v in el.get("bbox", (0, 0, 1, 1))]
            region: Region = (bbox[0], bbox[1], bbox[2], bbox[3])
            kind = el.get("type")
            if kind == "text":
                doc.texts.append(TextBlock(number, str(el["text"]), region))
            elif kind == "table":
                doc.tables.append(
                    Table(
                        number,
                        str(el["id"]),
                        str(el.get("caption", "")),
                        tuple(el["header"]),
                        tuple(tuple(r) for r in el["rows"]),
                        region,
                    )
                )
            elif kind == "figure":
                doc.figures.append(
                    Figure(number, str(el["id"]), str(el.get("caption", "")), region)
                )
            else:
                raise ValueError(f"unknown element type: {kind}")
    return doc


def _cells(line: str) -> tuple[str, ...]:
    return tuple(c.strip() for c in line.strip().strip("|").split("|"))


def from_markdown(doc_id: str, text: str) -> Document:
    doc = Document(doc_id)
    page = 1
    pending_caption = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        marker = re.match(r"<!--\s*page\s+(\d+)\s*-->", line)
        if marker:
            page = int(marker.group(1))
        elif line.startswith("!["):
            m = re.match(r"!\[(?:(F\d+):\s*)?([^\]]*)\]", line)
            if m:
                fid = m.group(1) or f"F{len(doc.figures) + 1}"
                doc.figures.append(Figure(page, fid, m.group(2)))
        elif re.match(r"^Table\s+T\d+:", line):
            pending_caption = line
        elif (
            line.startswith("|")
            and i + 1 < len(lines)
            and set(lines[i + 1].replace("|", "").strip()) <= {"-", " ", ":"}
        ):
            header = _cells(line)
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            tid = re.match(r"Table\s+(T\d+)", pending_caption)
            doc.tables.append(
                Table(
                    page,
                    tid.group(1) if tid else f"T{len(doc.tables) + 1}",
                    pending_caption,
                    header,
                    tuple(rows),
                )
            )
            pending_caption = ""
            continue
        elif line and not line.startswith("#"):
            doc.texts.append(TextBlock(page, line))
        i += 1
    return doc
