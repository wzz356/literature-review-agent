import json

import pytest

from src.phase2 import llm
from src.phase2.schemas import PaperRecord


def test_ollama_settings_do_not_require_an_openai_key(monkeypatch):
    monkeypatch.setenv("PHASE2_LLM_PROVIDER", "ollama")
    monkeypatch.setenv("PHASE2_OLLAMA_MODEL", "qwen3:4b")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    settings = llm._settings()

    assert settings.provider == "ollama"
    assert settings.model == "qwen3:4b"
    assert settings.ollama_base_url == "http://127.0.0.1:11434"


def test_ollama_structured_requests_keep_schema_local(monkeypatch):
    monkeypatch.setenv("PHASE2_LLM_PROVIDER", "ollama")
    captured = {}

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {"message": {"content": '{"decision":"Include"}'}}

    class Client:
        def __init__(self, *, timeout, trust_env):
            captured.update({"timeout": timeout, "trust_env": trust_env})

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def post(self, url, *, json):
            captured.update({"url": url, "payload": json})
            return Response()

    monkeypatch.setattr(llm.httpx, "Client", Client)
    schema = {"type": "object", "properties": {"decision": {"type": "string"}}}

    output = llm._response_text("return a decision", "paper evidence", schema)

    assert json.loads(output)["decision"] == "Include"
    assert captured["url"] == "http://127.0.0.1:11434/api/chat"
    assert captured["payload"]["format"] == schema
    assert captured["trust_env"] is False
    assert captured["payload"]["options"]["temperature"] == 0
    assert captured["payload"]["think"] is False
    assert captured["payload"]["options"]["num_predict"] == 1800
    assert "Return only JSON" in captured["payload"]["messages"][1]["content"]


def test_unsupported_llm_provider_is_rejected(monkeypatch):
    monkeypatch.setenv("PHASE2_LLM_PROVIDER", "unknown")

    with pytest.raises(RuntimeError, match="Unsupported PHASE2_LLM_PROVIDER"):
        llm._settings()


def test_focused_topic_guard_requires_the_core_mechanism_and_context():
    topic = "retrieval-augmented generation for medical question answering"
    adjacent = PaperRecord(
        paper_id="adjacent", title="Large language models for medical question answering",
        abstract="This study evaluates medical question answering with a general language model.",
    )
    direct = PaperRecord(
        paper_id="direct", title="RAG for medical question answering",
        abstract="This retrieval-augmented generation system answers medical questions using clinical evidence.",
    )
    clinical_qa = PaperRecord(
        paper_id="clinical", title="RAG for clinical Q&A",
        abstract="This retrieval-augmented generation system supports healthcare question and answer tasks.",
    )

    adjacent_core, adjacent_context = llm._focused_facet_coverage(topic, adjacent)
    direct_core, direct_context = llm._focused_facet_coverage(topic, direct)
    clinical_core, clinical_context = llm._focused_facet_coverage(topic, clinical_qa)

    assert adjacent_core is False
    assert adjacent_context == 1.0
    assert direct_core is True
    assert direct_context == 1.0
    assert clinical_core is True
    assert clinical_context == 1.0
