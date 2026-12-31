"""The library of finished stories, one text file per story. The format is explained in docs/story-format.md."""

import random
import re
from pathlib import Path

from . import people as P
from . import places as Q
from .topics import CROWD, EVENTS, TAGS, TOPICS

FOLDER = Path(__file__).parent / "stories"
SHORT = 11  # a story with at most this many lines is a short one, about half a minute
TIMES = ("morning", "day", "sunset", "night")
FRAMINGS = ("wide", "full", "medium", "close")
HEADER = ("title", "topic", "hero", "sign", "wears", "does", "cast", "description")
MOODS = (*P.MOODS, "proud", "asleep")

# Other words that mean the same thing, used to find the moment when a thing is mentioned.
SAY = {
    "phone": "phones?|call",
    "clock": "clocks?|watch",
    "money": "money|cash|coins?|pay|paid",
    "bag": "bags?|suitcase|purse",
    "letter": "letters?|note|envelope|paper",
    "photo": "photos?|pictures?|portrait",
    "television": "tv|television|screen",
    "bread": "bread|loaf|baker\\w*",
    "lantern": "lanterns?|lamps?|lights?|torch\\w*",
    "flashlight": "flashlight|torch",
    "gift": "gifts?|presents?",
    "box": "box(es)?|crates?|chest",
    "grave": "graves?|cemetery",
    "clock tower": "clock tower|tower",
    "cake tower": "huge cake|giant cake",
    "ball": "balls?",
    "hole": "holes?|pit",
    "bell": "bells?",
    "mask": "masks?",
    "safe": "safe|vault",
    "key": "keys?",
    "robot": "robots?|machine",
    "fire": "fire|flames?|burn\\w*",
}


class StoryError(ValueError):
    """Something in a story file is not right. The message says where, and what is allowed."""


# Characters that can take over a terminal or make text look different from what it is: control codes
# (C0 and C1) and the codes that turn the writing direction around. Tabs and line ends are fine, and so
# are the invisible characters that emoji, Arabic, Hebrew or Hindi need.
UNSAFE = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")


def plain(text):
    """The text without anything that could change the terminal it is printed in."""
    return UNSAFE.sub("?", str(text))


def pace(lines):
    """How fast the voice speaks. Long stories with few words are told a little slower."""
    if len(lines) <= SHORT:
        return 1.08
    return round(min(1.08, max(0.96, 1.08 * sum(len(x.split()) for x in lines) / 190)), 3)


def where(th, low):
    w = low.split()
    r = re.compile("\\W*(" + SAY.get(th, re.escape(th.split()[0]) + "s?") + ")\\b")
    return next((i for i, x in enumerate(w) if r.match(x)), 0) / max(1, len(w))


def narration(story):
    return "\n".join(line["narration"] for line in story["scenes"])


def one_of(value, allowed, what, at):
    if value not in allowed:
        raise StoryError(f"{at}: {what} is '{value}', but it has to be one of: {', '.join(allowed)}")
    return value


def who(text, names, at):
    """'the old man sit sad' becomes ('the old man', 'sit', 'sad')."""
    parts = text.rsplit(" ", 2)
    if len(parts) != 3:
        raise StoryError(f"{at}: '{text}' has to be a person, a movement and a mood, for example 'me walk happy'")
    one_of(parts[0], names, "the person", at)
    one_of(parts[1], P.ACTIONS, "the movement", at)
    one_of(parts[2], MOODS, "the mood", at)
    return parts[0], parts[1], "happy" if parts[2] == "proud" else parts[2]


def parse(text, name="story"):
    """Reads one story and checks every word in it."""
    head, lines, name = {}, [], plain(name)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if bad := UNSAFE.search(text):
        number = text.count("\n", 0, bad.start()) + 1
        raise StoryError(
            f"{name}, line {number}: there is an invisible control character (U+{ord(bad[0]):04X}), please remove it"
        )
    for number, row in enumerate(text.splitlines(), 1):
        row, at = row.strip(), f"{name}, line {number}"
        if not row or row.startswith("#"):
            continue
        if "|" in row:
            lines.append((at, [x.strip() for x in row.split("|")]))
        elif not lines and ":" in row:
            key, value = row.split(":", 1)
            head[one_of(key.strip().lower(), HEADER, "the setting", at)] = value.strip()
        else:
            raise StoryError(f"{at}: expected 'setting: value' or a story line with | between the columns")
    missing = [key for key in ("title", "topic", "hero", "sign") if not head.get(key)]
    if missing:
        raise StoryError(f"{name}: missing at the top: {', '.join(missing)}")
    if len(lines) < 4:
        raise StoryError(f"{name}: a story needs at least 4 lines")
    one_of(head["topic"], tuple(TOPICS), "topic", name)
    one_of(head["hero"], ("boy", "girl"), "hero", name)
    cast = {}
    for entry in filter(None, (x.strip() for x in head.get("cast", "").split(","))):
        person, _, kind = (x.strip() for x in entry.partition("="))
        one_of(kind.rstrip("*"), (*P.KINDS, "twin"), f"the kind of '{person}'", name)
        cast[person] = kind
    names, scenes, seen = ("me", "a townsperson", "everybody", *cast), [], set()
    for at, columns in lines:
        if len(columns) > 8:
            raise StoryError(f"{at}: more than 8 columns")
        spoken, place, main, other, thing, crowd, event, framing = columns + [""] * (8 - len(columns))
        place, _, time = place.rpartition(" ")
        main = who(main, names, at)
        other = who(other, [x for x in names if x != "everybody"], at) if other else (None, "stand", "calm")
        event = event or "none"
        scenes.append(
            dict(
                narration=spoken,
                place=one_of(place, Q.PLACES, "the place", at),
                time=one_of(time, TIMES, "the time", at),
                main=main[0],
                action=main[1],
                emotion=main[2],
                other=other[0],
                other_action=other[1],
                other_emotion=other[2],
                thing=one_of(thing, (*P.HAND, *P.FLOOR), "the thing", at) if thing else None,
                crowd=one_of(crowd or "nobody", CROWD, "the crowd", at),
                event=one_of(event, EVENTS, "the event", at),
                framing=one_of(framing or "full", FRAMINGS, "the framing", at),
                air="rain" if event == "rain" else "none",
                things=[],
            )
        )
        if thing and thing not in seen:  # the first time, it appears at the moment when it is named
            seen.add(thing)
            move = "drops_in" if event == "it falls from the sky" else "still"
            scenes[-1]["things"] = [dict(id=thing, word=where(thing, spoken.lower()), move=move, t=0.0)]
    spoken = [line["narration"] for line in scenes]
    return dict(
        title=head["title"],
        topic=head["topic"],
        tone=TOPICS[head["topic"]]["tone"],
        description=head.get("description", ""),
        hashtags=TAGS,
        hero=head["hero"],
        sign=head["sign"],
        wears=one_of(head.get("wears") or "nothing", (*P.WEARS, *P.HAND), "wears", name),
        does=one_of(head.get("does") or "walk", P.ACTIONS, "does", name),
        cast=cast,
        rule=spoken[0],
        speed=pace(spoken),
        max_pad=1.5,
        seed=random.randrange(10**6),
        scenes=scenes,
    )


def load(path):
    path = Path(path)
    return dict(parse(path.read_text(encoding="utf-8"), path.name), name=path.stem)


def library():
    """All finished stories that come with the project."""
    return [load(path) for path in sorted(FOLDER.glob("*/*.txt"))]
