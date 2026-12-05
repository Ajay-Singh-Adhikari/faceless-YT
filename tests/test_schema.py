#!/usr/bin/env python3
"""Structural validation for pipeline/schema.sql — the data contract.

We have no local Postgres, so this does NOT prove the DDL executes on Neon.
It DOES deterministically prove the properties that are easy to get wrong by hand:
  1. every table a FOREIGN KEY points at is actually defined in the file, and
  2. it is defined BEFORE the table that references it (no forward reference —
     the exact bug that makes `psql -f schema.sql` fail mid-apply),
  3. the view only selects from tables that exist,
  4. parentheses in each CREATE statement are balanced.

Run:  python3 -I tests/test_schema.py   (exit 0 = all pass)
"""
import os
import re
import sys

SCHEMA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "pipeline", "schema.sql")

PASS = 0
FAIL = 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}  {detail}")


def main():
    print("=== schema.sql structural validation ===")
    sql = open(SCHEMA, "r", encoding="utf-8").read()

    # strip line comments so '-- REFERENCES ...' in prose never counts as a real FK
    code = "\n".join(line.split("--", 1)[0] for line in sql.splitlines())

    # ordered list of defined tables
    tables = re.findall(r"CREATE TABLE IF NOT EXISTS (\w+)", code)
    order = {t: i for i, t in enumerate(tables)}
    check("found the expected 8 tables", len(tables) == 8, f"got {len(tables)}: {tables}")

    # split into per-table blocks to know WHICH table each REFERENCES sits in
    spans = [m.start() for m in re.finditer(r"CREATE TABLE IF NOT EXISTS \w+", code)]
    spans.append(len(code))
    for idx, tname in enumerate(tables):
        block = code[spans[idx]:spans[idx + 1]]
        for ref in re.findall(r"REFERENCES (\w+)", block):
            check(f"{tname} -> {ref}: target table exists", ref in order,
                  f"'{ref}' is referenced but never defined")
            if ref in order:
                check(f"{tname} -> {ref}: no forward reference",
                      order[ref] <= order[tname],
                      f"{ref} (def #{order[ref]}) defined AFTER {tname} (def #{order[tname]})")

    # the view must only read tables that exist
    view = re.search(r"CREATE OR REPLACE VIEW \w+ AS(.*)", code, re.S)
    check("view present", view is not None)
    if view:
        for ref in re.findall(r"\b(?:FROM|JOIN)\s+(?!LATERAL\b)(\w+)", view.group(1)):
            check(f"view reads existing table '{ref}'", ref in order,
                  f"view references unknown table '{ref}'")

    # balanced parens inside each CREATE TABLE (…)
    for idx, tname in enumerate(tables):
        block = code[spans[idx]:spans[idx + 1]]
        body = block[block.index("("):]
        check(f"{tname}: balanced parentheses", body.count("(") == body.count(")"))

    print(f"\n{PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
