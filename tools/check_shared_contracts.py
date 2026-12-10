#!/usr/bin/env python3
"""Check that the contracts shared by the story ecosystem are identical.

story-forge, story-audit and story-verify live in separate repositories and
share some reference files word for word. This script compares the local copy
of each shared file with the copies on the other repositories' main branch.

Usage: python tools/check_shared_contracts.py [--strict | --warn-only]
Without network the check is skipped (exit 0) unless --strict is given.
--warn-only reports differences but exits 0: CI uses it on every push, because
the repositories are published one after another and a contract change is
briefly different between them. --strict runs on releases.
"""
import argparse
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OWNER = "davilafon-popm"
REPOS = {  # repository -> folder of its plugin inside the repository
    "story-forge": "plugins/story-forge",
    "story-audit": "",
    "story-verify": "",
}
ALL = ["story-forge", "story-audit", "story-verify"]
SHARED = {  # file inside the plugin folder -> repositories that carry it
    "reference/check-catalog.md": ["story-forge", "story-audit"],
    "reference/findings-format.md": ALL,
    "reference/ecosystem.md": ALL,
    "scripts/build_brief.py": ["story-audit", "story-verify"],
    "scripts/schema_check.py": ["story-audit", "story-verify"],
    "reference/schemas/audit-record.schema.json": ["story-audit", "story-verify"],
    "reference/schemas/qa-ledger.schema.json": ["story-audit", "story-verify"],
    "reference/schemas/verification-record.schema.json": ["story-audit", "story-verify"],
}
REPO_SHARED = {  # file at the repository root -> repositories that carry it
    "tools/check_shared_contracts.py": ALL,
    "tools/release.py": ALL,
}


def this_repo():
    if (ROOT / "plugins" / "story-forge" / ".claude-plugin").exists():
        return "story-forge"
    name = (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    return "story-verify" if '"story-verify"' in name else "story-audit"


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument("--strict", action="store_true", help="fail when another repository cannot be read")
    g.add_argument("--warn-only", action="store_true", help="report differences, always exit 0")
    a = p.parse_args()
    here = this_repo()
    errors, checked = [], 0
    items = [(rel, repos, True) for rel, repos in SHARED.items()]
    items += [(rel, repos, False) for rel, repos in REPO_SHARED.items()]
    for rel, repos, in_plugin in items:
        if here not in repos:
            continue
        local_path = ROOT / (REPOS[here] if in_plugin else "") / rel
        if not local_path.exists():
            errors.append(f"{rel}: missing in {here}")
            continue
        local = local_path.read_text(encoding="utf-8")
        for other in repos:
            if other == here:
                continue
            path = "/".join(x for x in (REPOS[other] if in_plugin else "", rel) if x)
            url = f"https://raw.githubusercontent.com/{OWNER}/{other}/main/{path}"
            try:
                with urllib.request.urlopen(url, timeout=20) as r:
                    remote = r.read().decode("utf-8")
            except Exception as e:
                msg = f"{rel}: could not read {url} ({e})"
                if a.strict:
                    errors.append(msg)
                else:
                    print("skipped: " + msg)
                continue
            checked += 1
            if local != remote:
                errors.append(f"{rel}: differs from {other} ({url}). Change every copy or none.")
    if errors and a.warn_only:
        print("\n".join("warning: " + e for e in errors))
        return 0
    print("\n".join(errors) if errors else f"shared contracts OK ({here}, {checked} comparisons)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
