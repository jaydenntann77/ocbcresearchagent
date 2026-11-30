"""Questions about reports and publication dates, and looking up a question's own words.

* "today's Daily Treasury Outlook" / "what did OCBC publish on Friday?": only those reports are used;
* "... today" / "... this week" on a market question: recent reports are preferred, nothing is left out;
* "next week", "next year", event dates, topics that sound like report names and a plain "latest": unchanged;
* a report or date that isn't in the library is said plainly; an older issue is never passed off as it;
* a question that names no instrument also has its own words looked up, newest first.

The reports used here are made up (a tiny collection built in a temporary folder)."""
import json
import sqlite3
from datetime import date

import pytest

from app.common.schemas import CorpusConstraints, Publications, ReportRef, SpecialistResponse, SpecialistTask
from app.ingestion.indexer import COLLECTION_SCHEMA
from app.orchestrator import planner, publications, router
from app.research.collections import CollectionHandle
from app.research.specialists import Specialist, _has_word, report_sentences, topic_share

T = date(2026, 11, 30)  # a Monday
WIN = ("2026-11-01", "2026-11-30")


def span(a, b=None):
    return date(2026, *a), date(2026, *(b or a))


# ------------------------------------------------------------------ reading the question
@pytest.mark.parametrize("q", [
    "What is OCBC's latest USD/SGD forecast into 2027?",
    "What does the latest available research say about USD/SGD through 2027?",
    "What are the main risks identified in the latest credit research?",
    "What is OCBC's latest view on JPY and the BoJ?",
    "Summarize OCBC's published view on SGD interest rates.",
    "Could you send OCBC's latest view on SORA? Our swap matures next week and the board wants to decide.",
    "What does OCBC expect from the 9 December FOMC?",
    "What will happen to SGD rates next week?",
    "What is OCBC's FX outlook?",                      # a topic, not the FX Outlook report
    "What is OCBC's global outlook for next year?",
    "What has OCBC published on gold?",
    "USD-SGD forecast for Dec 27",
    "What was in my call report on Friday?",
])
def test_other_questions_are_not_about_publications(q):
    assert publications.find(q, T) is None


@pytest.mark.parametrize("q,report,dates", [
    ("What does today's Daily Treasury Outlook say?", "Daily Treasury Outlook", span((11, 30))),
    ("what does the daily treasury outlook say about indonesia", "Daily Treasury Outlook", None),
    ("What did the Daily Treasury Outlook say on 27 November?", "Daily Treasury Outlook", span((11, 27))),
    ("On 26 Nov, what did the Daily Market Outlook say about INR?", "Daily Market Outlook", span((11, 26))),
    ("Key points from Friday's Daily Treasury Outlook?", "Daily Treasury Outlook", span((11, 27))),
    ("What's in last week's Weekly Macro Views?", "Weekly Macro View", span((11, 23), (11, 29))),
    ("Summarise the latest FX Weekly", "FX Weekly", None),
    ("Main points of OCBC's Daily Treasury Outlook dated 30 Nov 2026 (FX, rates, macro)", "Daily Treasury Outlook",
     span((11, 30))),
    ("Daily Treasury Outlook, 27 Nov 2026: key points", "Daily Treasury Outlook", span((11, 27))),
    ("What does the FX Outlook report say about the yen?", "FX Outlook", None),
    ("What did OCBC publish today?", None, span((11, 30))),
    ("What did OCBC publish on November 27, 2026 about credit?", None, span((11, 27))),
    ("What did OCBC put out on Friday?", None, span((11, 27))),
    ("What are the key points in this morning's research?", None, span((11, 30))),
    ("What was in last week's credit reports?", None, span((11, 23), (11, 29))),
    ("What did OCBC say about oil yesterday?", None, span((11, 29))),
    ("What did OCBC publish last month?", None, span((10, 1), (10, 31))),
])
def test_questions_about_the_reports_themselves(q, report, dates):
    a = publications.find(q, T)
    assert a.only and a.report == report and ((a.start, a.end) if a.start else None) == dates


