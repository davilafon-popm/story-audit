#!/usr/bin/env python3
"""Deterministic scoring, repeatability and effectiveness for story audits.

See reference/scoring.md and reference/audit-record.md.

Usage:
  python -I score.py RECORD.json [...]          score each audit record
  python -I score.py --compare A.json B.json    repeatability between two runs of a story
  python -I score.py --summary FOLDER           effectiveness over the latest record of each story
  python -I score.py --check RECORD.json [...]  validate records against reference/schemas
  python -I score.py --gates FOLDER             calibration gates before leaving shadow mode
  python -I score.py --trend FOLDER [--by sprint|epic] [--html OUT.html]
                                                trend per sprint or epic, optionally as a chart page
"""
import importlib.util
import json
import pathlib
import sys

DEFAULT_WEIGHTS = {"blocks": 25, "fix": 8, "suggestion": 2}
SEVERITY_ORDER = {"suggestion": 0, "fix": 1, "blocks": 2}
CONFIDENCES = {"high", "medium", "low"}
QA_WEIGHT = {"story-gap": 1.0, "rule-not-cited": 0.5}
QA_CATEGORIES = {"story-gap", "rule-not-cited", "development", "environment", "design",
                 "out-of-story-scope", "content-data", "unclassified"}
MIN_CRITERIA = 5
# Calibration gates (reference/scoring.md): all must pass before audit.mode goes from shadow to active.
GATES = {"repeatability": 0.9, "blocking_acceptance": 0.8, "other_acceptance": 0.7}
MIN_DECIDED = 10


def _counted(findings):
    """Findings that count: known severity, not low confidence, not rejected."""
    out, to_check, rejected = [], [], 0
    for f in findings:
        sev, conf = f.get("severity"), f.get("confidence", "high")
        if sev not in SEVERITY_ORDER:
            raise ValueError(f"finding {f.get('id')}: unknown severity {sev!r}")
        if conf not in CONFIDENCES:
            raise ValueError(f"finding {f.get('id')}: unknown confidence {conf!r}")
        if f.get("decision") == "rejected":
            rejected += 1
        elif conf == "low":
            to_check.append(f.get("id"))
        else:
            out.append(f)
    return out, to_check, rejected


def score(record):
    weights = {**DEFAULT_WEIGHTS, **(record.get("weights") or {})}
    counted, to_check, rejected = _counted(record.get("findings", []))
    causes = {}
    for i, f in enumerate(counted):
        key = f.get("root_cause") or f"_{f.get('id', i)}"
        if key not in causes or SEVERITY_ORDER[f["severity"]] > SEVERITY_ORDER[causes[key]]:
            causes[key] = f["severity"]
    counts = {s: sum(1 for v in causes.values() if v == s) for s in DEFAULT_WEIGHTS}
    penalty = sum(weights[s] * n for s, n in counts.items())
    criteria = max(int(record.get("criteria_count") or 0), MIN_CRITERIA)
    value = max(0, round(100 - 10 * penalty / criteria))
    return {
        "story": record.get("story"),
        "score": value,
        "passes": counts["blocks"] == 0,
        "root_causes": counts,
        "findings_counted": len(counted),
        "to_check": to_check,
        "rejected": rejected,
    }


def _keys(record, severity=None):
    keys = set()
    for f in record.get("findings", []):
        if f.get("decision") == "rejected" or f.get("confidence") == "low":
            continue
        if severity and f.get("severity") != severity:
            continue
        crit = ",".join(sorted(str(f.get("criterion", "")).replace(" ", "").split(",")))
        keys.add((f.get("check"), crit))
    return keys


def _jaccard(a, b):
    return 1.0 if not a and not b else len(a & b) / len(a | b)


