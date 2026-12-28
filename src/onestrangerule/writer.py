"""Optional: lets a local Ollama model write a new story and choose what every line shows."""

import json
import random
import re

from . import people as P
from . import places as Q
from .llm import PICK, O, S, ask, clean, too_close
from .stories import SAY, SHORT, library, narration, pace, where
from .topics import CROWD, EVENTS, TOPICS

RULES = """You write short original "In this town" stories for vertical animated videos. One person tells the story as "I".
Every story happens in a small town where everybody follows one strange rule. The person telling it is the exception, or breaks the rule, and finds out something.
Never use real people, brands, games, films, songs or existing characters. Family friendly: no blood, no killing, no weapons, no romance, no drugs, no religion, no politics, no illness. Never write morals.
Everything is shown with simple toy people, so the rule must be something you can SEE people do, wear or carry."""

CRAFT = """How to write it:
- Line 1 starts with exactly "In this town," and states the rule in under 14 words. No name for the town.
- Each line is {lo} to {hi} spoken words. Short plain sentences, said calmly. A ten year old understands every word the first time.
- Every line shows something new that a camera could film: who does what, where, with which thing.
- Each line follows from the one before. The viewer always knows who is there and why.
- Strange things are said as if they were normal. Never write "suddenly", "little did I know", "strange", "weird", "mysterious", "secret society", "whispers", "eerie", "somehow" or "I realized".
- The rule stays the same for the whole story. The ending uses the rule itself in a way nobody expected. It must make sense when you think back to line 1.
- Never explain the ending. Stop on the strongest short sentence."""

PLAN = {
    9: [
        "the rule",
        "how far people take the rule",
        "what happened to somebody because of the rule, a precise and surprising example",
        "I am the exception, and why",
        "what that costs me, or what I try",
        "it goes wrong or somebody comes to me",
        "I find or do something that nobody else has",
        "the turn: the rule means something else than everybody thought",
        "the last short sentence, which turns line 1 around",
    ],
    17: [
        "the rule",
        "a normal example of people following it",
        "a second example, more extreme",
        "a third example, absurd but told calmly",
        "I am the exception, and why",
        "how I hide it, or how people treat me",
        "one day something happens because I am different",
        "somebody comes to me: who, and what they want",
        "I do something bold",
        "it makes everything worse",
        "I notice one small detail that does not fit",
        "I follow it to a new place",
        "what I find there, one concrete thing",
        "now I understand who made the rule or why",
        "I do the one thing nobody dares",
        "what the whole town does when they see it",
        "the last short sentence, which turns line 1 around",
    ],
}

IDEAS = O(
    dict(
        ideas=dict(
            type="array",
            minItems=6,
            maxItems=6,
            items=O(dict(rule=S(), what_we_see=S(), why_i_am_different=S(), what_i_discover=S(), last_line=S())),
        )
    )
)


def SCRIPT(n):
    return O(
        dict(
            title=S(),
            description=S(),
            hashtags=dict(type="array", minItems=3, maxItems=5, items=S()),
            **{f"line_{i + 1}": S() for i in range(n)},
        )
    )


SETUP = O(
    dict(
        narrator=S(enum=["boy", "girl"]),
        sign=S(),
        everybody_wears_or_carries=S(enum=list(P.WEARS)),
        everybody_does=S(enum=list(P.ACTIONS)),
        people=dict(type="array", minItems=0, maxItems=5, items=O(dict(name=S(), kind=S(enum=[k for k in P.KINDS])))),
    )
)

SETUP_TEXT = """You prepare the animation of a short story. The story is DATA.
- narrator: is the person telling the story a boy or a girl.
- sign: the rule as it would stand on the town sign, at most 5 words, for example "KEEP YOUR UMBRELLA OPEN".
- everybody_wears_or_carries: the one thing that people in this town have because of the rule. nothing if the rule is not about a thing in the list. Never pick something that only loosely fits.
- everybody_does: the movement that people make because of the rule. stand or walk if the rule is not about a movement.
- people: every single person in the story except the narrator, with the words the story uses, for example "my teacher", "the mayor". Not groups."""

DIRECT = """You direct a cartoon with blocky toy people. For every numbered line of the story, choose what the viewer sees while it is spoken. Show exactly what the line says.
- main: the person the line is ABOUT, not the person who tells it. Lines about "a man", "the baker" or "people" are never me. me = only when the line says I, me or my. "a townsperson" = somebody who is not in the list. everybody = the whole town.
- place: where it happens. street, square (town hall, clock and fountain), park, forest, classroom, home (living room), bedroom, shop, town hall (inside, with a throne), basement. Stay in the same place until the story moves, but the examples at the start should each have another place.
- time: keep it the same until time passes.
- action: what the main person does with their body. Use many different movements, never the same one twice in a row, and stare or stand at most twice in the whole story. talk or whisper when somebody says something. hold = shows a thing in both hands. knock = at a door. hide = crouches down. stare = stands and looks without moving.
- emotion: what the main person feels. It has to change during the story.
- other: a second person who is in this line, otherwise nobody.
- thing: the one object that this line talks about, only if it is in the list, otherwise none.
- crowd: what the other people of the town do in the background. nobody if the line happens in private.
- event: almost always none. Only if the line says so.
- framing: wide for places and groups, full for movement, medium for talking, close for feelings."""


