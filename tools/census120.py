"""One-time offline generation from Census TIGER/Line 2026 national ZCTA and state CD archives."""
import hashlib
import json
import sys
from pathlib import Path

import shapely as geo
from pyogrio.raw import read

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from zip_districts import FIPS, validate_national


def generate(folder):
    hashes = {}

    def features(name, columns):
        path = folder / ('tl_2026_' + name + '.zip')
        with path.open('rb') as f:
            hashes[path.name] = hashlib.file_digest(f, 'sha256').hexdigest()
        meta, _, shapes, data = read(str(path), columns=columns)
        assert meta['crs'] == 'EPSG:4269'
        values = dict(zip(meta['fields'], data))
        for i, wkb in enumerate(shapes):
            yield geo.from_wkb(wkb), [values[k][i] for k in columns]

    districts, keys = [], []
    for code, state in FIPS.items():
        for shape, (id_, session) in features(code + '_cd120', ['GEOID', 'CDSESSN']):
            if session != '120' or id_[:2] != code:
                raise ValueError(id_)
            if id_[2:] == 'ZZ':
                continue
            keys.append(f'{state}-{int(id_[2:])}')
            districts.append(shape)
            geo.prepare(shape)
    if len(set(keys)) != 435:
        raise ValueError('Incomplete district set')
    tree = geo.STRtree(districts)
    matches = {}
    for i, (shape, (zipcode,)) in enumerate(features('us_zcta520', ['GEOID20'])):
        if i % 1000 == 0:
            print(i, flush=True)
        candidates = []
        for j in tree.query(shape):
            district = districts[j]
            if not geo.intersects(district, shape):
                continue
            if geo.contains_properly(district, shape) or geo.relate_pattern(district, shape, '2********'):
                candidates.append(keys[j])
        if candidates:
            matches[zipcode] = sorted(candidates)
    result = dict(congress=120, matches=matches, archives=hashes)
    validate_national(result)
    return result


if __name__ == '__main__':
    data = generate(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(data, sort_keys=True, separators=(',', ':')) + '\n')