def compare(a, b):
    qa_a = {(q["qa_item"], q["point"]): q["category"] for q in a.get("qa", [])}
    qa_b = {(q["qa_item"], q["point"]): q["category"] for q in b.get("qa", [])}
    common = set(qa_a) & set(qa_b)
    agree = sum(1 for k in common if qa_a[k] == qa_b[k])
    return {
        "story": a.get("story"),
        "blocking_agreement": round(_jaccard(_keys(a, "blocks"), _keys(b, "blocks")), 2),
        "all_findings_agreement": round(_jaccard(_keys(a), _keys(b)), 2),
        "qa_agreement": round(agree / len(common), 2) if common else None,
        "qa_disagreements": sorted(f"{k[0]}#{k[1]}: {qa_a[k]} vs {qa_b[k]}" for k in common if qa_a[k] != qa_b[k]),
    }


def summary(folder):
    latest = {}
    for p in sorted(pathlib.Path(folder).rglob("*.json")):
        rec = json.loads(p.read_text(encoding="utf-8"))
        if "story" in rec and "findings" in rec:
            latest[rec["story"]] = rec  # sorted paths: later runs overwrite earlier ones
    stories = list(latest.values())
    scores = [score(r) for r in stories]
    qa = [q for r in stories for q in r.get("qa", []) if q.get("category") != "unclassified"]
    for q in qa:
        if q.get("category") not in QA_CATEGORIES:
            raise ValueError(f"unknown QA category {q.get('category')!r}")
    decided = [f for r in stories for f in r.get("findings", []) if f.get("decision") in ("accepted", "rejected")]
    return {
        "stories": len(stories),
        "passing": sum(1 for s in scores if s["passes"]),
        "mean_score": round(sum(s["score"] for s in scores) / len(scores), 1) if scores else None,
        "qa_points": len(qa),
        "qa_due_to_stories": round(sum(QA_WEIGHT.get(q["category"], 0) for q in qa) / len(qa), 2) if qa else None,
        "open_blocking": sum(s["root_causes"]["blocks"] for s in scores),
        "acceptance_rate": round(sum(1 for f in decided if f["decision"] == "accepted") / len(decided), 2) if decided else None,
    }


def _latest(folder):
    latest = {}
    for p in sorted(pathlib.Path(folder).rglob("*.json")):
        rec = json.loads(p.read_text(encoding="utf-8"))
        if "story" in rec and "findings" in rec and rec.get("level", "story") == "story":
            latest[rec["story"]] = rec
    return list(latest.values())


def trend(folder, by="sprint"):
    """Effectiveness per sprint or epic (latest record of each story); groups sorted by name."""
    groups = {}
    for rec in _latest(folder):
        groups.setdefault(rec.get(by) or "(none)", []).append(rec)
    rows = []
    for name in sorted(groups):
        recs = groups[name]
        scores = [score(r) for r in recs]
        qa = [q for r in recs for q in r.get("qa", []) if q.get("category") != "unclassified"]
        rows.append({by: name, "stories": len(recs),
                     "passing": sum(s["passes"] for s in scores),
                     "mean_score": round(sum(s["score"] for s in scores) / len(scores), 1),
                     "open_blocking": sum(s["root_causes"]["blocks"] for s in scores),
                     "qa_points": len(qa),
                     "qa_due_to_stories": round(sum(QA_WEIGHT.get(q["category"], 0) for q in qa) / len(qa), 2) if qa else None})
    return {"by": by, "rows": rows}


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def trend_html(data):
    """Self-contained page: mean score and share of QA points due to stories per group."""
    rows, by = data["rows"], data["by"]
    w, h, pad = 640, 260, 40
    n = max(len(rows), 1)

    def x(i):
        return pad + (w - 2 * pad) * (i / (n - 1) if n > 1 else 0.5)

    def line(values, scale, color):
        pts = [(x(i), h - pad - (h - 2 * pad) * v / scale) for i, v in enumerate(values) if v is not None]
        path = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        dots = "".join(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{color}"/>' for px, py in pts)
        return f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{path}"/>{dots}'

    labels = "".join(f'<text x="{x(i):.1f}" y="{h - 12}" font-size="11" text-anchor="middle">{_esc(r[by])}</text>'
                     for i, r in enumerate(rows))
    svg = (f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Trend per {by}">'
           f'<line x1="{pad}" y1="{h - pad}" x2="{w - pad}" y2="{h - pad}" stroke="#bbb"/>'
           + line([r["mean_score"] for r in rows], 100, "#2a6fdb")
           + line([r["qa_due_to_stories"] for r in rows], 1, "#d9622b") + labels + "</svg>")
    head = ["stories", "passing", "mean_score", "open_blocking", "qa_points", "qa_due_to_stories"]
    table = "<tr>" + "".join(f"<th>{c}</th>" for c in [by, *head]) + "</tr>" + "".join(
        "<tr>" + "".join(f"<td>{_esc('' if r[c] is None else r[c])}</td>" for c in [by, *head]) + "</tr>" for r in rows)
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Story audit trend</title>"
            "<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem}"
            "table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;padding:4px 6px;text-align:left}"
            ".k{display:inline-block;width:10px;height:10px;margin:0 4px 0 12px}</style></head><body>"
            f"<h1>Story audit trend per {by}</h1>"
            "<p><span class='k' style='background:#2a6fdb'></span>Mean story score (0–100)"
            "<span class='k' style='background:#d9622b'></span>Share of QA points due to stories (0–1; lower is better)</p>"
            f"{svg}<table>{table}</table></body></html>")


