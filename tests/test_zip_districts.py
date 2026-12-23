import io
import unittest
from datetime import datetime, timezone, timedelta
from unittest.mock import patch
from zip_districts import START_120, END_120
from pathlib import Path
from tempfile import TemporaryDirectory
from zip_districts import build_index, prepare_site, validate_national


class IndexTests(unittest.TestCase):
    def fixture(self, congress=119):
        return io.StringIO(f'GEOID_CD{congress}_20|GEOID_ZCTA5_20|AREALAND_PART\n'
                           '2501|01001|100\n2502|01001|5\n2501|01001|100\n'
                           '2503|01001|0\n0200|99501|20\n1100|20001|20\n'
                           '0698|90001|20\n0699|BAD|20\n')

    def test_candidates(self):
        self.assertEqual(build_index(self.fixture(), 119)['matches'],
                         {'01001': ['MA-1', 'MA-2'], '99501': ['AK-0']})

    def test_120(self):
        self.assertEqual(build_index(self.fixture(120), 120)['congress'], 120)

    def test_wrong_schema(self):
        with self.assertRaises(ValueError):
            build_index(self.fixture(), 120)

    def test_incomplete_national(self):
        with self.assertRaises(ValueError):
            validate_national(build_index(self.fixture(), 119))

    def test_transition(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / 'index.json'
            cache = Path(folder) / '119.txt'
            cache.write_text(self.fixture().getvalue())
            with patch('zip_districts.validate_national'):
                self.assertEqual(prepare_site(target, cache, now=START_120-timedelta(seconds=1))['congress'],119)
            result = prepare_site(target, cache, now=START_120)
            self.assertEqual(result['congress'], 120)
            self.assertEqual(result['matches']['92508'], ['CA-39','CA-40'])
            self.assertEqual(result['matches']['33125'], ['FL-24','FL-27'])
            self.assertEqual(result['matches']['99501'], ['AK-0'])
            self.assertEqual(result['matches']['01001'], ['MA-1'])
            self.assertEqual(len(result['archives']), 51)
            with patch('zip_districts.MAP_120', cache), self.assertRaises(ValueError):
                prepare_site(target, cache, now=START_120)
            self.assertFalse(target.exists())

    def test_expired_removes_previous_index(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / 'zip-districts.json'
            target.write_text('{}')
            with self.assertRaises(ValueError):
                prepare_site(target, now=END_120)
            self.assertFalse(target.exists())

    def test_empty(self):
        with self.assertRaises(ValueError):
            build_index(io.StringIO('GEOID_CD119_20|GEOID_ZCTA5_20|AREALAND_PART\n'), 119)


if __name__ == '__main__':
    unittest.main()
