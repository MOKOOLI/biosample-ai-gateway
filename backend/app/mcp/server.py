from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from app.core.llm import extract_sample_from_text
from app.core.validator import validate_sample

mcp = FastMCP("BioSample Gateway")


@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
async def extract_and_validate(text: str) -> dict:
    """Extract biological sample metadata from natural language and validate it against bioinformatics checklists.

    This tool only performs local LLM extraction and deterministic validation.
    It does not submit samples to BioSamples, modify records, or perform external writes.
    """
    sample = await extract_sample_from_text(text)
    validation = validate_sample(sample)
    return {
        "sample": sample.model_dump(),
        "validation": validation.model_dump(),
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
