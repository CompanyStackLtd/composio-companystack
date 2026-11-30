"""A Composio local toolkit for UK company data from the CompanyStack API.

Composio runs local toolkits inside a session created with
``composio.create(..., experimental={"local_toolkits": [toolkit]})``. The tools are
exposed to the model as ``LOCAL_COMPANYSTACK_<TOOL>``.
"""

from __future__ import annotations

from typing import Any

import httpx
from pydantic import BaseModel, Field

from composio_companystack._client import CompanyStackClient, CompanyStackError

TOOLKIT_SLUG = "COMPANYSTACK"
TOOLKIT_NAME = "CompanyStack"
TOOLKIT_DESCRIPTION = (
    "UK company data from the Companies House register through the CompanyStack API: search companies "
    "by name, and read a company's profile, officers and persons with significant control."
)


class SearchCompaniesInput(BaseModel):
    query: str = Field(..., description="Words in the company name, at least 2 characters, e.g. 'tesco'.")
    limit: int = Field(default=10, ge=1, le=100, description="Results to return (the Free plan returns at most 10).")
    status: str | None = Field(default=None, description="Optional company status filter, e.g. 'active'.")


class CompanyNumberInput(BaseModel):
    company_number: str = Field(
        ..., description="Companies House company number, e.g. '00445790' or 'SC586124'. Shorter numbers are padded."
    )


class CompanyStackOperations:
    """The four API calls, each returning the API's JSON or ``{"error": ...}``.

    Errors are returned rather than raised so the model sees a message it can act on,
    such as the upgrade link when a call is not on the key's plan.
    """

    def __init__(self, api_key: str | None = None, *, transport: httpx.BaseTransport | None = None) -> None:
        self._api_key = api_key
        self._transport = transport
        self._client: CompanyStackClient | None = None

    def _run(self, method: str, *args: Any, **kwargs: Any) -> Any:
        try:
            if self._client is None:
                self._client = CompanyStackClient(
                    self._api_key, transport=self._transport, user_agent="composio-companystack"
                )
            return getattr(self._client, method)(*args, **kwargs)
        except CompanyStackError as exc:
            out: dict[str, Any] = {"error": str(exc)}
            if exc.code:
                out["code"] = exc.code
            if exc.upgrade_url:
                out["upgrade_url"] = exc.upgrade_url
            return out
        except ValueError as exc:
            return {"error": str(exc)}

    def search_companies(self, data: SearchCompaniesInput) -> Any:
        return self._run("search_companies", data.query, limit=data.limit, status=data.status)

    def get_company(self, data: CompanyNumberInput) -> Any:
        return self._run("get_company", data.company_number)

    def get_officers(self, data: CompanyNumberInput) -> Any:
        return self._run("get_officers", data.company_number)

    def get_persons_with_significant_control(self, data: CompanyNumberInput) -> Any:
        return self._run("get_persons_with_significant_control", data.company_number)


def build_toolkit(composio: Any, api_key: str | None = None, *, transport: httpx.BaseTransport | None = None) -> Any:
    """Create the CompanyStack local toolkit on a ``composio.Composio`` instance.

    Args:
        composio: A ``Composio`` client.
        api_key: CompanyStack API key. Defaults to the COMPANYSTACK_API_KEY environment variable.
        transport: Optional ``httpx`` transport, for tests.
    """
    ops = CompanyStackOperations(api_key, transport=transport)
    toolkit = composio.experimental.Toolkit(slug=TOOLKIT_SLUG, name=TOOLKIT_NAME, description=TOOLKIT_DESCRIPTION)

    @toolkit.tool()
    def search_companies(input: SearchCompaniesInput, ctx: Any) -> Any:
        """Search UK companies on the Companies House register by name. Returns company number, name, status, type, incorporation date and registered office for each match."""
        return ops.search_companies(input)

    @toolkit.tool()
    def get_company(input: CompanyNumberInput, ctx: Any) -> Any:
        """Get a UK company's profile by company number: status, incorporation date, registered office, SIC codes, filing deadlines, previous names and counts of officers and persons with significant control."""
        return ops.get_company(input)

    @toolkit.tool()
    def get_officers(input: CompanyNumberInput, ctx: Any) -> Any:
        """List a UK company's officers (directors, secretaries or LLP members) with roles and dates. Needs the Starter API plan or pay-as-you-go credits; on a Free key it returns an error with the upgrade link."""
        return ops.get_officers(input)

    @toolkit.tool()
    def get_persons_with_significant_control(input: CompanyNumberInput, ctx: Any) -> Any:
        """List the persons with significant control of a UK company, as recorded on the Companies House register. Needs the Starter API plan or pay-as-you-go credits; on a Free key it returns an error with the upgrade link."""
        return ops.get_persons_with_significant_control(input)

    return toolkit
