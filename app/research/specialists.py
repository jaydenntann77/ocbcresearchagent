"""Specialist research agents (FX, Rates, Macro, Equities, Credit).

Each specialist receives a SpecialistTask, searches only the collections the
registry grants it, and returns a SpecialistResponse built exclusively from
ingested text: forecast values are copied cell-for-cell from parsed tables and
narrative findings are verbatim sentences with page-level evidence. There is no
code path from a specialist to the user and no network access in this process.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from datetime import date

from app.common import config, embedding
from app.common.instruments import CURRENCY_NAMES, display_name, find_pairs, instrument_aliases, related_rate_keys
from app.common.schemas import (SPECIALIST_LABELS, Conflict, Coverage, Evidence, Finding, ForecastValue, ReportRef,
                                SpecialistResponse, SpecialistTask)
from app.common.security import evidence_signature
from app.common.timeutil import parse_human_date, today_sgt
from app.research.collections import BOILERPLATE_RE, CollectionHandle, CollectionRegistry, Hit

VIEW_RE = re.compile(
    r"\b(we (?:expect|see|think|believe|look for|maintain|retain|remain|prefer|forecast|anticipate|project)|"
    r"our (?:view|forecast|house view|base case|bias)|house view|expect(?:ed|s)?|likely|bias|outlook|forecasts?|"
    r"should|could|may|would|supportive|support(?:ed|s)?|pressure|headwinds?|tailwinds?|constructive|cautious)\b", re.I)
TECHNICAL_RE = re.compile(
    r"\b(support at|resistance at|resistance|RSI|DMA|momentum|overbought|oversold|daily chart|fibo|retracement|"
    r"technically|last at|last closed|closed at|levels?\.)\b", re.I)
# A stated target is OCBC's call even in a sentence that also gives the latest level ("was last at X%").
TARGET_RE = re.compile(r"\bour (?:[\w-]+ )?targets?\b|\bon track (?:to|for)\b", re.I)
# OCBC's own explicit call ("we expect rates to rise", "we maintain our ... view") ranks above hedged
# commentary ("rates may also edge up").
HOUSE_CALL_RE = re.compile(r"\bwe (?:continue to |still )?(?:expect|see|forecast|look for|maintain|project|anticipate|"
                           r"keep|hold on to)\b|\bour (?:[\w-]+ )?(?:view|forecast|target|call|base[- ]case)\b", re.I)
RISK_RE = re.compile(
    r"\b(risks?|downside|upside risk|uncertain(?:ty)?|vulnerab\w*|threat|caution|concerns?|headwinds?|"
    r"could (?:weigh|derail|hurt|complicate|constrain)|stress|volatility|pressure)\b", re.I)
SCENARIO_RE = re.compile(r"\b(scenario|alternative|in the event|should the|if the|base case|bull case|bear case)\b", re.I)
NUM_RE = re.compile(r"\d")
DESCRIPTIVE_RE = re.compile(r"(overnight|yesterday|last week|this morning|traded|closed|was (?:broadly|mostly|little)|"
                            r"were (?:broadly|mostly)|edged|drifted|snapp\w+)", re.I)

SPECIALIST_FOCUS = {
    "fx": "currency outlook exchange rate FX forecast",
    "rates": "interest rates yields policy rate curve outlook",
    "macro": "economic outlook growth inflation policy",
    "equities": "equity market stocks earnings outlook",
    "credit": "credit outlook issuers spreads risks",
}
RATE_TERMS = {
    "SGD": ["SORA", "SGS", "SGD rates", "SGD interest rates", "Singapore government securities", "MAS", "T-bill"],
    "USD": ["Fed", "FOMC", "UST", "Treasury", "Treasuries", "SOFR", "fed funds"],
    "EUR": ["ECB", "Bund", "euro area"], "JPY": ["BoJ", "JGB"], "GBP": ["BoE", "gilt", "gilts"],
    "CNY": ["PBoC", "LPR", "CGB"], "MYR": ["BNM", "MGS", "OPR"], "IDR": ["BI ", "IndoGB"],
}
FX_TERMS = {"SGD": ["S$NEER", "SGD NEER", "NEER", "MAS", "Singapore dollar"]}
COUNTRY_NAMES = {"SG": "Singapore", "MY": "Malaysia", "ID": "Indonesia", "TH": "Thailand", "CN": "China",
                 "HK": "Hong Kong", "TW": "Taiwan", "KR": "Korea", "JP": "Japan", "IN": "India", "PH": "Philippines",
                 "VN": "Vietnam", "US": "US", "EA": "euro area", "UK": "UK", "AU": "Australia", "MO": "Macau"}


def _set_on(r: dict) -> date | None:
    """When a forecast was set: its stated forecast-update date, or - when the report states none - the
    report's own publication date (a forecast cannot postdate the report it appears in)."""
    stated = parse_human_date(r.get("data_date") or "")
    if stated:
        return stated
    try:
        return date.fromisoformat((r.get("publication_date") or "")[:10])
    except ValueError:
        return None


