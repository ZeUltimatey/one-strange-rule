"""The command line: one-strange-rule make, sheet, list, check, voice."""

import argparse
import random
import sys
from pathlib import Path

from . import __version__
from .stories import SHORT, StoryError, library, load, plain
from .topics import TOPICS
from .voice import VOICES, download


def choose(args):
    """The story to film: a file, a name from the library, a new one, or a random one."""
    if args.write or args.about:
        from . import llm, writer

        print("Writing a new story with Ollama, this takes a minute or two ...")
        story = writer.write(args.topic or "", args.about or "", 30 if args.short else 60, [])
        llm.unload()
        return story
    if args.story:
        if Path(args.story).is_file():
            return load(args.story)
        found = [story for story in library() if story["name"] == args.story]
        if not found:
            raise StoryError(f"There is no file or story called '{args.story}'. See: one-strange-rule list")
        return found[0]
    fits = [
        s
        for s in library()
        if (not args.topic or s["topic"] == args.topic) and (len(s["scenes"]) <= SHORT) == args.short
    ]
    if not fits:
        raise StoryError("No finished story fits. Try another topic, or --write to have a new one written.")
    return random.choice(fits)


def bar(done, total):
    if done % 30 == 0 or done == total:
        print(f"\rDrawing {100 * done // total}%", end="\n" if done == total else "", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="one-strange-rule",
        description='Makes "In this town" videos: short blocky 3D stories about a town with one strange rule.',
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("make", "make a video"), ("sheet", "make one picture with every shot, a quick preview")):
        c = commands.add_parser(name, help=text)
        c.add_argument("story", nargs="?", help="a story file, or a name from the list (default: a random story)")
        c.add_argument("--topic", choices=list(TOPICS))
        c.add_argument("--short", action="store_true", help="about half a minute instead of one minute")
        c.add_argument("--write", action="store_true", help="let a local Ollama model write a new story")
        c.add_argument("--about", help="your own idea for the rule, written by the local Ollama model")
        c.add_argument("--voice", choices=[*VOICES, "none"], default="am_liam" if name == "make" else "none")
        c.add_argument("--seed", type=int, help="the same seed gives the same people and houses")
        c.add_argument("-o", "--out", help="where to save it")
    commands.add_parser("list", help="show all finished stories")
    c = commands.add_parser("check", help="check story files for mistakes")
    c.add_argument("files", nargs="*", help="default: all stories of the project")
    commands.add_parser("voice", help="download the voice model now")
    args = parser.parse_args(argv)
    try:
        return run(args)
    except (StoryError, RuntimeError, OSError) as error:
        print(f"Error: {plain(error)}", file=sys.stderr)
        return 1


def run(args):
    if args.command == "list":
        for story in library():
            print(
                f"{story['name']:<28}{story['topic']:<10}{'short' if len(story['scenes']) <= SHORT else 'long':<7}{story['rule']}"
            )
    elif args.command == "check":
        stories = [load(path) for path in args.files] or library()
        print(f"{len(stories)} {'story is' if len(stories) == 1 else 'stories are'} fine.")
    elif args.command == "voice":
        download()
        print("The voice is ready.")
    else:
        from .render import render, sheet

        story = choose(args)
        if args.seed is not None:
            story["seed"] = args.seed
        print(plain(story["title"]))
        name = story.get("name", "new-story")
        if args.command == "sheet":
            print(f"Saved {plain(sheet(story, args.out or f'{name}.png', args.voice))}")
        else:
            print(f"Saved {plain(render(story, args.out or f'{name}.mp4', args.voice, bar))}")
    return 0
