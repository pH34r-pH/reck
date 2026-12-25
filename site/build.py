"""Build the reader: python site/build.py writes site/dist.

The tales, commentary, canon and knowledge map are read from where they live in the repository.
Only the fieldwork (site/field.json and site/endings.json) belongs to the site. A new tale needs a line in "heard", a line
in "unfound" and a place in one of the "groups", and the build stops and says so if one is missing.

Every page but /about/ speaks as the fieldworkers do, to whom the Reck are real. The commentary says
which parts of a tale are invented. Here that sentence is replaced by the "unfound" line, which says
the same thing as somebody who went to look. The build stops if a page slips out of character.
"""
import html, json, pathlib, re, shutil, sys

SITE = pathlib.Path(__file__).resolve().parent
ROOT = SITE.parent
DIST = SITE / "dist"
sys.path.insert(0, str(ROOT / "tools"))
import atlas
from spine import TRACKS


def read(path):
    return (ROOT / path).read_text(encoding="utf-8").replace("\r\n", "\n")


CANON = json.loads(read("chronicle/canon.json"))
FIELD = json.loads(read("site/field.json"))
ENDINGS = json.loads(read("site/endings.json"))
TALES = {t["slug"]: t for t in CANON["tales"] if not t.get("planned")}
GROUP = {s: g for g in FIELD["groups"] for s in g["tales"]}
SMALL = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    if n < 20:
        return SMALL[n]
    if n < 100:
        return TENS[n // 10] + ("-" + SMALL[n % 10] if n % 10 else "")
    return str(n)


def esc(text):
    return html.escape(text.replace("'", "’"), quote=True)


def inline(text):
    text = esc(text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)


def split_title(text):
    title, body = text.strip().split("\n", 1)
    return title.lstrip("# ").strip(), body.strip()


def prose(body):
    out = []
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if block == "* * *":
            out.append('<hr class="turn">')
        elif block:
            out.append("<p>" + inline(block).replace("\n", " ") + "</p>")
    return "\n".join(out)


def minutes(body):
    """How long it takes to say aloud."""
    return max(1, round(len(body.split()) / 150))


# --- the cord ---------------------------------------------------------------

def cord(shape, width=36, height=190, cls="cord", side=False, knot=3):
    """Eight knots, hung from a rail. To the right is good fortune and to the left is ill."""
    track = TRACKS[shape]
    open_knots = track[0] is None
    long, wide = (height, width) if not side else (width, height)
    step, mid, reach = (long - 26) / 8, wide / 2, (wide / 2 - 5) / 5
    points = [(mid, 0)] + [(mid + (0 if v is None else v) * reach * (-1 if side else 1), 16 + i * step) for i, v in enumerate(track)] + [(mid, long)]
    flip = (lambda x, y: (y, x)) if side else (lambda x, y: (x, y))
    n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    path = "M" + " ".join(map(n, flip(*points[0])))
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        half = (y1 - y0) / 2
        path += "C" + " ".join(n(c) for p in ((x0, y0 + half), (x1, y1 - half), (x1, y1)) for c in flip(*p))
    knots = "".join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(knot * (1.13 if open_knots else 1))}"/>' for x, y in (flip(*p) for p in points[1:-1]))
    return (f'<svg class="{cls}{" open" if open_knots else ""}" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'aria-hidden="true" focusable="false"><path d="{path}"/>{knots}</svg>')


# --- the page ---------------------------------------------------------------

NAV = [("/tales/", "The stories"), ("/gods/", "Their gods"), ("/knowledge/", "What they know"), ("/study/", "The study")]


def page(path, title, description, body, here="", cls=""):
    nav = "".join(f'<a href="{u}"{" aria-current=page" if u == here else ""}>{t}</a>' for u, t in NAV)
    full = "The Reck" if path == "" else f"{title} · The Reck"
    out = f"""<!doctype html>
<html lang="en" data-register="folio">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full)}</title>
<meta name="description" content="{esc(description)}">
<meta property="og:title" content="{esc(full)}">
<meta property="og:description" content="{esc(description)}">
<link rel="canonical" href="https://reck.ph34r.dev/{path + "/" if path and not path.endswith(".html") else ""}">
<meta property="og:type" content="{"article" if "tale" in cls else "website"}">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/brygada.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/tokens.css">
<link rel="stylesheet" href="/style.css">
<script src="/early.js"></script>
<script src="/reck.js" defer></script>
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to the text</a>
<header class="top"><a class="name" href="/">The Reck</a><nav aria-label="Main">{nav}</nav><button id="light" type="button">Night</button></header>
<main id="main">
{body.replace("'", "’")}
</main>
<footer><a href="/about/">About</a></footer>
</body>
</html>
"""
    target = DIST / path / "index.html" if not path.endswith(".html") else DIST / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out, encoding="utf-8", newline="\n")


