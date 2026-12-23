"""Opt-in CPU screening on bundled synthetic audio; never downloads or uploads audio.

Run each engine in its own process. Model directories must already exist locally.
Results are research artifacts, not population accuracy or browser benchmarks.
"""
import argparse
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import random
import re
try:
    import resource
except ModuleNotFoundError:  # Windows has no Unix resource module.
    resource = None
import struct
import subprocess
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
IDS = ['a7', 'a14', 'a17', 'a19', 'a21', 'a22', 'a26', 'a29', 'a39',
       'a43', 'a68', 'a75', 'a82', 'a96', 'a115', 'a119', 'a185', 'a194', 'w2', 'w31', 'a23']
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'zero ten twenty thirty forty fifty sixty seventy eighty ninety'.split()


def number_words(n):
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + (' ' + ONES[n % 10] if n % 10 else '')
    if n < 1000:
        return ONES[n // 100] + ' hundred' + (' ' + number_words(n % 100) if n % 100 else '')
    return str(n)


def tokens(text, equivalent=False):
    text = unicodedata.normalize('NFKC', text).lower().replace('’', "'")
    if equivalent:
        text = re.sub(r'\bu\.?\s*s\.?\b', 'us', text)
        text = re.sub(r'\bworld war ii\b', 'world war two', text)
        text = re.sub(r'\b\d+\b', lambda m: number_words(int(m[0])), text)
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text)


def errors(reference, hypothesis):
    """Levenshtein word errors; WER may exceed 100% with insertions."""
    row = list(range(len(hypothesis) + 1))
    for i, word in enumerate(reference, 1):
        nxt = [i]
        for j, other in enumerate(hypothesis, 1):
            nxt.append(min(nxt[-1] + 1, row[j] + 1, row[j - 1] + (word != other)))
        row = nxt
    return row[-1]


def percentile(values, p):
    return sorted(values)[max(0, math.ceil(len(values) * p) - 1)]


def file_hash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def pcm(path):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le',
                           '-ac', '1', '-ar', '16000', '-'], check=True, capture_output=True).stdout


def noisy(data):
    """Deterministic white noise at 15 dB signal-to-noise ratio, not room noise."""
    samples = struct.unpack('<' + 'h' * (len(data) // 2), data)
    rms = math.sqrt(sum(x * x for x in samples) / len(samples))
    rng = random.Random(20261218)
    scale = rms / 10 ** (15 / 20)
    out = [max(-32768, min(32767, round(x + rng.gauss(0, scale)))) for x in samples]
    return struct.pack('<' + 'h' * len(out), *out)


def summarize(rows):
    result = {}
    for condition in sorted({r['condition'] for r in rows}):
        group = [r for r in rows if r['condition'] == condition]
        words = sum(r['reference_words'] for r in group)
        times = [r['seconds'] for r in group if not r['first_inference']]
        result[condition] = {
            'clips': len(group), 'reference_words': words,
            'strict_wer': sum(r['strict_errors'] for r in group) / sum(r['strict_words'] for r in group),
            'equivalent_wer': sum(r['errors'] for r in group) / words,
            'exact_transcripts': sum(r['errors'] == 0 for r in group),
            'warm_median_seconds': percentile(times, .5),
            'warm_p95_seconds': percentile(times, .95),
            'real_time_factor': sum(r['seconds'] for r in group) / sum(r['duration'] for r in group),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', choices=['whisper', 'vosk'], required=True)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True, help='Keep outside Git; may contain transcripts')
    args = parser.parse_args()
    if not args.model.is_dir():
        parser.error('Model must be a pre-downloaded local directory')
    prompts = json.loads((ROOT / 'prompts.json').read_text())
    start = time.perf_counter()
    if args.engine == 'whisper':
        import numpy as np
        from faster_whisper import WhisperModel
        model = WhisperModel(str(args.model.resolve()), device='cpu', compute_type='int8', cpu_threads=2,
                             num_workers=1, local_files_only=True)

        def recognize(data):
            audio = np.frombuffer(data, dtype='<i2').astype('float32') / 32768
            segments, _ = model.transcribe(audio, language='en', beam_size=5, temperature=0,
                                           condition_on_previous_text=False, vad_filter=False)
            return ' '.join(s.text.strip() for s in segments)

        packages = ['faster-whisper', 'ctranslate2', 'numpy']
    else:
        import vosk
        vosk.SetLogLevel(-1)
        model = vosk.Model(str(args.model.resolve()))

        def recognize(data):
            rec = vosk.KaldiRecognizer(model, 16000)
            parts = []
            for offset in range(0, len(data), 8000):
                if rec.AcceptWaveform(data[offset:offset + 8000]):
                    parts.append(json.loads(rec.Result())['text'])
            parts.append(json.loads(rec.FinalResult())['text'])
            return ' '.join(parts).strip()

        packages = ['vosk']
    load_seconds = time.perf_counter() - start
    rows = []
    for voice in ['heart', 'michael']:
        for key in IDS:
            path = ROOT / 'audio' / voice / (key + '.mp3')
            data = pcm(path)
            reference = prompts[key]
            for condition, audio in [('clean', data), ('white-noise-15db', noisy(data))]:
                start = time.perf_counter()
                text = recognize(audio)
                elapsed = time.perf_counter() - start
                ref, hyp = tokens(reference, True), tokens(text, True)
                rows.append(dict(id=key, voice=voice, condition=condition, reference=reference,
                                 transcript=text, duration=len(audio) / 32000, seconds=elapsed,
                                 first_inference=not rows, reference_words=len(ref),
                                 errors=errors(ref, hyp), strict_words=len(tokens(reference)),
                                 strict_errors=errors(tokens(reference), tokens(text)),
                                 source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                 pcm_sha256=hashlib.sha256(audio).hexdigest()))
                print(voice, key, condition, round(elapsed, 3), text, flush=True)
    model_files = {str(p.relative_to(args.model)): file_hash(p)
                   for p in sorted(args.model.rglob('*')) if p.is_file() and '.cache' not in p.parts}
    result = dict(engine=args.engine, model=args.model.name, model_files=model_files,
                  model_bytes=sum(p.stat().st_size for p in args.model.rglob('*')
                                  if p.is_file() and '.cache' not in p.parts),
                  model_load_seconds=load_seconds, first_inference_seconds=rows[0]['seconds'],
                  peak_process_rss_kib=(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                                        if resource is not None else None),
                  platform=platform.platform(), python=platform.python_version(),
                  source_commit=subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip(),
                  prompts_sha256=file_hash(ROOT / 'prompts.json'),
                  versions={p: importlib.metadata.version(p) for p in packages},
                  settings=dict(cpu_threads=2 if args.engine == 'whisper' else 'engine default',
                                whisper_beam=5 if args.engine == 'whisper' else None,
                                sample_rate=16000, noise_seed=20261218),
                  summary=summarize(rows), rows=rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result['summary'], indent=2))


if __name__ == '__main__':
    main()