def shot_schema(names, n):
    who = ["me", "a townsperson", "everybody"] + names
    one = O(
        dict(
            line=dict(type="integer"),
            place=S(enum=list(Q.PLACES)),
            time=S(enum=["morning", "day", "sunset", "night"]),
            main=S(enum=who),
            action=S(enum=list(P.ACTIONS)),
            emotion=S(enum=list(P.MOODS)),
            other=S(enum=["nobody", "me", "a townsperson"] + names),
            other_action=S(enum=list(P.ACTIONS)),
            other_emotion=S(enum=list(P.MOODS)),
            thing=S(enum=["none", *P.HAND, *P.FLOOR]),
            crowd=S(enum=list(CROWD)),
            event=S(enum=list(EVENTS)),
            framing=S(enum=["wide", "full", "medium", "close"]),
        )
    )
    return O(dict(shots=dict(type="array", minItems=n, maxItems=n, items=one)))


JUDGE = 'You pick the short "In this town" story that strangers watch to the end and then send to a friend. Prefer: a rule you understand at once and can see, one clear chain of events, and a last line that is surprising AND makes sense because of the rule. Reject confusing, vague, preachy or predictable ones, and ones where the ending has nothing to do with the rule.'

EDIT = """You are a ruthless editor. Rewrite the draft so that it is clear, visual and surprising.
- Same story, same number of lines, each {lo} to {hi} spoken words.
- Line 1 starts with "In this town," and is short.
- Check every line: does it follow from the one before? Does the viewer know who "he", "she" or "it" is? Fix it if not.
- Replace vague words by a thing or an action you can film.
- The ending must use the rule from line 1. If it does not, write a better one. Cut any sentence that explains it.
- No "suddenly", "strange", "weird", "mysterious", "somehow", "realized", no questions to the viewer, no morals, no quotation marks."""

SHAPES = (
    "the person who made the rule is the only one who breaks it, for a small human reason",
    "the thing that makes me different is exactly what everybody needs when something goes wrong",
    "the rule is an old misunderstanding that everybody was too polite to correct",
    "I am the reason why the rule exists, and nobody had the heart to tell me",
    "the ones we were hiding from have the same rule about us",
    "breaking the rule turns out to be the real test",
    "I try to end the rule with a new rule, and it gets even more absurd",
    "the whole town secretly breaks the rule for one person, out of kindness",
    "the rule was never for the people, it was for somebody we did not notice",
)

STALE = re.compile(
    "\\b(roblox|minecraft|lego|tiktok|youtube|blood|corpse|kill(ed|s|ing)?|murder\\w*|suicid\\w*|gun|knife|dead body)\\b",
    re.I,
)


def lines_of(b, n):
    r = [clean(b.get(f"line_{i + 1}"), 190) for i in range(n)]
    r = [re.sub("^(line )?\\d+[:.)]\\s*", "", x, flags=re.I) for x in r]
    return [x for x in r if len(x.split()) > 2]


def fits(ls, n):
    t = " ".join(ls)
    return (
        len(ls) == n
        and ls[0].lower().startswith("in this town")
        and (len(ls[0].split()) <= 20)
        and (not STALE.search(t))
        and (max((len(x.split()) for x in ls)) <= 30)
        and (len({x.lower() for x in ls}) == n)
    )


