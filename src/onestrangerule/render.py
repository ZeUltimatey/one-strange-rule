"""Turns a storyboard into an MP4 file."""

import shutil
import subprocess
import tempfile
from pathlib import Path

from . import sound
from .blocks import H, W
from .film import FPS, Film


def render(story, out, voice="am_liam", progress=lambda done, total: None):
    """Records the voice, draws every frame and writes a 1080x1920 video to out."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is needed to write the video. Please install it first.")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        track, video = f"{folder}/sound.wav", f"{folder}/video.mp4"
        sound.build(story, voice, story["seed"], track)
        film, total = Film(story), int(story["duration"] * FPS)
        command = ["ffmpeg", "-y", "-loglevel", "error"]
        command += ["-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", track]
        command += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]
        command += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k"]
        command += ["-shortest", "-movflags", "+faststart", video]
        encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
        try:
            for number in range(total):
                encoder.stdin.write(film.frame(number / FPS).tobytes())
                progress(number + 1, total)
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("ffmpeg could not write the video.")
        finally:
            if encoder.poll() is None:
                encoder.kill()
            film.close()
        shutil.move(video, out)
    return out


def sheet(story, out, voice="none", columns=8):
    """One small picture per camera shot, to check a story in seconds instead of rendering all of it."""
    import cairo
    import numpy as np

    with tempfile.TemporaryDirectory() as folder:
        sound.build(story, voice, story["seed"], f"{folder}/sound.wav")
    film, shots = Film(story), story["shots"]
    small_w, small_h, rows = W // 5, H // 5, -(-len(shots) // columns)
    page = np.zeros((rows * small_h, columns * small_w, 4), np.uint8)
    for i, shot in enumerate(shots):
        picture = film.frame(shot["t0"] + shot["dur"] * 0.6).reshape(small_h, 5, small_w, 5, 4).mean((1, 3))
        y, x = i // columns * small_h, i % columns * small_w
        page[y : y + small_h, x : x + small_w] = picture
    film.close()
    page[:, :, 3] = 255
    surface = cairo.ImageSurface.create_for_data(page, cairo.FORMAT_RGB24, page.shape[1], page.shape[0])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    surface.write_to_png(str(out))
    return Path(out)
