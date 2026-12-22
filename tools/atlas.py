"""What the cycle has taught, and what it has not. The source is chronicle/concepts.json.

    python tools/atlas.py map      rewrite chronicle/map.md from the data
    python tools/atlas.py open     list what is ready to be told next
    python tools/atlas.py check    look for breaks (canon.py check runs this too)

A concept is TOLD when a tale is built on it, CLAIMED when a planned tale is, TOUCHED when it only
turns up in passing or in a study, and OPEN otherwise. It is READY when everything it needs has been told.
A pair is two concepts that predict something together which neither predicts alone.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAP = json.loads((ROOT / "chronicle" / "concepts.json").read_text(encoding="utf-8"))
TALES = {t["slug"]: t for t in json.loads((ROOT / "chronicle" / "canon.json").read_text(encoding="utf-8"))["tales"]}
CONCEPTS = {c["id"]: c for c in MAP["concepts"]}
MARK = {"told": "●", "claimed": "◐", "touched": "◌", "open": "○"}


def status(item):
    if any(not TALES[t].get("planned") for t in item["tales"] if t in TALES):
        return "told"
    if item["tales"]:
        return "claimed"
    return "touched" if item.get("touched") or item.get("study") else "open"


def told(cid):
    return status(CONCEPTS[cid]) == "told"


def ready(c):
    return status(c) in ("open", "touched") and all(map(told, c["needs"]))


def problems():
    wrong = []
    if len(CONCEPTS) != len(MAP["concepts"]):
        wrong.append("map: two concepts share an id")
    for c in MAP["concepts"]:
        if c["field"] not in MAP["fields"]:
            wrong.append(f"map: {c['id']} has no such field as {c['field']}")
        if c.get("study") and not (ROOT / "myths" / "studies" / f"{c['study']}-claude.md").exists():
            wrong.append(f"map: {c['id']} names a study that is not there")
        wrong += [f"map: {c['id']} needs {n}, which is not on the map" for n in c["needs"] if n not in CONCEPTS]
        wrong += [f"map: {c['id']} names {t}, which is not in the canon" for t in c["tales"] + c["touched"] if t not in TALES]
    for p in MAP["pairs"]:
        wrong += [f"map: a pair names {x}, which is not on the map" for x in p["of"] if x not in CONCEPTS]
        wrong += [f"map: the pair {' + '.join(p['of'])} names {t}, which is not in the canon" for t in p["tales"] if t not in TALES]
    if wrong:
        return wrong
    done, trail = set(), []

    def walk(cid):
        if cid in trail:
            wrong.append("map: these need each other in a circle: " + ", ".join(trail[trail.index(cid):]))
        elif cid not in done:
            trail.append(cid)
            for n in CONCEPTS[cid]["needs"]:
                walk(n)
            trail.pop()
            done.add(cid)
    for cid in CONCEPTS:
        walk(cid)
    taught = {t for c in MAP["concepts"] for t in c["tales"]}
    return wrong + [f"{slug}: teaches nothing on the map" for slug in TALES if slug not in taught]


def link(slug):
    t = TALES[slug]
    return f"*{t['title']}* (planned)" if t.get("planned") else f"[{t['title']}](../myths/{slug}.md)"


def seen_in(c):
    """Where a concept has been told or, failing that, glimpsed."""
    if c["tales"]:
        return ", ".join(map(link, c["tales"]))
    glimpses = ["touched in " + ", ".join(map(link, c["touched"]))] if c["touched"] else []
    return ", ".join(glimpses + ([f"[study](../myths/studies/{c['study']}-claude.md)"] if c.get("study") else []))


def pair_name(p):
    return " + ".join(CONCEPTS[x]["name"] for x in p["of"])


def next_up():
    """Open pairs whose two halves are both told, then ready concepts, those that unlock most first."""
    unlocks = {c: sum(c in d["needs"] for d in MAP["concepts"]) for c in CONCEPTS}
    pairs = [p for p in MAP["pairs"] if status(p) == "open" and all(map(told, p["of"]))]
    return pairs, sorted(filter(ready, MAP["concepts"]), key=lambda c: -unlocks[c["id"]]), unlocks


def render():
    count = lambda items, s: sum(status(i) == s for i in items)
    cs, ps = MAP["concepts"], MAP["pairs"]
    pairs, singles, unlocks = next_up()
    out = ["# Knowledge map", "", "Written by `python tools/atlas.py map` from [concepts.json](concepts.json). Change the data, not this page.", "",
           f"The cycle has told **{count(cs, 'told')} of {len(cs)} concepts** on this map, and **{count(ps, 'told')} of {len(ps)} pairs**. "
           "The map is a chosen list and not all of science. Add to it freely.", "",
           "● told, a tale is built on it · ◐ claimed by a planned tale · ◌ touched in passing, or sketched in a [study](../myths/studies/README.md) · ○ open", "",
           "| Field | ● | ◐ | ◌ | ○ | |", "| --- | --- | --- | --- | --- | --- |"]
    for f in MAP["fields"]:
        mine = [c for c in cs if c["field"] == f]
        out.append(f"| [{f}](#{f.lower().replace(' ', '-')}) | " + " | ".join(str(count(mine, s)) for s in MARK) + " | "
                   + "".join(MARK[s] * count(mine, s) for s in MARK) + " |")
    out += ["", "## Pairs ready to be told", "", "Both halves have a tale of their own, and no tale has put them in one room. This is what RECK is for: "
            "a reader who knows both should see the trouble coming.", ""]
    out += [f"- **{pair_name(p)}** — {p['says']}" for p in pairs] or ["None."]
    out += ["", "## Concepts ready to be told", "", "Everything these need has been told already, or they need nothing. Those that open the way to most others come first.", ""]
    out += [f"- **{c['name']}** ({c['field']}) — {c['says']}" + (f" *Opens {unlocks[c['id']]}.*" if unlocks[c["id"]] else "") for c in singles]
    out += ["", "## The fields", "", "An arrow runs from what should be known first. A dashed box is a concept from another field.", ""]
    for f in MAP["fields"]:
        mine = [c for c in cs if c["field"] == f]
        ids = {c["id"] for c in mine}
        edges = [(n, c["id"]) for c in mine for n in c["needs"]]
        out += [f"### {f}", ""]
        if edges:
            shown = sorted({x for e in edges for x in e}, key=list(CONCEPTS).index)
            out += ["```mermaid", "flowchart LR"]
            out += [f"  {x.replace('-', '_')}[\"{MARK[status(CONCEPTS[x])]} {CONCEPTS[x]['name']}\"]:::{status(CONCEPTS[x]) if x in ids else 'far'}" for x in shown]
            out += [f"  {a.replace('-', '_')} --> {b.replace('-', '_')}" for a, b in edges]
            out += ["  classDef told fill:#1f6f54,color:#fff,stroke:#1f6f54", "  classDef claimed fill:#c98a1b,color:#fff,stroke:#c98a1b",
                    "  classDef touched fill:none,stroke:#1f6f54,stroke-width:2px", "  classDef open fill:none,stroke:#888",
                    "  classDef far fill:none,stroke:#888,stroke-dasharray:4 4", "```", ""]
        out += ["| | Concept | What it says | Told in |", "| --- | --- | --- | --- |"]
        out += [f"| {MARK[status(c)]} | {c['name']} | {c['says']} | " + seen_in(c) + " |" for c in mine] + [""]
    out += ["## All pairs", "", "| | Pair | Together they say | Told in |", "| --- | --- | --- | --- |"]
    out += [f"| {MARK[status(p)]} | {pair_name(p)} | {p['says']} | {', '.join(map(link, p['tales']))} |" for p in ps]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    if command not in ("map", "open", "check"):
        sys.exit(__doc__)
    wrong = problems()
    if wrong:
        sys.exit("\n".join(wrong))
    if command == "map":
        (ROOT / "chronicle" / "map.md").write_text(render(), encoding="utf-8", newline="\n")
    elif command == "open":
        pairs, singles, unlocks = next_up()
        print("PAIRS", *(f"- {'+'.join(p['of'])}: {p['says']}" for p in pairs), "", "CONCEPTS",
              *(f"- {c['id']} ({c['field']}, opens {unlocks[c['id']]}): {c['says']}" for c in singles), sep="\n")
    else:
        print("The map holds together.")
