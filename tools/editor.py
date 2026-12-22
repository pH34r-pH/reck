"""An editor in the loop. It hands a writer one random stem at a time.

Recoding-Decoding (https://arxiv.org/abs/2603.19519) puts a random priming noun on the prompt
and a random three-letter stem at the start of each sentence. Here the unit is a passage of a
few sentences. The writer sees the next stem only after the last passage is accepted, so the
story cannot be planned around it. The beat and its fortune come from tools/spine.py. They are
the fixed part.

    python tools/editor.py start SLUG --shape "Man in Hole" [--passages 16]
    python tools/editor.py add SLUG passage.txt
    python tools/editor.py show SLUG

State is kept in the folder named by RECK_DRAFTS (default: .drafts).
"""
import argparse, json, os, pathlib, re, sys
from draw import NOUNS, WORDS, fetch, pick
from spine import TRACKS, cue

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(os.environ.get("RECK_DRAFTS", ".drafts"))


def vocabulary():
    ROOT.mkdir(parents=True, exist_ok=True)
    cache = ROOT / "vocabulary.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    nouns = [w.strip() for w in fetch(NOUNS).splitlines() if re.fullmatch(r"[a-z]+", w.strip())]
    stems = [w.strip()[:3] for w in fetch(WORDS).splitlines()[:5000] if len(w.strip()) >= 3]
    cache.write_text(json.dumps([nouns, stems]), encoding="utf-8")
    return [nouns, stems]


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("command", choices=["start", "add", "show"])
    options.add_argument("slug")
    options.add_argument("passage", nargs="?")
    options.add_argument("--passages", type=int, default=16)
    options.add_argument("--shape", choices=list(TRACKS))
    args = options.parse_args()
    path = ROOT / f"{args.slug}.json"
    if args.command == "start":
        if path.exists():
            sys.exit("Already started. The first draw stands.")
        if not args.shape:
            sys.exit("Name the shape with --shape.")
        nouns, stems = vocabulary()
        state = {"shape": args.shape, "noun": pick.choice(nouns), "stems": [pick.choice(stems) for _ in range(args.passages)], "text": []}
        print(f"**Related to {state['noun'].upper()}**")
    else:
        state = json.loads(path.read_text(encoding="utf-8"))
    done = len(state["text"])
    if args.command == "show":
        print("\n\n".join(state["text"]))
        return
    if args.command == "add":
        if done == len(state["stems"]):
            sys.exit("The draft is complete.")
        passage = pathlib.Path(args.passage).read_text(encoding="utf-8").strip()
        opening = re.sub(r"^[^A-Za-z]+", "", passage).lower()
        if not opening.startswith(state["stems"][done]):
            sys.exit(f"Not accepted. The first word must begin with “{state['stems'][done]}”.")
        state["text"].append(passage)
        done += 1
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    if done == len(state["stems"]):
        print("Draft complete.")
    else:
        words = sum(len(p.split()) for p in state["text"])
        print(f"Passage {done + 1} of {len(state['stems'])}. {cue(state['shape'], done, len(state['stems']))}")
        print(f"{words} words so far. The first word begins with: {state['stems'][done]}")


if __name__ == "__main__":
    main()
