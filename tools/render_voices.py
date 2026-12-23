"""Regenerate static Kokoro English packs using only public study prompts."""
import hashlib
import json
from pathlib import Path
import sys
import re
from urllib.request import urlopen

import lameenc
import numpy as np
from kokoro_onnx import Kokoro

VOICES = {"heart": "af_heart", "michael": "am_michael", "bella": "af_bella"}
FILES = {
    "kokoro-v1.0.int8.onnx": "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def asset(name, digest):
    cache = Path(".kokoro-build")
    cache.mkdir(exist_ok=True)
    path = cache / name
    if not path.exists():
        url = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/" + name
        with urlopen(url, timeout=180) as response:
            path.write_bytes(response.read(100_000_000))
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected asset: " + name)
    return str(path)


def render(pack):
    voice = VOICES[pack]
    engine = Kokoro(*(asset(k, v) for k, v in FILES.items()))
    out = Path("audio", pack)
    out.mkdir(exist_ok=True)
    prompts = json.loads(Path("prompts.json").read_text(encoding="utf8"))
    for index, (key, text) in enumerate(prompts.items()):
        if not key.isalnum():
            raise ValueError(key)
        text = text.replace("World War II", "World War Two").replace("World War I", "World War One")
        # Printed answers include a second, parenthesized copy of the number.
        if key in {"a7", "a18", "a19", "a21", "a22", "a26"}:
            text = re.sub(r" \(\d+\)\.$", ".", text)
        samples, rate = engine.create(text, voice=voice, speed=0.94, lang="en-us")
        if len(samples) < rate / 6 or not np.isfinite(samples).all() or abs(samples).max() < 0.01:
            raise ValueError(key)
        pcm = (np.clip(samples * (0.88 / abs(samples).max()), -1, 1) * 32767).astype("<i2")
        enc = lameenc.Encoder()
        enc.set_in_sample_rate(rate)
        enc.set_channels(1)
        enc.set_bit_rate(64)
        enc.set_quality(2)
        data = enc.encode(pcm.tobytes()) + enc.flush()
        if len(data) < 1000:
            raise ValueError(key)
        (out / (key + ".mp3")).write_bytes(data)
        if index % 25 == 0:
            print(pack, index, key, flush=True)


if __name__ == "__main__":
    render(sys.argv[1])