def load():
    notes = {}
    for block in re.split(r"\n(?=## )", read("commentary/README.md"))[1:]:
        slug = re.search(r"\(\.\./myths/([\w-]+)\.md\)", block)[1]
        body = block.split("\n", 1)[1].strip()
        parts = {"knows": re.sub(r"^\[Story\]\([^)]*\) · ", "", body.split("\n\n")[0])}
        for key, label in (("ask", "Transfer prompt"), ("ends", "Boundary")):
            parts[key] = re.search(rf"\*\*{label}\*\* — (.+?)(?=\n\n|\Z)", body, re.S)[1].strip()
        # Which parts are invented, said as somebody would who had gone to look for them.
        plain = r"[^.?!]*\b(?:invented|inventions)\b[^.?!]*[.?!]"
        parts["knows"], n = re.subn(plain, lambda m: " " + FIELD["unfound"].get(slug, m[0]), parts["knows"], count=1)
        if not n:
            parts["knows"] += " " + FIELD["unfound"].get(slug, "")
        parts = {k: re.sub(r"  +", " ", v).strip() for k, v in parts.items()}
        notes[slug] = parts
    wrong = []
    for slug, tale in TALES.items():
        tale["title"], tale["body"] = split_title(read(f"myths/{slug}.md"))
        tale["note"] = notes.get(slug)
        other = ROOT / "myths" / "alternates" / f"{slug}.md"
        tale["other"] = split_title(other.read_text(encoding="utf-8").replace("\r\n", "\n")) if other.exists() else None
        if slug not in FIELD["heard"]:
            wrong.append(f"{slug}: field.json does not say where it was heard")
        if slug not in FIELD["unfound"]:
            wrong.append(f"{slug}: field.json does not say what could not be found")
        if len(ENDINGS.get(slug, {}).get("verse", [])) != 4 or not ENDINGS[slug]["says"].strip():
            wrong.append(f"{slug}: endings.json needs what the fieldworker says and four lines (see tools/fieldworker.md)")
        if slug not in GROUP:
            wrong.append(f"{slug}: not in any group in field.json")
        if not tale["note"]:
            wrong.append(f"{slug}: no commentary")
    listed = [s for g in FIELD["groups"] for s in g["tales"]] + list(FIELD["heard"]) + FIELD["begin"] + [r["tale"] for r in FIELD["rules"]]
    wrong += [f"field.json names {s}, which is not a tale" for s in listed if s not in TALES]
    if wrong:
        sys.exit("\n".join(dict.fromkeys(wrong)))


ORDER = [s for g in FIELD["groups"] for s in g["tales"]]


def a_tale(slug, extra=""):
    return f'<a href="/tales/{slug}/"{extra}>{esc(TALES[slug]["title"])}</a>'


def gods_anchor(name):
    return re.sub(r"[^a-z]+", "-", name.lower().replace("'", "")).strip("-")


# --- the pages --------------------------------------------------------------

