#!/usr/bin/env python3
"""Build the ecosystem's learning brief for one market (reference/ecosystem.md).

Deterministic: it reads the findings registry and, if given, the patterns
registry (markdown tables, English or Spanish headers) and writes the brief the
writer reads first. No model is involved, so every member produces the same file.

Usage:
  python -I scripts/build_brief.py --market ES --findings REGISTRY.md \
      [--patterns PATTERNS.md] --out BRIEF.md [--by story-audit] [--date 2026-12-10]
  python -I scripts/build_brief.py --check BRIEF.md      (structure check only)

For a registry kept on a wiki page, save the page as markdown first and pass that file.
"""
import argparse
import datetime
import pathlib
import re
import sys

MAX_ROWS = 40
ALIASES = {
    "code": ("code", "código", "codigo"),
    "lesson": ("lesson", "lección", "leccion"),
    "applies": ("applies when", "aplica cuando"),
    "status": ("status", "estado"),
    "evidence": ("evidence", "evidencia"),
    "repeats": ("repeats", "repeticiones"),
    "pattern": ("pattern", "patrón", "patron"),
    "owner": ("owner", "responsable"),
    "type": ("type", "tipo"),
    "action": ("action", "acción", "accion", "acción propuesta", "accion propuesta"),
    "last": ("last seen", "última vez", "ultima vez"),
    "occurrences": ("occurrences", "ocurrencias"),
    "stories": ("stories", "historias"),
}
APPROVED = {"approved", "aprobada", "aprobado"}
GUARD = {"confirmed", "confirmada", "confirmado", "reported", "reportada", "reportado", "recurring", "recurrente"}
RECURRING = {"recurring", "recurrente"}
SAFEGUARD = {  # reference/ecosystem.md, "Safeguard in the story"
    "D-TEXT": "Quote every UI text literally from the design (Q-25).",
    "D-I18N": "Cite the language rule and say where translated texts come from (Q-20).",
    "D-MARKET": "Name the market's data explicitly: phone, currency, links, catalogs (Q-15).",
    "D-ERROR": "Give each service error its literal message or catalog code (Q-18, Q-19).",
    "D-VALIDATION": "State formats, limits and the validation path (Q-21, Q-27).",
    "D-STATE": "List what is out of scope and when each element is enabled or visible (Q-29, Q-08).",
    "D-NAV": "Cover the alternative paths and where each one leads (Q-27).",
    "D-DATA": "Name the service or catalog and the format of each value (Q-13, Q-21).",
    "D-UNFINISHED": "Keep only what is in this release's scope (Q-29).",
}


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower().replace("*", ""))


def tables(text):
    """Yield each markdown table as a list of dicts keyed by canonical column name."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:\-|]+\|\s*$", lines[i + 1]):
            head = [norm(c) for c in lines[i].strip().strip("|").split("|")]
            keys = []
            for h in head:
                keys.append(next((k for k, al in ALIASES.items() if h in al), h))
            rows = []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(dict(zip(keys, cells, strict=False)))
                i += 1
            yield rows
        else:
            i += 1


def rows_with(text, *needed):
    out = []
    for t in tables(text):
        if t and all(k in t[0] for k in needed):
            out += [r for r in t if re.match(r"^[A-Z]-", r.get("code", "")) or r.get("code", "").startswith(("L-", "P-"))]
    return out


def status_of(row):
    return norm(row.get("status", "")).split(" ")[0].strip("·,")


def build(market, findings_text, patterns_text, by, date):
    lessons = rows_with(findings_text, "code", "lesson", "status")
    approved = [r for r in lessons if status_of(r) in APPROVED]
    pending_lessons = sum(1 for r in lessons if status_of(r) in {"candidate", "candidata"})
    patterns = rows_with(patterns_text, "code", "pattern", "status") if patterns_text else []
    guards = [r for r in patterns if status_of(r) in GUARD or "recurr" in norm(r.get("status", ""))]
    pending_patterns = sum(1 for r in patterns if status_of(r) in {"candidate", "candidata"})
    out = [f"# Learning brief — {market} — updated {date} by {by}",
           f"Sources: findings registry ({len(approved)} approved), patterns registry ({len(guards)} confirmed or recurring)",
           "", "## Do (approved lessons)", "| Code | Applies when | Do this | Why (evidence) |", "| --- | --- | --- | --- |"]
    room = MAX_ROWS
    for r in approved[:room]:
        why = " · ".join(x for x in (f"{r['repeats']}×" if r.get("repeats") else "", r.get("evidence", "")) if x)
        out.append(f"| {r['code']} | {r.get('applies', '')} | {r.get('lesson', '')} | {why} |")
    room -= min(room, len(approved))
    if not approved:
        out.append("| — | | No approved lessons yet. | |")
    out += ["", "## Guard (confirmed defect patterns → safeguard in the story)",
            "| Pattern | Owner | Type | Recurring | Safeguard to write | Seen |", "| --- | --- | --- | --- | --- | --- |"]
    guards.sort(key=lambda r: (0 if "recurr" in norm(r.get("status", "")) else 1, r.get("code", "")))
    for r in guards[:max(room, 0)]:
        t = r.get("type", "").strip("` ")
        safeguard = SAFEGUARD.get(t) or r.get("action", "")
        rec = "yes" if "recurr" in norm(r.get("status", "")) else "no"
        seen = f"{r.get('occurrences', '')} in {r.get('stories', '')} stories, last {r.get('last', '')}"
        out.append(f"| {r['code']}: {r.get('pattern', '')} | {r.get('owner', '')} | {t} | {rec} | {safeguard} | {seen} |")
    if not guards:
        out.append("| — | | | | No confirmed patterns yet. | |")
    pending = f"{pending_lessons} candidate lessons · {pending_patterns} candidate patterns — ask the Product Owner"
    out += ["", "## Pending decisions", pending, ""]
    return "\n".join(out)


def check(text):
    sections = ("# Learning brief", "## Do (approved lessons)", "## Guard", "## Pending decisions")
    errors = [f"missing section: {s}" for s in sections if s not in text]
    rows = [l for l in text.splitlines() if l.startswith("| ") and not l.startswith("| ---") and not l.startswith(("| Code", "| Pattern"))]
    if len(rows) > MAX_ROWS + 2:
        errors.append(f"{len(rows)} rows; the limit is {MAX_ROWS}")
    return errors


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--market")
    p.add_argument("--findings")
    p.add_argument("--patterns")
    p.add_argument("--out")
    p.add_argument("--by", default="story ecosystem")
    p.add_argument("--date", default=datetime.date.today().isoformat())
    p.add_argument("--check")
    a = p.parse_args(argv)
    if a.check:
        errs = check(pathlib.Path(a.check).read_text(encoding="utf-8"))
        print("\n".join(errs) if errs else "brief OK")
        return 1 if errs else 0
    if not (a.market and a.findings and a.out):
        p.error("give --market, --findings and --out (or --check)")
    findings = pathlib.Path(a.findings).read_text(encoding="utf-8") if pathlib.Path(a.findings).exists() else ""
    patterns = pathlib.Path(a.patterns).read_text(encoding="utf-8") if a.patterns and pathlib.Path(a.patterns).exists() else ""
    brief = build(a.market, findings, patterns, a.by, a.date)
    pathlib.Path(a.out).write_text(brief, encoding="utf-8")
    print(f"brief written: {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
