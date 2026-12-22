"""Build one opt-in Moonshine bundle next to the verified Whisper runtime."""
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
import time

root = Path('_site/local-speech')
name = 'moonshine-base-ONNX'
owner = 'onnx-community'
model = json.loads(Path('tools/speech-models.json').read_text())[name]
manifest = {k:v for k,v in json.loads((root/'assets.json').read_text()).items()
            if k.endswith(('.js','.mjs','.wasm'))}
target = root/'moonshine'
target.mkdir(exist_ok=True)
for key,(size,digest) in model['files'].items():
    path = target/key
    path.parent.mkdir(exist_ok=True)
    manifest[key] = [size,digest]
    if path.exists() and path.stat().st_size == size and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
        continue
    url = f"https://huggingface.co/{owner}/{name}/resolve/{model['revision']}/{key}"
    for attempt in range(3):
        try:
            with urlopen(url,timeout=90) as response:
                data = response.read(size+1)
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Failed integrity check for '+key)
    path.write_bytes(data)
(target/'assets.json').write_text(json.dumps(manifest))
print('Moonshine bytes including shared runtime',sum(v[0] for v in manifest.values()))
