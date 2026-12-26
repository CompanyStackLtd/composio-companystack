# composio-companystack: Companies House data for Composio agents

A [Composio](https://docs.composio.dev) local toolkit with four tools that let an agent look up UK companies: search by name, then read a company's register profile, its officers and its persons with significant control (PSC). The data comes from CoIntel™ by CompanyStack through the [CompanyStack API](https://companystack.co.uk/docs): one key, and no Companies House API key of your own to get.

**Who uses it.** People building agents that check a UK business before dealing with it: is it real and active, who runs it, who owns it, are its accounts overdue. Typical jobs are customer and supplier onboarding (KYB), credit control and sales research.

CompanyStack is not in Composio's hosted toolkit catalogue. This package uses Composio's local toolkits, which Composio marks as experimental: the tools run in your own process, with your own CompanyStack key, and Composio passes them to the model alongside its hosted tools.

## Install

```bash
pip install -U composio-companystack
```

## API keys

You need a Composio API key and a CompanyStack API key. Create a CompanyStack account at <https://companystack.co.uk/signup> to get a free key, then set it:

```bash
export COMPANYSTACK_API_KEY="cs_your_key"
export COMPOSIO_API_KEY="your_composio_key"
```

## Use

```python
from composio import Composio
from composio_companystack import build_toolkit

composio = Composio()
companystack = build_toolkit(composio)  # or build_toolkit(composio, api_key="cs_your_key")

session = composio.create(
    user_id="user_1",
    experimental={"local_toolkits": [companystack]},
)
tools = session.tools()
```

Pass `tools` to your agent framework as for any Composio session. The model sees four tools:

| Tool | API call | Plans |
|---|---|---|
| `LOCAL_COMPANYSTACK_SEARCH_COMPANIES` | `GET /company/search` | Free (first 10 results) and above |
| `LOCAL_COMPANYSTACK_GET_COMPANY` | `GET /company/{number}` | Free and above |
| `LOCAL_COMPANYSTACK_GET_OFFICERS` | `GET /officers/company/{number}` | Starter and above, or pay-as-you-go credits |
| `LOCAL_COMPANYSTACK_GET_PERSONS_WITH_SIGNIFICANT_CONTROL` | `GET /psc/company/{number}` | Starter and above, or pay-as-you-go credits |

Each tool returns the API's JSON. If a call fails it returns `{"error": ...}` with a message that says what to do: the upgrade link (also in `upgrade_url`) when the call is not on the key's plan, or where to get a free key when none is set.

The calls also work without Composio:

```python
from composio_companystack import CompanyNumberInput, CompanyStackOperations

ops = CompanyStackOperations()  # reads COMPANYSTACK_API_KEY
print(ops.get_company(CompanyNumberInput(company_number="00445790")))
```

What comes back (laid out and shortened here; read on 26 December 2026):

```json
{
  "company_number": "00445790",
  "company_name": "TESCO PLC",
  "company_status": "active",
  "company_type": "Public Limited Company",
  "date_of_creation": "1947-11-27",
  "registered_office_address": "TESCO HOUSE, SHIRE PARK, KESTREL WAY, WELWYN GARDEN CITY, AL7 1GA, UNITED KINGDOM",
  "sic_codes": [{ "code": "47110", "description": "Retail sale in non-specialised stores with food, beverages or tobacco predominating" }],
  "accounts": { "next_due": "2027-08-26", "last_made_up_to": "2026-02-28", "overdue": false },
  "confirmation_statement": { "next_due": "2027-07-02", "last_made_up_to": "2026-06-18", "overdue": false },
  "mortgages": { "total_count": 9, "outstanding_count": 2 }
}
```

## Plans and limits

From <https://companystack.co.uk/llms.txt>, where current prices and limits are kept:

- **Free:** £0. 1,000 requests a day, 30 a minute. Search companies (top 10 results) and pull a full company profile by number.
- **Starter:** £29/month or £288/year. 10,000 requests a day, 60 a minute. Adds officers, owners (PSC) and filing history, among other things.
- **Pay as you go:** prepaid credits, from £10 for 1,000 credits, for calls your plan does not include. A standard lookup costs 1 credit.

Full details: <https://companystack.co.uk/pricing?product=api>.

## Development

```bash
pip install -e ".[test]"
pytest
```

The tests use a mocked HTTP transport and make no network calls.

## Other ways to use the same data

- In code: the [Python client](https://github.com/CompanyStackLtd/companystack-python) and the [JavaScript and TypeScript client](https://github.com/CompanyStackLtd/companystack-js) cover the whole API, including figures from filed accounts, health scores, KYB checks and the register change feed.
- In an assistant: the [MCP server](https://github.com/CompanyStackLtd/companystack-mcp) for Claude, Cursor and other MCP clients.
- In an agent framework: [LangChain tools](https://github.com/CompanyStackLtd/langchain-companystack), [CrewAI tools](https://github.com/CompanyStackLtd/crewai-companystack) and a Composio toolkit (this repository).
- Without code: [n8n nodes](https://github.com/CompanyStackLtd/n8n-nodes-companystack) and [Clay recipes](https://github.com/CompanyStackLtd/companystack-clay).
- How this differs from the Companies House API: [the comparison](https://companystack.co.uk/compare/companies-house).

## About the data

CompanyStack's data is a copy of public registers, mainly the Companies House register. It may be incomplete or out of date. Check anything important against the company's entry at Companies House. CompanyStack is not affiliated with or endorsed by Companies House. Contains public sector information licensed under the Open Government Licence v3.0.

## Licence

MIT. See [LICENSE](LICENSE).
