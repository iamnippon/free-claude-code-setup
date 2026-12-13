#!/usr/bin/env python3
"""Builds docs/GUIDE.md from config/guide.json (the same guides the launcher's HOW TO USE screen shows).
Run after editing config/guide.json:  python3 scripts/make-guide-md.py   (CI checks the two match)."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
guides = json.load(open(os.path.join(ROOT, "config", "guide.json")))


def anchor(title):
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).strip().replace(" ", "-")


out = ["# TokenQuest guide: what you can do, and how", "",
       "The same guides are in the app: open TokenQuest and click **📖 HOW TO USE** (or press **H**). "
       "There, each example has a **COPY** button and a button that starts the right mode.", "",
       "| Task | For |", "|---|---|"]
out += [f"| {g['icon']} [{g['title']}](#{anchor(g['title'])}) | {g['who']} |" for g in guides]
for g in guides:
    out += ["", "---", "", f"## {g['icon']} {g['title']}", "", f"*{g['who']}.* {g['short']}", ""]
    if g.get("intro"):
        out += [g["intro"], ""]
    out += ["**Step by step**", ""] + [f"{i}. {s}" for i, s in enumerate(g.get("steps", []), 1)]
    if g.get("prompts"):
        out += ["", "**Examples to copy** (replace the `<parts>` with your own)", ""]
        for p in g["prompts"]:
            out += ["```text", p, "```"]
    if g.get("tips"):
        out += ["", "**Tips for good results**", ""] + [f"- {t}" for t in g["tips"]]
out += ["", "---", "", "[◀ Back to the README](../README.md)", ""]
open(os.path.join(ROOT, "docs", "GUIDE.md"), "w").write("\n".join(out))
print("docs/GUIDE.md written:", len(guides), "guides")
