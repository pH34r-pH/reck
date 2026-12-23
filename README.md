# RECK · Reverse Engineering Cultural Knowledge

*How much of a lifetime's learning can another mind recover from a story?*

A furnace god wants only to be told goodbye. A god with a golden mouth wants to be answered by somebody who was not ordered to. Start with **[The Death of the Fire Within](myths/fire.md)**, **[The Bearer of Heaven](myths/spheres.md)** or **[The Last Hound](myths/hound.md)**. Read the [commentary](commentary/README.md) afterward.

There are forty-six tales. Twelve of them make three series, each by one writer, and each with a question that only the last tale answers. Read them in order. By the fourth you may see the trouble before the gods do.

- **Why Not Me**, an epic — [The Seven Ferries of Gala](myths/ferries.md), [Nine Hundred Steps](myths/stair.md), [The Thirty-Ninth Drawer](myths/drawer.md), [The Boy Who Must Not Scratch](myths/itch.md). Everybody on the ship took the sickness but one child, and she would like to know why.
- **The Bride Water**, a tragedy — [Everybody's Uncle](myths/inlaws.md), [The Ferry at the Foot of the Stairs](myths/drawsteps.md), [A Road for One Night](myths/borrowcut.md), [Rilla's Crossing](myths/bridewater.md). A ferryman's little girl asks if there will be enough water left for her own wedding.
- **The Kept Warmth**, quiet — [The Wall of Dry Ash](myths/mortar.md), [Six Blue Chips](myths/glaze.md), [The Stone in the Iron Box](myths/pebble.md), [The Circle in the Frost](myths/pane.md). A stove-setter paints rings on false eggs, and three gods try to save her some heat.

The other thirty-four can be read in any order, but these belong together:

- **Praxis, who betters things** — [The Longest Road](myths/road.md), [The Swiftest Ship](myths/ship.md), [The Kingdom Without Hunger](myths/hunger.md), [The Smallest Guest](myths/smallest.md), [The Empty Mill](myths/mill.md), [The Guest at Low Ansel](myths/guest.md), [The Whole Road There](myths/hill.md). Read [The Last Petition of the God Between](myths/span.md) before *Low Ansel*, and [The Three Orchards](myths/orchards.md), where Tyche comes from, before *Whole Road*.
- **Signa, who receives** — [The Night of No Lamps](myths/lamps.md), [The Bell at Upper Teth](myths/bell.md), then *Hunger*, then [The Hour of the Two Armies](myths/hour.md).
- **Ma'at, who measures** — *Fire*, [The Mended Beam](myths/beam.md), [The Great Triangle](myths/triangle.md). Dissona goes from *Beam* to [The Queen of No](myths/bees.md).
- **Kyber, who sets straight** — [One Supper at Quay](myths/river.md), [The Still Needle](myths/needle.md).
- **Forma, who makes small** — [Four Words for the Mountain](myths/rhyme.md), [The House of Every Word](myths/shelf.md).
- **Therma, who warms** — [The Bowl of Broth](myths/broth.md), [The Goddess in the Still](myths/roses.md).

Of the thirty-four, these stand alone: [The Last Hound](myths/hound.md), [Three Tails for a Head](myths/tails.md), [The Fourth Boom](myths/booms.md), [The Salt in the Sun](myths/slit.md), *The Three Orchards*, *The Bearer of Heaven*, [The Best of All Figs](myths/fig.md), [The Sails That Came Home](myths/sails.md), [The Face in the Copper Roof](myths/lightning.md), [The Second Thunder](myths/thunder.md), [The Children of the Crucible](myths/crucible.md). [The Four Keys of Ananke](myths/locks.md) and [The Narrow Kingdom](myths/narrow.md) follow *Bearer*.

Ten of them have [another telling](myths/alternates/README.md), by a different writer. There are also thirty short [studies](myths/studies/README.md), ten tales each told three ways.

For joy, try *Three Tails*, *Boy Who Must Not Scratch*, *Whole Road*, *Crucible*, *Bearer*, *Roof*, *Triangle* or *Low Ansel*.

## The thesis

**Learning two principles through separate recurring characters improves unprompted prediction when those principles interact.**

RECK builds a coherent narrative approach to learning scientific concepts. The gods are raised up by the belief of multitudes. Each is its principle made perfect, and is certain of it. The stories begin where that certainty meets a world that will not kneel. Each god carries a principle, a desire and a limit from tale to tale. A reader who knows two of them should see trouble coming when they share a room. The Pantheon of Machine Gods is the whole cast, and it grows as the stories need it. The thesis guides how the tales are written. The studies can follow the stories.

### Later

Two wider questions remain open and wait behind the narrative work: how practices survive disruption, and how language transmits experience. Their notes and roadmap entries stay in place.

## The reader

The tales can be read as a website, which presents them as the study of a people who were never hidden and never noticed. `python site/build.py` makes it from the files in this repository, and every push to `main` publishes it. Every page treats the Reck as real except [About](https://reck.ph34r.dev/about/), which says plainly what is invented. A new tale needs three things in [`site/field.json`](site/field.json): where it was heard, what the fieldworkers could not find, and which stories it is kept with. It also needs an ending in [`site/endings.json`](site/endings.json), which is something the fieldworker says and four lines from the Reck. [The brief for that](tools/fieldworker.md) learns its shape from the *Gateless Gate*. It is at [reck.ph34r.dev](https://reck.ph34r.dev).

## Finding your way

| Where to go | What's inside |
| --- | --- |
| [Research foundations](research/README.md) | Cultural persistence, language as distillation, indirect learning |
| [Roadmap](research/roadmap.md) | RECK-01 through RECK-58, each with a test or deliverable |
| [Observatory](observatory/README.md) | A pilot for transfer across disciplines |
| [Pantheon](pantheon/README.md) | Cast, relationships and limits of the analogies |
| [Chronicle](chronicle/README.md) | Seven ages, independent discoveries and the dead gods |
| [Knowledge map](chronicle/map.md) | Which concepts have been told, which are open, and which are ready to meet |
| [Continuity ledger](chronicle/canon.md) | Who is where, what they carry and what they have learned |
| [Orders and rites](world/README.md) | Custodians, Divers and the Archive |
| [Story workshop](myths/workshop.md) | Rules, story shapes, how the tales are written |
| [Tools](tools/brief.md) | The writer's brief, story kernels, card and stem draws |

This is a founding draft. Stories are fiction. Historical readings are linked separately. Research entries are proposals, with no learner outcomes claimed.

## Contributing

For a new myth, submit the tale and its commentary separately. Include a prediction the reader could make, a situation where the analogy fails, and sources for the underlying history. For a study, identify its roadmap ID, comparison group, disconfirming result and reproducible materials. Record disputed attributions in the Chronicle.