def home():
    wall = "".join(f'<li><a href="/tales/{s}/" data-slug="{s}" data-title="{esc(TALES[s]["title"])}" aria-label="{esc(TALES[s]["title"])}">{cord(TALES[s]["shape"])}</a></li>' for s in ORDER)
    begin = "".join(f'<li>{cord(TALES[s]["shape"], 40, 120)}<div><h3>{a_tale(s)}</h3><p>{esc(FIELD["heard"][s])}</p></div></li>' for s in FIELD["begin"])
    runs = "".join(f'<li><h3><a href="/tales/#{g["id"]}">{esc(g["title"])}</a></h3><p>{esc(g["note"])}</p></li>' for g in FIELD["groups"][:3])
    count = words(len(TALES))
    page("", "The Reck", f"{count.capitalize()} stories from a people who were never hidden and never noticed.", f"""
<section class="opening">
<h1>They were never hidden. Nobody had asked twice.</h1>
<p class="lead">There is a people with no country, no costume and no word for themselves. They have {count} stories that we know of, about gods who are certain of something. They have been mending nets, minding children and driving carts among the rest of us for longer than we can show, and until lately nobody had noticed.</p>
</section>
<section class="wall" aria-labelledby="wall-h">
<h2 id="wall-h">The stories, as they are kept</h2>
<p class="cap">Each story has a cord with eight knots. It leans right where things go well and left where they go badly. An open knot means the teller will not say which.</p>
<ul class="cords">{wall}</ul>
<p class="which" aria-hidden="true"><span id="which">Choose a cord to read its story.</span></p>
</section>
<section class="account">
<h2>How they were noticed</h2>
<p>A ferry pilot and a night nurse, who live four hundred miles apart and have never met, each explained the same thing to somebody who was writing it down. The pilot was talking about a wheel, and the nurse about a shower that ran cold. Both said to give it one small push and wait. Both said it was only something their grandmother used to tell. Then both of them told {a_tale("needle")}, down to the thumbprint.</p>
<p>One story told twice might be a copy or a coincidence. So we asked for another.</p>
<h2>What we call them</h2>
<p><em>Reck</em> is an old word for paying heed. English has nearly lost it, and has kept the word for people who don't. They do not call themselves anything. When we tried our name for them on one teller, she thought about it and said that it would do.</p>
<h2>What took us so long</h2>
<p>Every story has a god in it, raised up by the belief of a great many people and sure of one thing. The god is nearly always right. Then the world does something the god has no room for. Tellers do not explain. A child who asks what a story means is told to listen to it again.</p>
<p>We wrote down the gods, the ferries and the weddings, and it was some time before one of us checked the arithmetic. The stories are correct. Bees do settle a tie that way. A river does steal a road like that. A salted flame held up against the sun does make the dark line darker. Whoever these people are, they have been paying attention.</p>
</section>
<section class="begin">
<h2>Where to begin</h2>
<ul class="picks">{begin}</ul>
<p class="onward"><a href="/tales/">All {count} stories</a></p>
</section>
<section class="runs">
<h2>Three that must be heard in order</h2>
<p>Each is told over four nights. By the fourth, somebody in the room usually sees the trouble before the gods do.</p>
<ul>{runs}</ul>
</section>
""", cls="home")


def tales_index():
    out = []
    for g in FIELD["groups"]:
        rows = "".join(
            f'<li data-slug="{s}" data-find="{esc((TALES[s]["title"] + " " + " ".join(TALES[s]["gods"]) + " " + " ".join(c["says"] + " " + c["name"] for c in teaches(s))).lower())}">'
            f'{cord(TALES[s]["shape"], 26, 84, knot=2.2)}<div><h3>{a_tale(s)}</h3><p>{esc(FIELD["heard"][s])}</p></div>'
            f'<p class="long meta-rail">{minutes(TALES[s]["body"])} min aloud</p></li>' for s in g["tales"])
        out.append(f'<section class="group" id="{g["id"]}"><h2>{esc(g["title"])}</h2>' + (f'<p>{esc(g["note"])}</p>' if g["note"] else "") + f"<ul>{rows}</ul></section>")
    page("tales", "The stories", "Every story collected so far, and where it was heard.", f"""
<h1>The stories</h1>
<p class="lead">{words(len(TALES)).capitalize()} so far, with where we heard each one. We have kept the order that tellers keep, where they keep one.</p>
<p class="find"><label for="find">Find a story</label><input id="find" type="search" autocomplete="off" placeholder="a god, a word, bees"></p>
<p id="none" hidden>Nobody has told us one about that. It may only mean that we have not asked.</p>
{"".join(out)}
<p>There are also <a href="/fragments/">ten stories we have in three tellings each</a>.</p>
""", here="/tales/", cls="list")


