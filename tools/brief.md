# Brief for one storyteller

You are writing one myth. Other writers are writing the others, and you will not see them. **Do not open any file in `myths/`, `commentary/`, `chronicle/` or `pantheon/`.** Anything you need is here or in your kernel.

## The world

- Gods are made by belief in the mass. A creed held by multitudes stands up and walks. No single person or village makes a god, and none can wound, trick, instruct or outwit one.
- They are vast. When a god acts, coasts move. Each is a concept perfected, and is *certain* of its dominion. That certainty is magnificent and nearly always deserved.
- Reality does not kneel. The story is what happens when the certainty meets a fact. The science is carried by events. It is never explained and never named.
- Mortals pray, burn, bring, beg, praise, suffer. A mortal never calmly solves the god's problem. What changes a god is the world, another god, its own act, or the turning of a whole people.
- Prayer in the mass is strength, even when the god is wrong.

## The shape

Your kernel names one of Kurt Vonnegut's shapes: the protagonist's fortune, good to ill, from beginning to end. Hit it. A reader should be able to draw the curve.

- **Man in Hole** — trouble, then out of it, ending a little higher than the start.
- **Boy Meets Girl** — finds something wonderful, loses it, gets it (or something of it) back.
- **Cinderella** — gifts in steps, a sudden fall that is not all the way down, then off-the-scale joy.
- **New Testament** — gifts, a catastrophic fall, then joy past measuring.
- **Creation Story** — gift upon gift, each larger.
- **Old Testament** — gifts, then a fall for good.
- **From Bad to Worse** — starts low and goes lower.
- **Which Way Is Up** — as in *Hamlet*. We honestly cannot tell the good news from the bad. Never settle it.

Triumph must be paid for. No list of wins. In a dark shape let there be real joy on the way.

## Complete means

1. Somebody wants something particular, and we know it early.
2. Something real opposes it.
3. There is a turn: a choice or a discovery that changes the direction. An escalation is not a turn.
4. Something is different for good.
5. The ending answers the question the opening raised.

## Voice

Oral and exact, told as if it happened. Concrete nouns, live verbs, some comedy. Short scenes, spare dialogue in curly quotes. 550 to 900 words. No moral, no explanation, no modern terms, no science words, no semicolons.

Worn out here, so avoid: a calm ironic last line in which the god has learned nothing; "He had never" as a refrain; a hair of difference that is ignored; a crowd that grows while the god fails; similes in every paragraph; eyes like lamps; opening on "There was a".

## How you will write it

This is an adaptation of Recoding-Decoding. You are the completion engine, and a separate program is the editor. It gives you a noun, then one three-letter stem at a time. You cannot see the next stem until a passage is accepted.

1. Start, from the repository folder: `RECK_DRAFTS="$D" python tools/editor.py start SLUG --passages N`. `D`, `SLUG` and `N` are in your kernel. Let the noun colour the whole tale without being its subject.
2. Write **one passage** of two to six sentences. Its first word must begin with the stem. Take the *first strong word the stem suggests*, even an awkward one, and let it take the story somewhere you had not meant to go. Do not write ahead, and do not bend it back to a plan. Submit it in a single Bash command:

   ```
   cat > "$D/SLUG.txt" <<'EOF_PASSAGE'
   Your passage.
   EOF_PASSAGE
   RECK_DRAFTS="$D" python tools/editor.py add SLUG "$D/SLUG.txt"
   ```

   Begin a passage with `* * *` and a blank line where a scene breaks. A passage may run to several paragraphs.
3. Repeat until it says the draft is complete. Never restart, and never open or edit the state file.
4. Then polish once, as the paper does. Fix grammar, continuity and rhythm. Keep the first word of every passage, and keep whatever is strange. Do not smooth it back into the expected story. Check the five points above and the shape, and repair them if they fail.
5. Save the finished tale to `myths/SLUG.md`, replacing whatever is there without reading it. The form is `# Title`, a blank line, then the story. Use a Bash heredoc.
6. Save commentary to `$C/SLUG.md` in exactly this form, plain and accurate, in at most 170 words:

   ```
   ## Title

   [Story](../myths/SLUG.md) · What the science is, how the tale carries it, and what is invented.

   **Transfer prompt** — A question in a completely different setting that the reader can now answer.

   **Boundary** — Where the analogy or the science stops being true.
   ```
7. Reply in under 90 words: the noun and stems, where a stem took you somewhere unplanned, the last line, and any fact a later tale must not contradict. Start no subagents. Change no other files.
