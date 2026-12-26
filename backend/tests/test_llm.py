from __future__ import annotations

import logging

import pytest

from app.core import llm
from app.models.schemas import SampleExtraction


@pytest.mark.asyncio
async def test_ollama_extraction_does_not_log_sample_text_or_model_output(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    sample_text = "CONFIDENTIAL-SAMPLE-9281"
    model_output = (
        '{"organism":"human","tissue":"blood","disease":"healthy",'
        '"location":"lab-a","collection_date":"2026"}'
    )

    class FakeClient:
        def __init__(self, *, host: str) -> None:
            assert host == llm.settings.ollama_base_url

        async def chat(self, **kwargs):
            assert sample_text in kwargs["messages"][0]["content"]
            return {"message": {"content": model_output}}

    monkeypatch.setattr(llm.ollama, "AsyncClient", FakeClient)
    caplog.set_level(logging.DEBUG)

    result = await llm.extract_sample_from_text(sample_text)

    assert isinstance(result, SampleExtraction)
    assert result.organism == "human"
    assert sample_text not in caplog.text
    assert model_output not in caplog.text


@pytest.mark.asyncio
async def test_ollama_failure_is_not_silently_converted_to_empty_sample(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    sample_text = "CONFIDENTIAL-SAMPLE-9281"

    class FailingClient:
        def __init__(self, *, host: str) -> None:
            pass

        async def chat(self, **kwargs):
            raise ValueError(f"request failed for {sample_text}")

    monkeypatch.setattr(llm.ollama, "AsyncClient", FailingClient)
    caplog.set_level(logging.ERROR)

    with pytest.raises(RuntimeError, match="Sample metadata extraction failed"):
        await llm.extract_sample_from_text(sample_text)

    assert sample_text not in caplog.text
    assert "ValueError" in caplog.text