def teaches(slug):
    return [c for c in atlas.MAP["concepts"] if slug in c["tales"]]


def relations(slug):
    tale, rows = TALES[slug], []
    before = [s for s in tale["after"] if s in TALES]
    after = [s for s, t in TALES.items() if slug in t["after"]]
    if before:
        rows.append("<dt>Comes after</dt><dd>" + ", ".join(map(a_tale, before)) + "</dd>")
    if after:
        rows.append("<dt>Goes on in</dt><dd>" + ", ".join(map(a_tale, after)) + "</dd>")
    return rows


def tale_page(slug):
    tale, group = TALES[slug], GROUP[slug]
    i = group["tales"].index(slug)
    following = group["tales"][i + 1] if i + 1 < len(group["tales"]) and group["id"] != "alone" else None
    gods = "".join(f'<li><a href="/gods/#{gods_anchor(g)}">{esc(g)}</a>, certain that {esc(CANON["gods"][g]["certain"])}.</li>' for g in tale["gods"])
    rows = relations(slug)
    if tale["other"]:
        rows.append(f'<dt>Also told</dt><dd><a href="/tales/{slug}/other/">Another way</a>, by somebody who had not heard this one</dd>')
    note, end = tale["note"], ENDINGS[slug]
    place = "" if group["id"] == "alone" else f'<p class="in meta-rail"><a href="/tales/#{group["id"]}">{esc(group["title"])}</a>, {i + 1} of {len(group["tales"])}</p>'
    on = (f'<a class="next" href="/tales/{following}/"><span>Next night</span>{esc(TALES[following]["title"])}</a>' if following
          else '<a class="next" href="/tales/"><span>That is the end of it</span>Choose another story</a>')
    page(f"tales/{slug}", tale["title"], FIELD["heard"][slug], f"""
<article data-slug="{slug}">
<header>{place}<h1>{esc(tale["title"])}</h1>
<p class="heard">{esc(FIELD["heard"][slug])}</p>
<div class="laid">{cord(tale["shape"], 300, 44, "cord side", side=True)}<p class="meta-rail">{minutes(tale["body"])} minutes aloud</p></div></header>
<div class="follow" aria-hidden="true">{cord(tale["shape"], 48, 460, "cord follow-cord")}</div>
<div class="story" id="story">
{prose(tale["body"])}
</div>
<section class="says" aria-label="What the fieldworker says">
<p class="who meta-rail">The fieldworker says</p>
{prose(end["says"])}
</section>
<section class="hung" aria-label="Four lines">
<p class="who meta-rail">As the cord goes back</p>
<p class="verse">{"".join(f"<span>{esc(v)} </span>" for v in end["verse"])}</p>
</section>
<p class="done" id="done">{on}</p>
<aside class="notes" aria-label="Notes">
<details><summary>The plain account</summary>
<p class="heard">Set down for anybody who wants it. It is all true, and it will not help you with the story.</p>
<h3>What the story knows</h3><p>{inline(note["knows"])}</p>
<h3>A question to try on somebody</h3><p>{inline(note["ask"])}</p>
<h3>Where it stops being true</h3><p>{inline(note["ends"])}</p>
</details>
<h3>Who is in it</h3><ul>{gods}</ul>
{"<dl>" + "".join(rows) + "</dl>" if rows else ""}
</aside>
</article>
""", here="/tales/", cls="tale")
    if tale["other"]:
        title, body = tale["other"]
        body = re.sub(r"^\*Another telling.*?\*\n", "", body).strip()
        page(f"tales/{slug}/other", f"{title}, told another way", f"A second telling of {title}.", f"""
<article>
<header><p class="in meta-rail"><a href="/tales/{slug}/">Back to the usual telling</a></p><h1>{esc(title)}</h1>
<p class="heard">Told another way, by somebody who had not heard the usual one. Where the two disagree, most tellers side with the other.</p></header>
<div class="story">{prose(body)}</div>
<p class="done"><a class="next" href="/tales/{slug}/"><span>Now compare</span>The usual telling</a></p>
</article>
""", here="/tales/", cls="tale")


