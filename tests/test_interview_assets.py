"""Exercise the launcher allowlist without installing voice packages or opening windows."""
import hashlib
import sys
import unittest
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import launch


class InterviewAssets(unittest.TestCase):
    def test_recordings(self):
        for clip in launch.INTERVIEW_CLIPS:
            digests = set()
            for voice in ('jenny', 'guy', 'aria'):
                data = (launch.ROOT / 'interview' / voice / clip).read_bytes()
                self.assertGreater(len(data), 1000)
                self.assertTrue(data.startswith((b'ID3', b'\xff')))
                digests.add(hashlib.sha256(data).digest())
            self.assertEqual(len(digests), 3, clip)

    def test_launcher(self):
        with launch.ThreadingHTTPServer((launch.HOST, 0), launch.Handler) as server:
            previous = launch.PORT
            launch.PORT = server.server_port
            base = f'http://{launch.HOST}:{launch.PORT}/interview/'
            Thread(target=server.serve_forever, daemon=True).start()
            try:
                for name, mime in [('bank.json', 'application/json'), ('session.mjs', 'text/javascript'),
                                   ('coaching.mjs', 'text/javascript'), ('conversation.mjs', 'text/javascript'), ('view.mjs', 'text/javascript'), ('jenny/greeting-01.mp3','audio/mpeg')]:
                    with urlopen(base + name, timeout=5) as response:
                        self.assertEqual(response.headers.get_content_type(), mime)
                        self.assertEqual(response.read(), (launch.ROOT / 'interview' / name).read_bytes())
                for name in ['jenny/../bank.json', 'private.mp3', 'unknown/greeting-01.mp3']:
                    with self.assertRaises(HTTPError) as error:
                        urlopen(base + name, timeout=5)
                    self.assertEqual(error.exception.code, 404)
            finally:
                server.shutdown()
                launch.PORT = previous


if __name__ == '__main__':
    unittest.main()
