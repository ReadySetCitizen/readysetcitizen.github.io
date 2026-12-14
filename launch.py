from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from collections import OrderedDict
import asyncio, json, os, subprocess, sys, threading, webbrowser, hashlib, tempfile
from importlib.metadata import version
from civics_live import refresh as refresh_civics, lookup_zip

HOST, PORT = '127.0.0.1', 8765
URL = f'http://{HOST}:{PORT}/'
ROOT = Path(__file__).resolve().parent
PAGE = ROOT / 'index.html'
PROMPTS = json.loads((ROOT / 'prompts.json').read_text(encoding='utf-8'))
VOICES = {'en-US-JennyNeural','en-US-GuyNeural','en-US-AriaNeural','en-US-DavisNeural'}
# Install once per Python version in a shared user directory, not per ZIP.
# No administrator privileges or repeated setup script required.
USER_DIR = Path(os.environ.get('LOCALAPPDATA') or (Path.home() / '.cache')) / 'CitizenshipStudio'
DEPENDENCIES = USER_DIR / ('python-' + str(sys.version_info.major) + '.' + str(sys.version_info.minor))
edge_tts = None
voice_import_error = ''
voice_version = ''
def load_voice(install=False):
    global edge_tts, voice_import_error, voice_version
    import importlib
    for path in (ROOT / '.natural-voice', DEPENDENCIES):
        if path.is_dir() and str(path) not in sys.path: sys.path.insert(0, str(path))
    def try_import():
        global edge_tts, voice_import_error, voice_version
        try:
            importlib.invalidate_caches()
            edge_tts = importlib.import_module('edge_tts')
            voice_version = getattr(edge_tts, '__version__', '') or version('edge-tts')
            voice_import_error = ''
            return True
        except Exception as exc:
            edge_tts = None
            voice_import_error = type(exc).__name__ + ': ' + str(exc)[:200]
            return False
    if try_import() or not install: return
    print('First-time natural voice setup (reused by future versions)...', flush=True)
    try:
        DEPENDENCIES.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--disable-pip-version-check', '--retries', '1', '--timeout', '12', '--target', str(DEPENDENCIES), '--upgrade', 'edge-tts'], check=True, timeout=120)
        if str(DEPENDENCIES) not in sys.path: sys.path.insert(0, str(DEPENDENCIES))
        if try_import(): print('Natural voice setup complete.', flush=True)
    except (OSError, subprocess.SubprocessError) as exc:
        voice_import_error = 'Automatic setup failed: ' + str(exc)[:200]
    if edge_tts is None: print('Natural voice unavailable. Browser and bundled audio still work.', flush=True)

load_voice()
cache = OrderedDict()
# Cache public prompt audio only. Reuse across sessions in this extracted folder.
CACHE_DIR = USER_DIR / 'voice-cache'
def disk_path(prompt, voice, rate):
    digest = hashlib.sha256(json.dumps([PROMPTS[prompt], voice, rate], ensure_ascii=False).encode()).hexdigest()
    return CACHE_DIR / (digest + '.mp3')
def read_disk(path):
    try:
        data = path.read_bytes()
        return data if 128 <= len(data) <= 2_000_000 and (data.startswith(b'ID3') or data[0]==255 and data[1]&224==224) else None
    except OSError: return None
def write_disk(path, data):
    name = None
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=CACHE_DIR, delete=False) as f:
            name = f.name
            f.write(data)
        os.replace(name, path)
    except OSError: pass
    finally:
        if name and os.path.exists(name):
            try: os.unlink(name)
            except OSError: pass
lock = threading.Lock()
slots = threading.BoundedSemaphore(3)

async def synthesize(text, voice, rate):
    audio = bytearray()
    async for part in edge_tts.Communicate(text, voice, rate=f'{rate:+d}%').stream():
        if part['type'] == 'audio':
            audio.extend(part['data'])
            if len(audio) > 2_000_000:
                raise ValueError('Audio too large')
    if not audio:
        raise ValueError('No audio returned')
    return bytes(audio)

INTERVIEW_CLIPS = {
    prompt['id'] + suffix + '.mp3'
    for prompt in json.loads((ROOT / 'interview/bank.json').read_text(encoding='utf-8'))['prompts']
    for suffix in ('', '-alt')
}

