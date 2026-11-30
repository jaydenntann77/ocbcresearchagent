# Ingestion and coverage report

* **Requested window:** 30 October – 28 November 2026 inclusive (30 calendar days ending on the run date, Asia/Singapore). Expanded beyond default: no.
* **First full run:** `run-20261128-205426-6a29` started 28 Nov 2026, 20:54 SGT.
* **Last successful ingestion:** `run-20261128-223809-43b0` finished 28 Nov 2026, 22:48 SGT (re-run; every document reported `unchanged`).
* **Source boundary:** https://www.ocbc.com research pages and `/iwov-resources/sg/ocbc/gbc/pdf/` only; robots.txt honoured; ≥1 s between requests; bounded retries; every redirect re-checked against the allow-list.
* **Coverage complete:** NO - see failures below.

## Totals (first full run)

| Outcome | Count |
|---|--:|
| Discovered (unique PDF URLs) | 203 |
| Downloaded, validated and indexed | 18 |
| Excluded by publication date | 120 |
| Duplicates (same content hash) | 1 |
| Quarantined (date uncertain) | 2 |
| Inaccessible | 2 |
| Download failed | 1 |
| Invalid PDF | 0 |
| Parse failed | 0 |

## Pages and sections checked

| Source | Section | Status | Items |
|---|---|---|--:|
| Research index (Recent Updates) | — | empty | 0 |
| Macro Views page | Macro Views | ok — static page; listings load via AJAX | 0 |
| Macro Views listing October 2026 | Regional Focus | ok | 14 |
| Macro Views listing October 2026 | Daily Treasury Outlook | ok | 22 |
| Macro Views listing October 2026 | Weekly Macro Views | ok | 4 |
| Macro Views listing November 2026 | Regional Focus | ok | 6 |
| Macro Views listing November 2026 | Daily Treasury Outlook | ok | 19 |
| Macro Views listing November 2026 | Weekly Macro Views | ok | 4 |
| FX And Rates page | FX And Rates | ok — static page; listings load via AJAX | 0 |
| FX And Rates listing October 2026 | Foreign Exchange (FX) | ok | 25 |
| FX And Rates listing October 2026 | Interest Rates and Bond Yields | ok | 12 |
| FX And Rates listing October 2026 | Interest Rates and Bonds Yields Forecast | empty | 0 |
| FX And Rates listing November 2026 | Foreign Exchange (FX) | ok | 22 |
| FX And Rates listing November 2026 | Interest Rates and Bond Yields | ok | 8 |
| FX And Rates listing November 2026 | Interest Rates and Bonds Yields Forecast | empty | 0 |
| Sustainability And Commodities page | Sustainability And Commodities | ok — static page; listings load via AJAX | 0 |
| Sustainability And Commodities listing October 2026 | ESG Weekly Reports | ok | 4 |
| Sustainability And Commodities listing October 2026 | ESG Thematic Reports | empty | 0 |
| Sustainability And Commodities listing October 2026 | Commodities | ok | 3 |
| Sustainability And Commodities listing November 2026 | ESG Weekly Reports | ok | 4 |
| Sustainability And Commodities listing November 2026 | ESG Thematic Reports | ok | 1 |
| Sustainability And Commodities listing November 2026 | Commodities | ok | 1 |
| Credit Research page | Credit Research | ok — static page; listings load via AJAX | 0 |
| Credit Research listing October 2026 | Credit Research | ok | 16 |
| Credit Research listing November 2026 | Credit Research | ok | 16 |
| Equity Research page | Equity Research | ok — static page; listings load via AJAX | 0 |
| Equity Research listing October 2026 | Equity Research | ok | 2 |
| Equity Research listing November 2026 | Equity Research | empty | 0 |
| Investment reports (equity) | Equity Research | ok | 21 |

## Coverage by specialist collection

| Specialist | Documents | Passages | Forecast cells |
|---|--:|--:|--:|
| FX | 63 | 264 | 2100 |
| RATES | 62 | 227 | 506 |
| MACRO | 63 | 1149 | 400 |
| EQUITIES | 23 | 59 | 0 |
| CREDIT | 27 | 424 | 0 |

Multi-sector reports (e.g. Daily Treasury Outlook, Daily Credit Snapshot) are indexed section-by-section into every specialist collection their content belongs to, keeping the original document ID and page.

**Gap:** no Equity Research publication was listed in the window (the most recent equity report on the site is dated 5 Oct 2026). The Equities collection contains only equity-market passages from multi-sector daily reports, so equity questions will mostly return a missing-coverage notice.

## Indexed documents

