"""Draw story seeds: three tarot cards, a priming noun and diverting letter-stems.

Cards come from the public reader at https://tarot.ph34r.dev. The noun and stems adapt
Recoding-Decoding (Luo, King, Puett and Smith, https://arxiv.org/abs/2603.19519).

    python tools/draw.py --cards 5          five full seeds, each from a different deck
    python tools/draw.py --words 8          eight noun-and-stem seeds without cards

Use the first draw. Redrawing until you like the result brings the habits back.
"""
import argparse, html, re, secrets, sys, urllib.parse, urllib.request

SITE = "https://tarot.ph34r.dev/api/viewer/"
NOUNS = "https://raw.githubusercontent.com/psobko/Common-English-Nouns/master/README.md"
WORDS = "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english.txt"
# Light and dark catalogues. The adults-only catalogue is left out, as is the one deck with its own protocol.
DECKS = ["far-orchard", "morning-meridian", "lucid-veil", "borrowed-light",
         "first-listener", "negative-census", "courtesy-of-knives", "house-of-the-open-eye",
         "the-load-that-sings", "blackwall-meridian", "kill-fee"]
pick = secrets.SystemRandom()


def fetch(url, form=None):
    data = urllib.parse.urlencode(form).encode() if form else None
    request = urllib.request.Request(url, data, {"User-Agent": "story-seed-draw/1"})
    with urllib.request.urlopen(request, timeout=40) as reply:
        return reply.read().decode("utf-8")


def text(markup):
    markup = re.sub(r"<(svg|style|script|form|nav|header)\b.*?</\1>", " ", markup, flags=re.S)
    markup = re.sub(r"</(p|h\d|li|article|section|figure|dd|dt)>", "\n", markup)
    lines = html.unescape(re.sub(r"<[^>]+>", " ", markup)).splitlines()
    return "\n".join(" ".join(line.split()) for line in lines if line.strip())


def cards(deck):
    page = fetch(SITE + deck + "/draw", {"core": "protection", "spread": "3", "reversals": "yes"})
    main = re.search(r"<main.*?</main>", page, re.S)
    return text(main.group(0) if main else page)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("--cards", type=int, default=0)
    options.add_argument("--words", type=int, default=0)
    options.add_argument("--stems", type=int, default=6)
    args = options.parse_args()
    nouns = [w.strip() for w in fetch(NOUNS).splitlines() if re.fullmatch(r"[a-z]+", w.strip())]
    stems = [w.strip()[:3] for w in fetch(WORDS).splitlines()[:5000] if len(w.strip()) >= 3]
    decks = pick.sample(DECKS, min(args.cards, len(DECKS)))
    for number, deck in enumerate(decks + [None] * args.words, 1):
        print(f"\n## Seed {number}\n")
        print(f"Related to {pick.choice(nouns).upper()}")
        print("Stems: " + ", ".join(pick.choice(stems) for _ in range(args.stems)))
        if deck:
            print(f"Deck: {deck}\n{cards(deck)}")


if __name__ == "__main__":
    main()
