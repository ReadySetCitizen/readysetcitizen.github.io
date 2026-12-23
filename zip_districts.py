"""Build a compact ZIP-area candidate index from a Census CD/ZCTA relationship file.

Offline conversion only; the caller selects the Congress whose members are seated.
"""
import argparse
import hashlib
import io
from datetime import datetime, timezone
from urllib.request import Request, urlopen
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

FIPS = dict(item.split(':') for item in (
    '01:AL 02:AK 04:AZ 05:AR 06:CA 08:CO 09:CT 10:DE 12:FL 13:GA '
    '15:HI 16:ID 17:IL 18:IN 19:IA 20:KS 21:KY 22:LA 23:ME 24:MD '
    '25:MA 26:MI 27:MN 28:MS 29:MO 30:MT 31:NE 32:NV 33:NH 34:NJ '
    '35:NM 36:NY 37:NC 38:ND 39:OH 40:OK 41:OR 42:PA 44:RI 45:SC '
    '46:SD 47:TN 48:TX 49:UT 50:VT 51:VA 53:WA 54:WV 55:WI 56:WY'
).split())


def build_index(stream, congress):
    if congress not in (119, 120):
        raise ValueError('Unsupported Congress; review the source schema first')
    cd = f'GEOID_CD{congress}_20'
    zcta = 'GEOID_ZCTA5_20'
    reader = csv.DictReader(stream, delimiter='|')
    if not {cd, zcta, 'AREALAND_PART'} <= set(reader.fieldnames or ()):
        raise ValueError('Unexpected Census relationship file header')
    matches = defaultdict(set)
    for row in reader:
        district, zip_code = row[cd], row[zcta]
        if not re.fullmatch(r'[0-9]{4}', district or '') or not re.fullmatch(r'[0-9]{5}', zip_code or ''):
            continue
        state = FIPS.get(district[:2])
        if not state or district[2:] == '98':  # nonvoting delegations excluded
            continue
        if int(row['AREALAND_PART'] or 0) <= 0:
            continue
        matches[zip_code].add(f'{state}-{int(district[2:])}')
    if not matches:
        raise ValueError('No usable district candidates')
    return {'congress': congress, 'source': 'US Census CD/ZCTA relationship file',
            'kind': 'ZCTA candidates, not USPS address confirmation',
            'matches': {z: sorted(v) for z, v in sorted(matches.items())}}


SOURCE_119 = 'https://www2.census.gov/geo/docs/maps-data/data/rel2020/cd-sld/tab20_cd11920_zcta520_natl.txt'
VALID_UNTIL = '2027-01-03T17:00:00Z'
START_120 = datetime(2027, 1, 3, 17, tzinfo=timezone.utc)
END_120 = datetime(2029, 1, 3, 17, tzinfo=timezone.utc)
MAP_120 = Path(__file__).with_name('data') / 'districts120.json'
SHA_120 = '1096cfac6dc227ae14ceb2be0424aef715716ed02ee882c4ad4d30630a6a2dd7'
MAX_BYTES = 40_000_000

def validate_national(result):
    from civics_live import COUNTS
    expected = {f'{st}-{d}' for st, n in COUNTS.items()
                for d in ([0] if n == 1 else range(1, n + 1))}
    actual = {d for candidates in result['matches'].values() for d in candidates}
    if len(result['matches']) < 30000 or actual != expected:
        raise ValueError(f'Unexpected ZIP or district coverage: {len(result["matches"])} ZIP areas; missing {sorted(expected-actual)}; extra {sorted(actual-expected)}')

def prepare_site(output, cache=Path('.zip-cache/119.txt'), *, now=None):
    """Publish only the reviewed Congress vintage; fail closed after its term."""
    now = now or datetime.now(timezone.utc)
    output = Path(output)
    output.unlink(missing_ok=True)
    if now < datetime(2025, 1, 3, 17, tzinfo=timezone.utc) or now >= END_120:
        raise ValueError('No verified map for this term')
    if now >= START_120:
        raw = MAP_120.read_bytes()
        if hashlib.sha256(raw).hexdigest() != SHA_120:
            raise ValueError('Unverified 120th map')
        result = json.loads(raw)
        if result['congress'] != 120:
            raise ValueError('Wrong Congress')
        validate_national(result)
        result.update(source='2026 Census TIGER/Line CD120 and ZCTA520',
                      kind='Area overlaps, not address confirmation',
                      sourceUrl='https://www2.census.gov/geo/tiger/TIGER2026/',
                      sourceSha256=SHA_120, validUntil='2029-01-03T17:00:00Z')
    else:
        if cache.exists():
            raw = cache.read_bytes()
        else:
            with urlopen(Request(SOURCE_119, headers={'User-Agent': 'ReadySetCitizen/1.0'}), timeout=35) as response:
                raw = response.read(MAX_BYTES + 1)
        if not raw or len(raw) > MAX_BYTES:
            raise ValueError('Unexpected Census file size')
        result = build_index(io.StringIO(raw.decode('utf-8-sig')), 119)
        validate_national(result)
        result.update(sourceUrl=SOURCE_119, sourceSha256=hashlib.sha256(raw).hexdigest(),
                      validUntil=VALID_UNTIL)
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(raw)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, separators=(',', ':')) + '\n', encoding='utf-8')
    print(f'ZIP index: {len(result["matches"])} areas, {output.stat().st_size} bytes, source SHA-256 {result["sourceSha256"]}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--congress', type=int, required=True, choices=(119, 120))
    args = parser.parse_args()
    with args.input.open(encoding='utf-8-sig', newline='') as stream:
        result = build_index(stream, args.congress)
    if len(result['matches']) < 30000:
        raise ValueError('Unexpectedly small national dataset; refusing to publish')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, separators=(',', ':')) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
