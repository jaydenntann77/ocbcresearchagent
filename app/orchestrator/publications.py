"""Which reports is a question about?

"What does today's Daily Treasury Outlook say?", "the latest FX Weekly" and "what did OCBC publish on 27
November?" ask about reports by name or publication date, which a search by topic cannot answer. find() reads
the report name, the publication dates and what is left to look for (the topic):

* only=True   the question is about the reports themselves, so only those reports are used;
* only=False  a market question that says "today" or "this week" ("what does OCBC expect from the RBI this
              week?"): reports published then are preferred and nothing is left out.

A question that names no instrument ("France's rating", "nonfarm payrolls", "OPEC+") also has its own words
looked up, newest reports first (anywhere() and add_found()), because a search by view or topic can miss them.

Dates about something else ("our swap matures next week", "the forecast for next year", "the 9 December
FOMC") and a plain "latest" are not publication dates. Report names, and the desk that holds each report in
full, are listed in config/specialists.json ("report_desks"). Deterministic: no model, no corpus access."""
from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from datetime import date, timedelta

from app.common import config
from app.common.instruments import find_pairs
from app.common.schemas import Publications, SpecialistResponse
from app.common.timeutil import MONTHS, fmt_range, today_sgt

REPORT_DESKS: dict[str, str] = config.load_json_config("specialists.json")["report_desks"]

WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
_MONTH = (r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|"
          r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)")
_DMY = rf"\d{{1,2}}(?:st|nd|rd|th)?(?:\s+of)?\s+{_MONTH}\b(?:,?\s+20\d\d)?"
_MDY = rf"{_MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?\b(?!\s*%)(?:,?\s+20\d\d)?"
WHEN = (rf"(?:today|this\s+morning|yesterday|(?:this|last|past)\s+week|(?:this|last)\s+month|"
        rf"(?:(?:last|this)\s+)?(?:{'|'.join(WEEKDAYS)})|{_DMY}|{_MDY})")
_POSS = r"(?:'s|’s|s')?"

# Words for OCBC's own output. "Reports" alone can be anyone's ("today's jobs report"), so the words allowed
# around them are limited and NOT_OURS rules out the rest.
DOC = r"(?:research(?:\s+(?:notes?|reports?|updates?|publications?))?|reports?|publications?|dailies|daily)"
FIELD = (r"(?:ocbc(?:'s|’s)?|new|latest|fx|currency|rates?|macro|economics?|credit|equit(?:y|ies)|commodit(?:y|ies)|"
         r"esg|sustainability|markets?|global|treasury|research)")
NOT_OURS = set("""jobs job payrolls payroll cpi ppi pce inflation labour labor gdp pmi earnings employment
unemployment sales trade budget book data results annual quarterly company client clients meeting call my their
visit credit-rating census housing""".split())
OURS = r"(?:ocbc(?:'s|’s)?|research(?:ers)?|analysts?|economists?|strategists?|(?:the|your|our)\s+(?:team|desk|house))"
_FILL = r"(?:\s+(?:global\s+markets|group|research|team|desk|has|have|had|did|also|just|recently|newly))*"
_VERB = (r"(?:publish(?:ed|es|ing)?|releas(?:e|ed|es|ing)|put(?:ting)?\s+out|c[ao]me\s+out\s+with|"
         r"issu(?:e|ed|es|ing)|writ(?:e|ten|ing)|wrote)")
PUBLISHED = [re.compile(p, re.I) for p in (
    rf"\b{OURS}{_FILL}\s+{_VERB}\b",                                               # what did OCBC publish
    r"\b(?:we|you)\s+(?:just\s+|have\s+)?publish(?:ed)?\b",
    rf"\b(?:did|has|have)\s+{OURS}(?:\s+research)?\s+(?:say|said|highlight(?:ed)?|mention(?:ed)?|flag(?:ged)?|"
    rf"cover(?:ed)?|comment(?:ed)?)\b",                                            # what did OCBC say (on Friday)
)]
NEW_RE = re.compile(r"\b(?:what'?s|what’s|what\s+is|anything|something|any|is\s+there)\s+(?:(?:is|are|there|anything)\s+)*"
                    r"(?:new|out)\b", re.I)
