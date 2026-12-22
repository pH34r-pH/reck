"""The spine every tale shares: eight beats, and a line of fortune for each shape.

The beats stay the same from tale to tale. The shape says how well things are going for the
protagonist at each one, from -5 to +5. The random stems decide what happens.
"""
BEATS = [
    ("The want", "What the god wants for itself, and who is praying. Both are plain before this beat ends."),
    ("The certainty", "The god's dominion, seen working. It is magnificent, and deserved."),
    ("The gift", "Something is given, won or found, and it matters."),
    ("The fact", "The world does the one thing the certainty has no room for."),
    ("The answer", "The god answers the fact in its own way, with all it has, and that has consequences."),
    ("The turn", "The god chooses or discovers, and the direction changes. This is its own act. In a dark shape it may be the wrong choice, or a refusal."),
    ("The price", "What the turn costs, on the page, in people and things we have met."),
    ("The mark", "What is different for good, in the world as well as the god. The question of the first beat is answered, or in Which Way Is Up it is asked again and hurts more."),
]
# None means that it must read as good news and bad news at once.
TRACKS = {
    "Man in Hole": [1, 2, 0, -2, -4, -2, 1, 3],
    "Boy Meets Girl": [-1, 1, 4, 2, -3, -4, 0, 4],
    "Cinderella": [-3, -1, 2, 4, -3, -1, 2, 5],
    "New Testament": [0, 2, 4, 1, -5, -4, 1, 5],
    "Creation Story": [-1, 0, 1, 2, 3, 4, 4, 5],
    "Old Testament": [2, 3, 5, 4, 1, -2, -4, -5],
    "From Bad to Worse": [-2, -1, -2, -3, -2, -4, -4, -5],
    "Which Way Is Up": [None] * 8,
}
# The low end is what the best short tales needed. Shapes with more turns may take more room.
LENGTH = {
    "Man in Hole": (900, 1500), "Creation Story": (900, 1400), "From Bad to Worse": (900, 1700), "Old Testament": (900, 1700),
    "Which Way Is Up": (900, 1700), "Boy Meets Girl": (900, 1900), "Cinderella": (1200, 2000), "New Testament": (1200, 2000),
}


def fortune(shape, beat):
    value = TRACKS[shape][beat]
    return "good and bad at once" if value is None else f"{value:+d}"


def beat_of(passage, passages):
    """Which beat a passage belongs to, counting both from zero."""
    return min(7, passage * 8 // passages)


def cue(shape, passage, passages):
    beat = beat_of(passage, passages)
    first = passage == 0 or beat_of(passage - 1, passages) != beat
    name, job = BEATS[beat]
    return f"Beat {beat + 1} of 8, {name}. Fortune {fortune(shape, beat)}." + (f" {job}" if first else " It continues.")


def describe(shape):
    return "\n".join(f"{i + 1}. **{name}** (fortune {fortune(shape, i)}) — {job}" for i, (name, job) in enumerate(BEATS))