@pytest.mark.parametrize("q", ["What does OCBC expect from the RBI this week?", "How does OCBC see today's jobs report?",
                               "What should clients watch in this week's CPI report?",
                               "What is OCBC's view on USD/SGD today?"])
def test_market_questions_that_say_when_only_prefer_recent_reports(q):
    a = publications.find(q, T)
    assert a.only is False and (a.start, a.end) == span((11, 30))


def test_dates_that_have_not_happened_are_not_publication_dates():
    assert publications.dates("9 December", T) is None and publications.dates("31 November", T) is None
    assert publications.dates("Monday", T) == span((11, 30)) and publications.dates("last Monday", T) == span((11, 23))


def test_what_is_left_to_look_for():
    w = publications.content_words
    assert w("What does today's report say about France's rating?") == ["France", "rating"]
    assert w("What does OCBC expect for US nonfarm payrolls?") == ["US", "nonfarm", "payrolls"]
    assert w("give us the main points") == []                         # "us" is not the US
    assert w("OCBC's view on USD/SGD") == ["USDSGD"] and w("What is OCBC's take on Nvidia?") == ["Nvidia"]
    assert w("SORA fixings have been running high and our loan interest moves with them, the board wants to decide "
             "how much to re-fix before the swap matures and the treasurer asked Ryan") == []   # a message, not a topic


def test_dates_and_layout_words_are_not_a_topic():
    for q in ("Main points of OCBC's Daily Treasury Outlook dated 30 Nov 2026 (FX, rates, macro)",
              "Daily Treasury Outlook, 27 Nov 2026: key points", "Summarise Friday's research in 3 bullet points"):
        assert publications.find(q, T).words == []


def test_a_named_report_answers_a_general_question_itself():
    def general(q):
        return planner.plan_reports(q, publications.find(q, T), PUBLISHED, WIN)[1]
    assert general("What does today's Daily Treasury Outlook say about inflation?") is None
    assert general("What does today's Daily Treasury Outlook say about USD/SGD?").instruments == ["USDSGD"]
    assert general("What did OCBC publish today about inflation?").specialists == ["macro"]


def test_follow_up_stays_on_the_same_report():
    first = publications.find("What does today's Daily Treasury Outlook say?", T)
    plan, _ = planner.plan_reports("q", first, PUBLISHED, WIN)
    again = publications.find("What else does it say about Indonesia?", T, plan.to_state())
    assert again.only and again.report == first.report and again.words == ["Indonesia"]
    assert publications.find("What else is happening in Indonesia?", T) is None


def test_about_ocbc_itself_is_not_a_request_for_its_view():
    assert publications.ASKS_VIEW.search("What does OCBC say about the Spanish election?")
    assert not publications.ASKS_VIEW.search("What products does OCBC sell?")


# ------------------------------------------------------------------ routing and desks
PUBLISHED = {"fx": {"days": ["2026-11-23", "2026-11-27"], "reports": {"2026-11-23": 1, "2026-11-27": 1}},
             "rates": {"days": ["2026-11-27", "2026-11-30"], "reports": {}},
             "macro": {"days": ["2026-11-27", "2026-11-30"], "reports": {"2026-11-27": 2, "2026-11-30": 1}},
             "credit": {"days": ["2026-11-27"], "reports": {"2026-11-27": 1}}, "equities": {"days": [], "reports": {}}}


def desks(q):
    return planner.plan_reports(q, publications.find(q, T), PUBLISHED, WIN)[0].specialists


def test_the_report_name_does_not_decide_the_topic():
    assert "rates" in planner.plan_request("What does today's Daily Treasury Outlook say?", None, WIN).specialists
    assert desks("What does today's Daily Treasury Outlook say?") == ["macro"]      # not a question about yields
    assert desks("Summarise the latest FX Weekly") == ["fx"]