OCBC_RE = re.compile(r"\b(?:ocbc|research|house|reports?)\b", re.I)
# Asking for OCBC's view, not about OCBC itself ("what products does OCBC sell?").
ASKS_VIEW = re.compile(r"\bocbc(?:'s|’s)?\b.*\b(?:say|says|said|saying|views?|think|thinks|thinking|expect|expects|expecting|"
                       r"take|sees?|forecasts?|outlook|watching|comment\w*|research|call)\b|\b(?:the|our|your|house)\s+"
                       r"(?:research|views?)\b", re.I | re.S)
# "research published today", "reports from last week", "the report dated 27 November"
DOC_WHEN = re.compile(rf"\b{DOC}\s+(?:(?:that|which)\s+)?(?:(?:was|were|is|are|has\s+been|have\s+been|came|come)\s+)?"
                      rf"(?:(?:published|released|issued|dated|out|from|of)\s+)?(?:on\s+)?(?P<when>{WHEN})\b", re.I)
# "today's research", "this week's credit reports", "the 27 November report"
WHEN_DOC = re.compile(rf"\b(?P<when>{WHEN}){_POSS}\s+(?:{FIELD}\s+){{0,3}}{DOC}\b", re.I)
NEWEST = re.compile(rf"\b(?:latest|newest|most\s+recent(?:ly)?)\s+(?:{FIELD}\s+){{0,2}}(?:{DOC}|published)\b", re.I)
# A market question that says when: prefer what was published then.
RECENT = re.compile(r"\b(?:today|this\s+morning|yesterday|(?:this|past)\s+week)\b", re.I)
# A follow-up on the same report: "what else does it say?", "does the report mention oil?"
SAME = re.compile(r"\b(?:that|this|the|same)\s+(?:report|publication|issue)s?\b|\b(?:does|did|do)\s+(?:it|they)\s+(?:also\s+)?"
                  r"(?:say|mention|cover|expect|flag|discuss)\b|\b(?:what|anything)\s+else\b", re.I)

# Words that say what kind of answer is wanted, not what it should be about.
GENERIC = set("""a about above after all also am an and any anything are as at available be been being best between brief
briefing briefly but by call came can client clients come comment commentary comments content contents could cover
covered covers daily dailies day did discuss discussed do does done driver drivers edition else everything expect
expectation expectations expected expecting expects explain fill find flag flagged focus for forecast forecasts found
from general get give given go going good got had has have hear hello help here hi highlight highlighted highlights
house how i if important in including info information interesting into is issue issues it its just key know last
latest let like list look looking main major make me mention mentioned mentions might month more morning most much
need new newest news next note notes now ocbc of off ok okay on one only or other our out outlook over overview
pick please point points project projected put puts projects publication publications publish published quick rationale
read reading recap recent recently release released releases report reported reporting reports research rest
risk risks roundup run said salesperson say saying says scenario scenarios section see seen sees send share should
show some something stance story summaries summarise summarised summarize summary takeaway takeaways talk talking
team tell than thanks that the their them themes theme there these they thing things think thinking thinks this those
through to today told tonight too top topic topics up update updates us use view views want wants was watch
watching we week weekly weeks well were what whats when where whether which who why will with would write written
wrote year yes yesterday you your
affect affected affects bearish better big bigger biggest bullish cause caused causes change changed changes changing
compare compared concern concerned concerns condition conditions current currently difference different drive driven
drives driving effect effects end environment factor factors fall falling fit happen happened happening happens high
higher identified identify impact impacts implication implications increase influence interact large larger level
levels likely long low lower mean means medium move moved movement movements moves moving near negative outlooks
picture position positive possible potential price prices reason reasons respond response rise rising short side
situation small stronger strong support supporting take takes taking term terms together trend trends weak weaker
worry worse anticipate anticipated anticipates believe believes feel opinion opinions predict predicted prediction
predictions question questions answer answers guess maybe really bit lot quite even still yet ever
date dated dates titled called named copy version text bullet bullets short sentence sentences paragraph line lines
jan january feb february mar march apr april may jun june jul july aug august sep sept september oct october nov
november dec december""".split() + list(WEEKDAYS))
# A desk's own name isn't a word to look up either; it decides which desk answers.
DESK_WORDS = set("""fx currency currencies rate rates macro economic economics economy credit equity equities
commodity commodities esg sustainability market markets desk global treasury bond bonds stock stocks""".split())


