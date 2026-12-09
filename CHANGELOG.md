# Changelog

All notable changes to this package are recorded here. The project follows
[semantic versioning](https://semver.org/).

## 0.1.4 (2026-12-09)

- README: read a PDF page by page; check the numbers in a document.

## 0.1.3 (2026-12-08)

- The `Citation` type declares the optional `passage` (`text`, `sha256`) and `deep_link`
  fields of a verify citation, so type checkers accept `citation["passage"]["text"]` and
  `citation["deep_link"]`. The API returns `deep_link` when it could bind the passage to the
  page it read. Types only; a response without the fields is unchanged.
- The README recipe for checking one page and linking to the passage reads `deep_link` from
  the verify citation first, and calls `source_preview` only when the citation has none.

## 0.1.2

Package listing and README only. No change to the client.

- The package summary, keywords, classifiers and project links describe Webcite in the same
  words as [webcite.co](https://webcite.co); the homepage link is the site, with documentation,
  pricing, changelog, repository and issues beside it.
- The README opens with what Webcite is, the install line, a first call, current plan prices
  and who makes Webcite. The ParseBench 2 sentence matches the site.
- `llms.txt` carries the same description and maker paragraph.
- README fixes from the 8 December 2026 agent docs tests: the first paragraph says Webcite is
  not the WebCite archive and names `WEBCITE_API_KEY`; a recipe checks one page and links to
  the passage, with a note on the verdict when `source_urls` is set; the parse example prints
  each unit's page and text; the local MCP server command is named.

## 0.1.1

Security fixes from the 2026-12-03 audit.

- `Config` no longer shows the API key in its `repr`, so debuggers and error trackers do not print it.
- `base_url` and `WEBCITE_API_URL` must use `https://`; plain `http://` is accepted only for
  localhost, 127.0.0.1 and ::1.

## 0.1.0

First version.

- `Webcite` and `AsyncWebcite` clients over `httpx` for every operation in the public OpenAPI
  document (28 operations) plus the credit balance route (29 methods in all).
- API key from `api_key=` or `WEBCITE_API_KEY`; base URL from `base_url=` or `WEBCITE_API_URL`.
- Typed errors carrying the server's message, a next step and a documentation link.
- Retries with backoff for GET requests and keyed verifications on 429 and 5xx only.
- 15-minute default timeout for long extractions; `wait_for_ask()` polling helper.
- Verification streaming that fails loudly when the stream ends without a result and `done`.
- No telemetry.
