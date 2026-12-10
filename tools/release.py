#!/usr/bin/env python3
"""Check and package a release of a story ecosystem plugin.

Shared, identical, by story-forge, story-audit and story-verify.

Usage: python tools/release.py [--evals] [--skip-contracts] [--publish]

1. Runs every check: plugin structure, paths, shared contracts (strict),
   sensitive data, ruff, pytest, `claude plugin validate` (when the claude CLI
   is installed), the marketplace versions (story-forge) and, with --evals,
   `claude plugin eval`.
2. Builds dist/<plugin>.plugin: a deterministic zip of the plugin folder from
   the committed tree (same bytes for the same commit).
3. With --publish and an authenticated `gh`, creates the GitHub release
   v<version> with the .plugin asset; otherwise prints the manual steps.
"""
import argparse
import hashlib
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import zlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
INCLUDE = [".claude-plugin", "skills", "agents", "reference", "templates", "scripts", "evals", "docs",
           "README.md", "README.es.md", "LICENSE", "NOTICE", "CHANGELOG.md"]
DOS_DATE = 0x5D89  # 2026-12-09, fixed so the same commit gives the same bytes


def plugin_dir():
    nested = ROOT / "plugins" / "story-forge"
    return (nested, "plugins/story-forge/") if (nested / ".claude-plugin").exists() else (ROOT, "")


def run(name, cmd, optional=False):
    if optional and not shutil.which(cmd[0]):
        print(f"skip  {name} ({cmd[0]} not installed)")
        return True
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    ok = r.returncode == 0
    print(f"{'ok  ' if ok else 'FAIL'}  {name}")
    if not ok:
        print((r.stdout + r.stderr).strip()[-2000:])
    return ok


def committed_files(prefix):
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    rel = [p[len(prefix):] for p in out if p.startswith(prefix)]
    if not prefix:
        rel = [p for p in rel if any(p == i or p.startswith(i + "/") for i in INCLUDE)]
    return sorted(rel)


def build_zip(prefix):
    body, central, offset = b"", b"", 0
    files = committed_files(prefix)
    for rel in files:
        data = subprocess.run(["git", "show", f"HEAD:{prefix}{rel}"], cwd=ROOT, capture_output=True, check=True).stdout
        name, crc = rel.encode(), zlib.crc32(data) & 0xFFFFFFFF
        body += struct.pack("<IHHHHHIIIHH", 0x04034B50, 20, 0x0800, 0, 0, DOS_DATE, crc, len(data), len(data), len(name), 0)
        body += name + data
        central += struct.pack("<IHHHHHHIIIHHHHHII", 0x02014B50, 20, 20, 0x0800, 0, 0, DOS_DATE, crc, len(data),
                               len(data), len(name), 0, 0, 0, 0, 0o100644 << 16, offset) + name
        offset += 30 + len(name) + len(data)
    end = struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, len(files), len(files), len(central), offset, 0)
    return body + central + end, len(files)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--evals", action="store_true", help="also run claude plugin eval")
    p.add_argument("--skip-contracts", action="store_true", help="offline: skip the cross-repository check")
    p.add_argument("--publish", action="store_true", help="create the GitHub release with gh")
    a = p.parse_args()
    folder, prefix = plugin_dir()
    manifest = json.loads((folder / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    name, version = manifest["name"], manifest["version"]
    py = sys.executable
    checks = [
        ("plugin structure", [py, "tools/validate_plugin.py"]),
        ("paths and links", [py, "tools/check_references.py"]),
        ("sensitive data", [py, "tools/sanitize_check.py"]),
        ("ruff", [py, "-m", "ruff", "check", "."]),
        ("tests", [py, "-m", "pytest", "-q", "tests"]),
    ]
    if not a.skip_contracts:
        checks.insert(2, ("shared contracts", [py, "tools/check_shared_contracts.py", "--strict"]))
    if (ROOT / "tools" / "check_marketplace_versions.py").exists():
        checks.append(("marketplace versions", [py, "tools/check_marketplace_versions.py", "--strict"]))
    ok = all([run(n, c) for n, c in checks])
    ok &= run("claude plugin validate", ["claude", "plugin", "validate", str(folder)], optional=True)
    if a.evals:
        ok &= run("claude plugin eval", ["claude", "plugin", "eval", str(folder)], optional=True)
    if subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip():
        print("FAIL  uncommitted changes: the package is built from the last commit")
        ok = False
    if not ok:
        return 1
    data, count = build_zip(prefix)
    out = ROOT / "dist" / f"{name}.plugin"
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(data)
    print(f"built {out.relative_to(ROOT)} · {count} files · {len(data)} bytes · sha256 {hashlib.sha256(data).hexdigest()}")
    tag = f"v{version}"
    if a.publish and shutil.which("gh"):
        return 0 if run("gh release", ["gh", "release", "create", tag, str(out), "--title", tag,
                                       "--notes-file", "CHANGELOG.md"]) else 1
    print(f"Manual release: push main, open Releases → Draft a new release → tag {tag} → attach {out.name} → Publish.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