| Published | Title | Type / age | Date basis | Specialists | OCR pages | Doc ID |
|---|---|---|---|---|---|---|
| 2026-11-27 | [Daily Market Outlook: Hike Now, Rethink Later?](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20112726.pdf) | daily · Recent (1d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-9196d55e0c50` |
| 2026-11-27 | [Daily Treasury Outlook (27 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20271126.pdf) | daily · Recent (1d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-9f323857f01a` |
| 2026-11-27 | [Singapore 1H2027 Credit Outlook (271126)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Compendium/2026/OCBC%20Group%20Research%20-%20Singapore%201H2027%20Credit%20Outlook.pdf) | monthly · Recent (1d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-efd0d5e71e97` |
| 2026-11-26 | [Daily Market Outlook: INR Relief Builds](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20112626.pdf) | daily · Recent (2d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-563201e80457` |
| 2026-11-26 | [Daily Treasury Outlook (26 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20261126.pdf) | daily · Recent (2d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-f476d8476d9b` |
| 2026-11-25 | [Daily Market Outlook: Gold Needs Patience](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20112526.pdf) | daily · Older (3d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-9c065c060972` |
| 2026-11-25 | [Daily Treasury Outlook (25 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20251126.pdf) | daily · Older (3d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-3c2c3bffe66b` |
| 2026-11-24 | [Daily Credit Snapshot (24 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2024%20November%202026.pdf) | daily · Older (4d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, RATES | — | `ocbc-78c03f02c59c` |
| 2026-11-24 | [Daily Market Outlook: Risk-On, Dollar-On](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20112426.pdf) | daily · Older (4d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-fa33cad5c38f` |
| 2026-11-24 | [Daily Treasury Outlook (24 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20241126.pdf) | daily · Older (4d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-fd3c54a8a155` |
| 2026-11-24 | [Sustainability Weekly (24 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261124.pdf) | weekly · Recent (4d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-886efe7d99df` |
| 2026-11-23 | [Commodities Outlook: Liquidation Pressure](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Commodities%20Research/Outlook/2026/PMT23112026.pdf) | thematic · Recent (5d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-ea38bcf0f2e6` |
| 2026-11-23 | [Daily Credit Snapshot (23 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2023%20November%202026.pdf) | daily · Older (5d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-55424ecfc88c` |
| 2026-11-23 | [Daily Treasury Outlook (23 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20231126.pdf) | daily · Older (5d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-8535ff1e7df0` |
| 2026-11-23 | [FX Weekly: From Rates to Growth](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Weekly%20112326.pdf) | weekly · Recent (5d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-9de086cb9f7b` |
| 2026-11-23 | [Weekly Macro View (23 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%2023%20Nov%202026.pdf) | weekly · Recent (5d at window end) | listing date corroborated by PDF metadata (high) | FX, MACRO, RATES | 1, 21, 23 | `ocbc-aef33ecca9df` |
| 2026-11-20 | [Daily Credit Snapshot (20 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2020%20November%202026.pdf) | daily · Stale (8d at window end) | listing date and printed date agree (high) | CREDIT, FX, RATES | — | `ocbc-267793a0b02c` |
| 2026-11-20 | [Daily Market Outlook: Dollar Holds Firm](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20112026.pdf) | daily · Stale (8d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-8708c5f31708` |
| 2026-11-19 | [Daily Market Outlook: Metals Crack, Dollar Holds](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20111926.pdf) | daily · Stale (9d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-c13207a878c7` |
| 2026-11-19 | [Daily Treasury Outlook (19 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20191126.pdf) | daily · Stale (9d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-207774d01ef5` |
| 2026-11-18 | [Daily Credit Snapshot (18 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2018%20November%202026.pdf) | daily · Stale (10d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-1de0865c04d5` |
| 2026-11-18 | [Daily Market Outlook: USD Has More Room](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20111826.pdf) | daily · Stale (10d at window end) | listing date and printed date agree (high) | FX, RATES | — | `ocbc-a05ab33da6e4` |
| 2026-11-18 | [Interest Rates Focus: Recent high SORA fixings](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Recent%20high%20SORA%20fixings.pdf) | thematic · Recent (10d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-414f56b1fdc6` |
| 2026-11-17 | [Daily Market Outlook: Asian FX Marked Lower](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20111726.pdf) | daily · Stale (11d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-112a9186ecd7` |
| 2026-11-17 | [Daily Treasury Outlook (17 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20171126.pdf) | daily · Stale (11d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-ba2d13180694` |
| 2026-11-17 | [Sustainability Weekly (17 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261117.pdf) | weekly · Older (11d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-ee4e149ea893` |
| 2026-11-16 | [A US-China technology relationship without Jensen Huang](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/China/Week%20in%20Review/2026/China%20WIR%2016Nov26.pdf) | weekly · Older (12d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-b87cdc624e26` |
| 2026-11-16 | [Daily Credit Snapshot (16 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2016%20November%202026.pdf) | daily · Stale (12d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-670384c9f67f` |
| 2026-11-16 | [Daily Treasury Outlook (16 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20161126.pdf) | daily · Stale (12d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-b4cae7becca1` |
| 2026-11-16 | [FX Outlook: Peak Dollar? Not Yet](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Focus%20111626.pdf) | thematic · Recent (12d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-437425aafef9` |
| 2026-11-16 | [FX Weekly: Rates Reignite the Dollar](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Weekly%20111626.pdf) | weekly · Older (12d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-8b85e663d400` |
| 2026-11-16 | [Global Outlook: Download PDF](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Macro%20Global%20Outlook/OCBC%20Global%20Economic%20Outlook%201H27.pdf) | monthly · Recent (12d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-0da812eef37c` |
| 2026-11-16 | [Interest Rates Focus: Central banks outlook](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Central%20bank%20outlook%20Nov2026.pdf) | thematic · Recent (12d at window end) | listing date and printed date agree (high) | MACRO, RATES | — | `ocbc-2cccedc13b54` |
| 2026-11-16 | [Weekly Macro View (16 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%2016%20Nov%202026.pdf) | weekly · Older (12d at window end) | listing date corroborated by PDF metadata (high) | FX, MACRO, RATES | 1, 16, 18, 20, 21 | `ocbc-875664c5ff69` |
| 2026-11-13 | [Daily Credit Snapshot (13 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2013%20November%202026.pdf) | daily · Stale (15d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-1a96bd6a416d` |
| 2026-11-13 | [Daily Market Outlook: Rates Lift King Dollar](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20111326.pdf) | daily · Stale (15d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-0b716a358fd5` |
| 2026-11-13 | [Daily Treasury Outlook (13 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20131126.pdf) | daily · Stale (15d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-8d1ca4a8c992` |
| 2026-11-12 | [Daily Credit Snapshot (12 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2012%20November%202026.pdf) | daily · Stale (16d at window end) | listing date and printed date agree (high) | CREDIT, FX, RATES | — | `ocbc-fb0eed5724a0` |
| 2026-11-12 | [Daily Market Outlook: AI Recharges Dollar](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20111226.pdf) | daily · Stale (16d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-b998bcb8add6` |
| 2026-11-12 | [Daily Treasury Outlook (12 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20121126.pdf) | daily · Stale (16d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-c82e940c4f9d` |
| 2026-11-11 | [Daily Credit Snapshot (11 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2011%20November%202026.pdf) | daily · Stale (17d at window end) | listing date and printed date agree (high) | CREDIT, FX, RATES | — | `ocbc-e101743b840b` |
| 2026-11-11 | [Daily Market Outlook: Fed Risk Favours USD](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20111126.pdf) | daily · Stale (17d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-92c0ee8931a0` |
| 2026-11-11 | [Daily Treasury Outlook (11 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20111126.pdf) | daily · Stale (17d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-6126e66aae74` |
| 2026-11-11 | [Interest Rates Focus: 2027 SGS issuance calendar](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/2027%20SGS%20issuance%20calendar.pdf) | thematic · Older (17d at window end) | listing date and printed date agree (high) | MACRO, RATES | — | `ocbc-b02a548429a7` |
| 2026-11-11 | [Interest Rates Focus: UST curve bearish flattened on CPI](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/UST%20curve%20bearish%20flattened%20on%20CPI.pdf) | thematic · Older (17d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-738c8ab4887c` |
| 2026-11-10 | [Credit Week in Brief (10 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Credit%20Weekly/2026/Credit%20Week%20in%20Brief%20101126.pdf) | weekly · Older (18d at window end) | listing date and printed date agree (high) | CREDIT | 1 | `ocbc-8d148bb2dd1f` |
| 2026-11-10 | [Daily Credit Snapshot (10 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2010%20November%202026.pdf) | daily · Stale (18d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-9f0853cbbc02` |
| 2026-11-10 | [Daily Treasury Outlook (10 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20101126.pdf) | daily · Stale (18d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-127b5382de50` |
| 2026-11-10 | [FX Weekly: Dollar Down, Not Yet](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Weekly%20111026.pdf) | weekly · Older (18d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-b04a64a22c96` |
| 2026-11-10 | [Sustainability Weekly (10 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261110.pdf) | weekly · Older (18d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-1881bb3ed1b7` |
| 2026-11-10 | [Weekly Macro View (10 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%2010%20Nov%202026.pdf) | weekly · Older (18d at window end) | listing date corroborated by PDF metadata (high) | FX, MACRO, RATES | 1, 19, 21 | `ocbc-d3593f4f49e7` |
| 2026-11-06 | [Daily Credit Snapshot (06 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2006%20November%202026.pdf) | daily · Stale (22d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-2a4c589385f6` |
| 2026-11-06 | [Daily Market Outlook: AI Jitters, JPY Hedge](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20110626.pdf) | daily · Stale (22d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-67b86f8364e9` |
| 2026-11-06 | [Daily Treasury Outlook (6 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20061126.pdf) | daily · Stale (22d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-6be00de432e1` |
| 2026-11-06 | [OCBC Asia Credit - Monthly (06 November)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Monthly%20Reports/2026/OCBC%20Credit%20Monthly%20Credit%20View%20November%202026%20-%20Public.pdf) | monthly · Recent (22d at window end) | listing date and printed date agree (high) | CREDIT, RATES | — | `ocbc-573608fdfef4` |
| 2026-11-05 | [Daily Credit Snapshot (05 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2005%20November%202026.pdf) | daily · Stale (23d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-e6db11fdcd04` |
| 2026-11-05 | [Daily Market Outlook: Blue Sweep Reprices USD](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20110526.pdf) | daily · Stale (23d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-aedc0a72dbbb` |
| 2026-11-05 | [Daily Treasury Outlook (5 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20051126.pdf) | daily · Stale (23d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-b8babd76c8dd` |
| 2026-11-05 | [ESG: 1H 2027 Sustainability Outlook](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/1H%202027%20Sustainability%20Outlook.pdf) | thematic · Older (23d at window end) | listing date and printed date agree (high) | MACRO | 4, 8, 14, 18 | `ocbc-27b1f062d594` |
| 2026-11-05 | [Interest Rates Focus: Rates: market reaction to midterms and Treasury refunding](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/market%20reaction%20to%20midterms%20and%20Treasury%20refunding.pdf) | thematic · Older (23d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-af7d715e4404` |
| 2026-11-04 | [Daily Credit Snapshot (04 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2004%20November%202026.pdf) | daily · Stale (24d at window end) | listing date and printed date agree (high) | CREDIT, FX, RATES | — | `ocbc-2748e32c43f6` |
| 2026-11-04 | [Daily Market Outlook: AUD Nears Its Limit](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/Softer%20UST%20yields%3B%20toppish%20AUD%20rates.pdf) | daily · Stale (24d at window end) | listing date and printed date agree (high) | FX, RATES | — | `ocbc-890fc55b8cca` |
| 2026-11-04 | [Daily Treasury Outlook (4 November 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20041126.pdf) | daily · Stale (24d at window end) | listing date and printed date agree (high) | EQUITIES, FX, MACRO, RATES | — | `ocbc-a649c6dad40c` |
| 2026-11-04 | [Sustainability Weekly (4 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261104.pdf) | weekly · Stale (24d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-00bdc38be8fd` |
| 2026-11-03 | [Daily Credit Snapshot (03 Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2003%20November%202026.pdf) | daily · Stale (25d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-fd8277aa8e55` |
| 2026-11-03 | [Daily Market Outlook: Oil Relief, AI Doubts](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20110326.pdf) | daily · Stale (25d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-6d43d67051aa` |
| 2026-11-03 | [Daily Treasury Outlook (3 November 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20031126.pdf) | daily · Stale (25d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-344f196110d2` |
| 2026-11-03 | [Interest Rates Focus: USTs marked time; PBoC hiked FX reserve ratio](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/USTs%20marked%20time%3B%20PBoC%20hiked%20FX%20reserve%20ratio.pdf) | thematic · Older (25d at window end) | listing date and printed date agree (high) | FX, RATES | — | `ocbc-6c22920d27d7` |
| 2026-11-02 | [China: Signs of stabilisation in net interest margin](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/China/Week%20in%20Review/2026/China%20WIR%202Nov26.pdf) | weekly · Stale (26d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-d31ffe4399a3` |
| 2026-11-02 | [Daily Treasury Outlook (2 November 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20021126.pdf) | daily · Stale (26d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-a88fce5d6160` |
| 2026-11-02 | [FX Outlook: RMB: Longer Runway for Measured Appreciation](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/RMB_%20Longer%20Runway%20for%20Measured%20Appreciation.pdf) | thematic · Older (26d at window end) | listing date and printed date agree (high) | FX | — | `ocbc-f6103634c849` |
| 2026-11-02 | [FX Weekly: Firm, Not One-Way](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Weekly%20110226.pdf) | weekly · Stale (26d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-fe1023b392fb` |
| 2026-11-02 | [Interest Rates Focus: Rates: Event risks this week; PBoC benchmark](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Event%20risks%20this%20week%3B%20PBoC%20benchmark.pdf) | thematic · Older (26d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-e6f1fbf5482b` |
| 2026-11-02 | [Monthly Monitor: Research Monitor (Nov)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Research%20Monitor/Research%20Monitor%20%282Nov26%29.pdf) | monthly · Recent (26d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-b0f60d46d9b4` |
| 2026-11-02 | [Weekly Macro View (2 Nov 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%202%20Nov%202026.pdf) | weekly · Stale (26d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | 1, 18, 20, 21, 22 | `ocbc-ee1f36deea6a` |
| 2026-10-30 | [Daily Credit Snapshot (30 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2030%20October%202026.pdf) | daily · Stale (29d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-8179eedfbcb2` |
| 2026-10-30 | [Daily Market Outlook: AI Changes Risk-Off](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20103026.pdf) | daily · Stale (29d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-f238366707ce` |
| 2026-10-30 | [Daily Treasury Outlook (30 October 2026](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20301026%20.pdf) | daily · Stale (29d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-33c4aa111a0a` |
| 2026-10-29 | [Daily Credit Snapshot (29 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Credit%20Weekly/OCBC%20Daily%20Credit%20Snapshot%20-%2029%20October%202026.pdf) | daily · Stale (30d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-14a05391fbbe` |
| 2026-10-29 | [Daily Market Outlook: USD Support, Upside Capped](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20102926.pdf) | daily · Stale (30d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-23a1639632ad` |
| 2026-10-29 | [Daily Treasury Outlook (29 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20291026%20.pdf) | daily · Stale (30d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-f60510ee8a00` |
| 2026-10-29 | [Global Outlook: United Kingdom: Autumn Budget - Small steps](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Global%20Outlook/UK.Budget29Oct2026.pdf) | thematic · Older (30d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-4de5b83d1bda` |
| 2026-10-29 | [Global Outlook: United States: FOMC Review - Dovish at the margins](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Global%20Outlook/US.FOMCReview29Oct26.pdf) | thematic · Older (30d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-edc7a4d23f9b` |
| 2026-10-29 | [Interest Rates Focus: UST curve steepened on Fed hold; long-end gilts outperformed upon UK budget](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/UST%20curve%20steepened%20on%20Fed%20hold%3B%20long-end%20gilts%20outperformed%20upon%20UK%20budget.pdf) | thematic · Older (30d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-85b487096eaa` |
| 2026-10-28 | [Daily Credit Snapshot (28 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Credit%20Weekly/OCBC%20Daily%20Credit%20Snapshot%20-%2028%20October%202026.pdf) | daily · Stale (31d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-9c2a2c55482f` |
| 2026-10-28 | [Daily Market Outlook: USD Still Has Support](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20102826.pdf) | daily · Stale (31d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-2eb7261c7163` |
| 2026-10-28 | [Daily Treasury Outlook (28 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20281026%20.pdf) | daily · Stale (31d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-358cec7cee72` |
| 2026-10-27 | [Credit Week in Brief (27 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Credit%20Weekly/Week%20in%20Brief%2027102026.pdf) | weekly · Stale (32d at window end) | listing date and printed date agree (high) | CREDIT | 1 | `ocbc-010c9d0429e0` |
| 2026-10-27 | [Daily Credit Snapshot (27 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2027%20October%202026.pdf) | daily · Stale (32d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-06f1ae85be93` |
| 2026-10-27 | [Daily Market Outlook: JPY Finds Its Hedge](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20102726.pdf) | daily · Stale (32d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-5328de9d5d64` |
| 2026-10-27 | [Daily Treasury Outlook (27 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20271026%20.pdf) | daily · Stale (32d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-eaed8313d942` |
| 2026-10-27 | [Interest Rates Focus: 5Y SGS Auction Preview](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/5Y%20SGS%20preview%20Oct2026.pdf) | thematic · Older (32d at window end) | listing date and printed date agree (high) | CREDIT, RATES | — | `ocbc-fe834979d8de` |
| 2026-10-27 | [Sustainability Weekly (27 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261027.pdf) | weekly · Stale (32d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-3a1af26e955a` |
| 2026-10-26 | [China: Easing through the policy framework, not outright rate cuts](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/China/Week%20in%20Review/2026/China%20WIR%2026Oct26.pdf) | weekly · Stale (33d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-09945e4e1baa` |
| 2026-10-26 | [Commodities Outlook: Searching for a Floor](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Commodities%20Research/Outlook/2026/PMT261026.pdf) | thematic · Older (33d at window end) | listing date and printed date agree (high) | MACRO, RATES | — | `ocbc-99b74edbabb2` |
| 2026-10-26 | [Daily Credit Snapshot (26 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2026%20October%202026.pdf) | daily · Stale (33d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-e30038c96a36` |
| 2026-10-26 | [Daily Treasury Outlook (26 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20261026%20.pdf) | daily · Stale (33d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-4e1086444fd5` |
| 2026-10-26 | [FX Weekly: AI Tests the Dollar](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Weekly%20102626.pdf) | weekly · Stale (33d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-87b1953be8a6` |
| 2026-10-26 | [Interest Rates Focus: UST yields in ranges](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/UST%20yields%20in%20ranges.pdf) | thematic · Older (33d at window end) | listing date and printed date agree (high) | FX, RATES | — | `ocbc-2ccd95839d52` |
| 2026-10-26 | [Weekly Macro View (26 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%2026%20Oct%202026.pdf) | weekly · Stale (33d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | 1, 13, 15 | `ocbc-23abb814f685` |
| 2026-10-23 | [Daily Credit Snapshot (23 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2023%20October%202026.pdf) | daily · Stale (36d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-8d5a882d7481` |
| 2026-10-23 | [Daily Market Outlook: Different Shocks, Different Havens](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20102326.pdf) | daily · Stale (36d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-f32dbad7b63c` |
| 2026-10-23 | [Daily Treasury Outlook (23 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20231026%20.pdf) | daily · Stale (36d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-a9b30a11fd04` |
| 2026-10-23 | [Interest Rates Focus: Bonds rallies; pass-through onto SGD rates](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Bonds%20rallies%3B%20pass-through%20onto%20SGD%20rates.pdf) | thematic · Older (36d at window end) | listing date and printed date agree (high) | MACRO, RATES | — | `ocbc-fec7ed91070d` |
| 2026-10-22 | [Daily Credit Snapshot (22 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2022%20October%202026.pdf) | daily · Stale (37d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-230689806933` |
| 2026-10-22 | [Daily Market Outlook: Relief, Not Resolution](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20102226.pdf) | daily · Stale (37d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-067001d5c22a` |
| 2026-10-22 | [Daily Treasury Outlook (22 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20221026%20.pdf) | daily · Stale (37d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-cf8aa442da26` |
| 2026-10-21 | [Daily Credit Snapshot (21 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2021%20October%202026.pdf) | daily · Stale (38d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-29093be72542` |
| 2026-10-21 | [Daily Market Outlook: GBP Boost, But Capped](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20102126.pdf) | daily · Stale (38d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-684ce4f0cfc1` |
| 2026-10-21 | [Daily Treasury Outlook (21 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20211026%20.pdf) | daily · Stale (38d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-bd8396825655` |
| 2026-10-21 | [Interest Rates Focus: Flatter curves; firmer SGD rates](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Flatter%20curves%3B%20firmer%20SGD%20rates.pdf) | thematic · Older (38d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-d8b8105d1775` |
| 2026-10-20 | [Credit Week in Brief (20 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Credit%20Weekly/2026/Week%20in%20Brief%20-%20Credit%20-%20201026.pdf) | weekly · Stale (39d at window end) | listing date and printed date agree (high) | CREDIT | 1 | `ocbc-6b599cae69c6` |
| 2026-10-20 | [Daily Credit Snapshot (20 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2020%20October%202026.pdf) | daily · Stale (39d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-aa685ad98e37` |
| 2026-10-20 | [Daily Market Outlook: USD: Still Supported](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20102026.pdf) | daily · Stale (39d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-ae87e99263da` |
| 2026-10-20 | [Daily Treasury Outlook (20 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20201026.pdf) | daily · Stale (39d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-f76e23c6f84a` |
| 2026-10-20 | [Interest Rates Focus: Diverging bond performances; PBoC o/n reverse repo](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Diverging%20bond%20performances%3B%20PBoC%20reverse%20repo.pdf) | thematic · Older (39d at window end) | listing date and printed date agree (high) | FX, RATES | — | `ocbc-c2dfb3200590` |
| 2026-10-20 | [Sustainability Weekly (20 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261020.pdf) | weekly · Stale (39d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-30fe166fea1e` |
| 2026-10-19 | [China: AI-Led Resilience Buys Time, but Structural Challenges Persist](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/China/China%20Insights/China%203Q%20GDP.pdf) | thematic · Older (40d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-94f5ae27bb59` |
| 2026-10-19 | [China: Stronger external demand](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/China/Week%20in%20Review/2026/China%20WIR%2019Oct26.pdf) | weekly · Stale (40d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-d0c6ed51a442` |
| 2026-10-19 | [Daily Treasury Outlook (19 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20191026.pdf) | daily · Stale (40d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-af93b55a9317` |
| 2026-10-19 | [FX Outlook: IDR: Beyond the MSCI Shock](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/IDR_%20Beyond%20the%20MSCI%20Shock.pdf) | thematic · Older (40d at window end) | listing date and printed date agree (high) | FX | — | `ocbc-24dbfed1866d` |
| 2026-10-19 | [FX Weekly: USD’s AI Achilles’ Heel](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Weekly%201019.pdf) | weekly · Stale (40d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-9b21fa423c16` |
| 2026-10-19 | [Weekly Macro View (19 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%2019%20Oct%202026.pdf) | weekly · Stale (40d at window end) | listing date and printed date agree (high) | MACRO, RATES | 1, 19, 21 | `ocbc-e6b1205e65e8` |
| 2026-10-16 | [Daily Market Outlook: USD’s AI Achilles’ Heel](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20101626.pdf) | daily · Stale (43d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-939b7dfdf799` |
| 2026-10-16 | [Daily Treasury Outlook (16 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20161026.pdf) | daily · Stale (43d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-3b91f1e0220f` |
| 2026-10-16 | [Indonesia: MSCI reclassification risks loom](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Indonesia/ID.MSCI.StandaloneConsultation.16Oct27.pdf) | thematic · Older (43d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-9d40f3050c8c` |
| 2026-10-15 | [Daily Market Outlook: Why Isn’t USD Stronger?](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20101526.pdf) | daily · Stale (44d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-486e1188a7b6` |
| 2026-10-15 | [Daily Treasury Outlook (15 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20151026%20.pdf) | daily · Stale (44d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-a0a999a6f4de` |
| 2026-10-15 | [Global Outlook: United States: Midterms 2026 Part 2](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Global%20Outlook/US.Midtermspart2.15Oct26%20.pdf) | thematic · Older (44d at window end) | listing date only (medium) | CREDIT, MACRO, RATES | — | `ocbc-0d3b0b0d11e0` |
| 2026-10-15 | [Interest Rates Focus: Bonds rallied; CNY rates softened](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Bonds%20rallied%3B%20CNY%20rates%20softened.pdf) | thematic · Older (44d at window end) | printed date (minor listing discrepancy) (medium) | RATES | — | `ocbc-240f03bc27e7` |
| 2026-10-14 | [Daily Market Outlook: Breakout On Hold](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20101426.pdf) | daily · Stale (45d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-5a3b5043fb1a` |
| 2026-10-14 | [Daily Treasury Outlook (14 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20141026%20.pdf) | daily · Stale (45d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-f3d2497274e8` |
| 2026-10-14 | [Global Outlook: United States: Midterms 2026 Part 1](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Global%20Outlook/US.Midtermspart1.14Oct26.pdf) | thematic · Older (45d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-5e8287709fdf` |
| 2026-10-14 | [Interest Rates Focus: MAS kept policy on hold](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/MAS%20kept%20policy%20on%20hold.pdf) | thematic · Older (45d at window end) | listing date and printed date agree (high) | FX, RATES | — | `ocbc-5f5ab9155f76` |
| 2026-10-14 | [Singapore's 3Q26 GDP moderates while MAS held S$NEER policy unchanged](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Singapore/SG.3QGDPandMAS14Oct26.pdf) | thematic · Older (45d at window end) | listing date and printed date agree (high) | MACRO, RATES | — | `ocbc-a245a4495a06` |
| 2026-10-13 | [Daily Market Outlook: Supported, Not Surging](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20101326.pdf) | daily · Stale (46d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-d0c611a71ed5` |
| 2026-10-13 | [Daily Treasury Outlook (13 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20131026%20.pdf) | daily · Stale (46d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-d7d510145fc7` |
| 2026-10-12 | [China’s response to mounting external pressure](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/China/Week%20in%20Review/2026/China%20WIR%2012Oct26.pdf) | weekly · Stale (47d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-4deddb7b3b96` |
| 2026-10-12 | [Daily Treasury Outlook (12 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20121026%20.pdf) | daily · Stale (47d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-b1ffb92a30ab` |
| 2026-10-12 | [FX Weekly: Relief, Not Breakout](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Weekly%20101226.pdf) | weekly · Stale (47d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-4b80ba05fd21` |
| 2026-10-12 | [Interest Rates Focus: UST consolidation; MGS supply](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/UST%20consolidation%3B%20MGS%20supply.pdf) | thematic · Stale (47d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-5b403f2b56fb` |
| 2026-10-12 | [Sustainability Weekly (12 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261012.pdf) | weekly · Stale (47d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-00740f449529` |
| 2026-10-12 | [Weekly Macro View (12 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%2012%20Oct%202026.pdf) | weekly · Stale (47d at window end) | listing date and printed date agree (high) | FX, MACRO | 1, 19, 21 | `ocbc-2d0ba2e9da13` |
| 2026-10-09 | [Commodities Outlook: Tentative Relief](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Commodities%20Research/Outlook/PMT091026.pdf) | thematic · Stale (50d at window end) | listing date and printed date agree (high) | MACRO, RATES | — | `ocbc-39b9fce018b0` |
| 2026-10-09 | [Daily Market Outlook: Volatility Relief?](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20100926.pdf) | daily · Stale (50d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-e7b264b4a09c` |
| 2026-10-09 | [Daily Treasury Outlook (9 October 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20091026%20.pdf) | daily · Stale (50d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-fbf9bcd8acd4` |
| 2026-10-09 | [Interest Rates Focus: Solid UST auctions; SGD rates lower](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Solid%20UST%20auctions%3B%20SGD%20rates%20lower.pdf) | thematic · Stale (50d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-14e7c33e5e32` |
| 2026-10-09 | [Malaysia: Budget 2027: Balancing policies, politics and priorities](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Malaysia/MA_Budget2027review_9Oct26.pdf) | thematic · Stale (50d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-5808fbc6eaa7` |
| 2026-10-08 | [Daily Market Outlook: Fed Firm, EUR Fragile](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20100826.pdf) | daily · Stale (51d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-3a3d0ae994d9` |
| 2026-10-08 | [OCBC Daily Treasury Outlook (8 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20081026%20.pdf) | daily · Stale (51d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-ac7ddd8974dd` |
| 2026-10-07 | [Daily Market Outlook: Rates Catch Breath](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20100726.pdf) | daily · Stale (52d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-52668d1c2fde` |
| 2026-10-07 | [Interest Rates Focus: Views on short-end SGD and HKD rates](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Views%20on%20short-end%20SGD%20and%20HKD%20rates.pdf) | thematic · Stale (52d at window end) | listing date and printed date agree (high) | RATES | — | `ocbc-eb8a8b4c9187` |
| 2026-10-07 | [OCBC Daily Treasury Outlook (7 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20071026%20.pdf) | daily · Stale (52d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-5b050e47a238` |
| 2026-10-06 | [Credit Week in Brief (05 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Credit%20Weekly/2026/Week%20in%20Brief%20061026.pdf) | weekly · Stale (53d at window end) | printed date (minor listing discrepancy) (medium) | CREDIT, MACRO, RATES | 1 | `ocbc-6901c62c16cb` |
| 2026-10-06 | [Daily Market Outlook: EURUSD's Balancing Act](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20100626.pdf) | daily · Stale (53d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-e818bb1362a2` |
| 2026-10-06 | [OCBC Asia Credit - Monthly (06 October)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Monthly%20Reports/2026/OCBC%20Asia%20Credit%20Monthly%20Credit%20View%20-%20Public%20%28October%202026%29.pdf) | monthly · Older (53d at window end) | listing date and printed date agree (high) | CREDIT, FX, RATES | — | `ocbc-54d7e892596d` |
| 2026-10-06 | [OCBC Daily Treasury Outlook (6 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20061026%20.pdf) | daily · Stale (53d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-07d11fbea99a` |
| 2026-10-05 | [FX Weekly: Volatility Awakens](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/FX%20Weekly%20100526.pdf) | weekly · Stale (54d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-61a93c591785` |
| 2026-10-05 | [Interest Rates Focus: Steeper UST curve; SGD rates retracement](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/Steeper%20UST%20curve%3B%20SGD%20rates%20retracement.pdf) | thematic · Stale (54d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-760fb1029e90` |
| 2026-10-05 | [OCBC Daily Treasury Outlook (5 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20051026%20.pdf) | daily · Stale (54d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-ee23279ff131` |
| 2026-10-05 | [Sector and Strategy Updates: Singapore Hospitality Monitor – Autumnal gold and glow](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/equity-research/2026_10_05-SG_Hospitality_Monitor.pdf) | thematic · Stale (54d at window end) | listing date and printed date agree (high) | EQUITIES | — | `ocbc-9e6aa6fd3aa9` |
| 2026-10-05 | [Singapore: August retail sales growth moderated mainly due to the auto-related drag](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/Singapore/SG.AugRetailSales5Oct26.pdf) | thematic · Stale (54d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-f72c3e13d45a` |
| 2026-10-05 | [Sustainability Weekly (5 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/sustainability/Sustainability%20Weekly%2020261005.pdf) | weekly · Stale (54d at window end) | listing date and printed date agree (high) | MACRO | — | `ocbc-2d8f34b629b0` |
| 2026-10-05 | [Weekly Macro View (5 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Weekly%20Macro%20View/WMV%205%20Oct%202026.pdf) | weekly · Stale (54d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | 1, 20, 22, 25 | `ocbc-b3800314db39` |
| 2026-10-02 | [Daily Credit Snapshot (02 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2002%20October%202026.pdf) | daily · Stale (57d at window end) | listing date and printed date agree (high) | CREDIT, FX, MACRO, RATES | — | `ocbc-61c8590f1f0a` |
| 2026-10-02 | [Daily Market Outlook: Europe's Fiscal Faultline](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20100226.pdf) | daily · Stale (57d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-9cf02bc9603e` |
| 2026-10-02 | [FX Outlook: JPY Nearing Turning Point](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/FX%20Focus%20100226.pdf) | thematic · Stale (57d at window end) | listing date and printed date agree (high) | FX | — | `ocbc-8b8b1101ab42` |
| 2026-10-02 | [FX Outlook: Looking for Another Slight Slope Increase](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/FX%20Ideas/MAS%20Preview%20-%20Looking%20for%20Another%20Slight%20Slope%20Increase.pdf) | thematic · Stale (57d at window end) | listing date and printed date agree (high) | FX, MACRO | — | `ocbc-ab8e08378626` |
| 2026-10-02 | [Sector and Strategy Updates: HK/CN: Attractive valuations offset by tech volatility](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/equity-research/2026_10_02-Attractive_valuations_offset_by_tech_volatility.pdf) | thematic · Stale (57d at window end) | listing date and printed date agree (high) | EQUITIES, MACRO, RATES | — | `ocbc-33a5baf1e24c` |
| 2026-10-01 | [Daily Credit Snapshot (01 Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Credit%20Research/Asian%20Credit%20Daily/2026/OCBC%20Daily%20Credit%20Snapshot%20-%2001%20October%202026.pdf) | daily · Stale (58d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-e69a7fd18f87` |
| 2026-10-01 | [Daily Market Outlook: Oil, Yields, USD](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/DMO/2026/DMO%20100126.pdf) | daily · Stale (58d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-cfc3ca3be84e` |
| 2026-10-01 | [Monthly Commodities Outlook](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Commodities%20Research/Outlook/2026/CommoditiesOutlook.1Oct26.pdf) | monthly · Older (58d at window end) | listing date and printed date agree (high) | FX, MACRO, RATES | — | `ocbc-dc53d0d846d4` |
| 2026-10-01 | [Monthly Monitor: Research Monitor (Oct)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Research%20Monitor/Research%20Monitor%20%281Oct%2026%29.pdf) | monthly · Older (58d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-833b9346e8b6` |
| 2026-10-01 | [OCBC Daily Treasury Outlook (1 Oct 2026)](https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20011026.pdf) | daily · Stale (58d at window end) | listing date and printed date agree (high) | CREDIT, EQUITIES, FX, MACRO, RATES | — | `ocbc-dd47f1ccca39` |

## Date discrepancies flagged

* Daily Credit Snapshot (16 Nov): PDF metadata title 'OCBC Daily Credit Snapshot - 12 November 2026' carries date 2026-11-12; it is not used (listing/printed date 2026-11-16 applies)
* Daily Market Outlook: USD Support, Upside Capped: PDF metadata title 'DMO 23 Apr 2026' carries date 2026-04-23; it is not used (listing/printed date 2026-10-29 applies)
* Global Outlook: United States: Midterms 2026 Part 2: no printed date found; listing date not corroborated by PDF metadata
* Interest Rates Focus: Bonds rallied; CNY rates softened: listing date 2026-10-16 differs from printed date 2026-10-15 by 1 day(s); printed date used
* Credit Week in Brief (05 Oct): listing date 2026-10-05 differs from printed date 2026-10-06 by 1 day(s); printed date used
* Download PDF: no website listing date; printed date used
* China: Bold move to support RMB assets: listing date 2026-11-10 conflicts with printed date 2026-11-18 (8 days)
* Global Outlook: United States: CPI Review - Core in line but headline missed narrowly: listing date 2026-10-15 conflicts with printed date 2026-10-05 (10 days)
* New US chips controls keep ASEAN in focus: listing date 2026-11-19 conflicts with printed date 2026-11-09 (10 days)

## Excluded by date

| Title | Reason |
|---|---|
| Monthly Commodities Outlook | website listing date 2026-10-01 outside window (not downloaded) |
| Searching for a Floor | website listing date 2026-10-26 outside window (not downloaded) |
| Tentative Relief | website listing date 2026-10-09 outside window (not downloaded) |
| Daily Credit Snapshot (01 Oct) | website listing date 2026-10-01 outside window (not downloaded) |
| Daily Credit Snapshot (02 Oct) | website listing date 2026-10-02 outside window (not downloaded) |
| Daily Credit Snapshot (19 Oct) | website listing date 2026-10-19 outside window (not downloaded) |
| Daily Credit Snapshot (20 Oct) | website listing date 2026-10-20 outside window (not downloaded) |
| Daily Credit Snapshot (21 Oct) | website listing date 2026-10-21 outside window (not downloaded) |
| Daily Credit Snapshot (22 Oct) | website listing date 2026-10-22 outside window (not downloaded) |
| Daily Credit Snapshot (23 Oct) | website listing date 2026-10-23 outside window (not downloaded) |
| Daily Credit Snapshot (26 Oct) | website listing date 2026-10-26 outside window (not downloaded) |
| Daily Credit Snapshot (27 Oct) | website listing date 2026-10-27 outside window (not downloaded) |
| Credit Week in Brief (20 Oct) | website listing date 2026-10-20 outside window (not downloaded) |
| Credit Week in Brief (05 Oct) | website listing date 2026-10-05 outside window (not downloaded) |
| Daily Credit Snapshot (28 Oct) | website listing date 2026-10-28 outside window (not downloaded) |
| Daily Credit Snapshot (29 Oct) | website listing date 2026-10-29 outside window (not downloaded) |
| Credit Week in Brief (27 Oct) | website listing date 2026-10-27 outside window (not downloaded) |
| OCBC Asia Credit - Monthly (06 October) | website listing date 2026-10-06 outside window (not downloaded) |
| OCBC Daily Treasury Outlook (1 Oct 2026) | website listing date 2026-10-01 outside window (not downloaded) |
| OCBC Daily Treasury Outlook (2 Oct 2026) | website listing date 2026-10-02 outside window (not downloaded) |
| OCBC Daily Treasury Outlook (5 Oct 2026) | website listing date 2026-10-05 outside window (not downloaded) |
| OCBC Daily Treasury Outlook (6 Oct 2026) | website listing date 2026-10-06 outside window (not downloaded) |
| OCBC Daily Treasury Outlook (7 Oct 2026) | website listing date 2026-10-07 outside window (not downloaded) |
| OCBC Daily Treasury Outlook (8 Oct 2026) | website listing date 2026-10-08 outside window (not downloaded) |
| Daily Treasury Outlook (9 Oct 2026) | website listing date 2026-10-09 outside window (not downloaded) |
| Daily Treasury Outlook (12 Oct 2026) | website listing date 2026-10-12 outside window (not downloaded) |
| Daily Treasury Outlook (13 Oct 2026) | website listing date 2026-10-13 outside window (not downloaded) |
| Daily Treasury Outlook (14 Oct 2026) | website listing date 2026-10-14 outside window (not downloaded) |
| Daily Treasury Outlook (15 Oct 2026) | website listing date 2026-10-15 outside window (not downloaded) |
| Daily Treasury Outlook (16 Oct 2026) | website listing date 2026-10-16 outside window (not downloaded) |
| Daily Treasury Outlook (19 Oct 2026) | website listing date 2026-10-19 outside window (not downloaded) |
| Daily Treasury Outlook (20 Oct 2026) | website listing date 2026-10-20 outside window (not downloaded) |
| Daily Treasury Outlook (21 Oct 2026) | website listing date 2026-10-21 outside window (not downloaded) |
| Daily Treasury Outlook (22 Oct 2026) | website listing date 2026-10-22 outside window (not downloaded) |
| Daily Treasury Outlook (23 Oct 2026) | website listing date 2026-10-23 outside window (not downloaded) |
| Daily Treasury Outlook (26 Oct 2026) | website listing date 2026-10-26 outside window (not downloaded) |
| Daily Treasury Outlook (27 Oct 2026) | website listing date 2026-10-27 outside window (not downloaded) |
| Daily Treasury Outlook (28 Oct 2026) | website listing date 2026-10-28 outside window (not downloaded) |
| Daily Treasury Outlook (29 Oct 2026) | website listing date 2026-10-29 outside window (not downloaded) |
| Oil, Yields, USD | website listing date 2026-10-01 outside window (not downloaded) |
| Europe's Fiscal Faultline | website listing date 2026-10-02 outside window (not downloaded) |
| EURUSD's Balancing Act | website listing date 2026-10-06 outside window (not downloaded) |
| Rates Catch Breath | website listing date 2026-10-07 outside window (not downloaded) |
| Fed Firm, EUR Fragile | website listing date 2026-10-08 outside window (not downloaded) |
| Volatility Relief? | website listing date 2026-10-09 outside window (not downloaded) |
| Supported, Not Surging | website listing date 2026-10-13 outside window (not downloaded) |
| Breakout On Hold | website listing date 2026-10-14 outside window (not downloaded) |
| Why Isn’t USD Stronger? | website listing date 2026-10-15 outside window (not downloaded) |
| USD’s AI Achilles’ Heel | website listing date 2026-10-16 outside window (not downloaded) |
| USD: Still Supported | website listing date 2026-10-20 outside window (not downloaded) |
| GBP Boost, But Capped | website listing date 2026-10-21 outside window (not downloaded) |
| Relief, Not Resolution | website listing date 2026-10-22 outside window (not downloaded) |
| Different Shocks, Different Havens | website listing date 2026-10-23 outside window (not downloaded) |
| JPY Finds Its Hedge | website listing date 2026-10-27 outside window (not downloaded) |
| USD Still Has Support | website listing date 2026-10-28 outside window (not downloaded) |
| USD Support, Upside Capped | website listing date 2026-10-29 outside window (not downloaded) |
| Volatility Awakens | website listing date 2026-10-05 outside window (not downloaded) |
| JPY Nearing Turning Point | website listing date 2026-10-02 outside window (not downloaded) |
| Relief, Not Breakout | website listing date 2026-10-12 outside window (not downloaded) |
| USD’s AI Achilles’ Heel | website listing date 2026-10-19 outside window (not downloaded) |
| AI Tests the Dollar | website listing date 2026-10-26 outside window (not downloaded) |
| IDR: Beyond the MSCI Shock | website listing date 2026-10-19 outside window (not downloaded) |
| Looking for Another Slight Slope Increase | website listing date 2026-10-02 outside window (not downloaded) |
| 5Y SGS Auction Preview | website listing date 2026-10-27 outside window (not downloaded) |
| Bonds rallied; CNY rates softened | website listing date 2026-10-16 outside window (not downloaded) |
| Bonds rallies; pass-through onto SGD rates | website listing date 2026-10-23 outside window (not downloaded) |
| Diverging bond performances; PBoC o/n reverse repo | website listing date 2026-10-20 outside window (not downloaded) |
| Flatter curves; firmer SGD rates | website listing date 2026-10-21 outside window (not downloaded) |
| MAS kept policy on hold | website listing date 2026-10-14 outside window (not downloaded) |
| Solid UST auctions; SGD rates lower | website listing date 2026-10-09 outside window (not downloaded) |
| Steeper UST curve; SGD rates retracement | website listing date 2026-10-05 outside window (not downloaded) |
| UST consolidation; MGS supply | website listing date 2026-10-12 outside window (not downloaded) |
| UST curve steepened on Fed hold; long-end gilts outperformed upon UK budget | website listing date 2026-10-29 outside window (not downloaded) |
| UST yields in ranges | website listing date 2026-10-26 outside window (not downloaded) |
| Views on short-end SGD and HKD rates | website listing date 2026-10-07 outside window (not downloaded) |
| AI-Led Resilience Buys Time, but Structural Challenges Persist | website listing date 2026-10-19 outside window (not downloaded) |
| China’s response to mounting external pressure | website listing date 2026-10-12 outside window (not downloaded) |
| Stronger external demand | website listing date 2026-10-19 outside window (not downloaded) |
| Easing through the policy framework, not outright rate cuts | website listing date 2026-10-26 outside window (not downloaded) |
| United Kingdom: Autumn Budget - Small steps | website listing date 2026-10-29 outside window (not downloaded) |
| United States: CPI Review - Core in line but headline missed narrowly | website listing date 2026-10-15 outside window (not downloaded) |
| United States: FOMC Review - Dovish at the margins | website listing date 2026-10-29 outside window (not downloaded) |
| United States: Midterms 2026 Part 1 | website listing date 2026-10-14 outside window (not downloaded) |
| United States: Midterms 2026 Part 2 | website listing date 2026-10-15 outside window (not downloaded) |
| MSCI reclassification risks loom | website listing date 2026-10-16 outside window (not downloaded) |
| Budget 2027: Balancing policies, politics and priorities | website listing date 2026-10-09 outside window (not downloaded) |
| Singapore's 3Q26 GDP moderates while MAS held S$NEER policy unchanged | website listing date 2026-10-14 outside window (not downloaded) |
| August retail sales growth moderated mainly due to the auto-related drag | website listing date 2026-10-05 outside window (not downloaded) |
| Research Monitor (Oct) | website listing date 2026-10-01 outside window (not downloaded) |
| Weekly Macro View (12 Oct 2026) | website listing date 2026-10-12 outside window (not downloaded) |
| Weekly Macro View (19 Oct 2026) | website listing date 2026-10-19 outside window (not downloaded) |
| Weekly Macro View (26 Oct 2026) | website listing date 2026-10-26 outside window (not downloaded) |
| Weekly Macro View (5 Oct 2026) | website listing date 2026-10-05 outside window (not downloaded) |
| HK/CN: Attractive valuations offset by tech volatility | website listing date 2026-10-02 outside window (not downloaded) |
| Singapore Hospitality Monitor – Autumnal gold and glow | website listing date 2026-10-05 outside window (not downloaded) |
| Salesforce.com Inc | website listing date 2020-12-02 outside window (not downloaded) |
| HSBC | website listing date 2020-12-07 outside window (not downloaded) |
| Mapletree Logistics Trust | website listing date 2020-12-16 outside window (not downloaded) |
| Adobe Inc. | website listing date 2020-12-18 outside window (not downloaded) |
| Alibaba Group | website listing date 2020-12-28 outside window (not downloaded) |
| Mapletree Industrial Trust | website listing date 2021-02-01 outside window (not downloaded) |
| DBS Group Holdings Ltd | website listing date 2021-02-10 outside window (not downloaded) |
| Wilmar International | website listing date 2021-02-24 outside window (not downloaded) |
| UOL Group Ltd | website listing date 2021-03-02 outside window (not downloaded) |
| Venture Corporation | website listing date 2021-03-02 outside window (not downloaded) |
| Singapore Hospitality – Beneficiary of vaccine development | website listing date 2020-12-18 outside window (not downloaded) |
| Singapore Strategy – Recovery will favour SG stocks | website listing date 2020-12-17 outside window (not downloaded) |
| Weekly S-REITS Tracker | website listing date 2020-12-07 outside window (not downloaded) |
| Singapore Residential Sector – Ending 2020 on a high | website listing date 2021-01-05 outside window (not downloaded) |
| Global Energy & Materials sectors – Riding on the reflation theme | website listing date 2021-01-13 outside window (not downloaded) |
| Global Real Estate – Ideas to play the Blue Wave | website listing date 2021-01-13 outside window (not downloaded) |
| Aviation – 2021: A year of recovery | website listing date 2021-01-14 outside window (not downloaded) |
| US Technology Sector – Let’s get cyclical | website listing date 2021-01-19 outside window (not downloaded) |
| Singapore Banks – Proposed guidelines for a green transition | website listing date 2021-02-01 outside window (not downloaded) |
| Asia Real Estate – Hitting the reset button | website listing date 2021-02-15 outside window (not downloaded) |
| Singapore REITs – Volatility expected given bond yields spike | website listing date 2021-03-10 outside window (not downloaded) |
| Sustainability Weekly (5 Oct 2026) | website listing date 2026-10-05 outside window (not downloaded) |
| Sustainability Weekly (12 Oct 2026) | website listing date 2026-10-12 outside window (not downloaded) |
| Sustainability Weekly (20 Oct 2026) | website listing date 2026-10-20 outside window (not downloaded) |
| Sustainability Weekly (27 Oct 2026) | website listing date 2026-10-27 outside window (not downloaded) |

## Inaccessible documents and failures

* https://www.ocbc.com/Softer%20UST%20yields%3B%20toppish%20AUD%20rates.pdf: inaccessible — source boundary: path outside OCBC research boundary: /Softer UST yields; toppish AUD rates.pdf
* https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20161126.pdf: failed_download — ConnectError: [Errno 11001] getaddrinfo failed
* https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Daily%20Treasury%20Outlook/2026/DTO%20181126.pdf: quarantined — listing date 2026-11-10 conflicts with printed date 2026-11-18 (8 days)
* https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/FX%20Outlook/Interest%20rates/1H%202027%20FX%20%26%20Rate%20Outlook%20_17%20Nov%202026.pdf: inaccessible — source boundary: path outside OCBC research boundary: /rejected-by-urlscan
* https://www.ocbc.com/iwov-resources/sg/ocbc/gbc/pdf/Regional%20Focus/ASEAN/ASEAN.New%20AI%20chip%20export%20rule.19Nov26.pdf: quarantined — listing date 2026-11-19 conflicts with printed date 2026-11-09 (10 days)

Passages withheld for embedded instruction-like text: 0.

