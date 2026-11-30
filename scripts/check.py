#!/usr/bin/env python3
"""Check the kit: python3 scripts/check.py. actionlint checks the workflows.

Fails, naming each problem, on:
- an em-dash or en-dash in any text file;
- a reference to one of the kit's own actions at any ref but its major
  version, which is the ref every caller uses;
- an action under actions/ with no action.yml.
"""

from __future__ import annotations

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAJOR = "v" + open(os.path.join(ROOT, "VERSION")).read().split()[0].split(".")[0]
OWN = re.compile(r"uses:\s*orchard-suite/pipelines/([^@\s]+)@(\S+)")


def files() -> list[str]:
    out = []
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != ".git"]
        out += [os.path.join(folder, n) for n in names
                if n.endswith((".md", ".yml", ".yaml", ".json", ".py")) or n == "Makefile"]
    return sorted(out)


def main() -> int:
    problems = []
    for path in files():
        rel = os.path.relpath(path, ROOT)
        text = open(path, encoding="utf-8").read()
        for n, line in enumerate(text.splitlines(), 1):
            if chr(0x2014) in line or chr(0x2013) in line:
                problems.append(f"{rel}:{n}: an em-dash or en-dash")
            m = OWN.search(line)
            if m and rel.startswith(("actions/", ".github/workflows/")):
                # The kit's first release is 0.x; its callers still name v1.
                want = MAJOR if MAJOR != "v0" else "v1"
                if m.group(2) != want:
                    problems.append(f"{rel}:{n}: {m.group(1)}@{m.group(2)}, not @{want}")
                target = os.path.join(ROOT, m.group(1), "action.yml")
                if m.group(1).startswith("actions/") and not os.path.exists(target):
                    problems.append(f"{rel}:{n}: {m.group(1)} has no action.yml")
    for name in sorted(os.listdir(os.path.join(ROOT, "actions"))):
        if not os.path.exists(os.path.join(ROOT, "actions", name, "action.yml")):
            problems.append(f"actions/{name}: no action.yml")
    for p in problems:
        print(p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