@dataclass
class Asked:
    """What find() read: the reports, and what to look for in them."""
    only: bool
    topic: str = ""                         # the question without the report name and dates
    words: list[str] = field(default_factory=list)
    report: str | None = None
    start: date | None = None
    end: date | None = None
    newest: bool = False                    # "the latest report": whatever was published last

    @property
    def desk(self) -> str | None:
        return REPORT_DESKS.get(self.report or "")

    def wire(self) -> Publications:
        return Publications(only=self.only, report=self.report, start=self.start and self.start.isoformat(),
                            end=self.end and self.end.isoformat(), topic=self.words)

    def published(self) -> str:
        """ "published on 30 November 2026" / "published 23–29 November 2026" """
        if not self.start:
            return "published"
        return f"published {'on ' if self.start == self.end else ''}{fmt_range(self.start, self.end)}"


def content_words(text: str, limit: int = 12) -> list[str]:
    """The words a passage should contain to be about the question. "US" and other codes keep their capitals,
    so they are never confused with "us". A currency pair is one word ("USDSGD"). A long message has no single
    topic: []."""
    out: dict[str, str] = {}
    for pair in find_pairs(text):
        out[pair.lower()] = pair
        text = re.sub(rf"\b{pair[:3]}\s?[-/]?\s?{pair[3:]}\b", " ", text, flags=re.I)
    for w in re.findall(r"[A-Za-z][A-Za-z0-9&]*", re.sub(r"(?:'|’)s\b", "", text)):
        code = re.fullmatch(r"[A-Z]{2,5}", w) is not None
        if len(w) < 2 or (w.lower() in GENERIC | DESK_WORDS and not (code and w == "US")):
            continue
        out.setdefault(w.lower(), w)
    return list(out.values()) if len(out) <= limit else []


def dates(text: str, today: date) -> tuple[date, date] | None:
    """The publication dates a WHEN phrase means; None for a day that hasn't happened yet."""
    t = re.sub(r"\s+", " ", text).lower().strip()
    one = timedelta(days=1)
    monday, first = today - today.weekday() * one, today.replace(day=1)
    fixed = {"today": (today, today), "this morning": (today, today), "yesterday": (today - one, today - one),
             "this week": (monday, today), "last week": (monday - 7 * one, monday - one),
             "past week": (today - 6 * one, today), "this month": (first, today),
             "last month": ((first - one).replace(day=1), first - one)}
    if t in fixed:
        return fixed[t]
    for i, name in enumerate(WEEKDAYS):
        if t.endswith(name):
            back = (today.weekday() - i) % 7 or (7 if t.startswith("last ") else 0)
            return today - back * one, today - back * one
    month = re.search(r"[a-z]{3,}", re.sub(r"\d+(?:st|nd|rd|th)|\bof\b", "", t))
    day = re.search(r"\b(\d{1,2})(?!\d)", t)
    year = re.search(r"\b(20\d\d)\b", t)
    if not month or not day or month.group(0)[:3] not in MONTHS:
        return None
    try:
        d = date(int(year.group(1)) if year else today.year, MONTHS[month.group(0)[:3]], int(day.group(1)))
    except ValueError:
        return None
    return (d, d) if d <= today else None


def _name_re(name: str) -> re.Pattern:
    """Names that say how often a report comes out ("FX Weekly") are unmistakable. The others are also
    everyday topics ("the FX outlook"), so they count only with "report" after them."""
    body = r"[\s\-–]+".join(re.escape(w) for w in re.findall(r"[A-Za-z0-9]+", name))
    periodic = re.search(r"\b(?:daily|weekly|week|monthly|focus)\b", name, re.I)
    return re.compile(rf"\b{body}s?\b" + ("" if periodic else r"\s+(?:reports?|notes?)\b"), re.I)


NAMES = [(n, _name_re(n)) for n in sorted(REPORT_DESKS, key=len, reverse=True)]


def _report_dates(q: str, start: int, end: int, today: date):
    """(dates, span) for a date that belongs to the report named at q[start:end]."""
    before, after = q[:start], q[end:]
    m = re.search(rf"\b({WHEN}){_POSS}\s+(?:(?:latest|new|ocbc(?:'s|’s)?)\s+)*$", before, re.I)
    if m:
        return dates(m.group(1), today), m.span(1)
    m = re.match(rf"\s*(?:report|note|issue|edition)?[\s,:(–-]*(?:(?:that\s+)?(?:was|is)\s+)?(?:(?:published|released|"
                 rf"issued|dated|out|from|of|for|say|says|said)\s+)?(?:on\s+)?({WHEN})\b", after, re.I)
    if m:
        return dates(m.group(1), today), (end + m.start(1), end + m.end(1))
    m = re.match(rf"\W*(?:on|from|for)\s+({WHEN})\b", q, re.I)                     # "On 27 November, what did ..."
    if m:
        return dates(m.group(1), today), m.span(1)
    m = re.search(rf"\bdid\b.*?\b({WHEN})\W*$", q, re.I | re.S)                    # "what did ... say about oil on Friday?"
    if m:
        return dates(m.group(1), today), m.span(1)
    return None, None


