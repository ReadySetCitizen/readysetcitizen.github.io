import unittest
from datetime import datetime, timezone
from tools.check_public import validate


class PublicHealth(unittest.TestCase):
    now = datetime(2027, 1, 3, 17, tzinfo=timezone.utc)

    def test_rollover(self):
        check = dict(validUntil="2027-01-03T17:00:00Z", matches=range(33585))
        with self.assertRaises(ValueError):
            validate(check, self.now)
        check["validUntil"] = "2029-01-03T17:00:00Z"
        validate(check, self.now)

    def test_directory(self):
        snapshot = dict(checkedAt=self.now.isoformat(), data=dict(
            governor="Example", house={"1": "A"}, senate=["B", "C"],
            federal=dict.fromkeys(range(6), "answer")))
        validate(snapshot, self.now, True)
        for change in [dict(checkedAt="2027-01-01T01:00:00Z"),
                       dict(errors={"house": "offline"}), dict(data={})]:
            with self.assertRaises(ValueError):
                validate({**snapshot, **change}, self.now, True)
