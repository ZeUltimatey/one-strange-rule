from pathlib import Path

import pytest

from onestrangerule import people as P
from onestrangerule import places as Q
from onestrangerule.cli import main
from onestrangerule.stories import MOODS, SHORT, StoryError, library, parse
from onestrangerule.topics import CROWD, EVENTS, TOPICS

GOOD = """title: In this town, test
topic: funny
hero: boy
sign: TEST
cast: the baker = shopkeeper

In this town, everybody tests. | street day | everybody walk happy | | | follow the rule | | wide
The baker holds a bread. | shop day | the baker hold sad | me talk calm | bread
I wait. | park night | me sit sad
Then a key falls. | street day | me jump shocked | | key | | it falls from the sky
"""


def test_every_story_is_fine_and_starts_with_the_rule():
    stories = library()
    assert len(stories) >= 16
    assert len({s["name"] for s in stories}) == len(stories)
    for story in stories:
        assert story["rule"].startswith("In this town, "), story["name"]
        assert max(len(line["narration"].split()) for line in story["scenes"]) <= 22, story["name"]


def test_every_topic_has_a_short_and_a_long_story():
    for topic in TOPICS:
        lengths = {len(s["scenes"]) <= SHORT for s in library() if s["topic"] == topic}
        assert lengths == {True, False}, topic


def test_columns_can_be_left_out():
    story = parse(GOOD)
    assert story["scenes"][1]["thing"] == "bread"
    assert story["scenes"][2]["framing"] == "full"
    assert story["scenes"][3]["things"][0]["move"] == "drops_in"


@pytest.mark.parametrize(
    "old, new, message",
    [
        ("street day | everybody", "moon day | everybody", "the place is 'moon'"),
        ("the baker hold sad", "the baker swim sad", "the movement is 'swim'"),
        ("the baker hold sad", "the butcher hold sad", "the person is 'the butcher'"),
        ("| bread", "| submarine", "the thing is 'submarine'"),
        ("sign: TEST\n", "", "missing at the top: sign"),
    ],
)
def test_mistakes_are_explained(old, new, message):
    assert old in GOOD
    with pytest.raises(StoryError, match=message):
        parse(GOOD.replace(old, new))


def test_command_line(tmp_path, capsys):
    assert main(["check"]) == 0
    assert main(["list"]) == 0
    assert "asleep-by-nine" in capsys.readouterr().out
    assert main(["make", "no-such-story"]) == 1
    assert "no-such-story" in capsys.readouterr().err


def test_the_guide_is_complete_and_its_example_works():
    guide = (Path(__file__).parent.parent / "docs" / "story-format.md").read_text(encoding="utf-8")
    assert len(parse(guide.split("```text\n")[1].split("```")[0])["scenes"]) == 5
    words = (*P.HAND, *P.FLOOR, *P.WEARS, *P.KINDS, *P.ACTIONS, *Q.PLACES, *MOODS, *CROWD, *EVENTS, *TOPICS)
    assert [word for word in words if f"`{word}`" not in guide] == []
