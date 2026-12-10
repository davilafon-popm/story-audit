"""Tests for the scripts shared by story-audit and story-verify."""
import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _mod(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


FINDINGS = """| Code | Lesson | Applies when | Status |
| --- | --- | --- | --- |
| L-X-001 | Name the service of every list | a list comes from a service | approved |
| L-X-002 | Avoid vague words | always | candidate |
"""
PATTERNS = """| Code | Pattern | Type | Owner | Status | Stories |
| --- | --- | --- | --- | --- | --- |
| P-X-001 | English titles on sheets | D-I18N | development | recurring | 3 |
| P-X-002 | Missing empty state | S-GAP | product-owner | candidate | 2 |
"""


def test_brief_has_do_guard_pending_and_passes_check():
    bb = _mod("build_brief")
    brief = bb.build("X", FINDINGS, PATTERNS, "test", "2026-12-09")
    assert "L-X-001" in brief and "L-X-002" not in brief.split("## Pending")[0]
    assert "P-X-001" in brief
    assert bb.check(brief) == []


def test_brief_is_deterministic():
    bb = _mod("build_brief")
    assert bb.build("X", FINDINGS, PATTERNS, "t", "2026-12-09") == bb.build("X", FINDINGS, PATTERNS, "t", "2026-12-09")


def test_schema_check_rejects_bad_result(tmp_path):
    sc = _mod("schema_check")
    rec = {"record_version": 2, "story": "ABC-1", "market": "main", "run": "2026-12-09-1",
           "app": {"id": "a", "version": "1"}, "criteria": [{"n": 1, "result": "passed"}]}
    f = tmp_path / "r.json"
    f.write_text(json.dumps(rec))
    errs = sc.check_file("verification-record", f)
    assert any("result" in e for e in errs)
    rec["criteria"][0]["result"] = "passes"
    f.write_text(json.dumps(rec))
    assert sc.check_file("verification-record", f) == []


def test_schema_check_ledger_lines(tmp_path):
    sc = _mod("schema_check")
    good = {"seen": "2026-12-05", "qa_item": "ABC-2", "point": 1, "category": "story-gap", "defect_type": "S-NOT-OBSERVABLE"}
    bad = {**good, "category": "bug"}
    f = tmp_path / "l.jsonl"
    f.write_text(json.dumps(good) + "\n" + json.dumps(bad) + "\n")
    errs = sc.check_file("qa-ledger", f)
    assert len(errs) == 1 and ":2." in errs[0]