def test_desks_for_a_date_cover_every_report_published_then():
    assert desks("What did OCBC publish today?") == ["macro"]
    assert set(desks("What did OCBC publish on Friday?")) == {"macro", "fx", "credit"}
    assert desks("What did OCBC publish on Friday about credit?") == ["credit"]


def test_a_reports_forecast_is_part_of_what_it_says():
    q = "What does the FX Weekly say about USD/SGD?"
    plan, general = planner.plan_reports(q, publications.find(q, T), PUBLISHED, WIN)
    assert plan.specialists == ["fx"] and plan.info_types[0] == "forecast" and general.specialists == ["fx"]
    assert "forecast" not in general.info_types


def test_routing():
    assert router.choose("What did OCBC publish today?", last_mode="agent") == "research"
    assert router.choose("Brief me on today's Daily Treasury Outlook") == "research"
    assert router.choose("Brief me on Harbourline Logistics before my meeting") == "agent"
    assert router.choose("Draft an email to Amy on today's Daily Treasury Outlook", client_matched=True) == "agent"


# ------------------------------------------------------------------ saying which reports were used
def reply(desk="macro", reports=(), on_topic=None, finding=True, status="ok"):
    f = [{"finding_id": "x", "kind": "rationale", "statement": f"{desk} view on tariffs and exports.",
          "statement_mode": "verbatim", "evidence_ids": ["E"]}] if finding else []
    return SpecialistResponse(task_id="t", specialist=desk, status=status, findings=f, on_topic=on_topic,
                              reports=[ReportRef(title="r", publication_date=d) for d in reports])


def settle(q, *responses, topical=False):
    return publications.settle(publications.find(q, T), list(responses), topical, PUBLISHED)


def test_an_older_issue_is_never_passed_off_as_the_one_asked_for():
    used, note, elsewhere = settle("What does this week's FX Weekly say?", reply("fx", ["2026-11-23"]))
    assert used and not elsewhere
    assert note == ("No FX Weekly published on 30 November 2026 is in the research library. This answer uses the latest "
                    "one, published on 23 November 2026.")
    assert settle("Summarise the latest FX Weekly", reply("fx", ["2026-11-23"]))[1] is None


def test_nothing_published_then():
    used, note, elsewhere = settle("What did OCBC publish on 28 November?", reply(finding=False))
    assert (used, elsewhere) == ([], False)
    assert note == ("No OCBC research published on 28 November 2026 is in the research library. The newest research there "
                    "was published on 30 November 2026.")


def test_a_topic_the_reports_do_not_cover():
    off = reply("macro", ["2026-11-30"], on_topic=False)
    used, note, elsewhere = settle("What did OCBC publish today on USD/SGD?", off, topical=True)
    assert (used, elsewhere) == ([], True) and "couldn't find anything on that" in note
    used, note, elsewhere = settle("What does today's Daily Treasury Outlook say about Argentina?", off)
    assert used == [off] and not elsewhere and "main points instead" in note
    # one desk covers it: the others' main points are left out
    on = reply("fx", ["2026-11-30"], on_topic=True)
    assert settle("What did OCBC publish today on USD/SGD?", off, on, topical=True) == ([on], None, False)


def test_a_failed_search_is_not_reported_as_missing_research():
    failed = reply(finding=False, status="error")
    assert settle("What did OCBC publish today?", failed) == ([failed], None, False)


def test_looked_up_passages_replace_only_what_misses_the_topic():
    found = reply("macro", on_topic=True)
    off, on = reply("rates", on_topic=False), reply("fx", on_topic=True)
    assert publications.add_found([off, on], [found], ["tariffs"], []) == [on, found]
    assert publications.add_found([off], [reply("macro", on_topic=False)], ["tariffs"], []) == [off]   # nothing found


