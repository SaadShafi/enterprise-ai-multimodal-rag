"""Per-modality indexes, RRF fusion, table QA and located citations."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

from multimodalrag.multimodal.model import Document, Figure, Table, TextBlock

STOP = frozenset(
    [
        "a",
        "an",
        "the",
        "is",
        "was",
        "were",
        "what",
        "which",
        "how",
        "did",
        "does",
        "do",
        "of",
        "in",
        "on",
        "for",
        "to",
        "and",
        "by",
        "from",
        "at",
        "with",
        "its",
        "it",
        "this",
        "that",
        "be",
        "been",
        "are",
        "as",
    ]
)
REFUSAL = "I don't know: the document does not contain this information."


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9.%]+", text.lower()) if t.strip(".") and t not in STOP]


@dataclass(frozen=True)
class Item:
    modality: str  # text | table_row | figure
    text: str
    page: int
    ref: str
    table: Table | None = None
    row: tuple[str, ...] | None = None


class Bm25Index:
    def __init__(self, items: list[Item], k1: float = 1.4, b: float = 0.7) -> None:
        self.items = items
        self.tokens = [tokenize(i.text) for i in items]
        self.k1, self.b = k1, b
        self.avgdl = sum(map(len, self.tokens)) / max(len(self.tokens), 1)
        df = Counter(t for toks in self.tokens for t in set(toks))
        self.idf = {t: math.log(1 + (len(items) - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, k: int = 5) -> list[tuple[Item, float]]:
        q = tokenize(query)
        scored = []
        for item, toks in zip(self.items, self.tokens, strict=True):
            tf = Counter(toks)
            norm = self.k1 * (1 - self.b + self.b * len(toks) / (self.avgdl or 1))
            s = sum(
                self.idf.get(t, 0) * tf[t] * (self.k1 + 1) / (tf[t] + norm) for t in q if t in tf
            )
            if s > 0:
                scored.append((item, s))
        return sorted(scored, key=lambda x: -x[1])[:k]


@dataclass(frozen=True)
class Answer:
    text: str
    citations: tuple[str, ...]
    modality: str
    refused: bool = False


class MultimodalEngine:
    def __init__(self, documents: list[Document], min_score: float = 1.5) -> None:
        texts: list[Item] = []
        rows: list[Item] = []
        figures: list[Item] = []
        for doc in documents:
            texts += [self._text_item(doc.doc_id, t) for t in doc.texts]
            for table in doc.tables:
                rows += self._row_items(doc.doc_id, table)
            figures += [self._figure_item(doc.doc_id, f) for f in doc.figures]
        self.indexes = {
            "text": Bm25Index(texts),
            "table_row": Bm25Index(rows),
            "figure": Bm25Index(figures),
        }
        self.min_score = min_score

    @staticmethod
    def _text_item(doc_id: str, t: TextBlock) -> Item:
        return Item("text", t.text, t.page, f"[{doc_id} p.{t.page}]")

    @staticmethod
    def _row_items(doc_id: str, table: Table) -> list[Item]:
        out = []
        for row in table.rows:
            cells = " ".join(f"{h} {v}" for h, v in zip(table.header, row, strict=False))
            out.append(
                Item(
                    "table_row",
                    f"{table.caption} {row[0]} {cells}",
                    table.page,
                    f"[{doc_id} p.{table.page} table:{table.table_id} row:{row[0]}]",
                    table,
                    row,
                )
            )
        return out

    @staticmethod
    def _figure_item(doc_id: str, f: Figure) -> Item:
        return Item("figure", f.caption, f.page, f"[{doc_id} p.{f.page} figure:{f.figure_id}]")

    def search(self, query: str, k: int = 5) -> list[tuple[Item, float]]:
        """RRF across modalities; the raw BM25 score is kept for confidence checks."""
        fused: dict[Item, float] = {}
        raw: dict[Item, float] = {}
        for index in self.indexes.values():
            for rank, (item, score) in enumerate(index.search(query, k)):
                fused[item] = fused.get(item, 0) + 1 / (60 + rank + 1)
                raw[item] = score
        ranked = sorted(
            fused, key=lambda i: (-raw[i] * (1.15 if i.modality != "text" else 1), -fused[i])
        )
        return [(i, raw[i]) for i in ranked[:k]]

    @staticmethod
    def _cell(item: Item, query: str) -> str | None:
        """Pick the column whose header best matches the question (e.g. a year)."""
        if item.table is None or item.row is None:
            return None
        q = set(tokenize(query))
        best, best_overlap = None, 0
        for col, header in enumerate(item.table.header[1:], start=1):
            overlap = len(q & set(tokenize(header)))
            if overlap > best_overlap and col < len(item.row):
                best, best_overlap = item.row[col], overlap
        if best is None:
            best = item.row[-1]
        return best

    def answer(self, question: str) -> Answer:
        hits = self.search(question)
        if not hits or hits[0][1] < self.min_score:
            return Answer(REFUSAL, (), "none", refused=True)
        top, _ = hits[0]
        if top.modality == "table_row" and top.table is not None:
            value = self._cell(top, question)
            column = next(
                (h for h, v in zip(top.table.header, top.row or (), strict=False) if v == value), ""
            )
            text = f"{top.row[0] if top.row else ''} ({column}) is {value}."
            return Answer(text, (top.ref,), "table_row")
        return Answer(top.text, (top.ref,), top.modality)
