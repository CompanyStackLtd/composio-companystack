from __future__ import annotations

from typing import Any

import httpx
import pytest

from composio_companystack import (
    CompanyNumberInput,
    CompanyStackOperations,
    SearchCompaniesInput,
    build_toolkit,
)

UPGRADE = {
    "error": "This endpoint needs the Starter API plan or above",
    "code": "plan_upgrade_required",
    "current_plan": "free",
    "required_plan": "starter",
    "upgrade_url": "https://companystack.co.uk/pricing?product=api",
}


class Recorder:
    def __init__(self, status: int = 200, body: Any = None) -> None:
        self.status = status
        self.body = body if body is not None else {"ok": True}
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return httpx.Response(self.status, json=self.body)


def ops(rec: Recorder) -> CompanyStackOperations:
    return CompanyStackOperations("cs_test_key", transport=httpx.MockTransport(rec))


def test_search() -> None:
    rec = Recorder(body={"total": 0, "limit": 2, "offset": 0, "results": []})
    out = ops(rec).search_companies(SearchCompaniesInput(query="tesco", limit=2))
    req = rec.requests[0]
    assert (req.url.host, req.url.path) == ("api.companystack.co.uk", "/company/search")
    assert req.url.params["q"] == "tesco"
    assert req.headers["Authorization"] == "Bearer cs_test_key"
    assert out["results"] == []


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get_company", "/company/00445790"),
        ("get_officers", "/officers/company/00445790"),
        ("get_persons_with_significant_control", "/psc/company/00445790"),
    ],
)
def test_number_calls(method: str, path: str) -> None:
    rec = Recorder()
    getattr(ops(rec), method)(CompanyNumberInput(company_number="445790"))
    assert rec.requests[0].url.path == path


def test_upgrade_error_is_returned() -> None:
    out = ops(Recorder(status=403, body=UPGRADE)).get_officers(CompanyNumberInput(company_number="00445790"))
    assert out["code"] == "plan_upgrade_required"
    assert out["upgrade_url"] == "https://companystack.co.uk/pricing?product=api"
    assert "not included in the API key's plan" in out["error"]


def test_missing_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("COMPANYSTACK_API_KEY", raising=False)
    out = CompanyStackOperations().get_company(CompanyNumberInput(company_number="00445790"))
    assert "https://companystack.co.uk/signup" in out["error"]
    assert out["code"] == "missing_api_key"


def test_bad_number() -> None:
    rec = Recorder()
    out = ops(rec).get_company(CompanyNumberInput(company_number="??"))
    assert "is not a UK company number" in out["error"]
    assert rec.requests == []


class FakeToolkit:
    def __init__(self, slug: str, name: str, description: str) -> None:
        self.slug, self.name, self.description = slug, name, description
        self.tools: dict[str, Any] = {}

    def tool(self) -> Any:
        def register(fn: Any) -> Any:
            self.tools[fn.__name__] = fn
            return fn

        return register


class FakeComposio:
    class experimental:  # noqa: N801 - mirrors composio.experimental
        Toolkit = FakeToolkit


def test_build_toolkit_registers_four_tools() -> None:
    rec = Recorder(body={"company_number": "00445790"})
    toolkit = build_toolkit(FakeComposio(), "cs_test_key", transport=httpx.MockTransport(rec))
    assert toolkit.slug == "COMPANYSTACK"
    assert sorted(toolkit.tools) == [
        "get_company",
        "get_officers",
        "get_persons_with_significant_control",
        "search_companies",
    ]
    assert all(fn.__doc__ for fn in toolkit.tools.values())
    out = toolkit.tools["get_company"](CompanyNumberInput(company_number="00445790"), None)
    assert out == {"company_number": "00445790"}


def test_build_toolkit_with_the_real_sdk() -> None:
    composio = pytest.importorskip("composio")
    client = composio.Composio(api_key="test_key_not_used")
    toolkit = build_toolkit(client, "cs_test_key", transport=httpx.MockTransport(Recorder()))
    assert toolkit is not None
