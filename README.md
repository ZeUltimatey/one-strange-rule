# One Strange Rule

Makes "In this town" videos: short, blocky 3D stories about a town with one strange rule. You write a small text file, and it gives you a finished vertical video with a voice, captions, music and sound effects.

![Four pictures from different stories](docs/preview.jpg)

- **Runs on your own computer.** No account, no API key, no cost per video.
- **Everything is drawn by code.** People, houses and props are original, there are no downloaded models or textures.
- **16 finished stories** in 8 topics: funny, creepy, secrets, school, money, powers, animals and feelings.
- **Adding a story needs no programming.** See [the story format](docs/story-format.md).
- **Optional:** a local [Ollama](https://ollama.com) model can write new stories. They are usually weaker than the ones written by hand.

## Install

Made and tested on Linux (Ubuntu 24.04). You need Python 3.10 or newer, ffmpeg and OpenGL 3.3. It should work on Windows and macOS too, but nobody has tested that yet, so reports are welcome.

```bash
sudo apt install ffmpeg python3-venv python3-dev build-essential pkg-config libcairo2-dev libegl1 fonts-ubuntu
git clone https://github.com/ZeUltimatey/one-strange-rule
cd one-strange-rule
python3 -m venv .venv && source .venv/bin/activate
pip install ".[voice]"
```

The first video downloads the voice model once, about 340 MB.

## Use

```bash
one-strange-rule make                             # a random long story, about a minute
one-strange-rule make asleep-by-nine              # one story from the list
one-strange-rule make --topic funny --short       # a random short one, about 25 seconds
one-strange-rule make my-story.txt -o town.mp4    # your own story

one-strange-rule list                             # all finished stories
one-strange-rule sheet my-story.txt               # one picture with every shot, a quick preview
one-strange-rule check my-story.txt               # explains mistakes in a story file
```

A new story written by Ollama (`ollama pull gemma3:12b` first):

```bash
one-strange-rule make --write --topic creepy
one-strange-rule make --about "everybody has to whisper"
```

Other voices: `--voice am_fenrir`, `af_heart`, `bm_george` and more, see `one-strange-rule make --help`.

A graphics card makes it much faster: a 25 second video takes about 25 seconds on an RTX 5070. It also runs without one, only slowly.

### Docker

```bash
docker build -t one-strange-rule .
docker run --rm -v "$PWD/out:/out" -v osr-models:/models one-strange-rule make --short
```

This draws on the processor. For an NVIDIA card, add `--gpus all -e NVIDIA_DRIVER_CAPABILITIES=all` (needs the NVIDIA Container Toolkit). If Docker answers that `--gpus` is not supported, use `--runtime nvidia -e NVIDIA_VISIBLE_DEVICES=all -e NVIDIA_DRIVER_CAPABILITIES=all` instead.

### Settings

| Variable | What it does | Default |
|---|---|---|
| `ONESTRANGERULE_MODELS` | where the voice model is kept | `~/.cache/onestrangerule` |
| `ONESTRANGERULE_FONT` | font for captions and signs | `Ubuntu Sans` |
| `OLLAMA_BASE_URL` | where Ollama runs | `http://localhost:11434` |
| `ONESTRANGERULE_MODEL` | the Ollama model that writes | `gemma3:12b` |

## How it works

| File | Job |
|---|---|
| `stories.py`, `stories/` | reads and checks the story files |
| `writer.py`, `llm.py` | optional: new stories from Ollama |
| `voice.py`, `sound.py` | voice, timing of every word, music, effects |
| `cutting.py` | cuts the story into shots of about two seconds |
| `film.py` | who stands where, what they do, where the camera is |
| `people.py`, `places.py` | the people, props and places |
| `blocks.py` | draws it all with OpenGL |
| `render.py`, `cli.py` | writes the MP4, and the commands |

## Contributing

New stories are the easiest way to help, and need no programming. New places, props, movements and voices are welcome too. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The code and stories are under the [MIT license](LICENSE). The optional voice is made of other projects with their own licenses, and is not included here: the Kokoro model (Apache 2.0), kokoro-onnx (MIT), and phonemizer with eSpeak NG (GPL 3). Keep that in mind if you ship them together with your own program.

This project is not connected to Roblox, and uses none of its names, characters or files.
