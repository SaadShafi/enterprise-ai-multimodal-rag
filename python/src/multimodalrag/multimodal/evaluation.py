"""Golden set across modalities."""

from __future__ import annotations

from importlib import resources

from multimodalrag.multimodal.engine import MultimodalEngine
from multimodalrag.multimodal.model import from_markdown

GOLDEN: list[tuple[str, str | None, str]] = [
    ("What was net profit in 2025?", "12.4", "table_row"),
    ("What was revenue in 2024?", "41.5", "table_row"),
    ("What is the bank's CET1 ratio in 2025?", "13.2%", "table_row"),
    ("What share of transactions were made on mobile?", "64%", "figure"),
    ("How did the non-performing loan ratio trend?", "5.1%", "figure"),
    ("How many mobile banking users does the bank have?", "3.1 million", "text"),
    ("Who is the chief executive's favourite footballer?", None, "none"),
]


def sample_engine() -> MultimodalEngine:
    text = (
        resources.files("multimodalrag.data")
        .joinpath("annual_report.md")
        .read_text(encoding="utf-8")
    )
    return MultimodalEngine([from_markdown("AR2025", text)])


def evaluate(engine: MultimodalEngine) -> dict[str, float]:
    correct = 0
    by_modality: dict[str, list[int]] = {}
    for question, expected, modality in GOLDEN:
        answer = engine.answer(question)
        ok = (
            answer.refused
            if expected is None
            else (expected in answer.text and bool(answer.citations))
        )
        correct += ok
        by_modality.setdefault(modality, []).append(int(ok))
    report = {"accuracy": round(correct / len(GOLDEN), 3)}
    report.update({f"accuracy_{m}": round(sum(v) / len(v), 3) for m, v in by_modality.items()})
    return report
