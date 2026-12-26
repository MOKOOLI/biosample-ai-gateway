from __future__ import annotations

import pytest

from app.core import biosamples_client


@pytest.mark.asyncio
async def test_mock_mode_never_fabricates_an_official_accession(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(biosamples_client.settings, "webin_token", "")

    result = await biosamples_client.submit_to_biosamples({"organism": "human"})

    assert result == {"accession": None, "source": "mock"}


@pytest.mark.asyncio
async def test_live_submission_returns_only_confirmed_accession(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(biosamples_client.settings, "webin_token", "test-webin-token")

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, str]:
            return {"accession": "SAMEA12345678"}

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, url: str, **kwargs):
            assert url.endswith("/samples")
            assert kwargs["headers"]["Authorization"] == "Bearer test-webin-token"
            assert kwargs["json"]["characteristics"]["organism"][0]["text"] == "human"
            return FakeResponse()

    monkeypatch.setattr(biosamples_client.httpx, "AsyncClient", FakeClient)

    result = await biosamples_client.submit_to_biosamples({"organism": "human"})

    assert result == {"accession": "SAMEA12345678", "source": "ebi_live"}


@pytest.mark.asyncio
async def test_live_submission_failure_does_not_expose_exception_or_sample_data(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sample_text = "CONFIDENTIAL-SAMPLE-48291"
    monkeypatch.setattr(biosamples_client.settings, "webin_token", "test-webin-token")

    class FailingClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, url: str, **kwargs):
            raise ValueError(f"request failed for {sample_text} and token test-webin-token")

    monkeypatch.setattr(biosamples_client.httpx, "AsyncClient", FailingClient)

    with pytest.raises(RuntimeError, match="BioSamples submission failed") as error:
        await biosamples_client.submit_to_biosamples({"organism": sample_text})

    assert sample_text not in str(error.value)
    assert "test-webin-token" not in str(error.value)
    assert error.value.__cause__ is None


@pytest.mark.asyncio
async def test_live_submission_rejects_success_response_without_accession(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(biosamples_client.settings, "webin_token", "test-webin-token")

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict[str, str]:
            return {"status": "accepted"}

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, url: str, **kwargs):
            return FakeResponse()

    monkeypatch.setattr(biosamples_client.httpx, "AsyncClient", FakeClient)

    with pytest.raises(RuntimeError, match="BioSamples submission failed"):
        await biosamples_client.submit_to_biosamples({"organism": "human"})
