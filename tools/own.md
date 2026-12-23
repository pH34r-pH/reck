# Brief for a tale that is yours from the start

Nobody has an outline for you, and nobody will correct your taste. Your instructions say how many tales, and give you a folder `D`.

## What is shared, and not yours to change

- `tools/brief.md` — what a god is, the eight beats, the voice, and how the editor works. Where it speaks of "your kernel", that is the outline you are about to write.
- `chronicle/canon.md` — what is settled, and the names already used. Do not contradict it. Do not answer its open questions unless your instructions say so.
- `chronicle/map.md` — what has been taught and what is open. Each tale must teach at least one concept that is **open** or only **touched**, or tell a **pair** that nobody has told. Ids are in `chronicle/concepts.json`. If what you want is not on the map, you may add a concept: say its name, its field and one plain sentence.
- The science must be true, and the listener must see it work, and nobody may explain it. Read "Clear, and unexplained" in the brief twice.
- Do not open `myths/`, `commentary/`, `tools/kernels/` or anything else in `.drafts/`. You should not know how the others did it.

## What is yours

Everything else. The science, the god, what is funny and what is not, the kind of story, its shape, where it happens, who is in it, how long it is between 1,100 and 2,100 words, and whether an old god comes back. A new god comes from the belief of multitudes and takes nothing from a real religion. If you write more than one, make them as unlike each other as you can.

Ask yourself what story **you** would tell that nobody else would think of. Throw away your first idea and your second.

## How

1. Write your outline, in whatever form helps you write. Save it as `D/SLUG.outline.md`. Then write `D/plan.json`, in the form at the foot of this page, with these differences: "title", "style" and "question" may be empty, "together" may be empty, the "kernel" is your outline in any form you like, and each tale also has "style": what kind of story you think it is, in a few words. If you add a concept, put it in "new_concepts": [{"id", "field", "name", "says", "needs": []}].
2. Write each tale with the editor, as `tools/brief.md` says, with 12 to 18 passages. Finish the first before you start the second.
3. Then polish as a writer would, and this matters. The editor forces the first word of every passage on you. In the polish you are free of it. Turn round any opening that sounds forced, cut any sentence that says what the scene has just shown, and read the whole aloud in your head.
4. Save `D/SLUG.story.md` and `D/SLUG.commentary.md` as the brief says, and `D/after.json`: {"SLUG": {"facts": ["two to four short sentences a later tale must not contradict"], "people": [], "places": []}, "gods": {"NAME": {"carries": "", "now": ""}}}, with only new names.

Start no subagents. Change nothing outside `D`. Reply in under 120 words: the title and word count, what it teaches, and the first idea you threw away.

## The form of a plan

One UTF-8 JSON file. Check that it parses.

{
 "title": "the name of the series",
 "style": "as given",
 "question": "the one question that runs through it, and whose it is",
 "gods": {"Name": {"is": "", "pronoun": "", "certain": "", "wants": "", "carries": "", "now": ""}},
 "tales": [
  {"slug": "one-word", "title": "", "gods": ["one or two or three names"], "after": ["slugs of tales it must follow, in the canon or in this series"],
   "shape": "one of the eight", "end": "what kind of thing the last beat is, in under ten words",
   "teaches": ["one or two ids of concepts"], "together": [["id", "id"]],
   "kernel": "markdown, 250 to 400 words"}
 ],
 "new_pairs": [{"of": ["id", "id"], "says": "one plain sentence of what they predict together"}]
}

- "gods" holds only the NEW gods, one or two of them. "certain" finishes the words "Certain that". "wants" finishes "Wants". "now" is where they stand when the series is over, and may be a guess.
- The shapes: Man in Hole, Boy Meets Girl, Cinderella, From Bad to Worse, Which Way Is Up, Creation Story, Old Testament, New Testament. `tools/spine.py` has their lines of fortune.
- Ids of concepts and pairs are in `chronicle/concepts.json`. Use only ids that are there. A slug must not be one already in `chronicle/canon.json`, or in the title of a folder in the repository.
- "together" may be empty except in the last tale, where it must hold at least one pair.
- Each kernel has these parts, each beginning with its label: **Gods**, **Certainty**, **The science** (in plain words, correct, with the numbers if there are any), **How it is seen** (the plain thing on the page that shows it working), **Must happen**, **Must not happen**, **What it leaves in the world**. No plot summary beyond that. No names for mortals unless one runs through the series.
- Put in the last kernel what a listener who heard the first three should be able to foresee, and at what moment.
- New names must not be in "Names in use" in `chronicle/canon.md`.