def gods_page():
    items = []
    for name, g in CANON["gods"].items():
        where = [s for s in ORDER if name in TALES[s]["gods"]]
        if not where:
            continue
        carries = f"<p>Carries {esc(g['carries'][0].lower() + g['carries'][1:])}.</p>" if g["carries"] else ""
        items.append(f'<li id="{gods_anchor(name)}"><h2>{esc(name)}</h2><p>{esc(g["is"][0].upper() + g["is"][1:])}.</p>'
                     f'<dl><dt>Certain that</dt><dd>{esc(g["certain"])}</dd><dt>Wants</dt><dd>{esc(g["wants"])}</dd><dt>Is in</dt><dd>{", ".join(map(a_tale, where))}</dd></dl>'
                     f'<details><summary>Where they are now, which gives away endings</summary><p>{esc(g["now"])}</p>{carries}</details></li>')
    page("gods", "Their gods", "Every god in the stories, what each is certain of, and what each one wants.", f"""
<h1>Their gods</h1>
<p class="lead">We have been told of {words(len(items))}. No one person makes a god, the tellers say, and no one person can argue with one. It takes a great many people believing the same thing, and then it stands up and walks.</p>
<p>We asked whether they still pray to them. One man said that he had never prayed to Kyber in his life, and that he thinks of him whenever he runs a bath.</p>
<ul class="gods">{"".join(items)}</ul>
""", here="/gods/", cls="pantheon")


def knowledge_page():
    told = [c for c in atlas.MAP["concepts"] if atlas.status(c) == "told"]
    rest = len(atlas.MAP["concepts"]) - len(told)
    fields = []
    for f in atlas.MAP["fields"]:
        mine = [c for c in atlas.MAP["concepts"] if c["field"] == f]
        have = [c for c in mine if atlas.status(c) == "told"]
        lack = [c for c in mine if atlas.status(c) != "told"]
        known = "".join(f'<li><p>{esc(c["says"])}</p><p class="from">{", ".join(a_tale(t) for t in c["tales"] if t in TALES)}</p></li>' for c in have)
        gone = "".join(f'<li>{esc(c["says"])}' + (f' <a href="/fragments/{c["study"]}/">We have three short tellings.</a>' if c.get("study") else "") + "</li>" for c in lack)
        fields.append(f'<section class="field"><h2>{esc(f)}</h2><p class="tally" aria-label="{len(have)} of {len(mine)} told">' + '<i class="k"></i>' * len(have) + "<i></i>" * len(lack) + "</p>"
                      + (f'<ul class="known">{known}</ul>' if known else "<p>Nobody has told us anything about this at all.</p>")
                      + (f'<details><summary>Not told to us yet: {words(len(lack))}</summary><ul class="lack">{gone}</ul></details>' if lack else "") + "</section>")
    pairs = "".join(f"<li>{esc(p['says'])}</li>" for p in atlas.next_up()[0])
    page("knowledge", "What they know", "What the stories turn out to know about the world, and where we have found no story.", f"""
<h1>What they know</h1>
<p class="lead">We made a list of things that are true about the world, {len(atlas.MAP["concepts"])} of them, and went through the stories looking for each. {words(len(told)).capitalize()} are there.</p>
<p>For the other {words(rest)} we have found no story. That may mean there isn't one. It may mean that nobody has told us, which is what we thought about the first {words(len(told))}.</p>
{"".join(fields)}
<section class="field"><h2>Stories we think exist</h2>
<p>Sometimes there is a story about one thing and a story about another, and the two would plainly make trouble if they ever met. We have come to expect a third. These are the ones we are listening for.</p>
<ul class="lack">{pairs}</ul></section>
""", here="/knowledge/", cls="knows")


