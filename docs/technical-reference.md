# ORCA technical reference

This is the detailed guide to how ORCA works. For an overview and setup steps, start with the
[README](../README.md). In the code and on screen, the app is called **Research Desk**.

## Contents

* [AI setup and modes](#ai-setup-and-modes)
* [Architecture](#architecture)
* [Ingestion](#ingestion)
* [Answer format](#answer-format)
* [Answer rules implemented](#answer-rules-implemented)
* [Agent mode: client insights for salespeople](#agent-mode-client-insights-for-salespeople)
* [Client-data rules and settings](#client-data-rules-and-settings)
* [Dates and freshness](#dates-and-freshness)
* [Hosting a demo on Hugging Face Spaces (free)](#hosting-a-demo-on-hugging-face-spaces-free)
* [Tests](#tests)
* [Known limitations](#known-limitations)

## AI setup and modes

**Model credential (optional).** Without `ANTHROPIC_API_KEY` in `.env` the app runs in **extractive mode**:

* forecast values come straight from parsed tables
* direct answers use fixed templates around those values
* rationale and risks are **verbatim** sentences from the PDFs

That is still a complete, validated answer, but nobody writes a synthesis. To use **model-assisted synthesis** on
a local copy, set `ANTHROPIC_API_KEY` in `.env`, restart, then click the **Extractive mode** badge at the top of
the page (or type "turn on Claude API") and confirm. The switch is off after every restart. In hosted mode
(`RA_PUBLIC_MODE=1`) there is no switch: the AI is on whenever a key is set. It works like this:

* it uses `claude-opus-5-5` with structured JSON output and server-side refusal fallback, and has no tools
* before searching, `claude-haiku-5-5` lists the research's own terms for the question ("the Fed" → FOMC, Fed funds,
  policy rate; "Singdollar" → SGD, S$NEER). The specialists add them to their search, and a question that names no
  instrument is planned again with them. The model sees only the question. Set `RA_QUERY_REWRITE=0` to turn it off
* the model sees only specialist evidence, wrapped as untrusted data
* every model sentence must cite evidence IDs and goes through the validator; failing sentences are dropped

On a local copy, the badge shows which mode is active. The end-to-end scenarios were last run on 1 Nov 2026,
before the client assistant was added. All 16 passed with the model on, and the validator removed model
sentences the evidence did not support.
A question costs roughly US$0.05–0.10 on Opus 5.5 (estimate from token counts, not metered).

## Architecture

```
 Browser ──► Gateway :8000 ──► Conversation API / Orchestrator :8100 ──► Specialist service :8101 (FX, Rates, Macro, Equities, Credit)
   │          (static UI,         │  plan → tasks → follow-up round          │  hybrid retrieval over its OWN collection only
   │           fixed proxy        │  compose → validate → answer             │  returns SpecialistResponse (signed evidence)
   │           routes)            ├────────────────────────────────────────► Validator :8102 (verdicts only)
   │                              └────────────────────────────────────────► Client data :8105 (synthetic client book)
   ├──────────► Document viewer :8103 (page images with highlight, original PDF)  ◄── corpus (read-only)
   └──────────► Ingestion worker + admin :8104 ── the ONLY process allowed to reach www.ocbc.com
                       │ writes
                       ▼
     data/corpus/raw/*.pdf  data/corpus/corpus.db  data/collections/{fx,rates,macro,equities,credit}-<build>.db
     data/orchestrator/ (conversations and client memory: the orchestrator's only storage)
     data/clientdata/clientdata.db (the client book and logged asks: client-data service only)
```

| Component | Code | Responsibility |
|---|---|---|
| Frontend | `frontend/` | Research workspace, source drawer, copy actions, corpus status/admin view. Renders all text with `textContent`. |
| Gateway | `app/gateway/service.py` | Serves the UI, checks the login and proxies a fixed list of routes: chat, conversations, client memory, documents and admin, plus two switches that only work locally. Has **no route** to specialists, validator or client data. |
| Orchestrator | `app/orchestrator/` | Guardrails (web/advice), planning (`planner.py`), specialist tasks, follow-up round, composition (`composer.py`), optional model synthesis (`llm.py`), conversation history. Research vs agent routing (`router.py`) and the agent-mode tool loop (`agent.py`). |
| Client data | `app/clientdata/` | The (synthetic) client book: client identification, logged asks, trade notes, and the read-only views agent mode's tools use (`insights.py`). Only the orchestrator can call it. |
| Specialists | `app/research/` | Five agents in one service. Each gets handles only to its permitted collection (`config/specialists.json`). Exact forecast-cell lookup plus BM25/FTS5 and local-embedding retrieval with RRF fusion and exact-identifier boosting. |
| Validator | `app/validator/` | Deterministic checks of draft answer + evidence ledger against the corpus. Returns verdicts only. |
| Document viewer | `app/docs/` | Page PNG with the cited excerpt highlighted, original PDF (`#page=N`), document metadata. |
| Ingestion | `app/ingestion/` | Discovery, allow-listed fetching, validation, dedup, extraction (prose, tables, OCR), date resolution, chunking/routing, indexing, checkpoints, scheduler, admin API, report. |

### Agent access controls: how they are enforced (not by prompts)

| Boundary | Enforcement |
|---|---|
| Orchestrator cannot read the corpus | It is a separate OS process. `app/common/guard.py` installs CPython audit hooks plus an import blocker at startup, and these cannot be removed. They deny `open`/`listdir`/SQLite connects anywhere under `data/` except `data/orchestrator/`. They block imports of PDF, OCR, embedding and retrieval modules. They allow DNS only for the model API, and only when a key is configured. They allow loopback connections only to the specialist, validator and client-data ports. Subprocesses are blocked. |
| Orchestrator has no retrieval tools | The specialist service has exactly one agent endpoint, `POST /v1/tasks`. There is no search, chunk, document or embedding endpoint. Corpus text reaches the orchestrator only as evidence excerpts inside a validated `SpecialistResponse`. |
| Scoped credentials | `run.py` generates fresh tokens per launch and gives each process only the ones it needs (orchestrator→specialists, orchestrator→validator, orchestrator→client data, gateway→orchestrator/docs/admin). The orchestrator holds no docs or admin token. |
| Evidence integrity | The specialist service HMAC-signs every evidence item with a key shared only with the validator. The validator rejects forged or altered evidence, then re-checks document, page, verbatim excerpt and forecast cell against the corpus. |
| Specialists cannot talk to the user | Wire contracts use `extra="forbid"`, so a `message_to_user` field fails validation. The gateway has no route to the specialist service. Progress messages ("Reviewing FX research") are fixed strings generated by the application. |
| Specialists only search their own collection | `CollectionRegistry.grant()` issues handles only for permitted collections. `open_for('fx','credit')` raises `CollectionAccessDenied`. |
| Internet access is limited to two processes | Ingestion may reach only `www.ocbc.com`. The orchestrator may reach only the Claude API, and only when a key is configured. The specialist, validator, docs, client-data and gateway processes allow no external DNS. |
| Ingestion stays inside OCBC research | Every URL and each redirect hop must be `https://www.ocbc.com` under `/group/research/` or `/iwov-resources/sg/ocbc/gbc/pdf/`. robots.txt is honoured. Requests are rate-limited (≥1 s apart) with bounded retries. No search engines. |

Audit hooks are defence in depth on top of process separation. Native code inside an allowed module could
still bypass them. For production, also run each service under its own OS account with filesystem ACLs and an
egress firewall.

## Ingestion

**Discovery.** The pipeline checks four sources:

* the research index page
* each category page
* the AJAX listing component that the category pages call: `POST /group/research/research-with-filter/<id>.ajax` with `monthParam/yearParam/category`, for every month overlapping the window. This returns the complete month; "See more" only pages on the client.
* the equity investment-reports page

**Window.** The window is computed at run time: N calendar dates ending today in Asia/Singapore, inclusive
(default N=7). A different N is recorded as an **expanded** window and shown in every answer banner.

**Eligibility** is decided by publication date, never by download date or HTTP `Last-Modified`. HTTP dates
are recorded for reference only.

**Date-resolution rule** (`app/ingestion/dates.py`). It uses two signals:

* **L**, the website listing date
* **P**, the printed date in the page-1 header

| Case | Outcome |
|---|---|
| L = P | high confidence |
| L and P differ by 1–3 days | P is used, medium confidence, flagged |
| L and P differ by more than 3 days | quarantined |
| L only | high if the PDF metadata date is within 3 days, else medium |
| P only | medium |
| neither | quarantined |

A PDF metadata title that carries a different date is flagged but never used. One DMO's metadata title says
"DMO 23 Apr 2026"; it is flagged.

**Validation and dedup.** Downloads are accepted only on the `%PDF-` signature plus a successful parse. HTML
served with a `.pdf` name is rejected. Documents are keyed by SHA-256 (`ocbc-<12 hex>`). Identical content at
another URL is recorded as an alias. New content at the same URL supersedes the old version, which is kept for
audit.

**Idempotent and resumable.** Item states are committed as they change. An interrupted run resumes. A re-run
reports `unchanged` and changes no records; this was verified on the real corpus.

**Extraction.**

* PyMuPDF, with a word-layout parser for forecast tables. Each cell keeps its instrument label, horizon label, exact string value, unit, group, table title, footnotes and stated data date.
* Spot or "Current" columns are stored as observations and never presented as forecasts.
* Generic tables become whole chunks; long ones are split by row with the header repeated.
* Image-only pages are OCR'd and flagged.
* Passages with instruction-like text are withheld from all collections.

**Routing.** Each section goes to its category's specialist. Multi-sector reports also go, section by
section, to any specialist whose lexicon score qualifies, with the original document ID and page kept.

**Refresh.** There is an admin "Refresh" button, an explicit "Run with this window" control (with a
confirmation), and a cron schedule (SGT) configurable in the admin view or with `RA_INGEST_SCHEDULE_CRON`.

## Answer format

Answers are laid out for a client audience (or for Sales talking to clients):

1. **Executive summary** (up to 8 sentences): any gap in what was asked comes first, then the house view and key
   forecast path, the main drivers and one risk. With a model key, Claude writes it in house voice ("We expect…",
   "Our house forecast is…"); without one, it uses fixed wording around the forecast values plus the research's
   own first-person view sentences, quoted verbatim.
2. **One forecast table** with a bold title, horizons across the top and one instrument per row. The calendar path
   is shown, or the 3M/6M/12M version when the question asks for it, never both. The forecast-update date and
   source sit beneath the table.
3. **Key implication** of the table (model mode), without repeating its values.
4. **Please note** only for material gaps or conflicts. Supporting research, sources and "How this answer was
   produced" (dates, specialists, validation) are collapsed underneath.

**Copy answer** gives client-ready text in the same order, with sources listed at the end. Model-written summary
and implication sentences need 35% word overlap with their cited excerpts, not 60%, so the model can translate
research language for clients. Their numbers, pair direction and recommendation wording are checked as strictly as
everything else.

## Questions about reports, dates and topics

A search by market or view can miss a question about a report, a publication date or a news topic. These rules
cover those questions. They are general rules in `app/orchestrator/publications.py`, with no stored answers.

| Question | What happens |
|---|---|
| About the reports: "today's Daily Treasury Outlook", "the latest FX Weekly", "what did OCBC publish on Friday?" | Only those reports are used. Facts count as well as views, because the question is what the report says. |
| About a market, saying when: "what does OCBC expect from the RBI this week?" | Reports published then are preferred, and the rest of the research is still searched. If the question names no market and those reports cover it, only those reports are used. |
| Names no instrument: "France's rating", "nonfarm payrolls", "OPEC+" | The question's own words are also looked up, newest reports first. Rarer words and names count for more. Desks whose passages never cover the topic give way to what is found, but their forecasts stay. |
| Anything else, including "next week", "next year", event dates and a plain "latest" | Searched by market and view. |

* Report names, and the desk that holds each report in full, are listed under `report_desks` in
  `config/specialists.json`. Names that are also everyday topics ("FX Outlook") count only with "report" or "note"
  after them.
* If a report or date isn't in the library, the answer says so. When it uses an older issue, or research from
  elsewhere, it says that first. The orchestrator works this out from report titles and dates, not the model.
* The orchestrator still can't read the reports. `/v1/coverage` gives it counts and dates only. The specialists do
  the searching, and every passage is still quoted word for word, cited and validated.

## Answer rules implemented

* Forecast values are copied cell for cell. There is no interpolation, inversion or unit conversion. A request for SGD/USD reports that OCBC publishes USD-SGD and that the pair was not inverted.
* Requested horizons that are missing are reported with the exact wording "The ingested OCBC research does not contain a verified forecast for the … horizon". Relative horizons (3M/6M/12M) are shown as published and never mapped to dates.
* Conflicts:
  * The same instrument and horizon with different values in different reports is a revision only when the newer report states a later forecast-update date. An older report that states no update date counts from its publication date. The table then shows the latest value with its forecast-update date and source.
  * Otherwise both values are shown in the table, and *Please note* says the sources don't establish which is newer.
  * Values are never averaged. The answer doesn't list individual revisions.
* Coverage statuses are kept distinct: no relevant information, document inaccessible, extraction failed, conflicting sources, horizon not covered.
* **Nothing technical reaches salespeople.** *Please note* shows only gaps in what the research covers (a horizon not covered, a pair OCBC doesn't publish, reports that disagree), in plain words. A report that couldn't be downloaded or read, internal checks, modes, specialists, model names, tokens and document IDs are not shown, and they don't mark an answer "partial". They stay in the data and on the Corpus status page, which the hosted site hides from its navigation.
* Web or browsing requests get a notice and are answered from the corpus only. Requests for original ideas or recommendations get a notice plus OCBC's published views. The validator blocks recommendation language that is not in the cited source.
* **Validation checks:**
  * evidence signature, document, page and verbatim excerpt
  * forecast-record match and row value/label/unit/scenario match
  * every number in a sentence present in its cited evidence
  * wording overlap for model summaries
  * recommendation language
  * currency-pair direction

  Failing statements are removed and the count is disclosed. If the validator is unreachable, the whole answer is withheld.

## Agent mode: client insights for salespeople

There is one chat box. Each question is answered by one of two paths, and the answer card says which:

* **OCBC research** is everything above. It is OCBC research only, verbatim or validated, cited to the page. It
  adds no ideas of its own.
* **Assistant** (agent mode) treats Research Desk as an assistant. It answers asks like *"Brief me on Harbourline
  before my meeting"*, *"Which clients have deals maturing in the next 2 weeks?"*, *"Any hedging ideas for
  Lumina?"* or *"What's a zero-cost collar?"*. When it needs OCBC's view, it calls the same research pipeline.

**How the path is chosen** (`app/orchestrator/router.py`, deterministic, no model call):

* Agent words such as brief, meeting, trades, maturing, roll, hedging ideas, collar, which clients, *what is a…*
  go to the assistant.
* Research words such as outlook, forecast, view, research, or a named market go to research.
* A follow-up to an assistant answer stays with the assistant.
* Anything else tries research first, and the assistant answers if research cannot place it.

There is no mode switch in the UI. The chat API still accepts `"mode": "research"` or `"agent"` to pin a path,
which the tests use.

**How the agent works** (`app/orchestrator/agent.py`). It is a Claude (`claude-opus-5-5`) tool-use loop with at
most 8 model turns. It has eight read-only tools:

| Tool | What it reads |
|---|---|
| `find_client`, `list_clients` | Who a name refers to; clients filtered by RM, segment, pair or free text |
| `client_overview` | Profile (incl. borrowing and hedging policy), contacts, activity, positions per pair and per swap group, deals maturing in 30 days, recent asks, rule-based pattern notes |
| `client_trades`, `client_positions`, `past_asks` | Deals (filters: pair or swap group, open/closed, product incl. `irs`, since), net positions or pay-fixed notional, offsets, rolls and re-fixes, logged asks |
| `upcoming_maturities` | Open FX deals and swaps maturing in the next N days, book-wide or for one client, with "has rolled / re-fixed before", plus the computed maturity profile (per week or month, per client, overall: counts, notional per currency, SGD equivalent) |
| `ocbc_research` | The full research pipeline (specialists and validator). It returns numbered items R1, R2…; at most 2 calls per answer |

The client tools are views on the client-data service (`app/clientdata/insights.py`). The agent gets names,
titles and trades, but no CIF, RM code or e-mail address. It has no web access, no market data and no write
access.

**What is enforced in code, not left to the prompt:**

* Every section is labelled with its source: *Client book*, *OCBC research · cited*,
  *AI suggestion · not OCBC research* or *General explanation · AI*.
* The model never writes research sections. It picks research items by id, and the answer shows those sentences
  and forecast rows exactly as the research pipeline produced them, with their citations. Verbatim excerpts are in
  quotation marks; model summaries that passed the validator carry a *Validated summary* badge. A research point
  naming no valid item is dropped.
* Whatever items the model picks, the research's gaps and conflicts (for example *"no verified forecast for the
  2028 horizon"*) are attached under *Please note (from OCBC research)*. A forecast table always carries the
  report's own published qualifications.
* Every figure with decimals, or of 100 and above, in client-book and suggestion text and tables is matched
  against the data the tools returned. A figure that is not found is shown as **Check …**. Calendar years and
  whole numbers below 100 are not checked.
* An AI suggestion or general section that attributes a view to OCBC is flagged, unless it is a trade idea that
  cites the research item the view comes from (its figures are then checked against that item).
* If the agent read a client's own records but left out the *Talking points & trade ideas* section, or asked OCBC
  research but quoted none of it, it is asked once (no further tools) to add what is missing.
* Each answer has a *How I worked this out* list: every lookup in plain words and what it found. The `D1` chips
  beside each fact jump to the step it came from. Model turns, tokens and timings are kept in the answer data,
  not shown.

**Without a model** (no key, Claude API switched off, or the daily cap reached), an agent ask about a client gets
a deterministic **client-book snapshot**. A maturities ask gets the maturities table. Anything else falls back to
research, and a notice explains why.

**The sales team's rulebook** goes in [`app/orchestrator/playbook.md`](../app/orchestrator/playbook.md). It is
added to the agent's instructions on every answer. The file in the repo holds starter rules until the
team's own rules arrive. Restart the app after editing it. The defaults cover:

* simple FX hedges (forwards, FX swap rolls, vanilla options, collars, participating forwards);
* FX structures: risk reversals, capped forwards, knock-out forwards, and call or put spreads;
* rate hedges for borrowers: re-fixing with a pay-fixed swap, forward-starting swaps, caps and collars;
* rate structures: subsidised swaps, capped (floating) swaps and extendable swaps.

For each, the playbook says how it works from the client's side, when it can fit and what happens in the worst
case. Structured ideas are raised only when something in the client's own data points to them, such as a
declined premium, a budget rate to beat or a policy that allows sold options, and always next to the plain
forward or swap. This is guidance, not a rule in code: the model chooses which ideas to raise, and levels,
exact terms and suitability are left to the desk. The playbook is cut at 20,000 characters, and a test fails
if it grows past that.

**Cost.** An agent answer makes 2–5 Opus 5.5 calls, plus one research synthesis when it asks OCBC research. Prompt
caching is on. Expect roughly US$0.10–0.30 per answer; this is an estimate, not metered. Each agent answer counts
once against `RA_MODEL_DAILY_CAP`.

**Data.** The client book in this repo is synthetic. Agent mode sends the client data it reads to the Anthropic
API. Real client data would need the bank's approval for that, or a pseudonymisation layer in front of the tools.

**Showcase client.** Brightway Engineering Pte Ltd (C013, contact Amy Lim) is the client used in the app
walkthrough and is always in the book, also on the hosted site. Its book tells one story: layered monthly
USD/SGD hedges, two past rolls, three deals and a yen instalment maturing within two weeks, the last yen
instalment not hedged yet, and a year of logged asks. It is loaded read-only from `dummy_data/showcase/`, where
every date is relative to today ("T-87", "T+4"), so the maturities stay upcoming whenever the app runs. Asks
logged about it go to the database like any other client's. Regenerate the files with
`python -m app.clientdata.showcase --write`.

**Rates showcase client.** Crestview Data Centres Pte Ltd (C014, contacts Ryan Goh, CFO, and Michelle Ho) shows
the same for interest rates. It has an SGD 400m SORA-linked term loan (in its profile: loans are not in the
sales/Murex export), and a board policy of keeping 50–80% of it fixed with SORA swaps of up to five years, without
upfront premiums. It holds three pay-fixed SGD SORA swaps (SGD 240m); the SGD 100m one matures within two weeks,
leaving SGD 140m fixed. One earlier maturity was re-fixed, and a year of logged asks includes a declined cap and a
question about fixing below the swap rate. A few USD/SGD forwards buy USD for equipment. It is loaded the same way
from `dummy_data/crestview/` (`python -m app.clientdata.crestview --write`). No answer logic
checks for this client. Its module only builds and loads the sample data, and one example-question button names
it. The answers come from the general swap support below and from the playbook.

**Interest rate swaps in the client book** (`app/clientdata/trade_context.py`, `insights.py`):

* Rows in the export's IRD family (group IRS/OIS) are interest rate swaps. `BUY` means the client pays fixed, and
  *Strike / Rate* is the fixed rate.
* Swaps are grouped by currency and floating index (*SGD SORA*), never netted with FX. The card shows the
  pay-fixed and receive-fixed notional outstanding, the next maturity, and the pay-fixed amount left after it.
* A new swap in the same direction traded within 7 days of an earlier swap's maturity looks like a **re-fix**. A
  swap maturing within 14 days gets a rule-based note with that history.
* A research answer about rates (SORA, SGD rates, Fed, USTs…) shows the client's swaps in that currency in the
  client box. A client with no swaps in it gets no card.

**The book as of today.** The seeded export (C001–C012) is a snapshot of 5 Nov 2026. A deal still marked LIVE
after its maturity date is read as matured (`app/clientdata/book.py`, `as_of`); the stored rows are unchanged.

## Client-data rules and settings

No AI is involved in these rules. A pattern rule says nothing unless its threshold is met. The code is in
[`trade_context.py`](../app/clientdata/trade_context.py) and [`insights.py`](../app/clientdata/insights.py).

| Rule | Settings |
|---|---|
| Net position | Open forwards and NDFs, plus an FX swap's far leg once its near leg is no longer live. Options are listed separately. FX swaps with both legs open net to zero. A net below 50,000 is treated as flat. |
| Offset | Opposite direction, size within 10% and maturity within 30 days. |
| Roll (FX) | An FX swap traded within 3 days of a deal's maturity, size within 10%, same direction. |
| Re-fix (interest rate swap) | A new swap in the same direction, traded within 7 days of an earlier swap's maturity. |
| Maturity note | An open deal other than spot that matures within 14 days. |
| Trading rhythm | At least 4 spot, forward or NDF trades. The median gap between trade dates is 25–35 or 80–100 days, and the standard deviation of the gaps is at most 0.35 of that median. |
| Unusual trade | Among spot, forward and NDF trades, with at least 3 earlier ones: at least 2× their median size, or a change of direction after 3 or more trades the other way. |
| Likely next question | Another pair was asked about within 7 days, at least 3 times and after at least 60% of questions about the first pair. |
| Notes shown | At most 3 pattern notes per pair or swap group in the client box. |
| Maturity profile | 30 days by default, up to 366. Weekly totals for windows of up to 31 days, monthly totals for longer ones. |

## Dates and freshness

Every answer shows four dates:

* source publication dates
* the corpus window
* the corpus refresh time
* the answer generation time

All are in SGT. Each source carries its own badge with age in days. Mixed-date answers say so, and passed
horizons are flagged separately. Freshness thresholds by report type live in `config/freshness.json` and are
shown in the UI:

| Report type | Recent | Older | Stale |
|---|---|---|---|
| Daily | ≤ 2 days | ≤ 7 days | beyond |
| Weekly | ≤ 7 days | ≤ 21 days | beyond |
| Thematic / event notes | ≤ 14 days | ≤ 45 days | beyond |
| Monthly / outlook | ≤ 31 days | ≤ 120 days | beyond |

"Date uncertain" is used whenever date confidence is low. These labels describe document age only; they are
not a judgement that a forecast is still valid.

## Hosting a demo on Hugging Face Spaces (free)

The hosted demo runs the same seven services in one Docker container, with `RA_PUBLIC_MODE=1`. In that mode:

* **Fixed corpus.** It is built on your machine and uploaded with the app. The container never crawls OCBC; the ingest and schedule endpoints return 403.
* **Access password.** Visitors sign in with a shared password (`APP_PASSWORD`) and get a signed session cookie. Failed logins are throttled.
* **Private history.** Each visitor sees only their own conversations.
* **Limits.** Each visitor can ask 20 questions per hour. After 200 model-written summaries in a day (SGT), answers switch to quoting sources directly until the next day.
* **Network exposure.** Only the gateway listens on the network (0.0.0.0:7860). Every other service stays on 127.0.0.1 inside the container.

**First deployment:**

1. Create a free account at huggingface.co.
2. In your own terminal, run `pip install huggingface_hub`, then `hf auth login` and paste a token with *write* access.
3. Upload the app and the current corpus:
   ```bash
   python scripts/deploy_space.py <your-hf-username>/research-desk --private
   ```
   The upload includes the downloaded OCBC reports, so keep the Space private (`--private`) unless OCBC has
   agreed to share them.
4. On the Space page, open **Settings → Variables and secrets** and add these as **Secrets**:
   * `APP_PASSWORD`: the shared password for visitors
   * `ANTHROPIC_API_KEY`: optional; without it the demo runs in extractive mode
5. The Space builds itself (about 5–10 minutes). Share the direct URL, `https://<username>-research-desk.hf.space`.

**To refresh the hosted corpus**, run `python -m app.ingestion.run` locally, then run the deploy script again.
The free tier sleeps after a period without visitors and wakes on the next visit. Conversation history
is lost when the Space restarts. Set a monthly spend limit in the Anthropic console.

## Tests

```bash
python -m pytest tests -v
```

This runs 360 automated tests. Tests that need particular reports are skipped when those reports aren't loaded:

* **Unit:** window, dates, freshness, horizons, pairs, planner (incl. rates questions and currencies named
  without a pair), guardrails, injection detection, chart-caption handling in retrieval
* **Client book:** trade context, rolls and re-fixes, interest rate swaps, the maturity profile, the showcase
  clients (their story holds whatever day the app runs), identification, past asks, the client-data service
* **Real corpus (read-only):** exact cell values against PDF page words, date confidence, table integrity, routing, no duplicates
* **Boundaries:** subprocesses install the real service policies and attempt forbidden operations
* **Fixture scenarios:** a full offline pipeline run against a mocked OCBC site in an isolated temp corpus

```bash
python -m tests.e2e_scenarios
```

This runs 16 end-to-end scenarios against a running app and the real corpus, and writes
[reports/scenario_results.md](../reports/scenario_results.md). The saved results are from 1 Nov 2026.

Results are summarised in [reports/test_results.md](../reports/test_results.md).

The development fixtures are synthetic PDFs marked "TEST FIXTURE":

* `tests/fixtures/make_fixtures.py` generates them
* `tests/fixtures/fixture_site.py` serves them from a mocked OCBC site

They are generated into a temporary `RA_DATA_DIR` with `RA_DEV_FIXTURE_CORPUS=1`. They are flagged
`dev_fixture=1` and never reach the real corpus, whose indexer only accepts `dev_fixture=0`.

## Known limitations

* **Model summaries depend on wording overlap.** The validator checks model sentences for cited numbers, pair direction, recommendation language and at least 60% word overlap with the cited excerpts. That catches added facts and figures, but a fluent paraphrase that shifts emphasis can still pass. Extractive mode (no key) avoids this entirely.
* **Scenarios that the real 7-day corpus does not contain** were verified only on isolated fixtures:
  * unresolved conflicts (forecast revisions were verified on the real corpus on 19 Nov 2026, when the Daily
    Market Outlook's 16 Nov USD/SGD update replaced the 30 Oct forecast)
  * a fully scanned document (only image-only divider and chart pages were OCR'd)
  * an unavailable listing section (all 29 checks succeeded)
  * a document with embedded malicious instructions (0 flagged)
* **Equity coverage is light.** The current library has some equity commentary but no equity forecast tables. Answers report gaps instead of widening the date range.
* **Narrative selection is heuristic.** Ranking uses retrieval score, entity mentions and view/risk phrasing. Findings are always verbatim and cited, but relevance can vary. Some answers include a headline-style sentence, or few excerpts.
* **OCR of chart pages yields noisy text.** It is flagged, and chart images are not interpreted.
* **The forecast-table parser** is tuned to OCBC's word-layout tables (period-header detection). An unusual table layout would fall back to a generic table, with no forecast cells extracted.
* **Process guards are defence in depth.** They are not an OS sandbox; see the access-control note above. There are no individual user accounts: access is by one shared password, when `APP_PASSWORD` is set.
* **The scheduler runs only while the ingestion service is up.**
* **The client-figure check is about presence, not context.** It confirms that a figure appears somewhere in the data the assistant looked up, not that it belongs to the right deal.
* **The playbook is guidance.** Market direction, when to raise a structured idea and how to explain its worst case rely on the model following its instructions. Code does not enforce them.
* **The OCBC-view check matches wording patterns.** An unusual phrasing could slip past it.
* **The client book is sample data.** It is not connected to any bank system.
