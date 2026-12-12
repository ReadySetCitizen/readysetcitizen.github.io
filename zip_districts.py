"""Build a compact ZIP-area candidate index from a Census CD/ZCTA relationship file.

Offline conversion only; the caller selects the Congress whose members are seated.
"""
import argparse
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
