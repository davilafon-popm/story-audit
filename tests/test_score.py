import importlib.util
import json
import subprocess
import sys

import pytest

from conftest import ROOT

AUDIT = ROOT
SCORE = AUDIT / "scripts" / "score.py"


def _load_score():
    spec = importlib.util.spec_from_file_location("score", SCORE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MOD = _load_score()
score, compare, summary = MOD.score, MOD.compare, MOD.summary


def test_clean_story_scores_100_and_passes():
    r = score({"story": "ABC-1", "criteria_count": 10, "findings": []})
    assert r["score"] == 100 and r["passes"]


def test_density_normalization():
    one_fix = [{"id": "F1", "severity": "fix", "check": "Q-06"}]
    assert score({"criteria_count": 20, "findings": one_fix})["score"] == 96
    assert score({"criteria_count": 5, "findings": [{"id": "F1", "severity": "blocks"}]})["score"] == 50
    assert score({"criteria_count": 2, "findings": one_fix})["score"] == 84  # minimum size 5


def test_root_cause_counts_once_with_highest_severity():
    r = score({"criteria_count": 10, "findings": [
        {"id": "F1", "severity": "fix", "root_cause": "RC1"},
        {"id": "F2", "severity": "blocks", "root_cause": "RC1"},
        {"id": "F3", "severity": "fix", "root_cause": "RC1"}]})
    assert r["root_causes"] == {"blocks": 1, "fix": 0, "suggestion": 0}
    assert r["score"] == 75 and not r["passes"]


def test_long_story_with_many_findings_does_not_saturate():
    findings = [{"id": f"B{i}", "severity": "blocks", "root_cause": f"B{i}"} for i in range(3)]
    findings += [{"id": f"F{i}", "severity": "fix", "root_cause": f"F{i}"} for i in range(10)]
    r = score({"criteria_count": 20, "findings": findings})
    assert 0 < r["score"] < 100


def test_low_confidence_and_rejected_do_not_count():
    r = score({"criteria_count": 10, "findings": [
        {"id": "F1", "severity": "blocks", "confidence": "low"},
        {"id": "F2", "severity": "fix", "confidence": "high", "decision": "rejected"},
    ]})
    assert r["score"] == 100 and r["passes"]
    assert r["to_check"] == ["F1"] and r["rejected"] == 1


def test_unknown_severity_is_an_error():
    with pytest.raises(ValueError):
        score({"findings": [{"id": "F1", "severity": "critical"}]})


def test_compare_repeatability():
    a = {"story": "ABC-1", "findings": [
        {"check": "Q-08", "criterion": "6, 8", "severity": "blocks"},
        {"check": "Q-06", "criterion": "2", "severity": "fix"}],
         "qa": [{"qa_item": "Q1", "point": 1, "category": "rule-not-cited"},
                {"qa_item": "Q1", "point": 2, "category": "development"}]}
    b = {"story": "ABC-1", "findings": [
        {"check": "Q-08", "criterion": "8,6", "severity": "blocks"}],
         "qa": [{"qa_item": "Q1", "point": 1, "category": "rule-not-cited"},
                {"qa_item": "Q1", "point": 2, "category": "story-gap"}]}
    r = compare(a, b)
    assert r["blocking_agreement"] == 1.0
    assert r["all_findings_agreement"] == 0.5
    assert r["qa_agreement"] == 0.5 and len(r["qa_disagreements"]) == 1


def test_summary_uses_latest_record_and_qa_weights(tmp_path):
    d = tmp_path / "main" / "ABC-1"
    d.mkdir(parents=True)
    (d / "2026-12-01-1.json").write_text(json.dumps({"story": "ABC-1", "criteria_count": 5,
        "findings": [{"severity": "blocks", "decision": "accepted"}], "qa": []}))
    (d / "2026-12-05-1.json").write_text(json.dumps({"story": "ABC-1", "criteria_count": 5,
        "findings": [{"severity": "fix", "decision": "accepted"}, {"severity": "fix", "decision": "rejected"}],
        "qa": [{"qa_item": "Q", "point": 1, "category": "story-gap"},
               {"qa_item": "Q", "point": 2, "category": "rule-not-cited"},
               {"qa_item": "Q", "point": 3, "category": "development"},
               {"qa_item": "Q", "point": 4, "category": "environment"}]}))
    r = summary(tmp_path)
    assert r["stories"] == 1 and r["passing"] == 1
    assert r["qa_due_to_stories"] == round(1.5 / 4, 2)
    assert r["acceptance_rate"] == 0.5


def test_cli_prints_json(tmp_path):
    f = tmp_path / "f.json"
    f.write_text(json.dumps({"story": "ABC-2", "criteria_count": 20, "findings": [{"id": "F1", "severity": "fix"}]}))
    out = subprocess.run([sys.executable, "-I", str(SCORE), str(f)], capture_output=True, text=True, check=True)
    assert json.loads(out.stdout)["score"] == 96


def test_catalog_ids_are_unique_and_cited_ids_exist():
    import re
    text = (AUDIT / "reference" / "check-catalog.md").read_text(encoding="utf-8")
    ids = re.findall(r"^\| (Q-\d{2}) \|", text, flags=re.M)
    assert len(ids) == len(set(ids))
    cited = set()
    for f in ROOT.rglob("*.md"):
        if ".git" not in f.parts:
            cited |= set(re.findall(r"Q-\d{2}", f.read_text(encoding="utf-8")))
    assert cited <= set(ids), sorted(cited - set(ids))



def _rec(story, run, findings):
    return {"record_version": 1, "story": story, "market": "m", "channel": "mobile", "run": run,
            "criteria_count": 10, "findings": findings}


def test_gates(tmp_path):
    import importlib.util
    import json
    import pathlib
    spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "score.py")
    sc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sc)
    f = {"id": "F1", "check": "Q-08", "criterion": "1", "severity": "blocks", "confidence": "high", "finding": "x"}
    for i in range(4):
        dec = [{**f, "id": f"F{j}", "check": f"Q-1{j}", "decision": "accepted"} for j in range(3)]
        (tmp_path / f"S{i}-1.json").write_text(json.dumps(_rec(f"S-{i}", "1", dec)))
        (tmp_path / f"S{i}-2.json").write_text(json.dumps(_rec(f"S-{i}", "2", dec)))
    g = sc.gates(tmp_path)
    assert g["repeat_pairs"] == 4 and g["gates"]["repeatability"]["ok"]
    assert g["gates"]["blocking_acceptance"]["value"] == 1.0
    assert not g["ready_for_active"]  # no decided non-blocking findings yet
    assert sc.main(["--check", str(tmp_path / "S0-1.json")]) == 0


def test_trend_groups_by_sprint(tmp_path):
    import importlib.util
    import json
    import pathlib
    spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "score.py")
    sc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sc)
    f = {"id": "F1", "check": "Q-08", "criterion": "1", "severity": "blocks", "confidence": "high", "finding": "x"}
    for i, sprint in enumerate(["Sprint 26", "Sprint 26", "Sprint 27"]):
        rec = {**_rec(f"S-{i}", "1", [f] if i == 0 else []), "sprint": sprint,
               "qa": [{"qa_item": "Q-1", "point": 1, "category": "story-gap" if i == 0 else "development"}]}
        (tmp_path / f"S{i}.json").write_text(json.dumps(rec))
    t = sc.trend(tmp_path)
    assert [r["sprint"] for r in t["rows"]] == ["Sprint 26", "Sprint 27"]
    assert t["rows"][0]["stories"] == 2 and t["rows"][0]["qa_due_to_stories"] == 0.5
    assert t["rows"][1]["qa_due_to_stories"] == 0.0
    html = sc.trend_html(t)
    assert html.startswith("<!DOCTYPE html>") and "<svg" in html
