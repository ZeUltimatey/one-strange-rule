"""Topics, and the words the story format allows for crowds and events."""

EVENTS = (
    "none",
    "rain",
    "snow",
    "fog",
    "confetti",
    "lights go out",
    "everyone vanishes",
    "everyone floats",
    "ground shakes",
    "it falls from the sky",
    "hero grows huge",
    "hero shrinks",
)

CROWD = (
    "nobody",
    "walk by",
    "follow the rule",
    "stare",
    "run away",
    "cheer",
    "laugh",
    "sleep",
    "point",
    "panic",
    "bow",
    "cry",
)

TOPICS = dict(
    funny=dict(
        tone="bright",
        brief="A silly rule that everybody takes completely seriously. Told with a straight face, the more absurd the calmer the voice. The last line is a dry punchline.",
    ),
    creepy=dict(
        tone="dark",
        brief="A rule that keeps people safe from something. Quiet, eerie, never bloody. Nobody explains the danger until the hero breaks the rule. The last line is a chilling small detail.",
    ),
    school=dict(
        tone="bright",
        brief="The rule is about school, teachers, homework, tests, friends or lunch. Something every pupil knows, turned upside down.",
    ),
    money=dict(
        tone="soft",
        brief="A strange kind of money, or a strange difference between rich and poor. Shows what things are really worth.",
    ),
    powers=dict(
        tone="bright",
        brief="Everybody in town has some power or ability. The hero has none, or one that seems useless, until it turns out to be the one that matters.",
    ),
    secrets=dict(
        tone="dark",
        brief="Everybody follows the rule and nobody knows why. The hero finds a clue, follows it, and discovers who made the rule and what it hides.",
    ),
    animals=dict(
        tone="bright",
        brief="The rule is about animals. Only use dogs, cats, birds or fish. The animals are in charge, or know something people do not.",
    ),
    feelings=dict(
        tone="soft",
        brief="A gentle, touching rule about family, friendship, loneliness, kindness or saying goodbye. The last line should give a lump in the throat, without explaining the feeling.",
    ),
)

TAGS = ["#inthistown", "#story", "#storytime", "#animation"]
