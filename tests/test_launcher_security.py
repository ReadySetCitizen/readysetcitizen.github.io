"""Defensive launcher boundary checks; no neural install, synthesis or network feeds."""
import http.client
from pathlib import Path
import sys
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import launch


class QuietHandler(launch.Handler):
    def log_message(self, *args):
        pass


class LauncherBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = launch.ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
        launch.PORT = cls.server.server_address[1]
        launch.URL = f'http://127.0.0.1:{launch.PORT}/'
        # A truthy stub exercises validation, without installing or contacting TTS.
        launch.edge_tts = object()
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, path, headers=None, method='GET'):
        conn = http.client.HTTPConnection('127.0.0.1', launch.PORT, timeout=5)
        try:
            conn.request(method, path, headers=headers or {})
            response = conn.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            conn.close()

    def test_public_asset_and_type_header(self):
        status, headers, body = self.request('/guides/privacy.html')
        self.assertEqual(status, 200)
        self.assertEqual(headers['X-Content-Type-Options'], 'nosniff')
        self.assertIn(b'Privacy', body)

    def test_host_and_cross_site_api(self):
        self.assertEqual(self.request('/', {'Host': 'untrusted.invalid'})[0], 404)
        self.assertEqual(self.request('/api/speech/status', {'Origin': 'https://untrusted.invalid'})[0], 403)
        self.assertEqual(self.request('/api/speech/status', {'Sec-Fetch-Site': 'cross-site'})[0], 403)
        self.assertEqual(self.request('/api/speech/status', {'Origin': launch.URL.rstrip('/'), 'Sec-Fetch-Site': 'same-origin'})[0], 200)

    def test_asset_allowlist(self):
        for path in ['/AGENTS.md', '/states.json', '/../AGENTS.md', '/%2e%2e/AGENTS.md',
                     '/audio/../../AGENTS.md', '/audio/jenny/../../AGENTS.md', '/api/not-a-route']:
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 404)

    def test_neural_arguments_rejected_before_synthesis(self):
        for query in ['id=unknown&voice=en-US-JennyNeural&rate=0',
                      'id=w1&voice=unknown&rate=0',
                      'id=w1&voice=en-US-JennyNeural&rate=999',
                      'id=w1&id=w2&voice=en-US-JennyNeural&rate=0']:
            with self.subTest(query=query):
                self.assertEqual(self.request('/api/speech?' + query)[0], 400)
        self.assertEqual(self.request('/api/library/speech?text=arbitrary&voice=en-US-JennyNeural&rate=0')[0], 400)
        self.assertEqual(self.request('/api/speech', method='POST')[0], 501)


if __name__ == '__main__':
    unittest.main()
