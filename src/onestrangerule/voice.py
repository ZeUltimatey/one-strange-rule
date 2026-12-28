"""The voice that tells the story. Kokoro runs on your own computer and is an optional extra."""

import hashlib
import os
import urllib.request
from pathlib import Path

import numpy as np

VOICES = ("am_liam", "am_fenrir", "am_michael", "am_puck", "af_heart", "af_bella", "bm_george", "bm_fable")
RATE = 24000
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {
    "kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
_engine = None


def folder():
    return Path(os.environ.get("ONESTRANGERULE_MODELS") or Path.home() / ".cache" / "onestrangerule")


def download(say=print):
    """Gets the voice model once, about 340 MB, and checks that the files are the right ones."""
    folder().mkdir(parents=True, exist_ok=True)
    for name, wanted in FILES.items():
        target = folder() / name
        if target.exists():
            continue
        say(f"Downloading {name} ...")
        part = target.with_suffix(".part")
        digest = hashlib.sha256()
        with urllib.request.urlopen(RELEASE + name, timeout=60) as source, open(part, "wb") as out:
            while block := source.read(1 << 20):
                digest.update(block)
                out.write(block)
        if digest.hexdigest() != wanted:
            part.unlink()
            raise RuntimeError(f"{name} did not arrive correctly, please try again.")
        part.rename(target)


def speak(text, voice, speed=1.08):
    """Returns the sound as numbers from -1 to 1, and the number of samples per second."""
    if voice == "none":  # a quiet hum as long as the words would take, for quick previews and tests
        t = np.arange(int(RATE * 0.34 * len(text.split()) / speed)) / RATE
        return (0.05 * np.sin(2 * np.pi * 150 * t)).astype(np.float32), RATE
    global _engine
    if _engine is None:
        try:
            from kokoro_onnx import Kokoro
        except ImportError:
            raise RuntimeError('The voice is not installed. Run: pip install ".[voice]", or use --voice none') from None
        download()
        _engine = Kokoro(str(folder() / "kokoro-v1.0.onnx"), str(folder() / "voices-v1.0.bin"))
    sound, rate = _engine.create(text, voice=voice, speed=speed, lang="en-gb" if voice[0] == "b" else "en-us")
    loud = np.where(np.abs(sound) > 0.012)[0]
    return sound[max(0, loud[0] - 300) : loud[-1] + 1200], rate
