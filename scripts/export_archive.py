#!/usr/bin/env python3
"""Turn a Signal Desk database export into the files kept in this repo.

Usage:  python3 -I scripts/export_archive.py <export_dir> <repo_dir>

<export_dir> holds the JSON written by ArtifactData's out_dir option:
    <export_dir>/editions/<YYYY-MM-DD>.json
    <export_dir>/items/<PREFIX-00000>.json

It writes, inside <repo_dir>:
    data/editions/*.json, data/items/*.json   raw documents (source of truth for agents)
    editions/<YYYY-MM-DD>.md                  one readable page per edition
    INDEX.md                                  every item ID on one page
The script only reads local JSON and writes inside <repo_dir>. It never touches the network.
"""
import json
import shutil
import sys
from pathlib import Path

KIND = {"launch": "Launch edition", "sunday": "Sunday, Tech & AI", "thursday": "Thursday, CS & algorithms"}
CONF = {"confirmed": "Confirmed", "reported": "Reported", "unverified": "Unverified", "background": "Background"}
LABELS = {
    "en": {"take": "My take", "opp": "Opportunity", "human": "Needs a human", "src": "Sources"},
    "ar": {"take": "رأيي", "opp": "الفرصة", "human": "يحتاج تدخّلك", "src": "المصادر"},
}


def load(folder):
    docs = []
    for p in sorted(Path(folder).glob("*.json")):
        with open(p, encoding="utf-8") as f:
            docs.append((p.stem, json.load(f)))
    return docs


def item_md(it):
    lang = it.get("lang", "en")
    L = LABELS.get(lang, LABELS["en"])
    tags = " · ".join(it.get("tags", []))
    out = [f"### {it['id']}: {it['title']}", ""]
    meta = [CONF.get(it.get("confidence"), it.get("confidence", ""))]
    if it.get("when"):
        meta.append(it["when"])
    if tags:
        meta.append(tags)
    out += ["*" + " | ".join(meta) + "*", ""]
    if lang == "ar":
        out += ['<div dir="rtl">', ""]
    out += [it.get("summary", ""), ""]
    for key, label in (("take", L["take"]), ("opportunity", L["opp"]), ("human", L["human"])):
        if it.get(key):
            out += [f"**{label}.** {it[key]}", ""]
    srcs = it.get("sources") or []
    if srcs:
        out += [f"**{L['src']}**", ""]
        out += [f"- [{s.get('label') or s.get('url')}]({s.get('url')})" for s in srcs]
        out += [""]
    if lang == "ar":
        out += ["</div>", ""]
    return out


def edition_md(date, ed, items):
    out = [f"# Edition {ed.get('no', '?'):>03} · {date} · {KIND.get(ed.get('kind'), ed.get('kind', ''))}", ""]
    if ed.get("headline"):
        out += [f"**{ed['headline']}**", ""]
    if ed.get("lead"):
        out += [ed["lead"], ""]
    for it in sorted(items, key=lambda x: x.get("order", 0)):
        out += item_md(it)
    if ed.get("quiet"):
        out += ["## Quiet this edition", ""] + [f"- {q}" for q in ed["quiet"]] + [""]
    if ed.get("rejected"):
        out += ["## Checked and not published", ""]
        out += [f"- **{r.get('claim', '')}** {r.get('why', '')}" for r in ed["rejected"]] + [""]
    return "\n".join(out)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    export, repo = Path(sys.argv[1]), Path(sys.argv[2])
    editions = load(export / "editions")
    items = load(export / "items")
    by_edition = {}
    for _, it in items:
        by_edition.setdefault(it.get("edition"), []).append(it)

    for sub in ("data/editions", "data/items", "editions"):
        (repo / sub).mkdir(parents=True, exist_ok=True)
    for name in ("editions", "items"):
        for p in (export / name).glob("*.json"):
            shutil.copyfile(p, repo / "data" / name / p.name)

    for date, ed in editions:
        text = edition_md(date, ed, by_edition.get(date, []))
        (repo / "editions" / f"{date}.md").write_text(text, encoding="utf-8")

    rows = ["# Item index", "",
            "Every ID ever published. Give an ID to any agent; the full record is in `data/items/<ID>.json`.", "",
            "| ID | Title | Edition | Confidence |", "|---|---|---|---|"]
    for _, it in sorted(items, key=lambda x: (x[1].get("prefix", ""), x[1].get("n", 0))):
        title = it.get("title", "").replace("|", "\\|")
        rows.append(f"| {it['id']} | {title} | [{it['edition']}](editions/{it['edition']}.md) | {CONF.get(it.get('confidence'), '')} |")
    (repo / "INDEX.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"exported {len(editions)} editions, {len(items)} items")


if __name__ == "__main__":
    main()