# ------------------------------------------------------------------ reading the reports (a made-up library)
DAILY = "Daily Treasury Outlook"
CHUNKS = [  # title, date, page, kind, text
    (f"{DAILY} (30 Nov 2026)", "2026-11-30", 1, "prose",
     "Markets were steady on Friday as investors waited for the week's data releases and events. Ministers in Ruritania "
     "said repairs to the pipeline would be “slow and costly for the whole region.” The week's main events "
     "include the Ruritania central bank decision and the Freedonia payrolls report. We expect the RCB to raise its "
     "policy rate by 25bp, while payrolls are expected to increase by 90k. It will also be a busy week for inflation "
     "releases across the region, with five reports due."),
    (f"{DAILY} (30 Nov 2026)", "2026-11-30", 2, "prose",
     "The ringgit was little changed against its peers after the trade figures came out. Growth in Freedonia is "
     "projected at 5.2% next year by its statistics office, which raised its estimate."),
    (f"{DAILY} (30 Nov 2026)", "2026-11-30", 2, "table",
     "By Global Markets | 30 November 2026 Key Market Movements | Index Value Change ions ted ding er of policy the "
     "broken words of a table that was never meant to be read as a sentence at all."),
    (f"{DAILY} (30 Nov 2026)", "2026-11-30", 3, "prose",
     "Disclaimers This report is solely for information purposes and general circulation only. We expect you to read "
     "the whole of this notice before relying on anything that is said in this report."),
    (f"{DAILY} (27 Nov 2026)", "2026-11-27", 1, "prose",
     "We expect the RCB to keep its policy rate unchanged for now, although the risks are rising. Payrolls in "
     "Freedonia could slow, which would support our view that growth will soften."),
    ("FX Weekly: Steady For Now", "2026-11-23", 1, "prose",
     "We expect the dollar to stay firm into year end as growth in other economies remains uneven. A broader decline "
     "is more likely in the second half of next year, in our view, as growth slows."),
]


@pytest.fixture
def desk(tmp_path):
    path = tmp_path / "macro.db"
    conn = sqlite3.connect(path)
    conn.executescript(COLLECTION_SCHEMA)
    conn.execute("INSERT INTO meta VALUES ('documents', '3')")
    for n, (title, day, page, kind, text) in enumerate(CHUNKS):
        conn.execute("INSERT INTO chunks VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (f"c{n}", f"doc-{title}", page, None, "Highlights", kind, text, None, n, 0, title, day, "high",
                      "report", "https://www.ocbc.com/x.pdf", None))
        conn.execute("INSERT INTO chunks_fts VALUES (?,?,?,?,?)", (f"c{n}", text, "", title, "Highlights"))
    conn.commit()
    conn.close()
    handle = CollectionHandle("macro", path)

    class Registry:
        def grant(self, name):
            return [handle]

    class Status:
        def problems_for(self, name):
            return {"inaccessible": [], "extraction_failed": [], "sections_failed": []}

    yield Specialist("macro", Registry(), Status()), handle
    handle.close()


def ask(desk, pub, info=("rationale", "risks"), terms=()):
    return desk[0].run(SpecialistTask(
        task_id="t", specialist="macro", original_question="q", objective="o", info_types=list(info),
        corpus=CorpusConstraints(window_start=WIN[0], window_end=WIN[1]), search_terms=list(terms),
        publications=Publications(**pub)))


TODAY = {"only": True, "start": "2026-11-30", "end": "2026-11-30"}


def test_reports_are_found_by_name_and_date(desk):
    h = desk[1]
    titles = lambda *a: [c["title"] for c in h.published(*a)]                          # noqa: E731
    assert set(titles(DAILY)) == {f"{DAILY} (30 Nov 2026)"}                            # the newest issue
    assert set(titles(DAILY, "2026-11-23", "2026-11-29")) == {f"{DAILY} (27 Nov 2026)"}
    assert len(set(titles(None, "2026-11-01", "2026-11-30"))) == 3
    assert titles("FX Weekly", "2026-11-30", "2026-11-30") == [] and titles("No Such Report") == []
    assert not any("solely for information" in c["text"] for c in h.published(DAILY))


