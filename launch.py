from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
import json, os, subprocess, webbrowser
from civics_live import refresh as refresh_civics, lookup_zip

HOST, PORT = '127.0.0.1', 8765
URL = f'http://{HOST}:{PORT}/'
ROOT = Path(__file__).resolve().parent
PAGE = ROOT / 'index.html'
PROMPTS = json.loads((ROOT / 'prompts.json').read_text(encoding='utf-8'))

class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, data, mime, status=200, cacheable=False):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'public, max-age=86400' if cacheable else 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        if self.headers.get('Host') != f'{HOST}:{PORT}':
            self.send_error(404); return
        url = urlsplit(self.path)
        assets = {'/feedback.js': 'text/javascript', '/favicon.svg': 'image/svg+xml', '/favicon.png': 'image/png',
                  '/guides/style.css': 'text/css'}
        for name in ('index.html', '2008-civics.html', '2025-civics.html', 'reading.html', 'writing.html', 'faq.html', 'privacy.html'):
            assets['/guides/' + name] = 'text/html; charset=utf-8'
        if url.path == '/guides/':
            self.send_bytes((ROOT / 'guides/index.html').read_bytes(), 'text/html; charset=utf-8'); return
        if url.path in assets:
            self.send_bytes((ROOT / url.path[1:]).read_bytes(), assets[url.path]); return
        if url.path == '/inter.woff2':
            self.send_bytes((ROOT / 'inter.woff2').read_bytes(), 'font/woff2'); return
        if url.path in ('/', '/index.html'):
            self.send_bytes(PAGE.read_bytes(), 'text/html; charset=utf-8'); return
        if url.path.startswith('/audio/'):
            name = url.path[len('/audio/'):]
            folder, _, clip = name.rpartition('/')
            allowed = folder in ('', 'rms', 'heart', 'michael', 'bella') and not name.startswith('/')
            if name in ('test.wav', 'a100-uscis.wav', 'a177-uscis.wav', 'a213-uscis.wav', 'a215-uscis.wav') or (allowed and clip.endswith('.mp3') and clip[:-4] in PROMPTS):
                path = ROOT / 'audio' / name
                if path.is_file():
                    self.send_bytes(path.read_bytes(), 'audio/wav' if name.endswith('.wav') else 'audio/mpeg', cacheable=True); return
            self.send_error(404); return
        if url.path not in ('/api/speech/status', '/api/speech', '/api/civics/live', '/api/civics/zip', '/api/library/speech'):
            self.send_error(404); return
        if self.headers.get('Sec-Fetch-Site') not in (None, 'same-origin', 'none') or self.headers.get('Origin') not in (None, URL.rstrip('/')):
            self.send_error(403); return
        if url.path == '/api/civics/zip':
            z=parse_qs(url.query).get('zip',[''])[0]
            try: result=lookup_zip(z)
            except Exception as e:
                self.send_bytes(json.dumps({'error':str(e)[:200]}).encode(), 'application/json', 502); return
            self.send_bytes(json.dumps(result).encode(), 'application/json'); return
        if url.path == '/api/civics/live':
            states=json.loads((ROOT / 'states.json').read_text(encoding='utf-8'))
            code=parse_qs(url.query).get('state',[''])[0]
            if code not in states: self.send_error(400); return
            result=refresh_civics(code,states[code])
            self.send_bytes(json.dumps(result).encode(), 'application/json'); return
        if url.path == '/api/speech/status':
            available = all((ROOT / 'audio' / (k + '.mp3')).is_file() for k in PROMPTS)
            self.send_bytes(json.dumps({'available': False, 'app': '9.4', 'bundled': available}).encode(), 'application/json')
            return
        # Retired remote synthesis endpoints must never accept text.
        self.send_error(410)

if __name__ == '__main__':
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as exc:
        print(f'Could not start the local server: {exc}. Close any previous launcher and retry.')
        raise SystemExit(1)
    print(f'ReadySetCitizen: {URL}\nKeep this window open while studying. Press Ctrl+C to stop.')
    print('Bundled audio: available for every prompt. No internet needed.')
    candidates = [Path(os.environ[k]) / 'Google/Chrome/Application/chrome.exe' for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if os.environ.get(k)]
    chrome = next((p for p in candidates if p.is_file()), None)
    try:
        if chrome:
            subprocess.Popen([str(chrome), URL])
        else:
            webbrowser.open(URL)
    except OSError:
        print('Open the address above in Chrome manually.')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