PATH_RE = re.compile(r"through|until|till|\binto\b|by|to end|out to|path")


def wants_path(horizon_text: str | None, years: list[int]) -> bool:
    """True when the ask runs from now up to a year ("through 2027", "into 2027"), so every forecast horizon
    from today to that year is shown, not only the ones that fall in it ("in 2027")."""
    return bool(PATH_RE.search((horizon_text or "").lower())) or not years


def later_update(newer: dict, older: dict) -> bool:
    """A revision only when the newer report states a forecast-update date later than when the older
    forecast was set. An older report with no stated update date is dated by its publication date."""
    stated = parse_human_date(newer.get("data_date") or "")
    set_on = _set_on(older)
    return bool(stated and set_on and stated > set_on)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def split_sentences(text: str) -> list[str]:
    text = _norm(text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z“\"(•])|\s*[•●]\s*", text)
    return [p.strip() for p in parts if 40 <= len(p.strip()) <= 700]


def report_sentences(text: str) -> list[str]:
    """split_sentences, and also after a closing quote: "... supply availability.” The week's main events ..." """
    return [p for s in split_sentences(text) for p in re.split(r"(?<=[.!?][”\"’])\s+(?=[A-Z])", s) if len(p) >= 40]


# A sentence that carries on from the one before ("It will also be a data-heavy week").
CARRIES_ON = re.compile(r"(?:It|Its|This|These|They|Their|That|Such|However|But|Nevertheless|Additionally|As a result|"
                        r"Hence|Therefore|We|Our)\b")


def _has_word(text: str, word: str) -> bool:
    """Pairs match however they are written, codes ("US", "RBI") exactly, currency names by their code too
    (yen, USDJPY), and longer words in their other forms (Malaysia, Malaysian)."""
    if len(word) == 6 and find_pairs(word):
        return word in find_pairs(text)
    if CURRENCY_NAMES.get(word.lower(), "\0") in text:
        return True
    if re.fullmatch(r"[A-Z]{2,5}", word):
        return re.search(rf"(?<![A-Za-z]){word}(?![A-Za-z])", text) is not None
    stem = re.sub(r"s$", "", word.lower()) if len(word) > 3 else word.lower()
    tail = r"[a-z]*" if len(stem) >= 5 else r"s?(?![A-Za-z])"
    return re.search(rf"(?<![A-Za-z]){re.escape(stem)}{tail}", text, re.I) is not None


def topic_share(text: str, weights: dict[str, float]) -> float:
    """How much of the question's topic a sentence covers (0 to 1), counting rarer words for more."""
    total = sum(weights.values())
    return sum(w for word, w in weights.items() if _has_word(text, word)) / total if total else 0.0


ON_TOPIC = 0.5


def _jaccard(a: str, b: str) -> float:
    ta, tb = set(re.findall(r"[a-z]+", a.lower())), set(re.findall(r"[a-z]+", b.lower()))
    return len(ta & tb) / max(1, len(ta | tb))


