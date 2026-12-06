#!/usr/bin/env python3
"""Check that the contracts shared by story-forge and story-audit are identical.

story-forge and story-audit live in separate repositories. Two files are shared
word for word: the check catalog and the findings registry format. This script
compares the local copies with the ones on the other repository's main branch.

Usage: python tools/check_shared_contracts.py [--strict]
Without network the check is skipped (exit 0) unless --strict is given.
"""
import argparse
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SHARED = ["reference/check-catalog.md", "reference/findings-format.md"]
REPOS = {  # repository -> folder of its plugin inside the repository
    "story-forge": "plugins/story-forge",
    "story-audit": "",
}
OWNER = "davilafon-popm"


def this_repo():
    if (ROOT / "plugins" / "story-forge" / ".claude-plugin").exists():
        return "story-forge"
    return "story-audit"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--strict", action="store_true", help="fail when the other repository cannot be read")
    a = p.parse_args()
    here = this_repo()
    other = "story-audit" if here == "story-forge" else "story-forge"
    errors = []
    for rel in SHARED:
        local = (ROOT / REPOS[here] / rel).read_text(encoding="utf-8")
        path = "/".join(x for x in (REPOS[other], rel) if x)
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
        if local != remote:
            errors.append(f"{rel}: differs from {other} ({url}). Change both or neither.")
    print("\n".join(errors) if errors else f"shared contracts OK ({here} vs {other})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