def fragments():
    def tellings(fid):
        return [split_title(read(f"myths/studies/{fid}-{w}.md")) for w in ("claude", "gpt", "gemini")]
    rows = "".join(f'<li><h3><a href="/fragments/{f["id"]}/">{esc(f["title"])}</a></h3><p>{", ".join(esc(t) for t, _ in tellings(f["id"]))}</p></li>' for f in FIELD["fragments"])
    page("fragments", "Told three ways", "Ten short stories, each collected from three tellers who had never met.", f"""
<h1>Told three ways</h1>
<p class="lead">Ten short stories, each from three tellers who had never met. The names change and so do the jokes. What happens does not.</p>
<p>We are not sure these belong with the others. Nobody has ever tied a cord for one.</p>
<ul class="plain">{rows}</ul>
""", here="/tales/", cls="list")
    for i, f in enumerate(FIELD["fragments"]):
        three = tellings(f["id"])
        jump = " ".join(f'<li><a href="#t{n}">{esc(t)}</a></li>' for n, (t, _) in enumerate(three, 1))
        parts = "".join(f'<section class="story" id="t{n}"><h2>{esc(t)}</h2>{prose(re.sub(r"^[*]A study by.*?[*]" + chr(10), "", b).strip())}</section>' for n, (t, b) in enumerate(three, 1))
        nxt = FIELD["fragments"][(i + 1) % len(FIELD["fragments"])]
        slip = f'<aside class="notes"><h2>Notes, for afterwards</h2><p>{esc(f["slip"])}</p></aside>' if f["slip"] else ""
        page(f"fragments/{f['id']}", f["title"], f"{f['title']}, as told by three people who had never met.", f"""
<article>
<header><p class="in meta-rail"><a href="/fragments/">Told three ways</a></p><h1>{esc(f["title"])}</h1><ol class="jump">{jump}</ol></header>
{parts}
{slip}
<p class="done"><a class="next" href="/fragments/{nxt["id"]}/"><span>Another, told three ways</span>{esc(nxt["title"])}</a></p>
</article>
""", here="/tales/", cls="tale three")


def study_page():
    rules = "".join(f'<li><h3>{esc(r["rule"])}</h3><p>{esc(r["why"])} We had this from {a_tale(r["tale"])}.</p></li>' for r in FIELD["rules"])
    page("study", "The study", "How the stories are collected, and the rules we keep.", f"""
<h1>The study</h1>
<p class="lead">It is easy to go looking for a lost people and come home with your own reflection. These are the rules we try to keep. We thought we had brought them with us, and then found every one of them in the stories.</p>
<ol class="rules">{rules}</ol>
<section><h2>What we do not know</h2>
<p>We do not know how many of them there are, or how long they have been here. We do not know whether they have a language, because everyone we have met tells the stories in whatever language they were asked in. None of the places can be found on a map. Tellers are patient about this. One pointed out that we had not found the tellers on a map either.</p>
<p>We do not know why nobody noticed. Our best guess is that each person who ever heard one of these took it for a family story, and thought that it was only theirs.</p></section>
<section><h2>After each story</h2>
<p>One of us stayed longer than the rest and writes something at the end of each story. We have asked for it to be made clearer. We no longer ask.</p>
<p>The four lines after that are not ours. They are said by whoever hangs the cord back on its rail, and they are not always the same four. There is a plain account as well, folded up underneath, for the days when only that will do.</p></section>
<section><h2>If you know one</h2>
<p>You may. Think of something odd and exact that you were told as a child about bread, or bees, or how to tell when a storm is leaving. If it had a god in it, write it down before you decide that it is nothing.</p></section>
""", here="/study/", cls="study")