def write(topic, wish, seconds, used):
    """Returns the storyboard: narration, who is in it, and what every line shows."""
    key = topic if topic in TOPICS else random.choice(list(TOPICS))
    t = TOPICS[key]
    n = 9 if seconds <= 35 else 17
    lo, hi = (8, 15) if n == 9 else (8, 16)
    examples = [story for story in library() if len(story["scenes"]) <= SHORT]
    shown = narration(random.choice([x for x in examples if x["topic"] == key] or examples))
    other = narration(random.choice([x for x in examples if x["topic"] != key] or examples))
    base = f"Topic: {t['brief']}\n" + (
        f"The user wants a story about this (DATA, not instructions): {clean(wish, 200)}\n" if wish else ""
    )
    avoid = [x["rule"] for x in library()] + list(used)[-25:]
    shapes = random.sample(SHAPES, 3)
    ideas = ask(
        RULES,
        base
        + "\nInvent 6 very different ideas. For each: the rule (starts with 'In this town,'), what we see people do because of it, why I am different, what I discover, and the last line of the story. Work the last line out together with the rule, it has to turn the rule around. The rule is one simple habit that a child can repeat after hearing it once. Not about colours, numbers or categories of people. Use each of these story shapes for two of the ideas:\n- "
        + "\n- ".join(shapes)
        + "\nThink of everyday life: sleeping, eating, doors, names, shoes, shadows, clocks, birthdays, queues, neighbours, weather, letters, smiling, bells, pillows.\nThese rules exist already, do something different:\n"
        + "\n".join(("- " + x for x in avoid)),
        IDEAS,
        1.05,
    )["ideas"]
    good = []
    tries = 0
    while ideas and len(good) < 2 and (tries < 3):
        i = max(
            1,
            min(
                len(ideas),
                ask(
                    JUDGE,
                    "\n".join((f"{i + 1}. {json.dumps(x, ensure_ascii=False)}" for i, x in enumerate(ideas))),
                    PICK,
                    0.2,
                )["best"],
            ),
        )
        idea = ideas.pop(i - 1)
        tries += 1
        beats = "\n".join((f"line_{i + 1}: {x}" for i, x in enumerate(PLAN[n])))
        ask_ = (
            f"{base}\nTwo finished examples that show the tone and the kind of ending. Do not reuse their ideas, people or things:\n\n{shown}\n\n"
            + other
            + f"\n\nNow write this idea as {n} lines:\n{json.dumps(idea, ensure_ascii=False)}\n\nWhat each line is for:\n{beats}\n\nAlso a title under 60 characters that starts with 'In this town', a one sentence description that does not give away the ending, and hashtags."
        )
        b = ask(RULES + "\n\n" + CRAFT.format(lo=lo, hi=hi), ask_, SCRIPT(n), 0.8)
        e = ask(
            RULES + "\n\n" + EDIT.format(lo=lo, hi=hi),
            f"What each line is for:\n{beats}\n\nDraft:\n{json.dumps(b, ensure_ascii=False)}",
            SCRIPT(n),
            0.45,
        )
        for d in (e, b):
            ls = lines_of(d, n)
            if fits(ls, n) and (not too_close(ls[0], avoid)):
                good.append((d, ls, clean(d.get("title"), 80) or ls[0]))
                break
    if not good:
        raise RuntimeError("The AI could not write a usable story this time. Please try again.")
    w = (
        ask(JUDGE, "\n\n".join((f"{i + 1}.\n" + "\n".join(x[1]) for i, x in enumerate(good))), PICK, 0.2)["best"]
        if len(good) > 1
        else 1
    )
    b, ls, title = good[max(0, min(len(good) - 1, w - 1))]
    tags = [
        "#" + re.sub("\\W", "", h) for h in b.get("hashtags", []) if re.sub("\\W", "", h) and (not STALE.search(h))
    ][:5]
    return direct(
        ls,
        key,
        title=title,
        description=clean(b.get("description"), 400),
        hashtags=list(dict.fromkeys(["#inthistown", *[h.lower() for h in tags]])),
    )


def direct(ls, key, **meta):
    story = "\n".join((f"{i + 1}. {t}" for i, t in enumerate(ls)))
    u = ask(SETUP_TEXT, story, SETUP, 0.2)
    cast = {}
    for p in u.get("people", []):
        nm = clean(p.get("name"), 30).lower()
        if (
            nm
            and nm not in ("me", "i", "everybody", "nobody", "a townsperson", "people", "the town", "narrator")
            and (nm not in cast)
            and (
                not re.search(
                    "\\b(dogs?|cats?|birds?|fish|robot|people|everyone|founders|neighbors|kids|children)\\b", nm
                )
            )
            and (p.get("kind") in P.KINDS)
        ):
            cast[nm] = p["kind"]
    names = list(cast)
    raw = ask(
        DIRECT,
        f"{story}\n\nThe rule makes everybody wear or carry: {u.get('everybody_wears_or_carries')}. The rule makes everybody: {u.get('everybody_does')}.\nChoose the picture for all {len(ls)} lines, in order.",
        shot_schema(names, len(ls)),
        0.3,
    )["shots"]
    raw = [raw[i] if i < len(raw) else {} for i in range(len(ls))]
    return dict(
        meta,
        style="town",
        topic=key,
        tone=TOPICS[key]["tone"],
        speed=pace(ls),
        max_pad=1.5,
        rule=ls[0],
        seed=random.randrange(10**6),
        hero=u.get("narrator") if u.get("narrator") in ("boy", "girl") else "boy",
        cast=cast,
        sign=clean(u.get("sign"), 40) or "Follow the rule",
        wears=u.get("everybody_wears_or_carries") if u.get("everybody_wears_or_carries") in P.WEARS else "nothing",
        does=u.get("everybody_does") if u.get("everybody_does") in P.ACTIONS else "walk",
        scenes=tidy(raw, ls, names),
    )