def _cut(q: str, *spans) -> str:
    out = list(q)
    for span in spans:
        if span:
            out[span[0]:span[1]] = " " * (span[1] - span[0])
    text = re.sub(r"(?<=\s)(?:'s|’s)(?=\s)", " ", "".join(out))
    return re.sub(r"\s+", " ", text).strip()


def _published_dates(q: str, today: date):
    """(dates, span) when the question asks what was published when, without naming a report."""
    for rx in (WHEN_DOC, DOC_WHEN):
        for m in rx.finditer(q):
            lead = re.findall(r"[a-z\-]+", q[:m.start()].lower())[-1:]
            if rx is DOC_WHEN and lead and lead[0] in NOT_OURS:
                continue
            got = dates(m.group("when"), today)
            if got:
                return got, m.span("when")
    cue = next((m for rx in PUBLISHED for m in [rx.search(q)] if m), None)
    if cue is None and OCBC_RE.search(q):
        cue = NEW_RE.search(q)
    if cue:
        found = [(m, dates(m.group(0), today)) for m in re.finditer(rf"\b{WHEN}\b", q, re.I)]
        found = [(m, d) for m, d in found if d]
        later = [f for f in found if f[0].start() >= cue.end()]
        if later or found:
            m, got = later[0] if later else found[-1]
            return got, m.span()
    return None, None


def find(question: str, today: date | None = None, previous: dict | None = None) -> Asked | None:
    """What the question says about reports and publication dates, or None when it says nothing."""
    q, today = question.strip(), today or today_sgt()
    for name, rx in NAMES:
        m = rx.search(q)
        if m:
            got, span = _report_dates(q, m.start(), m.end(), today)
            topic = _cut(q, m.span(), span)
            return Asked(True, topic, content_words(topic), name, *(got or (None, None)))
    got, span = _published_dates(q, today)
    if got:
        topic = _cut(q, span)
        return Asked(True, topic, content_words(topic), None, *got)
    words = content_words(q)
    if NEWEST.search(q) and not words and len(q) < 200 and not DESK_WORDS & set(re.findall(r"[a-z]+", q.lower())):
        return Asked(True, q, [], newest=True)
    last = (previous or {}).get("publications") or {}
    if last.get("only") and SAME.search(q):
        return Asked(True, q, words, last.get("report"), *(date.fromisoformat(last[k]) if last.get(k) else None
                                                           for k in ("start", "end")))
    m = RECENT.search(q)
    if m:
        got = dates(m.group(0), today)
        return Asked(False, q, content_words(_cut(q, m.span())), None, *got)
    return None


def about_reports(question: str) -> bool:
    asked = find(question)
    return bool(asked and asked.only)


def newest_day(published: dict[str, dict]) -> date | None:
    last = max((d for desk in published.values() for d in desk["days"]), default=None)
    return date.fromisoformat(last) if last else None


def newest_issue(asked: Asked, published: dict[str, dict]) -> Asked:
    """"The latest report": everything published on the newest date in the library."""
    last = newest_day(published)
    return replace(asked, start=last, end=last) if asked.newest and last else asked


def desks(asked: Asked, published: dict[str, dict], whole: bool = False) -> list[str]:
    """The desks with anything published on those dates; whole=True: the desks that between them hold every
    report published then in full, most reports first. `published` holds dates and counts only."""
    start, end = (asked.start or date.min).isoformat(), (asked.end or date.max).isoformat()
    if not whole:
        return [desk for desk, v in published.items() if any(start <= d <= end for d in v["days"])]
    n = {desk: sum(k for d, k in v["reports"].items() if start <= d <= end) for desk, v in published.items()}
    return [desk for desk in sorted(n, key=lambda d: -n[d]) if n[desk]]


