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


@pytest.mark.parametrize("code", [0x00, 0x07, 0x08, 0x0B, 0x1B, 0x7F, 0x85, 0x9B, 0x9D, 0x202E, 0x2066])
def test_control_characters_are_refused(code):
    with pytest.raises(StoryError, match=f"story, line 2: .*U\\+{code:04X}") as error:
        parse(GOOD.replace("topic: funny", f"topic: fun{chr(code)}ny"))
    assert chr(code) not in str(error.value)


@pytest.mark.parametrize(
    "words",
    [
        "Šajā pilsētā, čūska ēd žāvētas ķiršu ogas",
        "В этом городе все шепчут",
        "في هذه المدينة، الجميع يهمس",
        "בעיר הזאת כולם לוחשים\u200f",
        "इस शहर में क्\u200dष",
        "この町では、みんなささやく",
        "👩\u200d👩\u200d👧 ❤️ 👍🏽 🏴\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f",
        "tab\tis fine",
    ],
)
def test_other_languages_and_emoji_stay_as_they_are(words):
    story = parse(GOOD.replace("title: In this town, test", f"title: {words}").replace("I wait.", words))
    assert story["title"] == story["scenes"][2]["narration"] == words


def test_windows_line_ends_work():
    assert parse(GOOD.replace("\n", "\r\n"))["title"] == "In this town, test"


def test_a_file_name_cannot_reach_the_terminal(tmp_path, capsys):
    path = tmp_path / "bad\x1b]0;x\x07.txt"
    path.write_text("nonsense", encoding="utf-8")
    assert main(["check", str(path)]) == 1
    assert main(["make", "no\x1b[2Jstory"]) == 1
    err = capsys.readouterr().err
    assert "Error: " in err and "\x1b" not in err and "\x07" not in err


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
