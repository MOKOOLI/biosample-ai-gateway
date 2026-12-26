import logging

import ollama

from app.config import settings
from app.models.schemas import SampleExtraction


logger = logging.getLogger(__name__)


async def extract_sample_from_text(text: str) -> SampleExtraction:
    prompt = (
        "Extract sample metadata from this text and return JSON with keys: "
        "organism, tissue, disease, location, collection_date. "
        "If a field is missing, set it to null. "
        f"Text: {text}"
    )
    try:
        client = ollama.AsyncClient(host=settings.ollama_base_url)
        response = await client.chat(
            model=settings.ollama_model,
            messages=[{"role": "user", "content": prompt}],
            format="json",
            options={"temperature": 0},
        )
        return SampleExtraction.model_validate_json(response["message"]["content"])
    except Exception as exc:
        # Never log prompts, model output, sample metadata, endpoint credentials,
        # or exception messages: they may contain sensitive sample information.
        logger.error("Ollama metadata extraction failed (%s)", type(exc).__name__)
        raise RuntimeError(
            "Sample metadata extraction failed; verify Ollama availability and model configuration."
        ) from None
