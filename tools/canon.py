"""One canon, three uses. The source is chronicle/canon.json.

    python tools/canon.py kernel SLUG    everything one writer needs: kernel, spine, and the canon that touches it
    python tools/canon.py ledger         rewrite chronicle/canon.md from the data
    python tools/canon.py check          look for breaks before committing
"""
import argparse, json, pathlib, re, sys
from collections import defaultdict
import atlas
from spine import BEATS, LENGTH, TRACKS, describe

ROOT = pathlib.Path(__file__).resolve().parent.parent
CANON = json.loads((ROOT / "chronicle" / "canon.json").read_text(encoding="utf-8"))
TALES = {t["slug"]: t for t in CANON["tales"]}


def before(slug, seen=None):
    seen = set() if seen is None else seen
    for parent in TALES[slug]["after"]:
        if parent not in seen:
            seen.add(parent)
            before(parent, seen)
    return seen


def teaches(slug):
    """What the tale must carry, from the knowledge map."""
    said = [c["says"] for c in atlas.MAP["concepts"] if slug in c["tales"]]
    together = [p["says"] for p in atlas.MAP["pairs"] if slug in p["tales"]]
    return "**It teaches:** " + " ".join(said) + (" **And together:** " + " ".join(together) if together else "")


def kernel(slug):
    tale, earlier = TALES[slug], before(slug)
    low, high = LENGTH[tale["shape"]]
    body = (ROOT / "tools" / "kernels" / f"{slug}.md").read_text(encoding="utf-8").strip()
    out = [f"# Kernel: {tale['title']}", f"**Shape:** {tale['shape']}. **Length:** {low} to {high} words. "
           f"**The last beat is:** {tale['end']}.", teaches(slug), body, "## The spine of this tale", describe(tale["shape"]),
           "## Canon that touches this tale", "This is settled. Use it where it helps. Never contradict it."]
    for name in tale["gods"]:
        god = CANON["gods"][name]
        out.append(f"- **{name}** ({god['pronoun']}) is {god['is']}. Certain that {god['certain']}. Wants {god['wants']}.")
    for t in CANON["tales"]:
        shared = [g for g in t["gods"] if g in tale["gods"]]
        if t["slug"] in earlier and shared:
            out += [f"- Earlier, in *{t['title']}*: {fact}" for fact in t["facts"]]
    others = [t for t in CANON["tales"] if t["slug"] not in earlier and t["slug"] != slug and set(t["gods"]) & set(tale["gods"])]
    if others:
        out.append("- These have **not happened yet**, so do not refer to them: " + ", ".join(f"*{t['title']}*" for t in others) + ".")
    old = ROOT / "myths" / f"{slug}.md"
    own = body + (old.read_text(encoding="utf-8") if old.exists() else "") + json.dumps([TALES[s]["facts"] for s in earlier], ensure_ascii=False)
    taken = [n for kind in ("people", "places") for n in CANON["names"][kind] if not re.search(rf"\b{re.escape(n)}\b", own)]
    if old.exists():
        # A rewrite must arrive where the old version did, because later tales stand on it.
        out += [f"- **This tale must settle:** {fact}" for fact in tale["facts"]]
        text = old.read_text(encoding="utf-8")
        mine = [n for kind in ("people", "places") for n in CANON["names"][kind] if re.search(rf"{re.escape(n)}", text)]
        if mine:
            out.append("- Names that belong to this tale, to keep if you use what they name: " + ", ".join(mine) + ".")
    out.append("- Names already used for something else, so do not use them: " + ", ".join(taken) + ".")
    out += ["- " + rule for rule in CANON["rules"]]
    return "\n\n".join(out[:8]) + "\n" + "\n".join(out[8:]) + "\n"


