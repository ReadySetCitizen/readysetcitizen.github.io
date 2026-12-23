"""Prepare a private, static test directory from existing local q8 model bundles."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]


def prepare(models, output):
    output.mkdir(parents=True, exist_ok=False)
    folder = output / 'local-speech'
    (folder / 'moonshine').mkdir(parents=True)
    copyfile(ROOT / 'tools/device-bench.html', output / 'index.html')
    copyfile(ROOT / 'local-speech/worker.js', folder / 'worker.js')
    for name in ('a1.mp3', 'a21.mp3', 'a70.mp3'):
        copyfile(ROOT / 'audio/jenny' / name, output / name)
    for model, target in [('moonshine-base-ONNX', folder / 'moonshine'),
                          ('whisper-tiny.en', folder)]:
        source = models / model
        if (source / "local-speech").is_dir():
            source = source / "local-speech"
        manifest = source / 'assets.json'
        for name in json.loads(manifest.read_text()):
            if Path(name).is_absolute() or '..' in Path(name).parts:
                raise ValueError('Invalid asset name')
            dest = (folder if name.endswith(('.js','.mjs','.wasm')) else target) / name
            if dest.exists():
                if dest.read_bytes() != (source / name).read_bytes():
                    raise ValueError('Incompatible shared runtime')
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source / name, dest)
        copyfile(manifest, target / 'assets.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('models', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    prepare(args.models, args.output)
