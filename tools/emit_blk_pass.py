#!/usr/bin/env python3
"""emit_blk_pass.py — write a minimal schema-valid BLK-PASS artifact.

The §X discipline requires every gated artifact to be present **and**
schema-valid, regardless of status. A BLK-PASS artifact with empty bodies is
the canonical "we tried, couldn't, here's why" marker — but a schema
validator will still reject it if required fields are missing.

This tool reads the target schema under `schemas/<name>.schema.json`,
synthesises an empty-but-well-typed skeleton for every `required` field, and
writes the artifact with `status: "BLK-PASS"` + the given `reason`.

USAGE
    python3 tools/emit_blk_pass.py \
        --schema big5_table \
        --out <site-run>/audit-data/seo/big5_table.json \
        --reason site_unreachable \
        [--schema-dir schemas]

Exit 0 on success. Exit 1 if the schema cannot be read. Exit 2 if the
synthesised artifact still fails its own schema under jsonschema (when
installed) — that's a bug in this tool, not a caller error.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import pathlib
import sys
from typing import Any


def _now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _empty_for(schema: dict) -> Any:
    """Return a minimal, schema-compatible value for the given sub-schema."""
    if "const" in schema:
        return schema["const"]
    if "enum" in schema and schema["enum"]:
        return schema["enum"][0]
    t = schema.get("type")
    if isinstance(t, list):
        # Prefer null if allowed; else take the first type.
        if "null" in t:
            return None
        t = t[0]
    if t == "object":
        out: dict[str, Any] = {}
        for req in schema.get("required", []):
            sub = schema.get("properties", {}).get(req, {})
            out[req] = _empty_for(sub)
        return out
    if t == "array":
        return []
    if t == "string":
        # Some schemas require a non-empty-ish string (pattern / format);
        # emit an explicit BLK marker instead of blank to avoid "" patterns.
        return ""
    if t == "integer":
        return 0
    if t == "number":
        return 0
    if t == "boolean":
        return False
    if t == "null":
        return None
    # Unknown — default to null.
    return None


def build(schema: dict, reason: str) -> dict:
    """Build a minimal BLK-PASS instance conforming to `schema`."""
    inst = _empty_for(schema)
    if not isinstance(inst, dict):
        # Schemas in this repo are all object-typed at the root.
        raise ValueError("root schema is not an object")
    # Always overwrite status / reason / generated_at — every v5 schema
    # inherits these from schemas/_common.schema.json.
    inst["schema_version"] = "v5.0"
    inst["generated_at"] = _now_iso()
    inst["status"] = "BLK-PASS"
    inst["reason"] = reason
    return inst


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--schema", required=True,
                    help="schema name (without .schema.json suffix)")
    ap.add_argument("--out", required=True,
                    help="artifact output path")
    ap.add_argument("--reason", required=True,
                    help="non-empty BLK-PASS reason")
    ap.add_argument("--schema-dir", default="schemas")
    args = ap.parse_args()

    schema_path = pathlib.Path(args.schema_dir) / f"{args.schema}.schema.json"
    if not schema_path.exists():
        print(f"[emit_blk_pass] schema not found: {schema_path}", file=sys.stderr)
        return 1
    try:
        schema = json.loads(schema_path.read_text())
    except Exception as e:
        print(f"[emit_blk_pass] parse schema {schema_path}: {e}", file=sys.stderr)
        return 1

    try:
        inst = build(schema, args.reason)
    except Exception as e:
        print(f"[emit_blk_pass] build: {e}", file=sys.stderr)
        return 1

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(inst, indent=2))

    # Self-check with jsonschema if available (best-effort).
    try:
        import jsonschema  # type: ignore
        resolver = jsonschema.RefResolver(
            base_uri=f"file://{schema_path.resolve().parent}/", referrer=schema)
        errs = list(jsonschema.Draft7Validator(schema, resolver=resolver).iter_errors(inst))
        if errs:
            print("[emit_blk_pass] self-check failed:", file=sys.stderr)
            for e in errs[:6]:
                print(f"  {list(e.absolute_path)}: {e.message}", file=sys.stderr)
            return 2
    except ImportError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