def ledger():
    lines = ["# Continuity ledger", "", "Written by `python tools/canon.py ledger` from [canon.json](canon.json). Change the data, not this page. "
             "Record only what a later tale could contradict. The tales have the last word.", "", "## Order of events", "",
             "Dates are loose. Only these sequences are fixed.", ""]
    for t in CANON["tales"]:
        if t["after"]:
            lines.append(f"- *{t['title']}* comes after " + " and ".join(f"*{TALES[a]['title']}*" for a in t["after"]) + ".")
    free = [t["title"] for t in CANON["tales"] if not t["after"] and not any(t["slug"] in u["after"] for u in CANON["tales"])]
    lines += ["- These stand alone: " + ", ".join(f"*{x}*" for x in free) + ".", "", "## The gods", "",
              "| Being | Certain that | Carries | Where they stand now |", "| --- | --- | --- | --- |"]
    lines += [f"| {n} | {g['certain'][0].upper() + g['certain'][1:]} | {g['carries'] or '—'} | {g['now']} |" for n, g in CANON["gods"].items()]
    lines += ["", "## What each tale fixed", ""]
    lines += [f"- [{t['title']}](../myths/{t['slug']}.md) — " + " ".join(t["facts"]) for t in CANON["tales"] if not t.get("planned")]
    lines += ["- Planned: " + ", ".join(f"*{t['title']}*" for t in CANON["tales"] if t.get("planned")) + "."] if any(t.get("planned") for t in CANON["tales"]) else []
    lines += ["", "## Names in use", "", "**Places** — " + ", ".join(CANON["names"]["places"]) + ".", "",
              "**People** — " + ", ".join(CANON["names"]["people"]) + ".", "", "## Open questions", ""]
    lines += [f"- {q}" for q in CANON["open"]] + ["", "## Fixed rules", ""] + [f"- {r}" for r in CANON["rules"]]
    (ROOT / "chronicle" / "canon.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def check():
    wrong, notes = [], []
    myths = {p.stem: p.read_text(encoding="utf-8").replace("’", "'") for p in (ROOT / "myths").glob("*.md") if p.stem != "workshop"}
    comment = (ROOT / "commentary" / "README.md").read_text(encoding="utf-8")
    index = (ROOT / "README.md").read_text(encoding="utf-8")
    planned = {t["slug"] for t in CANON["tales"] if t.get("planned")}
    for slug in sorted((set(myths) ^ set(TALES)) - planned):
        wrong.append(f"{slug}: in only one of myths/ and canon.json")
    for slug, tale in TALES.items():
        try:
            if slug in before(slug):
                wrong.append(f"{slug}: comes before itself")
        except RecursionError:
            wrong.append(f"{slug}: the order runs in a circle")
        for god in tale["gods"]:
            if god not in CANON["gods"]:
                wrong.append(f"{slug}: {god} is not in the canon")
            elif slug in myths and god.split()[-1] not in myths[slug]:
                wrong.append(f"{slug}: {god} is listed and never appears")
        if tale["shape"] not in TRACKS:
            wrong.append(f"{slug}: no such shape as {tale['shape']}")
        if not (ROOT / "tools" / "kernels" / f"{slug}.md").exists():
            wrong.append(f"{slug}: no kernel")
        if slug in planned:
            continue
        if f"myths/{slug}.md" not in comment:
            wrong.append(f"{slug}: no commentary")
        if f"myths/{slug}.md" not in index:
            wrong.append(f"{slug}: not linked from the README")
        if slug in myths:
            text = myths[slug]
            if not text.startswith(f"# {tale['title']}\n"):
                wrong.append(f"{slug}: its title is not “{tale['title']}”")
            if ";" in text:
                notes.append(f"{slug}: has a semicolon")
            words, (low, high) = len(text.split()), LENGTH[tale["shape"]]
            if not low * 0.9 <= words <= high * 1.1:
                notes.append(f"{slug}: {words} words, planned {low} to {high}")
    # A listed name may appear only in tales joined by order or by a shared god.
    where = defaultdict(set)
    for slug, text in myths.items():
        text = "".join(text.splitlines(keepends=True)[1:])
        for name in CANON["names"]["places"] + CANON["names"]["people"]:
            if re.search(rf"\b{re.escape(name)}\b", text) and name not in CANON["gods"]:
                where[name].add(slug)
    for name, slugs in where.items():
        for a in slugs:
            for b in slugs:
                if a < b and a in TALES and b in TALES and a not in before(b) and b not in before(a) \
                        and not set(TALES[a]["gods"]) & set(TALES[b]["gods"]):
                    notes.append(f"“{name}” is in both {a} and {b}, which are not connected")
    # Capitalised words in the middle of a sentence are probably names.
    known = set(re.findall(r"\w+", " ".join(CANON["names"]["places"] + CANON["names"]["people"] + list(CANON["gods"]))))
    for slug, text in myths.items():
        text = "".join(text.splitlines(keepends=True)[1:])
        found = set(re.findall(r"(?<=[a-z,] )[A-Z][a-z]{2,}", text)) - known
        if found:
            notes.append(f"{slug}: names not in the canon: {', '.join(sorted(found))}")
    wrong += atlas.problems()
    if not wrong and (ROOT / "chronicle" / "map.md").read_text(encoding="utf-8") != atlas.render():
        wrong.append("the knowledge map is out of date: run python tools/atlas.py map")
    print("\n".join(["BREAKS"] + (wrong or ["none"]) + ["", "TO LOOK AT"] + (notes or ["nothing"])))
    return bool(wrong)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("command", choices=["kernel", "ledger", "check"])
    options.add_argument("slug", nargs="?")
    args = options.parse_args()
    if args.command == "kernel":
        print(kernel(args.slug))
    elif args.command == "ledger":
        ledger()
    else:
        sys.exit(check())