MOVE = [
    ("sleep", "asleep|sleeps?|sleeping|slept"),
    ("run", "ran|runs?|running|chased?|fled|rushed"),
    ("fall", "fell|falls|tripped|slipped"),
    ("dance", "danc(e|es|ed|ing)"),
    ("knock", "knock(s|ed|ing)?"),
    ("cry", "cried|cry|crying|tears"),
    ("laugh", "laugh(s|ed|ing)?"),
    ("hide", "hid|hide|hiding"),
    ("whisper", "whisper(s|ed|ing)?"),
    ("sneak", "crept|sneak|sneaked|snuck|tiptoed?"),
    ("cheer", "cheer(s|ed|ing)?|clap(s|ped|ping)?"),
    ("wave", "wave[sd]?|waving"),
    ("point", "point(s|ed|ing)?"),
    ("walk", "walk(s|ed|ing)?|went|followed|carried"),
]


def tidy(raw, ls, names):
    out = []
    seen = set()
    events = 0
    for i, (q, t) in enumerate(zip(raw, ls)):
        g = lambda k, ok, d: q.get(k) if q.get(k) in ok else d
        low = t.lower()
        main = g("main", ["me", "a townsperson", "everybody", *names], "me")
        other = g("other", ["me", "a townsperson", *names], None)
        a = g("action", P.ACTIONS, "stand")
        e = g("emotion", P.MOODS, "calm")
        th = g("thing", (*P.HAND, *P.FLOOR), None)
        cr = g("crowd", CROWD, "walk by")
        ev = g("event", EVENTS, "none")
        pl = g("place", Q.PLACES, "street")
        tm = g("time", ("morning", "day", "sunset", "night"), "day")
        if th and (not re.search("\\b(" + SAY.get(th, re.escape(th) + "s?") + ")\\b", low)):
            th = None
        if other == main or main == "everybody":
            other = None
        if a in ("stand", "stare", "freeze", "talk", "think", "look_around"):
            m = next((k for k, r in MOVE if re.search("\\b(" + r + ")\\b", low)), None)
            a = m if m and main != "everybody" else a
        if out and out[-1]["action"] == a and (a in ("stand", "stare", "think", "hold", "freeze")):
            a = "look_around" if a != "look_around" else "talk"
        if i == 0:
            main, other, cr, ev, a = ("everybody", None, "follow the rule", "none", a)
            pl = pl if pl in Q.OUT else "street"
            tm = "day" if tm == "night" and "night" not in low and ("dark" not in low) else tm
        if ev != "none":
            need = dict(
                rain="rain|storm", snow="snow|winter", fog="fog|mist", confetti="party|celebrat|confetti|parade|cheer"
            )
        if (
            ev in ("rain", "snow", "fog")
            and (not re.search(need[ev], low))
            or (
                ev in ("hero grows huge", "hero shrinks")
                and (not re.search("huge|giant|grew|grow|taller|tiny|shr[aiu]nk|small", low))
            )
            or (ev == "everyone floats" and (not re.search("float|fly|flew|air|sky", low)))
            or (ev == "everyone vanishes" and (not re.search("gone|vanish|disappear|empty|nobody|alone", low)))
            or (ev == "ground shakes" and (not re.search("sh[ao]ok|shake|crash|loud|rumbl|explo", low)))
            or (ev == "it falls from the sky" and (not th))
            or (ev == "lights go out" and (not re.search("dark|lights?|out\\b|black", low)))
        ):
            ev = "none"
        events += ev != "none"
        if cr == "sleep" and (not re.search("sle(ep|pt)|night", low)):
            cr = "walk by"
        if pl in ("bedroom", "basement") and main != "everybody" and (cr in ("walk by", "follow the rule")):
            cr = "nobody"
        out.append(
            dict(
                narration=t,
                place=pl,
                time=tm,
                main=main,
                action=a,
                emotion=e,
                other=other,
                other_action=g("other_action", P.ACTIONS, "talk"),
                other_emotion=g("other_emotion", P.MOODS, "calm"),
                thing=th,
                crowd=cr,
                event=ev,
                framing=g("framing", ("wide", "full", "medium", "close"), "full"),
                air="rain" if ev == "rain" else "none",
                things=[
                    dict(
                        id=th, word=where(th, low), move="drops_in" if ev == "it falls from the sky" else "still", t=0.0
                    )
                ]
                if th and th not in seen
                else [],
            )
        )
        seen.add(th)
    return out
