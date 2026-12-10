#!/usr/bin/env python3
"""Validate ecosystem records against reference/schemas (no dependencies).

Shared, identical, by story-audit and story-verify. Supports the subset of
JSON Schema the ecosystem schemas use: type, required, enum, properties,
items, minimum, minLength and pattern.

Usage:
  python -I scripts/schema_check.py audit-record FILE.json [...]
  python -I scripts/schema_check.py verification-record FILE.json [...]
  python -I scripts/schema_check.py qa-ledger LEDGER.jsonl
"""
import json
import pathlib
import re
import sys

SCHEMAS = pathlib.Path(__file__).resolve().parents[1] / "reference" / "schemas"
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def _is(value, t):
    if t == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if t == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, TYPES[t])


def errors(value, schema, where="$"):
    out = []
    types = schema.get("type")
    if types:
        types = types if isinstance(types, list) else [types]
        if not any(_is(value, t) for t in types):
            return [f"{where}: expected {'/'.join(types)}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        out.append(f"{where}: {value!r} not in {schema['enum']}")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            out.append(f"{where}: empty")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            out.append(f"{where}: {value!r} does not match {schema['pattern']}")
    if _is(value, "number") and "minimum" in schema and value < schema["minimum"]:
        out.append(f"{where}: {value} < {schema['minimum']}")
    if isinstance(value, dict):
        out += [f"{where}: missing {k!r}" for k in schema.get("required", []) if k not in value]
        for k, sub in schema.get("properties", {}).items():
            if k in value:
                out += errors(value[k], sub, f"{where}.{k}")
    if isinstance(value, list) and "items" in schema:
        for i, item in enumerate(value):
            out += errors(item, schema["items"], f"{where}[{i}]")
    return out


def load_schema(name):
    return json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))


def check_file(name, path):
    schema = load_schema(name)
    text = pathlib.Path(path).read_text(encoding="utf-8")
    if name == "qa-ledger":
        out = []
        for i, line in enumerate(text.splitlines(), 1):
            if line.strip():
                out += errors(json.loads(line), schema, f"{path}:{i}")
        return out
    return errors(json.loads(text), schema, str(path))


def main(argv):
    if len(argv) < 2 or not (SCHEMAS / f"{argv[0]}.schema.json").exists():
        sys.exit(__doc__)
    problems = [e for p in argv[1:] for e in check_file(argv[0], p)]
    print("\n".join(problems) if problems else f"{len(argv) - 1} file(s) OK ({argv[0]})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
