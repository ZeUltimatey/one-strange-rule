"""A very small client for a local Ollama server."""

import difflib
import json
import os
import re
import time
import urllib.request

URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
MODEL = os.environ.get("ONESTRANGERULE_MODEL", "gemma3:12b")


def ask(system, user, schema, temp):
    body = json.dumps(
        dict(
            model=MODEL,
            stream=False,
            keep_alive="2m",
            format=schema,
            options=dict(temperature=temp, num_ctx=8192, num_predict=4500),
            messages=[dict(role="system", content=system), dict(role="user", content=user)],
        )
    ).encode()
    for n in range(4):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(URL + "/api/chat", body, {"Content-Type": "application/json"}), timeout=300
            ) as r:
                return json.loads(json.load(r)["message"]["content"])
        except (OSError, ValueError):
            if n == 3:
                raise RuntimeError(
                    f"Ollama did not answer at {URL}. Is it running, and did you run: ollama pull {MODEL}?"
                )
            time.sleep(4 + 8 * n)


S = lambda **k: dict(type="string", **k)

O = lambda p: dict(type="object", properties=p, required=list(p))

PICK = O(dict(reason=S(), best=dict(type="integer", minimum=1, maximum=5)))


def clean(s, n):
    return re.sub(
        "\\s+([,.!?])",
        "\\1",
        re.sub("\\s+", " ", re.sub("[\\u2013\\u2014]", ", ", re.sub('[*_#"<>\\[\\]{}]', "", str(s or "")))),
    ).strip()[:n]


def too_close(a, titles):
    a = a.lower()
    return any((difflib.SequenceMatcher(None, a, t.lower()).ratio() > 0.72 for t in titles))


def unload():
    """Frees the graphics card before drawing starts."""
    body = json.dumps(dict(model=MODEL, keep_alive=0)).encode()
    try:
        urllib.request.urlopen(
            urllib.request.Request(URL + "/api/generate", body, {"Content-Type": "application/json"}), timeout=60
        ).read()
    except OSError:
        pass
