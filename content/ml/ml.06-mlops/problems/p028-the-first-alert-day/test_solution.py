import numpy as np

from conftest import make_customers
from solution import Reference, drift_report, first_alert_day


def reports(month, **kw):
    ref_df, ref_scores, days = month
    ref = Reference(ref_df, ref_scores)
    return ref, [drift_report(ref, w, s, **kw) for w, s in days]


def test_no_false_alarm_in_the_stable_fortnight(month):
    _, reps = reports(month)
    flagged = [i + 1 for i, r in enumerate(reps[:14]) if r["status"] != "ok"]
    assert not flagged, f"Days {flagged} of the stable first 14 days were not 'ok'. Compare PSI against psi_alert with > (default 0.2) on windows of 500 rows."


def test_the_price_change_is_flagged_and_names_the_cause(month):
    _, reps = reports(month)
    assert [r["status"] for r in reps[14:]].count("DRIFT") >= 15, "From day 15 the spend is 25% higher: almost every day must be DRIFT."
    for r in reps[14:]:
        if r["status"] == "DRIFT":
            assert "monthly_spend" in r["alerts"], f"The alert list must name monthly_spend (PSI about 0.3-0.5); got {r['alerts']}."
            assert "support_tickets" not in r["alerts"] and "region" not in r["alerts"], f"Tickets and region did not change and must not alert; got {r['alerts']}."


def test_the_first_alert_day_is_15_to_17(month):
    _, reps = reports(month)
    day = first_alert_day([r["status"] for r in reps])
    assert day is not None and 15 <= day <= 17, f"Drift starts on day 15; two DRIFT days in a row should complete on day 16 (15 to 17 allowed); got {day}."


def test_the_report_keys_and_alerts_are_sorted(month):
    _, reps = reports(month)
    r = reps[20]
    assert set(r) == {"status", "n", "psi", "alerts", "score_psi"}, f"Return the keys status, n, psi, alerts, score_psi; got {sorted(r)}."
    assert set(r["psi"]) == {"tenure_months", "monthly_spend", "support_tickets", "plan", "region"} and r["n"] == 500, "psi has one entry per feature."
    assert r["alerts"] == sorted(r["alerts"]) and all(r["psi"][a] > 0.2 for a in r["alerts"]), "alerts are the sorted names with psi > psi_alert."
    assert isinstance(r["score_psi"], float), "score_psi is a float: psi_numeric(ref.scores, scores, ref.score_edges)."


def test_a_small_window_is_insufficient_not_an_alert(month):
    ref_df, ref_scores, days = month
    ref = Reference(ref_df, ref_scores)
    window, scores = days[20]                           # a drifted day...
    small = drift_report(ref, window.head(120), scores[:120])
    assert small == {"status": "insufficient data", "n": 120, "alerts": []}, f"A window below min_rows (300) is 'insufficient data' with no alerts, even on a drifted day; got {small}."
    assert drift_report(ref, window.head(120), scores[:120], min_rows=100)["status"] == "DRIFT", "min_rows is a parameter: with min_rows=100 the same 120 rows are analysed."


def test_psi_alert_is_a_threshold_parameter(month):
    ref_df, ref_scores, days = month
    ref = Reference(ref_df, ref_scores)
    window, scores = days[20]
    assert drift_report(ref, window, scores, psi_alert=5.0)["status"] == "ok", "With psi_alert=5 nothing alerts."
    assert drift_report(ref, window, scores, psi_alert=0.0)["status"] == "DRIFT", "With psi_alert=0 every feature with any difference alerts."


def test_first_alert_day_rule():
    assert first_alert_day(["ok", "DRIFT", "ok", "DRIFT", "DRIFT", "DRIFT"]) == 5, "Two DRIFT days in a row are first completed on day 5."
    assert first_alert_day(["DRIFT", "ok", "DRIFT", "ok"]) is None, "Isolated DRIFT days never complete a run of two."
    assert first_alert_day(["DRIFT", "insufficient data", "DRIFT"]) is None, "A day with insufficient data breaks the run; it is not a DRIFT day."
    assert first_alert_day(["ok", "DRIFT", "DRIFT", "DRIFT"], consecutive=3) == 4, "consecutive=3: the run is completed on day 4."
    assert first_alert_day(["ok", "ok", "DRIFT"], consecutive=1) == 3, "consecutive=1: the first DRIFT day."
    assert first_alert_day([]) is None, "No days, no alert."