def gates(folder):
    """Repeatability over stories with two or more runs; acceptance of decided findings by severity."""
    runs = {}
    for p in sorted(pathlib.Path(folder).rglob("*.json")):
        rec = json.loads(p.read_text(encoding="utf-8"))
        if "story" in rec and "findings" in rec:
            runs.setdefault(rec["story"], []).append(rec)
    pairs = [compare(r[-2], r[-1]) for r in runs.values() if len(r) >= 2]
    repeat = round(sum(c["blocking_agreement"] for c in pairs) / len(pairs), 2) if pairs else None
    latest = [r[-1] for r in runs.values()]
    decided = [f for r in latest for f in r.get("findings", []) if f.get("decision") in ("accepted", "rejected")]

    def rate(fs):
        return round(sum(f["decision"] == "accepted" for f in fs) / len(fs), 2) if fs else None

    blocking = [f for f in decided if f.get("severity") == "blocks"]
    other = [f for f in decided if f.get("severity") != "blocks"]
    values = {"repeatability": repeat, "blocking_acceptance": rate(blocking), "other_acceptance": rate(other)}
    result = {k: {"value": v, "min": GATES[k], "ok": v is not None and v >= GATES[k]} for k, v in values.items()}
    enough = len(pairs) >= 3 and len(decided) >= MIN_DECIDED
    return {"stories": len(runs), "repeat_pairs": len(pairs), "decided": len(decided), "gates": result,
            "enough_data": enough, "ready_for_active": enough and all(g["ok"] for g in result.values())}


def _schema_check():
    path = pathlib.Path(__file__).with_name("schema_check.py")
    spec = importlib.util.spec_from_file_location("schema_check", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if argv[0] == "--compare" and len(argv) == 3:
        print(json.dumps(compare(_load(argv[1]), _load(argv[2])), ensure_ascii=False))
    elif argv[0] == "--summary" and len(argv) == 2:
        print(json.dumps(summary(argv[1]), ensure_ascii=False))
    elif argv[0] == "--gates" and len(argv) == 2:
        print(json.dumps(gates(argv[1]), ensure_ascii=False))
    elif argv[0] == "--trend" and len(argv) >= 2:
        args = argv[2:]
        by = args[args.index("--by") + 1] if "--by" in args else "sprint"
        data = trend(argv[1], by)
        if "--html" in args:
            out = pathlib.Path(args[args.index("--html") + 1])
            out.write_text(trend_html(data), encoding="utf-8")
            print(f"trend page written: {out}")
        else:
            print(json.dumps(data, ensure_ascii=False))
    elif argv[0] == "--check" and len(argv) >= 2:
        return _schema_check().main(["audit-record", *argv[1:]])
    else:
        for p in argv:
            print(json.dumps(score(_load(p)), ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
