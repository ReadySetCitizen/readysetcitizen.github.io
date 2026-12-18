"""Metric and noise controls; no models, microphone or network needed."""
import importlib.util
import json
from pathlib import Path
import struct
import unittest

spec = importlib.util.spec_from_file_location('speech_benchmark', Path(__file__).resolve().parents[1] / 'tools/speech_benchmark.py')
bench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench)


class BenchmarkTests(unittest.TestCase):
    def test_word_error_counts(self):
        self.assertEqual(bench.errors(['a', 'b'], ['a', 'b']), 0)
        self.assertEqual(bench.errors(['a', 'b'], ['a']), 1)
        self.assertEqual(bench.errors(['a'], ['b']), 1)
        self.assertEqual(bench.errors(['a'], ['a', 'b', 'c']), 2)
        self.assertEqual(bench.errors([], ['a']), 1)

    def test_equivalence_preserves_wrong_quantities_and_names(self):
        self.assertEqual(bench.tokens('World War II, U.S. diplomat, 435.', True),
                         bench.tokens('World War two US diplomat four hundred thirty five', True))
        self.assertNotEqual(bench.tokens('99', True), bench.tokens('9', True))
        self.assertNotEqual(bench.tokens('445', True), bench.tokens('435', True))
        self.assertNotEqual(bench.tokens('Gavin Nissan', True), bench.tokens('Gavin Newsom', True))
        self.assertNotEqual(bench.tokens('two two', True), bench.tokens('two', True))

    def test_noise_is_repeatable_and_bounded(self):
        data = struct.pack('<hhhh', 1000, -1000, 32767, -32768)
        noisy = bench.noisy(data)
        self.assertEqual(noisy, bench.noisy(data))
        self.assertEqual(len(noisy), len(data))
        self.assertNotEqual(noisy, data)

    def test_percentile_nearest_rank(self):
        self.assertEqual(bench.percentile([4, 1, 3, 2], .5), 2)
        self.assertEqual(bench.percentile([4, 1, 3, 2], .95), 4)

    def test_summary_weights_words_and_excludes_first_timing(self):
        rows = [dict(condition='clean', reference_words=2, strict_words=2, errors=1,
                     strict_errors=1, seconds=10, first_inference=True, duration=2),
                dict(condition='clean', reference_words=8, strict_words=8, errors=0,
                     strict_errors=0, seconds=1, first_inference=False, duration=8)]
        summary = bench.summarize(rows)['clean']
        self.assertEqual(summary['equivalent_wer'], .1)
        self.assertEqual(summary['warm_median_seconds'], 1)
        self.assertEqual(summary['real_time_factor'], 1.1)
        self.assertEqual(summary['exact_transcripts'], 1)

    def test_published_comparison_uses_same_trials(self):
        report = json.loads((bench.ROOT / 'docs/speech-benchmark-results.json').read_text())
        corpora = []
        for engine in report['engines'].values():
            rows = engine['trials']
            self.assertEqual(len(rows), 84)
            corpus = {(r['id'], r['voice'], r['condition']):
                      (r['source_sha256'], r['pcm_sha256'], r['duration'], r['reference_words'])
                      for r in rows}
            self.assertEqual(len(corpus), 84)
            corpora.append(corpus)
            for condition, summary in engine['summary'].items():
                group = [r for r in rows if r['condition'] == condition]
                self.assertEqual(summary['clips'], len(group))
                self.assertEqual(summary['equivalent_wer'],
                                 sum(r['errors'] for r in group) / sum(r['reference_words'] for r in group))
        self.assertEqual(corpora[0], corpora[1])
        self.assertEqual(corpora[1], corpora[2])


if __name__ == '__main__':
    unittest.main()