class CorpusStatus:
    """Read-only view of ingestion outcomes, used only to explain coverage gaps."""

    def __init__(self):
        self.path = config.META_DB

    def _conn(self):
        conn = sqlite3.connect(f"file:{self.path.as_posix()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    def corpus_state(self) -> dict:
        if not self.path.exists():
            return {}
        with self._conn() as conn:
            return {r["key"]: json.loads(r["value"]) for r in conn.execute("SELECT key, value FROM corpus_state")
                    if r["key"] in ("active_window", "last_successful_run")}

    def problems_for(self, specialist: str) -> dict[str, list[str]]:
        out = {"inaccessible": [], "extraction_failed": [], "sections_failed": []}
        if not self.path.exists():
            return out
        policy = config.load_json_config("specialists.json")["category_primary"]
        with self._conn() as conn:
            run = conn.execute("SELECT run_id FROM runs WHERE status='completed' ORDER BY finished_at DESC LIMIT 1").fetchone()
            if not run:
                return out
            for r in conn.execute("SELECT url,state,detail,listing FROM run_items WHERE run_id=? AND state IN "
                                  "('inaccessible','failed_download','invalid_pdf','parse_failed')", (run["run_id"],)):
                listing = json.loads(r["listing"] or "{}")
                spec = policy.get(listing.get("section") or "") or policy.get(listing.get("category") or "")
                if spec in (None, specialist):
                    key = "extraction_failed" if r["state"] in ("invalid_pdf", "parse_failed") else "inaccessible"
                    out[key].append(f"{listing.get('title') or r['url']} ({r['state']}: {r['detail']})")
            for r in conn.execute("SELECT source, category, detail FROM section_checks WHERE run_id=? AND status='failed'",
                                  (run["run_id"],)):
                spec = policy.get(r["category"] or "")
                if spec in (None, specialist):
                    out["sections_failed"].append(f"{r['source']} ({r['detail']})")
            for r in conn.execute("SELECT d.title, p.pdf_page FROM pages p JOIN documents d USING(doc_id) "
                                  "WHERE p.ocr_failed=1 AND d.specialists LIKE ?", (f'%"{specialist}"%',)):
                out["extraction_failed"].append(f"{r['title']} p.{r['pdf_page']} (image-only page, OCR failed)")
        return out


class Specialist:
    def __init__(self, name: str, registry: CollectionRegistry, status: CorpusStatus):
        self.name = name
        self.registry = registry
        self.status = status

    # ------------------------------------------------------------------ helpers
    def _evidence(self, chunk: dict, excerpt: str, table_id: str | None = None, data_date: str | None = None) -> Evidence:
        eid = "E-" + hashlib.sha1(f"{chunk['chunk_id']}|{excerpt}".encode("utf-8")).hexdigest()[:12]
        ev = {
            "evidence_id": eid, "doc_id": chunk["doc_id"], "title": chunk["title"] or chunk["doc_id"],
            "publication_date": chunk["publication_date"], "date_confidence": chunk["date_confidence"] or "medium",
            "data_date": data_date, "report_type": chunk["report_type"], "source_url": chunk["source_url"],
            "pdf_page": chunk["pdf_page"], "printed_page": chunk["printed_page"], "section": chunk["section"],
            "excerpt": excerpt, "ocr": bool(chunk["ocr"]), "chunk_id": chunk["chunk_id"], "table_id": table_id,
        }
        ev["signature"] = evidence_signature(config.EVIDENCE_SIGNING_KEY or "unsigned", ev)
        return Evidence(**ev)

    def focus_terms(self, task: SpecialistTask) -> list[str]:
        terms: list[str] = []
        for key in task.instruments:
            terms += instrument_aliases(key)
        for cur in task.currencies:
            if self.name == "rates":
                # A bare currency code is FX vocabulary; rates findings must
                # mention the rates instruments/institutions themselves.
                terms += RATE_TERMS.get(cur, []) + [f"{cur} rates", f"{cur} interest rates", f"{cur} yields"]
                continue
            terms.append(cur)
            if self.name in ("fx", "macro"):
                terms += FX_TERMS.get(cur, [])
            terms += [n for n, c in CURRENCY_NAMES.items() if c == cur and len(n) > 4]
        for c in task.countries:
            if c in COUNTRY_NAMES:
                terms.append(COUNTRY_NAMES[c])
        terms += task.issuers + task.sectors
        # Rewritten terms widen an existing filter; on their own (a broad question)
        # they would become the only filter and narrow it, so then they only steer the query.
        if terms:
            terms += task.search_terms
        return list(dict.fromkeys(t for t in terms if t))

    @staticmethod
    def _mentions(text: str, terms: list[str]) -> int:
        n = 0
        for t in terms:
            if re.fullmatch(r"[A-Z$]{3,8}", t):
                # "USD75/bbl" is a price, not the currency: a code running into a number is not a mention.
                n += len(re.findall(rf"(?<![A-Za-z]){re.escape(t)}(?![A-Za-z0-9])", text))
            else:
                n += len(re.findall(rf"(?<![A-Za-z]){re.escape(t)}s?(?![A-Za-z])", text, re.I))
        return n

    # ------------------------------------------------------------------ forecasts
    def _forecasts(self, task, handles, resp: SpecialistResponse, within: set[str] | None = None):
        requested = [k for k in task.instruments]
        if not requested:
            return
        available = set().union(*(h.available_instrument_keys() for h in handles)) if handles else set()
        keys = list(dict.fromkeys(requested + [rk for k in requested for rk in related_rate_keys(k, available)]))
        records = []
        for h in handles:
            for r in h.forecast_records(keys):
                r["_handle"] = h
                records.append(r)
        if within is not None:            # a question about particular reports: only their own forecasts
            records = [r for r in records if r["doc_id"] in within]
            if not records:
                return
        for key in keys:
            if len(key) == 6 and key not in available and (key[3:] + key[:3]) in available:
                resp.missing_coverage.append(
                    f"{key[:3]}/{key[3:]} is not published in the ingested forecast tables; OCBC publishes "
                    f"{key[3:]}-{key[:3]}. The pair was not inverted (inversion is not permitted).")
        forecasts = [r for r in records if not r["is_observation"]]
        found_keys = {r["instrument_key"] for r in forecasts}
        for key in requested:
            related = [key] + related_rate_keys(key, available)
            if not found_keys.intersection(related) and not any(key in m for m in resp.missing_coverage):
                resp.coverage.append(Coverage(status="no_relevant_information",
                                              detail=f"The ingested OCBC research does not contain a verified forecast for {display_name(key)}."))
        if not forecasts:
            return
        years = sorted(task.horizon_years)
        through = wants_path(task.horizon, years)
        today = today_sgt()

        def wanted(r) -> bool:
            if not years:
                return True
            if r["horizon_kind"] != "absolute":
                # Relative horizons (3M/12M) are offered for "through <year>"
                # requests only; they cannot be placed in a specific year.
                return through
            y = int(r["horizon_end"][:4])
            return (today.year <= y <= max(years)) if through else (y in years)

        selected = [r for r in forecasts if wanted(r)]
        # Group identical instrument/horizon/scenario across documents.
        groups: dict[tuple, list[dict]] = {}
        for r in selected:
            groups.setdefault((r["instrument_key"], r["horizon_label"], r["scenario"] or ""), []).append(r)
        chosen: list[dict] = []
        for (key, label, scen), recs in groups.items():
            values = {r["value"] for r in recs}
            recs.sort(key=lambda r: (r["publication_date"] or "", r["data_date"] or ""), reverse=True)
            if len(values) == 1:
                chosen.append(recs[0])
                continue
            docs = {r["doc_id"] for r in recs}
            newest, older = recs[0], [r for r in recs[1:] if r["value"] != recs[0]["value"]]
            supersedes = len(docs) > 1 and all(
                (newest["publication_date"] or "") > (o["publication_date"] or "") and later_update(newest, o)
                for o in older)
            chosen.append(newest)
            if supersedes:
                resp.conflicts.append(Conflict(
                    description=(f"{newest['instrument_label']} {label}: {newest['value']} in {newest['title']} "
                                 f"({newest['publication_date']}, {newest['data_date']}) replaces "
                                 + "; ".join(f"{o['value']} in {o['title']} ({o['publication_date']}, "
                                             f"{o['data_date'] or 'no forecast update date stated'})"
                                             for o in older) + ". The newer report states a later forecast update date."),
                    instrument_key=key, horizon_label=label,
                    record_ids=[newest["record_id"]] + [o["record_id"] for o in older],
                    resolution="latest_publication_applies"))
            else:
                chosen.extend(older)
                resp.conflicts.append(Conflict(
                    description=(f"{newest['instrument_label']} {label}: sources differ - "
                                 + "; ".join(f"{r['value']} in {r['title']} ({r['publication_date']}, p.{r['pdf_page']})"
                                             for r in [newest] + older)
                                 + ". The sources do not establish which supersedes the other; both are shown."),
                    instrument_key=key, horizon_label=label,
                    record_ids=[newest["record_id"]] + [o["record_id"] for o in older], resolution="unresolved"))
        ev_cache: dict[str, Evidence] = {}
        for r in chosen:
            h: CollectionHandle = r["_handle"]
            chunk = h.chunk(r["chunk_id"]) if r["chunk_id"] else None
            if not chunk:
                resp.limitations.append(f"Forecast cell {r['record_id']} could not be linked to its table text; omitted.")
                continue
            lines = chunk["text"].split("\n")
            header = next((ln for ln in lines if ln.startswith("Instrument |")), lines[0])
            row = next((ln for ln in lines if ln.startswith(r["instrument_label"] + " |")), None)
            if row is None:
                resp.limitations.append(f"Row for {r['instrument_label']} not found verbatim in table; omitted.")
                continue
            parts = [x for x in [r["table_title"], header, row] if x]
            excerpt = "\n".join(dict.fromkeys(parts))
            if excerpt not in ev_cache:
                ev = self._evidence(chunk, excerpt, r["table_id"], r["data_date"])
                ev_cache[excerpt] = ev
                resp.evidence.append(ev)
            ev = ev_cache[excerpt]
            resp.forecasts.append(ForecastValue(
                record_id=r["record_id"], instrument_label=r["instrument_label"], instrument_key=r["instrument_key"],
                horizon_label=r["horizon_label"], horizon_kind=r["horizon_kind"], horizon_end=r["horizon_end"],
                value=r["value"], unit=r["unit"], scenario=r["scenario"], table_title=r["table_title"],
                group_label=r["group_label"], footnotes=json.loads(r["footnotes"] or "[]"), data_date=r["data_date"],
                evidence_id=ev.evidence_id))
        # Table footnotes carry qualification language (e.g. "not meant to serve
        # as point forecast"); return them verbatim as cited source notes.
        noted = set()
        for r in chosen:
            chunk = r["_handle"].chunk(r["chunk_id"]) if r["chunk_id"] else None
            if not chunk:
                continue
            for note in json.loads(r["footnotes"] or "[]"):
                line = next((ln for ln in chunk["text"].split("\n") if _norm(note) and _norm(note) in _norm(ln)), None)
                if not line or (chunk["chunk_id"], line) in noted:
                    continue
                noted.add((chunk["chunk_id"], line))
                ev = self._evidence(chunk, line, r["table_id"], r["data_date"])
                resp.evidence.append(ev)
                resp.findings.append(Finding(finding_id=f"{self.name}-N{len(noted)}", kind="data_point",
                                             statement=line, statement_mode="verbatim",
                                             evidence_ids=[ev.evidence_id], instruments=[r["instrument_key"]]))
        if years:
            covered = {int(r["horizon_end"][:4]) for r in selected if r["horizon_kind"] == "absolute"}
            want = range(today.year, max(years) + 1) if through else years
            for y in want:
                if y not in covered:
                    resp.coverage.append(Coverage(
                        status="horizon_not_covered",
                        detail=f"The ingested OCBC research does not contain a verified forecast for the {y} horizon "
                               f"({', '.join(keys)})."))
            later = sorted({int(r["horizon_end"][:4]) for r in forecasts if r["horizon_kind"] == "absolute"} - covered)
            if later and not through:
                resp.limitations.append(f"Forecasts for other years ({', '.join(map(str, later))}) exist but were not requested.")
        if resp.forecasts:
            shown = list(dict.fromkeys(display_name(f.instrument_key) for f in resp.forecasts))
            resp.coverage.append(Coverage(status="found",
                                          detail=f"{len(resp.forecasts)} forecast values for {', '.join(shown)}"))

    # ------------------------------------------------------------------ narrative
    def _narrative(self, task: SpecialistTask, handles, resp: SpecialistResponse):
        terms = self.focus_terms(task)
        query = f"{task.objective} {task.original_question} {' '.join(task.search_terms)} {SPECIALIST_FOCUS[self.name]}"
        exact = [t for t in terms if re.fullmatch(r"[A-Z$/\-]{3,8}", t)]
        want_risks = "risks" in task.info_types
        want_rationale = any(t in task.info_types for t in ("rationale", "commentary", "forecast"))
        want_scen = "scenarios" in task.info_types
        # Credit and equity commentary often sits in table cells (issuer
        # descriptions); forecast tables are handled separately above.
        kinds = ("prose", "table") if self.name in ("credit", "equities") else ("prose",)
        # Reports whose title names a requested instrument ("SORA outlook") are read in full.
        title_terms = [a for k in task.instruments for a in instrument_aliases(k)
                       if not re.fullmatch(r"\d{1,2}(?:Y|-year| year)", a)]
        hits = []
        for h in handles:
            hits += [(h, x) for x in h.search(query, exact, k=18, kinds=kinds)
                     if not x.chunk["text"].startswith(("Instrument |", "FX Forecasts"))]
            hits += [(h, x) for x in h.titled(title_terms, kinds=kinds)
                     if not x.chunk["text"].startswith(("Instrument |", "FX Forecasts"))]
            if want_risks:
                hits += [(h, x) for x in h.search(query + " risks downside uncertainty pressure", exact, k=12, kinds=kinds)
                         if not x.chunk["text"].startswith(("Instrument |", "FX Forecasts"))]
        # "... today", "... this week": read what was published then too, and put it first when it is about what
        # was asked. Everything else stays in the running.
        recent = task.publications if task.publications and task.publications.start else None
        weights: dict[str, float] = {}
        for h in handles:
            weights |= h.rarity(task.publications.topic if task.publications else [])
            if recent:
                hits += [(h, Hit(c, 0.04, None, None, False))
                         for c in h.published(None, recent.start, recent.end, kinds)]
        cands = []
        seen_chunks = set()
        # Sentences naming each requested instrument directly, used or not.
        mentions: dict[str, list[str]] = {k: [] for k in task.instruments}
        for h, hit in hits:
            c = hit.chunk
            if c["chunk_id"] in seen_chunks:
                continue
            seen_chunks.add(c["chunk_id"])
            new = recent is not None and recent.start <= (c["publication_date"] or "") <= recent.end
            for s in report_sentences(c["text"]) if new else split_sentences(c["text"]):
                if s not in _norm(c["text"]) or (new and BOILERPLATE_RE.search(s)):
                    continue
                focus = self._mentions(s, terms) if terms else 0
                section_focus = self._mentions(c["section"] or "", terms) if terms else 0
                close = new and topic_share(s, weights) >= ON_TOPIC    # new, and about what was asked
                if terms and focus == 0 and section_focus == 0 and not close:
                    continue
                for k in task.instruments:
                    if self._mentions(s, instrument_aliases(k)) and s not in mentions[k]:
                        mentions[k].append(s)
                target = bool(TARGET_RE.search(s))   # "on track to our target of around X%"
                if TECHNICAL_RE.search(s) and not target:
                    continue
                digits = len(NUM_RE.findall(s))
                view = bool(VIEW_RE.search(s)) or target
                if digits > 18 and not view:
                    continue
                risk = bool(RISK_RE.search(s))
                scen = bool(SCENARIO_RE.search(s))
                # OCBC's explicit call counts extra only when the sentence itself is about what was asked.
                call = bool(HOUSE_CALL_RE.search(s)) and focus > 0
                score = (2.0 * min(focus, 3) + 1.0 * min(section_focus, 1) + 1.5 * view
                         + 2.0 * call + 1.5 * (risk and want_risks) + 40 * hit.score)
                if not view and not risk:
                    score -= 1.5
                if DESCRIPTIVE_RE.search(s):
                    score -= 1.5
                score += 5.0 * close + 2.0 * (new and not close and focus > 0)
                kind = "scenario" if scen and want_scen else "risk" if (risk and want_risks) else "rationale"
                # Narrative findings must carry a view, expectation or risk -
                # pure descriptions of past price moves are not rationale.
                if kind == "rationale" and not view:
                    if not close:
                        continue
                    kind = "commentary"     # news on exactly what was asked, reported as news
                if kind == "risk" and not risk:
                    continue
                if kind in ("rationale", "commentary") and not want_rationale:
                    continue
                cands.append((score, c, s, kind))
        cands.sort(key=lambda x: (-x[0], x[1]["publication_date"] or ""))
        limits = {"rationale": 6, "risk": 5, "scenario": 3, "commentary": 3}
        per_chunk: dict[str, int] = {}
        picked: list[tuple] = []
        for score, c, s, kind in cands:
            if score < 1.5:
                continue
            if sum(1 for p in picked if p[3] == kind) >= limits[kind]:
                continue
            if per_chunk.get(c["chunk_id"], 0) >= 2:
                continue
            if any(_jaccard(s, p[2]) >= 0.7 for p in picked):
                continue
            per_chunk[c["chunk_id"]] = per_chunk.get(c["chunk_id"], 0) + 1
            picked.append((score, c, s, kind))
        if weights:
            resp.on_topic = any(topic_share(s, weights) >= ON_TOPIC for _, _, s, _ in picked)
        picked.sort(key=lambda p: (p[1]["publication_date"] or ""), reverse=True)
        for n, (score, c, s, kind) in enumerate(picked, 1):
            ev = self._evidence(c, s)
            resp.evidence.append(ev)
            resp.findings.append(Finding(finding_id=f"{self.name}-F{n}", kind=kind, statement=s,
                                         statement_mode="verbatim", evidence_ids=[ev.evidence_id],
                                         instruments=task.instruments))
        if not picked:
            labels = {f.instrument_key: f.instrument_label for f in resp.forecasts}
            what = ", ".join([labels.get(k, k) for k in task.instruments] or task.currencies or task.issuers
                             or task.sectors)
            if task.instruments and not resp.forecasts:
                # Say, per instrument, whether it is absent altogether or named
                # only in descriptions of past market moves ("the SORA OIS curve
                # traded lower"), which are not forecasts or views.
                for k in task.instruments:
                    seen = mentions[k]
                    if not seen:
                        detail = (f"No passage mentioning {display_name(k)} was found in the "
                                  f"{SPECIALIST_LABELS[self.name]} research published in this window.")
                    else:
                        example = seen[0] if len(seen[0]) <= 140 else seen[0][:137] + "…"
                        detail = (f"{display_name(k)} is mentioned in {len(seen)} {SPECIALIST_LABELS[self.name]} "
                                  f"passage(s) published in this window, "
                                  f"but only as descriptions of past market moves (e.g. “{example}”), not "
                                  f"as a forecast or published view.")
                    resp.coverage.append(Coverage(status="no_relevant_information", detail=detail))
                return
            detail = (f"The research publishes the {what} forecast shown, but no written commentary explaining it "
                      f"in this window." if resp.forecasts else
                      f"No written commentary on {what} was found in OCBC research published in this window." if what
                      else f"No relevant {SPECIALIST_LABELS[self.name]} commentary was found in OCBC research "
                           f"published in this window.")
            resp.coverage.append(Coverage(status="no_relevant_information", detail=detail))

    # ------------------------------------------------------------------ questions about the reports themselves
    def _reports(self, task: SpecialistTask, handles) -> list[dict]:
        """The passages of the reports asked about. If that issue of a named report isn't in the library, its
        newest issue is read instead; its date goes back with the response, so the answer says so."""
        pub = task.publications
        kinds = ("prose", "table") if self.name in ("credit", "equities") else ("prose",)
        chunks = [c for h in handles for c in h.published(pub.report, pub.start, pub.end, kinds)]
        if not chunks and pub.report and (pub.start or pub.end):
            chunks = [c for h in handles for c in h.published(pub.report, kinds=kinds)]
        return chunks

    def _from_reports(self, task: SpecialistTask, handles, chunks: list[dict], resp: SpecialistResponse):
        """What these reports say: on the question's topic, or their main points when it names none. A fact a
        report states counts as well as a view, because the question is what the report says."""
        pub = task.publications
        weights: dict[str, float] = {}
        for h in handles:
            weights |= h.rarity(pub.topic)
        names = [a for k in task.instruments for a in instrument_aliases(k)]
        # The short name of what was asked (Reserve Bank of India -> RBI), not just any code that goes with it.
        initials = "".join(w[0] for w in pub.topic).upper()
        codes = [t for t in task.search_terms if re.fullmatch(r"[A-Z]{2,6}", t) and t in initials]
        if self.name == "fx":                 # "SGD" alone can be about USD/SGD here; elsewhere it is often about rates
            codes += [c for k in task.instruments if find_pairs(k) for c in (k[:3], k[3:]) if c != "USD"]
        want_risks = "risks" in task.info_types
        only_risks = want_risks and not {"rationale", "commentary", "forecast"} & set(task.info_types)
        docs = list(dict.fromkeys(c["doc_id"] for c in chunks))
        nth: dict[str, int] = {}
        cands = []
        for order, c in enumerate(chunks):
            place = nth[c["doc_id"]] = nth.get(c["doc_id"], -1) + 1
            text = _norm(c["text"])
            if text.startswith(("Instrument |", "FX Forecasts")):
                continue
            before = None
            for i, s in enumerate(report_sentences(c["text"])):
                if BOILERPLATE_RE.search(s):
                    break                     # the disclaimer runs to the end of the passage
                if "|" in s or s.endswith(":"):
                    continue                  # table cells and headings
                view = bool(VIEW_RE.search(s))
                risk = bool(RISK_RE.search(s))
                if (s not in text or s[0].islower() or (len(NUM_RE.findall(s)) > 18 and not view)
                        or (only_risks and not risk)):
                    continue
                share = topic_share(s, weights)
                named = bool(names) and self._mentions(s, names) > 0
                call = bool(HOUSE_CALL_RE.search(s))
                kind = "risk" if risk and (only_risks or want_risks and view) else "rationale" if view else "commentary"
                before = {"score": 1.5 * view + 2.0 * call + 0.5 * risk, "c": c, "s": s, "kind": kind,
                          "at": (order, i), "place": place, "technical": bool(TECHNICAL_RE.search(s)),
                          "share": share, "on": share >= ON_TOPIC or named, "before": before,
                          "code": sum(self._mentions(s, [t]) > 0 for t in codes)}
                cands.append(before)
        asked = bool(weights or names)
        picks = [x for x in cands if x["on"]]
        if asked and not picks:               # the report may use the short name ("RBI") for what was asked
            picks = [x for x in cands if x["code"]]
        if asked:
            resp.on_topic = bool(picks or resp.forecasts)
        if picks:
            newest = date.fromisoformat(chunks[0]["publication_date"])
            for x in picks:                   # across several reports, newer ones first
                age = (newest - date.fromisoformat(x["c"]["publication_date"])).days
                x["score"] += 10 + 4.0 * x["share"] + x["code"] + 3.0 * max(0.0, 1 - age / 14)
            found, passages = {id(x) for x in picks}, {x["c"]["chunk_id"] for x in picks}
            few = len(picks) < 4              # then the same passage's other sentences on part of the topic help
            picks += [x for x in cands if id(x) not in found
                      and (id(x["before"]) in found and CARRIES_ON.match(x["s"])
                           or few and x["share"] > 0 and x["c"]["chunk_id"] in passages)]
            limit, per_doc, per_chunk = 6 if len(docs) > 10 else 8, 4, 4
        elif resp.forecasts:
            return                            # its forecast table is what it says about this
        else:                                 # main points: the opening summary first, then spread across the report
            picks = [x for x in cands if not x["technical"] and x["c"]["kind"] == "prose"]
            for x in picks:
                x["score"] += 2.0 * (x["place"] < 2) + 0.5 * (x["at"][1] == 0)
            limit, per_doc, per_chunk = 10, max(1, 10 // max(1, len(docs))), 3 if len(docs) == 1 else 2
        picks.sort(key=lambda x: (-x["score"], x["at"]))
        used: dict[str, int] = {}
        kept: list[dict] = []
        for x in picks:
            d, k = x["c"]["doc_id"], x["c"]["chunk_id"]
            if (len(kept) >= limit or (len(docs) > 1 and used.get(d, 0) >= per_doc) or used.get(k, 0) >= per_chunk
                    or any(_jaccard(x["s"], y["s"]) >= 0.7 for y in kept)):
                continue
            used[d], used[k] = used.get(d, 0) + 1, used.get(k, 0) + 1
            kept.append(x)
        kept.sort(key=lambda x: x["at"])      # newest report first, in reading order
        for n, x in enumerate(kept, 1):
            ev = self._evidence(x["c"], x["s"])
            resp.evidence.append(ev)
            resp.findings.append(Finding(finding_id=f"{self.name}-R{n}", kind=x["kind"], statement=x["s"],
                                         statement_mode="verbatim", evidence_ids=[ev.evidence_id],
                                         instruments=task.instruments))

    # ------------------------------------------------------------------ entry
    def run(self, task: SpecialistTask) -> SpecialistResponse:
        if task.specialist != self.name:
            raise ValueError("task routed to the wrong specialist")
        handles = self.registry.grant(self.name)
        resp = SpecialistResponse(task_id=task.task_id, specialist=self.name, status="ok")
        if not handles:
            resp.status = "error"
            resp.limitations.append("The research collections have not been built yet (run ingestion).")
            return resp
        resp.documents_considered = sum(h.meta.get("documents", 0) for h in handles)
        if resp.documents_considered == 0:
            resp.status = "no_evidence"
            resp.coverage.append(Coverage(status="no_relevant_information",
                                          detail=f"No {self.name.upper()} research documents were published in the "
                                                 f"ingested window ({task.corpus.window_start} to {task.corpus.window_end})."))
        elif task.publications and task.publications.only:
            chunks = self._reports(task, handles)
            resp.reports = [ReportRef(title=t, publication_date=d) for t, d in
                            dict.fromkeys((c["title"] or c["doc_id"], c["publication_date"]) for c in chunks)]
            if "forecast" in task.info_types:
                self._forecasts(task, handles, resp, {c["doc_id"] for c in chunks})
            self._from_reports(task, handles, chunks, resp)
        else:
            if "forecast" in task.info_types:
                self._forecasts(task, handles, resp)
            self._narrative(task, handles, resp)
        if not embedding.available():
            resp.limitations.append(embedding.error() or "semantic retrieval unavailable; lexical retrieval only")
        problems = self.status.problems_for(self.name)
        for p in problems["inaccessible"]:
            resp.coverage.append(Coverage(status="document_inaccessible", detail=p))
        for p in problems["extraction_failed"]:
            resp.coverage.append(Coverage(status="extraction_failed", detail=p))
        for p in problems["sections_failed"]:
            resp.limitations.append(f"Research section could not be checked during ingestion: {p}")
        # A revision (a newer report states a later forecast update) is not a gap in coverage: it is shown under
        # "Differing views" with the latest value applied. Only conflicts the sources can't settle are flagged.
        unresolved = [c for c in resp.conflicts if c.resolution == "unresolved"]
        if unresolved:
            resp.coverage.append(Coverage(status="conflicting_sources",
                                          detail="Some OCBC reports give different forecasts for the same date and "
                                                 "don't say which is newer, so both values are shown."))
        if any(e.ocr for e in resp.evidence):
            resp.limitations.append("Some evidence was extracted by OCR from image-only pages; verify against the page image.")
        if resp.documents_considered and not resp.findings and not resp.forecasts:
            resp.status = "no_evidence"
        elif resp.coverage and any(c.status != "found" for c in resp.coverage):
            resp.status = "partial" if (resp.findings or resp.forecasts) else resp.status
        return resp
