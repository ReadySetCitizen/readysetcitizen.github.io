"""Offline paired speech replay. No audio, transcripts or network required."""
import argparse
import json
from pathlib import Path
from statistics import median

DEFAULT = Path(__file__).resolve().parents[1] / 'docs' / 'combined-replay.json'


def decide(primary, secondary, policy, slot=0):
    """Return automatic credit, possible manual credit and added latency.

    A = automatic match, M = match only on Check, X = nonmatch, E = empty.
    Never consult the reference or secondary grading outcome to trigger a call.
    """
    if policy not in ('primary', 'empty', 'automatic', 'review'):
        raise ValueError('Unknown fallback policy')
    first, second = primary[slot], secondary[slot]
    if first == 'A' or policy == 'primary' or (policy == 'empty' and first != 'E'):
        return first == 'A', first == 'M', 0
    automatic = policy != 'review' and second == 'A'
    return automatic, not automatic and (first == 'M' or second in ('A', 'M')), secondary[2]


def summarize(rows, engine, policy):
    positive, negative, delays, totals = [], [], [], []
    for row in rows:
        base, other = row['base'], row[engine]
        if row['batch'] != 'near':
            auto, manual, delay = decide(base, other, policy)
            positive.append((auto, manual))
            totals.append(base[2] + delay)
            if delay:
                delays.append(delay)
        # Wrong prompts must trigger routing independently of the valid prompt.
        negative.append(decide(base, other, policy, slot=1))
    credited = sum(x[0] for x in positive)
    return dict(n=len(positive), credited=credited, review=len(positive)-credited,
                possible=sum(x[1] for x in positive), controls=len(negative),
                false_accept=sum(x[0] for x in negative),
                manual_risk=sum(x[1] for x in negative), calls=len(delays),
                median_total_ms=round(median(totals)),
                median_extra_ms=round(median(delays)) if delays else 0)


def ceiling(rows, engines):
    """Generous upper bound if the learner selects a passing transcript every time."""
    def matches(row, slot):
        return any(row[engine][slot] in ('A', 'M') for engine in engines)

    return dict(possible_total=sum(matches(r, 0) for r in rows if r['batch'] != 'near'),
                vulnerable_controls=sum(matches(r, 1) for r in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, nargs='?', default=DEFAULT)
    data = json.loads(parser.parse_args().file.read_text())
    for name, batches in [('human', {'digits','cn','lib','extra','near'}),
                          ('Mandarin', {'cn','extra'}), ('synthetic', {'synthetic'})]:
        rows = [r for r in data['rows'] if r['batch'] in batches]
        for engine in data['engines']:
            for policy in (['primary'] if engine == 'base' else ['empty','review','automatic']):
                result = summarize(rows, engine, policy)
                print(name, engine, policy, json.dumps(result))
        print(name, 'all engines, upper bound', json.dumps(ceiling(rows, data['engines'])))


if __name__ == '__main__':
    main()
