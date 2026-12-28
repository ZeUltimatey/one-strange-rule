# Contributing

Thank you for helping! Small pull requests are the easiest to review: one story, one prop or one fix at a time.

## Add a story (no programming)

1. Copy a file from `src/onestrangerule/stories/` into the folder of your topic and give it a short name, like `never-whistle.txt`.
2. Write your story. All words you can use are in [docs/story-format.md](docs/story-format.md).
3. Run `one-strange-rule check your-file.txt`, then `one-strange-rule sheet your-file.txt` and look at the picture.
4. Open a pull request and add that picture.

What makes a good one:

- The first line is the rule and starts with "In this town, ".
- 9 lines for a short story, about 17 for a long one, and at most 22 words per line.
- Everybody takes the rule seriously, and the person telling the story is the exception.
- The last line changes how you see the rule.
- It is your own story, not a retelling of somebody else's video.
- Fine for children: no blood, weapons, real people or brands.

## Change the code

```bash
pip install -e ".[voice,dev]"
ruff check . && ruff format .
pytest
```

The tests need no voice model, graphics card or Ollama. If you change how something looks, add a picture to the pull request.

Adding a prop: put its name in `HAND` (carried) or `FLOOR` (stands on the ground) in `people.py`, and draw it in `thing()`. Adding a place: see `places.py`. Please update `docs/story-format.md` too, a test checks that.