class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, data, mime, status=200, voice=None, cacheable=False):
        self.send_response(status)
        if voice: self.send_header('X-Voice-Engine', 'edge-tts'); self.send_header('X-Voice-Name', voice)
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
        for name in ('index.html', '2008-civics.html', '2025-civics.html', 'reading.html', 'writing.html', 'interview.html', 'faq.html', 'privacy.html'):
            assets['/guides/' + name] = 'text/html; charset=utf-8'
        if url.path == '/guides/':
            self.send_bytes((ROOT / 'guides/index.html').read_bytes(), 'text/html; charset=utf-8'); return
        assets.update({'/interview/bank.json': 'application/json',
                       '/interview/conversation.mjs': 'text/javascript',
                       '/interview/session.mjs': 'text/javascript',
                       '/interview/coaching.mjs': 'text/javascript',
                       '/interview/view.mjs': 'text/javascript'})
        if url.path.startswith('/interview/') and url.path.endswith('.mp3'):
            folder, _, clip = url.path[len('/interview/'):].partition('/')
            if folder in ('jenny', 'guy', 'aria') and clip in INTERVIEW_CLIPS:
                assets[url.path] = 'audio/mpeg'
        if url.path in assets:
            self.send_bytes((ROOT / url.path[1:]).read_bytes(), assets[url.path]); return
        if url.path == '/inter.woff2':
            self.send_bytes((ROOT / 'inter.woff2').read_bytes(), 'font/woff2'); return
        if url.path in ('/', '/index.html'):
            self.send_bytes(PAGE.read_bytes(), 'text/html; charset=utf-8'); return
        if url.path.startswith('/audio/'):
            name = url.path[len('/audio/'):]
            folder, _, clip = name.rpartition('/')
            allowed = folder in ('', 'rms', 'jenny', 'guy', 'aria') and not name.startswith('/')
            if name == 'test.wav' or (allowed and clip.endswith('.mp3') and clip[:-4] in PROMPTS):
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
        if url.path.endswith('/status'):
            self.send_bytes(json.dumps({'available': edge_tts is not None, 'version': voice_version, 'error': voice_import_error, 'app': '9.4', 'bundled': all((ROOT / 'audio' / (k + '.mp3')).is_file() for k in PROMPTS)}).encode(), 'application/json'); return
        if edge_tts is None:
            self.send_bytes(json.dumps({'error':'Natural voice package unavailable. Restart the launcher to retry automatic setup.'}).encode(), 'application/json', 503); return
        try:
            args = parse_qs(url.query, max_num_fields=3, strict_parsing=True)
            dynamic=url.path=='/api/library/speech'
            if set(args) != ({'text','voice','rate'} if dynamic else {'id','voice','rate'}) or any(len(v)!=1 for v in args.values()):
                raise ValueError()
            prompt, voice, rate = args.get('id',[''])[0], args['voice'][0], int(args['rate'][0])
            text=args.get('text',[''])[0] if dynamic else PROMPTS.get(prompt,'')
            if not text or len(text)>1500 or (dynamic and not text.startswith(('Question ','Item ','Accepted answer','This current answer'))) or voice not in VOICES or not -40 <= rate <= 15:
                raise ValueError()
        except (ValueError, KeyError):
            self.send_error(400); return
        k = (text, voice, rate)
        with lock:
            data = cache.get(k)
            if data: cache.move_to_end(k)
        path = CACHE_DIR / (hashlib.sha256(json.dumps([text,voice,rate],ensure_ascii=False).encode()).hexdigest()+'.mp3')
        if not data: data = read_disk(path) or read_disk(ROOT / '.voice-cache' / path.name)
        if not data:
            if not slots.acquire(blocking=False):
                self.send_error(503); return
            try:
                data = asyncio.run(asyncio.wait_for(synthesize(text, voice, rate), timeout=8))
            except Exception as exc:
                print('Natural voice unavailable:', type(exc).__name__, str(exc)[:240], flush=True)
                self.send_bytes(json.dumps({'error': 'Online voice failed: '+type(exc).__name__+'. Check internet or select a browser voice.'}).encode(), 'application/json', 502); return
            finally:
                slots.release()
            write_disk(path, data)
            with lock:
                cache[k] = data
                while len(cache) > 64: cache.popitem(last=False)
        self.send_bytes(data, 'audio/mpeg', voice=voice)

if __name__ == '__main__':
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as exc:
        print(f'Could not start the local server: {exc}. Close any previous launcher and retry.')
        raise SystemExit(1)
    load_voice(install=True)
    print(f'ReadySetCitizen: {URL}\nKeep this window open while studying. Press Ctrl+C to stop.')
    print('Bundled audio: available for every prompt. No internet needed.')
    print('Optional online neural package: ' + ('installed (online audio not yet verified)' if edge_tts else 'unavailable; browser and bundled playback still work'))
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
