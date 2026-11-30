# ORCA: OCBC Research Client Assistant

**ORCA helps salespeople answer a client's question and prepare for the conversation that follows.** It brings
together OCBC's published research, the client's own trades and history, and hedging ideas worth discussing. It
also shows where each part came from.

> [!NOTE]
> **This is a working prototype.** Every client, person and trade in this repository is fictional. ORCA is built
> for salespeople and isn't client-facing. It has no live prices, places no trades and makes no suitability
> decisions. On screen, the app is called **Research Desk**.

[What it does](#what-it-does) ·
[Questions to try](#questions-to-try) ·
[How it works](#how-it-works) ·
[How answers are checked](#how-answers-are-checked) ·
[Get started](#get-started) ·
[Known limits](#known-limits) ·
[Documentation](#documentation)

## What it does

| A salesperson wants to… | ORCA provides |
|---|---|
| **Find OCBC's view** | Published forecasts copied exactly from OCBC's tables, with the reasons and risks behind them. Citations open the report page with the passage highlighted. |
| **Answer a client's e-mail** | Paste it in. If the sender is in the client book, ORCA recognises them and shows OCBC's research alongside their related positions, trades and past questions. |
| **Prepare for a meeting** | A brief covering the client's hedging policy, positions, upcoming maturities and recent questions, with suggested talking points. |
| **See what's maturing** | Maturing deals across the book, with totals by week or month and by client, and who to call first. |
| **Look for trade ideas** | Plain hedges come first. The playbook allows structured alternatives only when the client's situation supports them, shown next to the plain hedge with the trade-off and worst case. |
| **Keep a record** | Save a question to the client's profile, ready for the next conversation. |

## Questions to try

**OCBC research**
* What is OCBC's latest USD/SGD forecast into 2027?
* What is OCBC's view on SGD rates?
* What are the main risks in the latest credit research?

**Clients and the book** (the AI must be on for talking points and trade ideas)
* Brief me on Crestview Data Centres before my call with Ryan.
* Any hedging ideas for Brightway Engineering?
* Which of my clients have deals maturing in the next 2 weeks?

Answers aren't scripted. No answer logic checks for a particular client or question. The named clients are sample
data, and the question buttons in the app are only shortcuts.

## How it works

ORCA is made up of seven small programs, each with its own job and its own permissions. Together, they turn a
question into an answer. Each question can use OCBC's research, the client's data or both:

```mermaid
flowchart TD
    Q([A salesperson asks a question]) --> O[Work out what is needed]
    O --> R[Search OCBC's reports]
    O --> C[Look up the client's data]
    R --> W[Prepare the answer]
    C --> W
    W --> K[Check key figures and sources]
    K --> A([Show the answer and its sources])
```

The [technical reference](docs/technical-reference.md#architecture) shows how the seven programs connect.

**For a research question,** ORCA:
1. works out what's being asked and which specialists to use: FX, rates, macro, credit or equities;
2. finds the matching forecast tables and passages in the OCBC reports it has loaded;
3. writes a summary using only that material, or quotes it directly when the AI is off;
4. checks the answer against the original reports before showing it, with its sources.

**For a client question,** the AI:
1. looks up the client's profile, trades, maturities and past questions, using read-only tools;
2. asks for OCBC's view when it's needed, through the same research process;
3. writes the answer in labelled sections, following the sales team's
   [playbook](app/orchestrator/playbook.md), which can be edited without changing code.

ORCA then checks key figures and OCBC views before showing the answer.

**Trade ideas are designed to combine three things:**

| What the client needs | How the client usually acts | What OCBC expects |
|---|---|---|
| Upcoming maturities, gaps in cover, hedging policy | Past rolls and re-fixes, trading rhythm, earlier questions | The relevant view from OCBC's published research, with its source |

Positions, maturities and trading patterns are worked out by
[fixed rules](docs/technical-reference.md#client-data-rules-and-settings), without AI. The AI uses those facts to
suggest ideas. The salesperson decides what to raise, and the desk handles pricing and suitability.

## How answers are checked

| Check | What it means |
|---|---|
| **OCBC research only** | Research answers use only the OCBC reports that have been loaded. There's no web search or live market data. |
| **Exact forecasts** | Forecast figures are copied from OCBC's tables. They're never averaged, inverted or estimated. |
| **Research checked against its source** | Claims and forecast figures are checked against the OCBC reports they cite. Anything that fails is removed. If the checker isn't available, the answer isn't shown. |
| **Client figures checked** | In the summary, client facts and AI suggestions, figures with decimals and numbers of 100 or more (except years) are compared with the data ORCA looked up. Any it can't find there are marked **Check**. |
| **OCBC views need a source** | The AI-written summary, suggestions and explanations are checked for uncited OCBC views, and any found are flagged. |
| **Clear labels** | Each section of a client answer is labelled as client data, OCBC research, an AI suggestion or a general explanation. |
| **Limited access** | Only two of the seven programs may use the internet: one downloads reports from OCBC's website, and the other can contact only the Claude API. |

## Get started

You need Python 3.10 or newer. Run each command from the project folder after cloning it:

```bash
git clone https://github.com/jaydenntann77/ocbcresearchagent.git
cd ocbcresearchagent
pip install -r requirements.txt
```

Download the search model (about 65 MB, needed once):

```bash
python -m app.setup_models
```

Download recent OCBC reports. This loads the last 7 days by default:

```bash
python -m app.ingestion.run
```

Start the app, then open http://127.0.0.1:8000:

```bash
python run.py
```

To load 30 days of reports instead, copy `.env.example` to `.env`, set `RA_INGEST_WINDOW_DAYS=30` and run the
download step again. Larger downloads take longer.

### Turn on the AI (optional)

Without the AI, research answers quote OCBC directly. Questions about a single client show a summary of that
client's data, without trade ideas. To turn the AI on:

1. Copy `.env.example` to `.env` if you haven't already, and add your `ANTHROPIC_API_KEY`.
2. Restart the app.
3. Click the **Extractive mode** badge at the top of the page and confirm. The AI starts off each time you run a
   local copy, so it won't use API credit until you turn it on.

Estimated cost: US$0.05–0.10 for a research question and US$0.10–0.30 for a client answer.

Never commit your `.env` file. Set `APP_PASSWORD` in it before giving anyone else access to the app. The
[technical reference](docs/technical-reference.md#hosting-a-demo-on-hugging-face-spaces-free) covers hosting.

## What's in the repository

| Folder | What it contains |
|---|---|
| [`app/`](app) | The seven programs: gateway, orchestrator, research, validator, client data, document viewer and ingestion |
| [`frontend/`](frontend) | The web page salespeople use |
| [`config/`](config) | Which reports each research specialist can search, and when a report counts as out of date |
| [`dummy_data/`](dummy_data) | The fictional client book |
| [`tests/`](tests) | Automated tests |
| [`reports/`](reports) | Test results and details of the research library |
| [`docs/`](docs) | The technical reference |
| [`scripts/`](scripts) | The script for hosting a demo |

## Tests

```bash
python -m pytest tests
```

There are 360 automated tests. They cover forecast accuracy, citations, client data, trade patterns and access
rules, and they don't need an API key. On 30 November 2026:

| Setup | Passed | Skipped | Failed |
|---|--:|--:|--:|
| With a research library | 358 | 2 | 0 |
| Fresh copy, without a research library | 348 | 12 | 0 |

Tests that need particular reports are skipped when those reports aren't loaded. The separate end-to-end
scenarios were last run on 1 November 2026, before the client assistant was added. See the
[test results](reports/test_results.md).

## Known limits

* **AI answers can vary and can be wrong.** A salesperson should review every answer before using it with a client.
* **The client-figure check has limits.** It confirms that a figure appears in the data ORCA looked up, not that it
  belongs to the right deal. It doesn't check years or whole numbers below 100.
* **The playbook is guidance.** Code doesn't enforce its rules on market direction or on when to suggest a
  structured product.
* **The check for uncited OCBC views looks for wording patterns,** so unusual wording could slip through.
* **Answers cover only the loaded reports.** Some reports can't be downloaded, charts aren't interpreted, and
  equity coverage is light.
* **This isn't ready for real clients.** It uses sample data, isn't connected to bank systems and has one shared
  password instead of individual accounts. Real use would need the bank's approvals, security review and login.

## Data and privacy

* **Client data:** the client book is entirely fictional.
* **OCBC reports:** the report files aren't included here. Setup downloads published reports from OCBC's website,
  and they remain OCBC's property.
* **AI:** when the AI is on, questions and the research excerpts it uses are sent to Anthropic's Claude API. For
  client questions, so is the client data it looks up. Using real client data would need the bank's approval first.
* **Keys and passwords:** these are kept in a local `.env` file, which git ignores.

## Documentation

* [Technical reference](docs/technical-reference.md): architecture, access controls, answer rules and settings
* [Sales playbook](app/orchestrator/playbook.md): the rules the AI follows for briefs and trade ideas
* [Sample client data](dummy_data/README.md): what's in the fictional client book
* [Test results](reports/test_results.md) and [research library report](reports/ingestion_report.md)
* [Contributing](CONTRIBUTING.md): how to make and test a change
