"""Assemble verified assets for the optional static browser experiment."""
import hashlib, io, json, tarfile, time
from pathlib import Path
from urllib.request import urlopen

root = Path('_site/local-speech')
revision = '51eefc0af78b103839eda9e7e4f4186acc6517fe'
assets = json.loads(Path('local-speech/assets.json').read_text())

def get(url, limit):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=55) as response:
                data = response.read(limit + 1)
                if len(data) > limit:
                    raise ValueError('oversized file')
                return data
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2)

def valid(data, size, digest):
    return len(data) == size and hashlib.sha256(data).hexdigest() == digest

archive = None
for name, (size, digest) in assets.items():
    path = root / name
    if path.exists() and valid(path.read_bytes(), size, digest):
        continue
    if name.endswith(('.js', '.mjs', '.wasm')):
        if archive is None:
            data = get('https://registry.npmjs.org/@huggingface/transformers/-/transformers-3.7.2.tgz', 32000000)
            archive = tarfile.open(fileobj=io.BytesIO(data))
        data = archive.extractfile('package/dist/' + name).read(size+1)
    else:
        data = get('https://huggingface.co/onnx-community/whisper-base.en/resolve/' + revision + '/' + name, size)
    if not valid(data, size, digest):
        raise ValueError('Failed integrity check for ' + name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    print('Verified', name, size)
