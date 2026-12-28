import json

import numpy as np
import pytest

from onestrangerule import sound, writer
from onestrangerule.cutting import shoot
from onestrangerule.stories import library


@pytest.fixture(scope="module")
def story(tmp_path_factory):
    story = dict(next(s for s in library() if s["name"] == "sneeze"), seed=7)
    sound.build(story, "none", 1, str(tmp_path_factory.mktemp("sound") / "sound.wav"))
    return story


def test_shots_cover_the_whole_video(story):
    shots = story["shots"]
    for a, b in zip(shots, shots[1:]):
        assert a["t0"] + a["dur"] == pytest.approx(b["t0"], abs=0.01)
        assert a["kind"] != b["kind"], "two shots after each other should have another size"
    assert shots[-1]["t0"] + shots[-1]["dur"] == pytest.approx(story["duration"], abs=0.01)


def test_frames_are_drawn(story):
    try:
        from onestrangerule.film import Film

        film = Film(story)
    except Exception as error:
        pytest.skip(f"no OpenGL here: {error}")
    first, later = film.frame(1.0), film.frame(9.0)
    film.close()
    assert first.shape == (1920, 1080, 4)
    assert first[:, :, :3].std() > 25, "the picture is almost empty"
    assert np.abs(first.astype(int) - later).mean() > 5


def test_a_model_answer_becomes_a_storyboard(monkeypatch):
    lines = [
        "In this town, a very old goose decides who may go swimming.",
        *[f"Here is sentence number {i} about a dog." for i in range(8)],
    ]
    shot = dict(place="nowhere", main="nobody known", action="walk", emotion="happy", thing="dog", crowd="walk by")

    def answer(system, user, schema, temp):
        wants = schema["properties"]
        if "ideas" in wants:
            return dict(ideas=[dict(rule="r")] * 2)
        if "best" in wants:
            return dict(best=1)
        if "shots" in wants:
            return dict(shots=[shot] * 3)  # too few on purpose
        if "narrator" in wants:
            return dict(narrator="girl", sign="WHISPER", people=[dict(name="The Mayor", kind="mayor")])
        return dict(
            title="In this town, hush",
            description="d",
            hashtags=["#a"],
            **{f"line_{i + 1}": x for i, x in enumerate(lines)},
        )

    monkeypatch.setattr(writer, "ask", answer)
    story = writer.write("funny", "", 30, [])
    assert len(story["scenes"]) == 9 and story["hero"] == "girl"
    assert story["scenes"][0]["place"] in ("street", "square", "park", "forest")
    json.dumps(story)


@pytest.mark.parametrize("framing", ["wide", "full", "medium", "close"])
@pytest.mark.parametrize("thing", [None, "bread", "piano"])
def test_long_lines_can_always_be_cut(framing, thing):
    line = dict(
        n=1, t0=0.0, dur=9.0, framing=framing, main="me", action="stand", place="street", thing=thing, things=[]
    )
    story = dict(scenes=[line])
    shoot(story)
    assert len(story["shots"]) == 3


@pytest.mark.parametrize("pace", [0.25, 0.4, 0.7])  # seconds per word, from fast to very slow
def test_every_story_can_be_cut(pace):
    for story in library():
        start = 0.0
        for n, line in enumerate(story["scenes"]):
            length = pace * len(line["narration"].split()) + 0.4
            line.update(n=n, t0=start, dur=length)
            start += length
        shoot(story)
        assert len(story["shots"]) >= len(story["scenes"]), story["name"]
