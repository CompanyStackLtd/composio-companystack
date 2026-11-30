"""Composio local toolkit for the CompanyStack API: UK company data from Companies House."""

from composio_companystack._client import CompanyStackClient, CompanyStackError, normalise_company_number
from composio_companystack.toolkit import (
    TOOLKIT_SLUG,
    CompanyNumberInput,
    CompanyStackOperations,
    SearchCompaniesInput,
    build_toolkit,
)

__version__ = "0.1.0"

__all__ = [
    "TOOLKIT_SLUG",
    "CompanyNumberInput",
    "CompanyStackClient",
    "CompanyStackError",
    "CompanyStackOperations",
    "SearchCompaniesInput",
    "__version__",
    "build_toolkit",
    "normalise_company_number",
]
