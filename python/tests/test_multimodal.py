import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from multimodalrag.adapters.api.app import create_app
from multimodalrag.config import Settings
from multimodalrag.multimodal.engine import MultimodalEngine
from multimodalrag.multimodal.evaluation import evaluate, sample_engine
from multimodalrag.multimodal.model import from_layout_json

TOKEN = "m" * 40


def test_markdown_parser_extracts_all_modalities() -> None:
    engine = sample_engine()
    assert len(engine.indexes["table_row"].items) == 6
    assert len(engine.indexes["figure"].items) == 2
    assert any(i.page == 3 for i in engine.indexes["table_row"].items)


def test_table_qa_returns_exact_cell_with_location() -> None:
    answer = sample_engine().answer("What was net profit in 2025?")
    assert "12.4" in answer.text
    assert answer.citations == ("[AR2025 p.3 table:T1 row:Net profit]",)


def test_figure_and_text_answers() -> None:
    engine = sample_engine()
    assert engine.answer("What share of transactions were made on mobile?").modality == "figure"
    assert "3.1 million" in engine.answer("How many mobile banking users does the bank have?").text


def test_golden_set() -> None:
    report = evaluate(sample_engine())
    assert report["accuracy"] >= 0.85
    assert report["accuracy_none"] == 1.0


def test_layout_json_parser() -> None:
    layout = {
        "pages": [
            {
                "number": 1,
                "elements": [
                    {"type": "text", "text": "Branches grew to 120.", "bbox": [0, 0, 1, 0.1]},
                    {
                        "type": "table",
                        "id": "T9",
                        "caption": "Branches",
                        "header": ["Region", "Count"],
                        "rows": [["North", "70"], ["South", "50"]],
                    },
                    {"type": "figure", "id": "F9", "caption": "Map of branches"},
                ],
            }
        ]
    }
    doc = from_layout_json("X", layout)
    engine = MultimodalEngine([doc], min_score=0.1)
    assert "70" in engine.answer("How many branches in North region count?").text
    with pytest.raises(ValueError):
        from_layout_json("X", {"pages": [{"number": 1, "elements": [{"type": "video"}]}]})


def test_api() -> None:
    client = TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))
    h = {"X-Service-Token": TOKEN}
    a = client.post(
        "/v1/multimodal/ask", json={"question": "What was revenue in 2024?"}, headers=h
    ).json()
    assert "41.5" in a["answer"]
    assert client.get("/v1/multimodal/evaluation", headers=h).json()["accuracy"] >= 0.85
