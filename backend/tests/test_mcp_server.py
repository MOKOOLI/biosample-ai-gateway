from __future__ import annotations

import pytest

from app.mcp.server import extract_and_validate, mcp
from app.models.schemas import SampleExtraction, ValidationResult


@pytest.mark.asyncio
async def test_declared_tool_has_explicit_boolean_safety_annotations() -> None:
    tools = await mcp.list_tools()

    assert len(tools) == 1
    tool = tools[0]
    assert tool.name == "extract_and_validate"
    assert tool.annotations is not None

    annotations = tool.annotations
    assert annotations.readOnlyHint is True
    assert annotations.destructiveHint is False
    assert annotations.idempotentHint is True
    # Ollama's endpoint is configurable and may be remote.
    assert annotations.openWorldHint is True

    for field in (
        "readOnlyHint",
        "destructiveHint",
        "idempotentHint",
        "openWorldHint",
    ):
        assert isinstance(getattr(annotations, field), bool)


@pytest.mark.asyncio
async def test_extract_and_validate_invokes_extraction_and_validation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sample = SampleExtraction(
        organism="human",
        tissue="blood",
        disease="healthy",
        location="Berlin",
        collection_date="2026",
    )
    validation = ValidationResult(is_valid=True, missing_fields=[], warnings=[])

    async def fake_extract(text: str) -> SampleExtraction:
        assert text == "Human blood sample collected in Berlin in 2026"
        return sample

    def fake_validate(value: SampleExtraction) -> ValidationResult:
        assert value is sample
        return validation

    monkeypatch.setattr("app.mcp.server.extract_sample_from_text", fake_extract)
    monkeypatch.setattr("app.mcp.server.validate_sample", fake_validate)

    result = await extract_and_validate(
        "Human blood sample collected in Berlin in 2026"
    )

    assert result == {
        "sample": sample.model_dump(),
        "validation": validation.model_dump(),
    }
