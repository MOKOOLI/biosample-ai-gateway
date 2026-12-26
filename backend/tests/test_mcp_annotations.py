import pytest
from pydantic import BaseModel

from app.models.schemas import SampleExtraction
from app.core.validator import validate_sample
from app.mcp import server


def test_validator_requires_organism():
    result = validate_sample(SampleExtraction())
    assert result.is_valid is False
    assert "organism" in result.missing_fields


def test_validator_requires_disease_for_human_blood():
    result = validate_sample(SampleExtraction(organism="human", tissue="blood"))
    assert result.is_valid is False
    assert "disease" in result.missing_fields


def test_validator_accepts_complete_human_blood_sample():
    result = validate_sample(
        SampleExtraction(
            organism="human",
            tissue="blood",
            disease="diabetes",
            location="Tehran",
            collection_date="2026-12-26",
        )
    )
    assert result.is_valid is True
    assert result.missing_fields == []
    assert result.warnings == []


@pytest.mark.asyncio
async def test_mcp_tool_annotations_and_execution(monkeypatch):
    async def fake_extract(text: str) -> SampleExtraction:
        assert text == "human blood sample"
        return SampleExtraction(organism="human", tissue="blood", disease="diabetes")

    monkeypatch.setattr(server, "extract_sample_from_text", fake_extract)

    result = await server.extract_and_validate("human blood sample")

    assert result["sample"]["organism"] == "human"
    assert result["validation"]["is_valid"] is True

    tools = await server.mcp.list_tools()
    tool = next(item for item in tools if item.name == "extract_and_validate")
    assert tool.annotations.readOnlyHint is True
    assert tool.annotations.destructiveHint is False
    assert tool.annotations.idempotentHint is True
    assert tool.annotations.openWorldHint is True
