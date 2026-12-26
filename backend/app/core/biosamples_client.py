import uuid

import httpx

from app.config import settings


async def submit_to_biosamples(sample_data: dict) -> dict:
    token = settings.webin_token
    payload = {
        "name": f"BioSample-AI-{uuid.uuid4().hex[:8]}",
        "characteristics": {
            "organism": [{"text": sample_data.get("organism") or "unknown"}],
            "tissue": [{"text": sample_data.get("tissue") or "unknown"}],
            "disease": [{"text": sample_data.get("disease") or "unknown"}],
            "location": [{"text": sample_data.get("location") or "unknown"}],
            "collection_date": [{"text": sample_data.get("collection_date") or "unknown"}],
        },
    }

    if not token:
        # Keep demo mode explicit; never fabricate an accession that resembles
        # an official EMBL-EBI BioSamples identifier.
        return {"accession": None, "source": "mock"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.biosamples_base_url}/samples",
                json=payload,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                timeout=15.0,
            )
            response.raise_for_status()
            result = response.json()
            accession = result.get("accession") if isinstance(result, dict) else None
            if not isinstance(accession, str) or not accession.strip():
                raise ValueError("BioSamples response did not contain an accession")
            return {"accession": accession, "source": "ebi_live"}
    except Exception:
        # Do not log request payloads, credentials, response bodies, or
        # exception text: these may expose sample metadata or secrets.
        raise RuntimeError(
            "BioSamples submission failed; verify Webin credentials and service availability."
        ) from None
