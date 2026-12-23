"""Read-only checks of public study resources. No learner or report data."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import json
import time
from urllib.request import urlopen

ROOT = "https://readysetcitizen.github.io/"


def fetch(path):
    for attempt in range(3):
        try:
            with urlopen(ROOT + path, timeout=25) as response:
                return response.read()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3)


def validate(data, now, state=False):
    if state:
        age = now - datetime.fromisoformat(data["checkedAt"].replace("Z", "+00:00"))
        d = data["data"]
        if age > timedelta(hours=24) or age < -timedelta(minutes=15):
            raise ValueError("directory timestamp outside expected window")
        if data.get("errors") or not d.get("house") or len(d.get("senate", [])) != 2 or not d.get("governor") or len(d.get("federal", {})) != 6:
            raise ValueError("incomplete directory")
    else:
        remaining = datetime.fromisoformat(data["validUntil"].replace("Z", "+00:00")) - now
        if remaining <= timedelta() or len(data["matches"]) < 30000:
            raise ValueError("expired or incomplete district map")
        if remaining < timedelta(days=45):
            print("::warning::District map expires " + data["validUntil"] + ". Verify successor map and seated roster.")


def main():
    now = datetime.now(timezone.utc)
    states = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
    paths = ["", "guides/privacy.html", "local-speech/moonshine/assets.json", "zip-districts.json"]
    paths += ["officials/" + st + ".json" for st in states]

    def check(path):
        try:
            raw = fetch(path)
            if path.startswith("officials/"):
                validate(json.loads(raw), now, True)
            elif path.startswith("zip-"):
                validate(json.loads(raw), now)
            elif path.endswith(".json"):
                if not json.loads(raw):
                    raise ValueError("empty model manifest")
            elif b"ReadySetCitizen" not in raw:
                raise ValueError("missing branding")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print("::error::", path, type(exc).__name__, str(exc)[:120])
            return False
        return True

    with ThreadPoolExecutor(5) as pool:
        results = list(pool.map(check, paths))
    print(sum(results), "of", len(results), "public resources passed")
    if not all(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