def settle(asked: Asked, responses: list[SpecialistResponse], topical: bool,
           published: dict[str, dict]) -> tuple[list[SpecialistResponse], str | None, bool]:
    """After the desks have read the reports: (the responses to use, a note saying anything the reader must
    know about which reports were used, whether to search all the research instead).

    The note is worked out here from dates and titles. An older issue is never passed off as the one asked for."""
    got = [r for r in responses if r.findings or r.forecasts]
    if not got and any(r.status == "error" for r in responses):
        return responses, None, False
    seen = sorted({d.publication_date for r in responses for d in r.reports if d.publication_date})
    newest = fmt_range(*[date.fromisoformat(seen[-1])] * 2) if seen else None
    older = bool(asked.report and asked.start and seen
                 and not any(asked.start.isoformat() <= d <= asked.end.isoformat() for d in seen))
    if not seen:
        name = asked.report or "OCBC research"
        missing = f"No {name} {asked.published()} is in the research library" if asked.start else \
            f"No {name} is in the research library"
        if topical:
            return [], f"{missing}, so here is the latest OCBC research on that.", True
        last = newest_day(published)
        tail = f" The newest research there was published on {fmt_range(last, last)}." if last else ""
        return [], f"{missing}.{tail}", False
    if older:
        where = f"the latest one, published on {newest}"
        lead = f"No {asked.report} {asked.published()} is in the research library. "
    else:
        where = (f"the research {asked.published()}" if not asked.report else
                 f"the {asked.report} published on {newest}" if len(seen) == 1 else
                 f"the {asked.report} reports {asked.published()}")
        lead = ""
    about = [r for r in got if r.on_topic is not False]
    if about:
        return about, (f"{lead}This answer uses {where}." if older else None), False
    if topical or not got:
        tail = "so here is the latest OCBC research on it." if topical else "so there is nothing to show."
        return [], f"{lead}I couldn't find anything on that in {where}, {tail}", topical
    return got, f"{lead}I couldn't find anything on that in {where}, so here are the main points instead.", False


def anywhere(words: list[str], window: tuple[str, str]) -> dict:
    """Look the question's own words up in everything published in the window."""
    return Publications(only=True, start=window[0], end=window[1], topic=words).model_dump()


def _mentions(text: str, words: list[str]) -> bool:
    return any(re.search(rf"(?<![a-z]){re.escape(w.lower().rstrip('s'))}", text.lower()) for w in words)


def add_found(responses: list[SpecialistResponse], extra: list[SpecialistResponse], words: list[str],
              terms: list[str]) -> list[SpecialistResponse]:
    """Add the passages found by looking up the question's own words. Desks whose passages never cover what was
    asked give way to them, and once there are a few, so do single passages that don't mention it at all
    (in the question's words or the research's own terms). Forecasts always stay."""
    extra = [r for r in extra if r.on_topic and r.findings]
    if not extra:
        return responses
    kept = [r for r in responses if r.on_topic is not False or r.forecasts or r.status == "error"]
    if sum(len(r.findings) for r in extra) >= 3:
        for r in kept:
            r.findings = [f for f in r.findings if f.kind == "data_point" or _mentions(f.statement, words + terms)]
            used = {i for f in r.findings for i in f.evidence_ids} | {f.evidence_id for f in r.forecasts}
            r.evidence = [e for e in r.evidence if e.evidence_id in used]
        kept = [r for r in kept if r.findings or r.forecasts or r.status == "error"]
    for x in extra:
        same = next((r for r in kept if r.specialist == x.specialist), None)
        if same is None:
            kept.append(x)
            continue
        if not same.findings:
            same.coverage = [c for c in same.coverage if c.status != "no_relevant_information"]
        have, ids = {f.statement for f in same.findings}, {e.evidence_id for e in same.evidence}
        same.findings = [f for f in x.findings if f.statement not in have] + same.findings
        same.evidence += [e for e in x.evidence if e.evidence_id not in ids]
    return kept


# How the summary is written when the question is about reports (added to the request, not to the standing rules).
GUIDE = ("This question is about particular OCBC reports rather than one market, so this replaces the usual order. All "
         "the evidence comes from those reports. If the question asks for something specific, answer just that. "
         "Otherwise open by naming the report (or reports) and publication date, then give the main points: OCBC's own "
         "views first, then the key developments reported. Present reported news as news, never as our house view.")
GUIDE_ELSEWHERE = ("The evidence below is the latest OCBC research on the topic. It does NOT come from the report or date "
                   "the question mentions, so never say or imply that it does.")
