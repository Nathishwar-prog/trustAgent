import json
import pytest
import httpx
from pydantic import BaseModel
from trustds.config import Settings
from trustds.llm.providers import CompatibleProvider, ProviderError, OfflineProvider
from trustds.schemas import Step


class Answer(BaseModel):
    value: int


def test_offline():
    p = OfflineProvider()
    plan = p.plan("Summarize", [Step(operation="profile", agent="data_engineer")])
    assert plan.mode == "offline deterministic"
    assert p.tokens == 0


def test_provider_retry_and_budget(monkeypatch, tmp_path):
    calls = []

    def post(self, url, **kwargs):
        calls.append(url)
        if len(calls) == 1:
            return httpx.Response(429, request=httpx.Request("POST", url))
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": '{"value":7}'}}],
                "usage": {"total_tokens": 12},
            },
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx.Client, "post", post)
    monkeypatch.setattr("trustds.llm.providers.time.sleep", lambda _: None)
    p = CompatibleProvider(
        Settings(
            llm_model="configured-model",
            llm_base_url="https://example.com/v1",
            max_llm_requests_per_run=2,
        )
    )
    assert p.structured("schema only", Answer).value == 7
    assert p.tokens == 12
    with pytest.raises(ProviderError, match="budget"):
        p.structured("again", Answer)


def test_provider_secret_not_in_error(monkeypatch):
    def post(*a, **kw):
        raise httpx.ConnectError("SECRET-KEY")

    monkeypatch.setattr(httpx.Client, "post", post)
    monkeypatch.setattr("trustds.llm.providers.time.sleep", lambda _: None)
    p = CompatibleProvider(
        Settings(
            llm_model="configured",
            llm_api_key="SECRET-KEY",
            llm_base_url="https://example.com",
        )
    )
    with pytest.raises(ProviderError) as exc:
        p.structured("x", Answer)
    assert "SECRET-KEY" not in str(exc.value)


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost.evil.test/v1",
        "ftp://example.com",
        "https://key:secret@example.com",
    ],
)
def test_provider_endpoint_validation(url):
    with pytest.raises(ProviderError):
        CompatibleProvider(Settings(llm_model="configured", llm_base_url=url))


def test_provider_schedule_rejects_untrusted_tools():
    from trustds.llm.providers import validate_schedule
    from trustds.schemas import Plan

    steps = [
        Step(operation="raw", agent="data_engineer"),
        Step(operation="profile", agent="data_engineer", inputs=["raw"]),
        Step(operation="count", agent="statistical_analyst", inputs=["raw"]),
    ]
    validate_schedule(Plan(objective="x", steps=[steps[0], steps[2], steps[1]]), steps)
    with pytest.raises(ProviderError):
        validate_schedule(
            Plan(objective="x", steps=[steps[1], steps[0], steps[2]]), steps
        )
    with pytest.raises(ProviderError):
        validate_schedule(
            Plan(objective="x", steps=[Step(operation="shell", agent="unsafe")]), steps
        )