def test_main_points_are_real_sentences_from_those_reports_only(desk):
    r = ask(desk, TODAY)
    said = [f.statement for f in r.findings]
    assert {e.publication_date for e in r.evidence} == {"2026-11-30"} and r.on_topic is None
    assert [x.title for x in r.reports] == [f"{DAILY} (30 Nov 2026)"]
    assert any(s.startswith("We expect the RCB") for s in said) and any("5.2%" in s for s in said)   # view and fact
    assert not any("|" in s or "broken words" in s or "this notice" in s for s in said)
    assert next(f for f in r.findings if "5.2%" in f.statement).kind == "commentary"                 # news, not a view
    assert all(f.statement in next(c for c in CHUNKS if f.statement in c[4])[4] for f in r.findings)  # word for word


def test_a_topic_inside_a_report(desk):
    r = ask(desk, TODAY | {"topic": ["payrolls"]})
    said = [f.statement for f in r.findings]
    assert r.on_topic and all("ayrolls" in s or s.startswith(("It will also", "We expect")) for s in said)
    assert any(s.startswith("The week's main events include") for s in said)    # split after the closing quote
    assert ask(desk, TODAY | {"topic": ["Argentina"]}).on_topic is False
    # the report uses the short name of what was asked; other codes that go with the topic don't count
    short = ask(desk, TODAY | {"topic": ["Ruritanian", "Crown", "Bank"]}, terms=["RCB", "GDP"])
    assert short.on_topic and any("RCB" in f.statement for f in short.findings)
    assert ask(desk, TODAY | {"topic": ["USDSGD"]}, terms=["RCB", "SGD"]).on_topic is False


def test_missing_issue_falls_back_to_the_newest_and_says_its_date(desk):
    r = ask(desk, {"only": True, "report": "FX Weekly", "start": "2026-11-30", "end": "2026-11-30"})
    assert r.findings and [x.publication_date for x in r.reports] == ["2026-11-23"]
    none = ask(desk, {"only": True, "start": "2026-11-28", "end": "2026-11-28"})
    assert none.status == "no_evidence" and none.reports == [] and none.findings == []


def test_looking_up_words_puts_the_newest_report_first(desk):
    r = ask(desk, publications.anywhere(["payrolls", "Freedonia"], WIN))
    assert r.on_topic and r.evidence[0].publication_date == "2026-11-30"


def test_preferring_recent_reports_leaves_the_rest_in(desk):
    r = ask(desk, {"only": False, "start": "2026-11-30", "end": "2026-11-30", "topic": ["RCB"]})
    dates = {e.publication_date for e in r.evidence}
    assert r.on_topic and "2026-11-30" in dates and len(dates) > 1


def test_word_matching():
    assert _has_word("the Malaysian ringgit", "Malaysia") and _has_word("USD-SGD eased", "USDSGD")
    assert _has_word("USDJPY near 160", "yen") and not _has_word("it gave us more", "US")
    assert not _has_word("USD was firm", "USDSGD")
    assert topic_share("France was downgraded", {"France": 8.0, "take": 5.0}) > 0.5 > \
        topic_share("they take a view", {"France": 8.0, "take": 5.0})
    two = report_sentences("They noted that repairs would take time and “affect overall supply availability.” "
                           "The week's main events include a decision and a report.")
    assert len(two) == 2 and two[1].startswith("The week's main events")


def test_names_count_double_and_rare_words_count_more(desk):
    w = desk[1].rarity(["Ruritania", "growth", "pipeline"])
    assert w["Ruritania"] > w["pipeline"] > w["growth"]


def test_the_wire_format_carries_only_what_is_needed():
    wire = publications.find("What does today's Daily Treasury Outlook say about France?", T).wire().model_dump()
    assert json.loads(json.dumps(wire)) == {"only": True, "report": DAILY, "start": "2026-11-30", "end": "2026-11-30",
                                            "topic": ["France"]}
