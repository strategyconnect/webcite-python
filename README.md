# Webcite Python SDK

Webcite ([webcite.co](https://webcite.co)) reads documents, checks every claim against sources, and cites the exact evidence. It turns PDFs, scans, spreadsheets and office files into Markdown with page and cell positions, binds each citation to the quoted passage, and checks figures and numbers. This package is the official Python client for the [Webcite API](https://webcite.co/api-docs). Webcite (webcite.co) is an API and MCP server, not the WebCite archive at webcitation.org. The API key is read from the `WEBCITE_API_KEY` environment variable.

```bash
pip install webcite
```

Python 3.9 or newer. The only dependency is `httpx`.

## First call

```python
from webcite import Webcite

client = Webcite()  # reads WEBCITE_API_KEY
result = client.verify("The Great Wall of China is visible from the Moon with the naked eye.")
group = result["claim_groups"][0]
print(group["verdict"]["result"], result["usage"]["credits"])
for citation in group["citations"][:1]:
    print(citation["stance"], citation["url"])
```

Recorded output (from the saved response at
[webcite.co/samples/claim-great-wall.json](https://webcite.co/samples/claim-great-wall.json),
recorded from the API on 24 November 2026):

```text
contradicted 4
contradicts https://www.nasa.gov/image-article/great-wall/
```

A verification costs 4 credits with the default stance and verdict. Pricing: the Free plan is $0 with 100 credits, renewing every 30 days while credits remain. Builder is $20 per month with 500 credits per month and $0.04 per additional credit. See [webcite.co/pricing](https://webcite.co/pricing).

In the [citation-resolves benchmark](https://webcite.co/benchmarks/citation-resolves), four AI models with web search wrote short reports carrying 1,266 citations on 7 December 2026: 1,004 opened as readable text, 4 were dead links, and 441 opened on a page that stated every fact in the sentence it was cited for.

In its own full run, Webcite scored 91.74 overall on [ParseBench 2](https://webcite.co/benchmarks), the public document parsing benchmark.

## Read a PDF page by page

`upload_url` stores a public PDF for 0 credits and `extract` returns one unit per page, with the page number in `provenance.page` and the page's text as Markdown in `text`.

```python
from webcite import Webcite

client = Webcite()  # reads WEBCITE_API_KEY
asset = client.upload_url("https://webcite.co/samples/number-checks/D04.pdf")["data"]
doc = client.extract(asset["asset_id"], mode="lite")
print(doc["state"], doc["usage"]["pages"])
for unit in doc["units"]:
    print(unit["provenance"]["page"], unit["text"].splitlines()[0][:60])
```

Output of a run against the API on 9 December 2026: the state and page count, then each page's number and first line.

```text
complete 3
1 # Halvering Payroll Systems: board pack summary
2 ## 5. Revenue by region
3 The FY2026 budget is revenue of $37.9m and EBITDA of $8.3m,
```

The first read of this file cost 0.1531 credits in lite mode, and a repeat read within 24 hours is free. The [extraction guide](https://webcite.co/api-docs/extraction) shows the same call with curl and with the Python standard library. Lite, the mode used here, scored 88.75 overall on [ParseBench 2](https://webcite.co/benchmarks) in Webcite's own run.

## Check the numbers in a document

`analyze_document` reads every figure in the file and recomputes column totals, shares and growth rates from the document's own figures. This continues the example above and costs 3 credits.

```python
report = client.analyze_document(asset["asset_id"])
print(len(report["figures"]), len(report["checks"]))
for check in report["checks"]:
    if check["outcome"] == "mismatch":
        print(check["kind"], check["subject"])
        print("printed", check["printed"], "computed", check["computed"])
```

Output of the same run:

```text
127 28
growth_rate Core payroll revenue grew by 18.7% from $7.2m to $7.9m.
printed 18.7 computed 9.7
```

The board pack says core payroll revenue grew by 18.7% from $7.2m to $7.9m, and those two figures give 9.7%. On the [number-check benchmark](https://webcite.co/benchmarks/number-checks), a published set of 40 PDFs with 45 planted errors, this endpoint flagged 3 of 45 on 7 December 2026 and 45 of 45 on 8 December, after a fix. Webcite wrote the documents and wrote the checks after seeing them, and the PDFs, answer key and scoring script are public.

## Who makes Webcite

Webcite is built by StrategyConnect (StrategyConnect FZCO, Dubai). Marvin and Webcite are both products of StrategyConnect. [Marvin](https://consultmarvin.com) is the team's strategy agent harness. Webcite is the evidence layer.

## Check one page and link to the passage

To check one page and link to the passage: call verify with `source_urls: [url]`, read the citation whose `url` matches and its `stance`, and read `deep_link` on the citation when present. That is one call: `passage.text` is the passage and `deep_link` opens the page at it. The API returns `deep_link` only when it bound the passage to the page it read, so a citation can lack it. Otherwise pass the citation's `passage.text` (or `snippet`) and `url` to `source_preview`, and print its `deep_link` when `binding.method` is `exact` or `normalized`; failing that, print the page URL and `binding.matched_text`.

```python
from webcite import Webcite

client = Webcite()  # reads WEBCITE_API_KEY
url = "https://en.wikipedia.org/wiki/Apollo_11"
result = client.verify(
    "Armstrong and Aldrin landed in the Sea of Tranquility on July 20 at 20:17 UTC.",
    source_urls=[url],
)
for group in result["claim_groups"]:
    for citation in group["citations"]:
        if citation["url"] != url:
            continue
        quote = (citation.get("passage") or {}).get("text") or citation["snippet"]
        print(citation["stance"], quote)
        if citation.get("deep_link"):
            print(citation["deep_link"])
            continue
        preview = client.source_preview(url=url, quote=quote)
        found = preview["binding"]["method"] in ("exact", "normalized")
        print(preview["deep_link"] if found else url)
```

When you pass `source_urls`, `verdict.result` still measures independent corroboration, so one supporting page can return `partially_supported`. To answer whether that page supports the claim, read the citation's `stance`.

## Parse a document

```python
from webcite import Webcite

client = Webcite()
asset = client.upload("irs-form-w9-page-1.pdf")["data"]
doc = client.extract(asset["asset_id"])
print(doc["state"], doc["usage"]["credits"])
print(doc["markdown"].splitlines()[0])
```

Recorded output (saved response at
[webcite.co/samples/doc-irs-w9.json](https://webcite.co/samples/doc-irs-w9.json)):

```text
complete 0.4966
Form **W-9**
```

Uploading is free. Extraction is charged per page at cost. Check `state` before using
`markdown`: `complete: false` and `lost` name parts that were not recovered. The request stays
open until every page is read; there is no job to poll. `extract_pages()` returns anchored
chunks for indexing and `extract_figures()` returns every recognised number with its source.

To print each unit's page and text:

```python
for unit in doc["units"]:
    print(unit["provenance"].get("page"), unit["text"])
```

Local MCP server for files on disk: `npx -y webcite-mcp-server` (reads `WEBCITE_API_KEY`).

## Check quotes against sources

```python
sec = "https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm"
results = client.verify_batch([
    {"id": "q1", "quote": "Total net sales 391,035", "url": sec},
    {"id": "q2", "quote": "Revenue was $12 million.", "asset_id": asset["asset_id"], "page": 1},
])
for item in results:
    print(item)
```

## Search sources and preview evidence

```python
found = client.search("Apple total net sales fiscal 2024", limit=5)
preview = client.source_preview(url=found["citations"][0]["url"], quote="Total net sales")
```

## Stream a verification

```python
for event in client.verify_stream("The Eiffel Tower is 330 meters tall"):
    print(event["data"].get("type"))
```

The iterator raises `IncompleteStreamError` (with the events received so far) if the stream
ends without a `result` and a later `done` event, or reports `error`.

## Ask a question over a document

```python
job = client.ask("What was revenue in FY2025?", doc["markdown"])
answer = client.wait_for_ask(job["id"])  # polls GET /api/v1/ask/{id}
print(answer["status"])
```

`wait_for_ask` stops on `done` or `failed`. After `max_wait` seconds (600 by default) it returns
the latest job view instead of raising, so you can keep polling.

## Credits

```python
print(client.balance()["credits"]["remaining"])  # free
```

## Async

```python
import asyncio
from webcite import AsyncWebcite

async def main() -> None:
    async with AsyncWebcite() as client:
        result = await client.verify("The Eiffel Tower is 330 meters tall")
        print(result["claim_groups"][0]["verdict"]["result"])

asyncio.run(main())
```

Every method on `Webcite` exists on `AsyncWebcite`.

## Authentication

Create a key on the [API Keys page](https://webcite.co/api-keys) (sign-in required) and set it
as `WEBCITE_API_KEY`, or pass `Webcite(api_key=...)`. The key is sent in the `x-api-key`
header. Keep it on your server; never put it in frontend code, a public repository or a chat
with an AI agent. The `webcite` command line tool in the
[TypeScript package](https://github.com/strategyconnect/webcite-js) can store a key with
`webcite login`.

## Self-hosted deployments

Set `WEBCITE_API_URL` or pass `base_url`:

```python
client = Webcite(base_url="https://webcite.internal.example.com")
```

The default is `https://api.webcite.co`. A key works only against the environment that issued it. The base URL must use `https://`; plain `http://` is accepted only for localhost.

## Errors

Every error is a `webcite.WebciteError` with `status`, `code`, `message` (the server's text),
`next_step`, `doc_url` and `retry_after`.

| Error | When |
| --- | --- |
| `AuthenticationError` | 401, or no key. `next_step` points to the API keys page. |
| `PermissionDeniedError` | 403. App keys cannot upload or extract. |
| `NotFoundError` | 404. The ID does not belong to this account. |
| `ConflictError` | 409. An Idempotency-Key was reused with a different payload. |
| `InsufficientCreditsError` | The balance is below the cost. Nothing was charged. |
| `RateLimitError` | 429. `retry_after` is in seconds. |
| `ServerError` | 5xx. |
| `WebciteTimeoutError`, `WebciteConnectionError` | The request did not complete. |
| `IncompleteStreamError` | A stream ended without a result and `done`. |

```python
import webcite

try:
    client.verify("...")
except webcite.InsufficientCreditsError as err:
    print(err.message, err.next_step)
```

## Retries and timeouts

GET requests and `verify()` are retried up to twice on 429 and 5xx, with backoff that honours
`Retry-After`. `verify()` sends an `Idempotency-Key`, so a retry is not charged twice. Other
paid calls (extraction, batch, upload) are never repeated automatically; a timeout does not
prove the server did no work. The default timeout is 15 minutes, matching the extraction docs;
pass `timeout=` (seconds or an `httpx.Timeout`) and `max_retries=` to change them.

The SDK sends no telemetry. Each request carries `x-webcite-surface: sdk-python` and a
`webcite-python/<version>` user agent, which Webcite stores as labels only.

## Use with agent frameworks

Short runnable examples are in [`examples/frameworks/`](examples/frameworks):

| Framework | File | How it connects |
|---|---|---|
| LangChain | `langchain_agent.py` | [`langchain-webcite`](https://github.com/strategyconnect/langchain-webcite) tools and retriever |
| Haystack | `haystack_pipeline.py` | [`webcite-haystack`](https://github.com/strategyconnect/webcite-haystack) components |
| CrewAI | `crewai_mcp.py` | Hosted MCP server |
| Google ADK | `google_adk_mcp.py` | Hosted MCP server through `McpToolset` |
| OpenAI Agents SDK | `openai_agents_mcp.py` | Hosted MCP server through `MCPServerStreamableHttp` |
| Pydantic AI | `pydantic_ai_mcp.py` | Hosted MCP server through `MCPToolset` |

The MCP examples list the Webcite tools without calling a model when run with no arguments.

## Links

- API documentation: https://webcite.co/api-docs (each page has a Markdown copy)
- OpenAPI: https://api.webcite.co/api/v1/openapi.json
- Errors and rate limits: https://webcite.co/api-docs/errors
- MCP server for AI agents: https://webcite.co/api-docs/mcp
- TypeScript SDK and CLI: https://github.com/strategyconnect/webcite-js

## Development

```bash
make install
make check   # ruff, mypy --strict, pytest; no network calls
```

MIT licensed.
