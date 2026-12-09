#!/usr/bin/env python3
"""Validate the plugin: marketplace and plugin manifests, skill and agent frontmatter."""
import json
import pathlib
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("pip install pyyaml")

root = pathlib.Path(__file__).resolve().parents[1]
errors = []

market = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
meta = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
entry = {e["name"]: e for e in market.get("plugins", [])}.get(meta["name"])
if not entry:
    errors.append(f"{meta['name']}: not listed in marketplace.json")
else:
    if entry.get("version") != meta.get("version"):
        errors.append(f"{meta['name']}: version {meta.get('version')} != marketplace {entry.get('version')}")
    if entry.get("source") != "./":
        errors.append(f"{meta['name']}: marketplace source must be './' (the plugin is the repository root)")
for name, data in (("marketplace.json", market), ("plugin.json", meta)):
    if not re.fullmatch(r"[a-z0-9-]+", data.get("name", "")):
        errors.append(f"{name}: name must be kebab-case")
for name, text in (("plugin.json", meta.get("description", "")),
                   ("marketplace.json metadata", (market.get("metadata") or {}).get("description", "")),
                   *((f"marketplace.json {e['name']}", e.get("description", "")) for e in market.get("plugins", []))):
    if len(text) > 500:
        errors.append(f"{name}: description is {len(text)} characters; the limit is 500")


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError("missing frontmatter")
    return yaml.safe_load(text.split("---\n", 2)[1])


for skill in sorted((root / "skills").iterdir()):
    f = skill / "SKILL.md"
    try:
        fm = frontmatter(f)
        if fm.get("name") != skill.name:
            errors.append(f"{f}: name '{fm.get('name')}' != folder '{skill.name}'")
        d = fm.get("description", "")
        if not d or len(d) > 1024:
            errors.append(f"{f}: description missing or over 1024 characters ({len(d)})")
    except Exception as e:
        errors.append(f"{f}: {e}")

for agent in sorted((root / "agents").glob("*.md")):
    try:
        fm = frontmatter(agent)
        for k in ("name", "description", "model", "color"):
            if k not in fm:
                errors.append(f"{agent}: missing {k}")
        if fm.get("model") not in ("inherit", "haiku", "sonnet", "opus"):
            errors.append(f"{agent}: invalid model {fm.get('model')}")
    except Exception as e:
        errors.append(f"{agent}: {e}")

for y in root.rglob("*.y*ml"):
    if ".git" in y.parts:
        continue
    try:
        yaml.safe_load(y.read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"{y}: {e}")

print("\n".join(errors) if errors else "plugin OK")
sys.exit(1 if errors else 0)
