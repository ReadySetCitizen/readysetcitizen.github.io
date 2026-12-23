"""Validate the static recordings without calling any remote speech service."""
import hashlib
import json
from pathlib import Path

prompts = json.loads(Path('prompts.json').read_text(encoding='utf8'))
packs = ['heart', 'michael', 'bella']
for old in ['jenny', 'guy', 'aria']:
    assert not Path('audio', old).exists(), old
for pack in packs:
    assert {f.stem for f in Path('audio', pack).glob('*.mp3')} == set(prompts)
for key in prompts:
    digests = set()
    for voice in packs:
        path = Path('audio', voice, key + '.mp3')
        data = path.read_bytes()
        assert len(data) > 1000 and (data.startswith(b'ID3') or data[:1] == b'\xff'), path
        digests.add(hashlib.sha256(data).digest())
    assert len(digests) == len(packs), f'Repeated voice file for {key}'
print(f'{len(prompts)} prompts checked for different recordings across {len(packs)} voices')