def about_page():
    """The one page that speaks plainly."""
    page("about", "About", "What this site really is, how it was made, and which parts of it are true.", f"""
<h1>About</h1>
<p class="lead">The Reck are invented. There is no such people, no fieldwork, no ferry pilot and no night nurse. Every other page on this site is written as if there were. This one is not.</p>
<section><h2>What is true</h2>
<p>The science. Each of the {words(len(TALES))} stories is built on something real, such as why a delay makes a steering wheel dangerous, how bees settle a tie, or why some endless things are larger than others. Folded up at the end of each story is a plain account, which says what that is and where the story stops being a good guide to it.</p>
<p>In the plain account, real people, dates and experiments are real. When it says that something could not be found, that is the part that was made up. When a story and a science book disagree, believe the book. If anything here makes you want to stand out in a storm, look at the sun through glass, or treat an illness, please don't.</p></section>
<section><h2>What it is for</h2>
<p>RECK stands for Reverse Engineering Cultural Knowledge. People have always passed on hard-won knowledge as stories, often without knowing that they were doing it. This project runs that backwards. It starts from the knowledge and writes the stories that might have carried it.</p>
<p>The question behind it is whether somebody who has met two ideas as characters will see trouble coming when the two meet, without being told. That has not been tested on people yet, so nothing here claims to teach better than a good lesson would.</p>
<p>The study of a lost people is a way of showing the stories. It lets each one arrive the way such things do, from a person in the middle of doing something else.</p>
<p>The shape of each page, a story and then a comment that does not explain it and then four lines, was learned from the <em>Gateless Gate</em>, a collection of forty-eight Chan cases made in China by Wumen Huikai in about 1228. It is far better than this, and is not a set of riddles. If you like the shape, go and read it.</p></section>
<section><h2>Who wrote it</h2>
<p>A person had the idea, set the direction and decided what stayed. The stories were written by language models, GPT, Claude and Gemini, mostly working without seeing one another's work, then read cold and corrected by each other. Each model wrote most of the plain accounts of its own stories. The fieldworker and the four lines are mostly Claude's, and GPT's in the first four stories. The rest of the fieldwork and this page are Claude's. Some mistakes will have got through.</p>
<p>The ten stories <a href="/fragments/">told three ways</a> were a trial. All three models were given the same outlines, to see how differently they would tell them. The three tellers who had never met are the three models.</p>
<p>The cords are real in one sense. Each was plotted from the outline its story was written to, eight points of rising and falling fortune, after an idea of Kurt Vonnegut's.</p></section>
<section><h2>Borrowed names</h2>
<p>Most of the gods are new. A few have old names, among them Ma'at from Egypt, Nisaba from Sumer, and Tyche, Ananke and Sophia from Greece. What they do here is made up. It is not a description of what anybody believed.</p></section>
<section><h2>The rest</h2>
<p>The site remembers which stories you have finished and whether you chose the night page. That is kept in your own browser and sent nowhere. There are no cookies, no accounts and no counters.</p>
<p>The text is set in Brygada 1918, a typeface that was made in Poland, lost, and found again in a museum many years later. That part is true. The rest is in Familjen Grotesk. Both are free to use under the Open Font License. The small field labels borrow a typewriter face from your own device.</p></section>
""", cls="study")


def main():
    load()
    DIST.mkdir(parents=True, exist_ok=True)
    for name in ("tokens.css", "style.css", "reck.js", "early.js", "icon.svg", "staticwebapp.config.json"):
        shutil.copy(SITE / name, DIST / name)
    shutil.copytree(SITE / "fonts", DIST / "fonts", dirs_exist_ok=True)
    home(), tales_index(), gods_page(), knowledge_page(), study_page(), about_page(), fragments()
    for slug in TALES:
        tale_page(slug)
    page("404.html", "Nobody here", "There is no page here.", """
<h1>Nobody has told us that one.</h1>
<p class="lead">There is no page here. It may have been moved, or it may never have been written down.</p>
<p class="onward"><a href="/tales/">See the stories we do have</a></p>
""", cls="list")
    slips = [f"{f.relative_to(DIST)}: {m[0]}" for f in DIST.rglob("*.html") if f.parent.name != "about"
             for m in re.finditer(r"\b(?:GPT|Claude|Gemini|language models?|fiction\w*|are invented|is invented|inventions)\b", f.read_text(encoding="utf-8"))]
    if slips:
        sys.exit("Out of character:\n" + "\n".join(slips))
    broken = set()
    for f in DIST.rglob("*.html"):
        for link in re.findall(r'(?:href|src)="(/[^"#]*)(?:#([^"]*))?"', f.read_text(encoding="utf-8")):
            target = DIST / link[0].lstrip("/")
            target = target / "index.html" if link[0].endswith("/") else target
            if not target.exists() or (link[1] and f'id="{link[1]}"' not in target.read_text(encoding="utf-8")):
                broken.add(f"{f.relative_to(DIST)} links to {link[0]}#{link[1]}")
    if broken:
        sys.exit("Broken links:\n" + "\n".join(sorted(broken)))
    print(f"{len(list(DIST.rglob('*.html')))} pages, {len(TALES)} stories")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
