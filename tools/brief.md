# Brief for one storyteller

You are writing one myth. Other writers are writing the others, and you will not see them. **Do not open any file in `myths/`, `commentary/`, `chronicle/` or `pantheon/`, and do not read other writers' drafts.** Anything you need is here or in your kernel. The kernel holds the settled canon.

## The world

- Gods are made by belief in the mass. A creed held by multitudes stands up and walks. No single person or village makes a god, and none can wound, trick, instruct or outwit one.
- They are vast. When a god acts, coasts move. Each is a concept perfected, and is *certain* of its dominion. That certainty is magnificent and nearly always deserved.
- Reality does not kneel. The story is what happens when the certainty meets a fact. The science is carried by events. It is never explained and never named.
- Mortals pray, burn, bring, beg, praise, suffer. A mortal never calmly solves the god's problem. What changes a god is the world, another god, its own act, or the turning of a whole people.
- Prayer in the mass is strength, even when the god is wrong.

## The spine

Every tale in the cycle goes through the same eight beats, in order: the want, the certainty, the gift, the fact, the answer, the turn, the price, the mark. Your kernel lists them, with a fortune from -5 to +5 for each. That line is one of Kurt Vonnegut's story shapes. The editor tells you the beat as you go.

- Give each beat its own scene, with somebody in it who wants something. **Let the fortune be felt before it changes.** Joy needs a scene as much as disaster does.
- The turn belongs to the god. It is a choice or a discovery. An escalation is not a turn.
- The mark answers the want. Something is different for good.
- Triumph must be paid for. No list of wins. In a dark shape let there be real joy on the way. In *Which Way Is Up*, never settle which is the good news.

The spine is fixed. Everything that happens on it is yours and the stems'.

## Voice

Oral and exact, told as if it happened. Concrete nouns, live verbs, some comedy. Spare dialogue in curly quotes. No moral, no explanation, no modern terms, no science words, no semicolons.

**A listener who hears it once must be able to follow it.** When the plot depends on how a thing works, a gate, a gutter, a pair of scales, show it working plainly before it goes wrong. Use the length you are given to be clear and to let scenes breathe. Do not use it for ornament.

- **Everything comes back.** A stem may bring in a gander, an auction or a dog. Give it a job in the story and use it again. A side trip with its own cast that never returns is the commonest fault in long drafts.
- **This may be the only tale the listener ever hears.** If you use something from an earlier tale, say in half a line what happened.
- **Tell each thing once.** If the god tries something twice, the second time must be different in kind. After the climax, get out quickly.
- **Say plainly why things change.** When a face goes out or a crowd turns, the listener should know the cause at once, even if the god does not.

Worn out here, so avoid: a calm ironic last line in which the god has learned nothing; "He had never" as a refrain; a hair of difference that is ignored; similes in every paragraph; joy that moves the tide; the cure being only to hold back, unless your kernel asks for it; paragraphs that open on a bare noun.

## How you will write it

This is an adaptation of Recoding-Decoding. You are the completion engine, and a separate program is the editor. It gives you a noun, then one three-letter stem at a time. You cannot see the next stem until a passage is accepted.

Your instructions give you a folder `D`, a `SLUG`, a shape and a number of passages `N`. Work from the repository folder.

1. Start: `RECK_DRAFTS="$D" python tools/editor.py start SLUG --shape "SHAPE" --passages N`. Let the noun colour the whole tale without being its subject.
2. Write **one passage** of about 90 to 130 words. Its first word must begin with the stem. Take the *first strong word the stem suggests*, a verb or a name as readily as a noun, and let it take the story somewhere you had not meant to go. Do not write ahead, and do not bend it back to a plan. Save it to `$D/SLUG.txt` as UTF-8, then submit it with `RECK_DRAFTS="$D" python tools/editor.py add SLUG "$D/SLUG.txt"`.

   Begin a passage with `* * *` and a blank line where a scene breaks. A passage may run to several paragraphs.
3. Repeat until it says the draft is complete. Never restart, and never open or edit the state file.
4. Then polish once. `python tools/editor.py show SLUG` prints the draft. Fix grammar, continuity, clarity and rhythm. Keep whatever is strange. Do not smooth it back into the expected story.
5. Save the finished tale to `$D/SLUG.story.md` in the form `# Title`, a blank line, then the story.
6. Save commentary to `$D/SLUG.commentary.md` in exactly this form, plain and accurate, in at most 170 words. `NAME` is the part of SLUG before any hyphen.

   ```
   ## Title

   [Story](../myths/NAME.md) · What the science is, how the tale carries it, and what is invented.

   **Transfer prompt** — A question in a completely different setting that the reader can now answer.

   **Boundary** — Where the analogy or the science stops being true.
   ```
7. Reply in under 90 words: the noun, where a stem took you somewhere unplanned, the last line, and new facts and names that a later tale must not contradict. Start no subagents. Change no other files.
