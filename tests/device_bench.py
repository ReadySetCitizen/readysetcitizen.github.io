"""Exercise device test routing offline with deterministic worker replies."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 320, 'height': 640})
    page.set_content(Path('tools/device-bench.html').read_text())
    page.evaluate("""() => {
      window.fetch = async () => ({arrayBuffer: async () => new ArrayBuffer(1)});
      window.OfflineAudioContext = class {
        async decodeAudioData() { return {getChannelData: () => new Float32Array(10)}; }
      };
      window.Worker = class {
        constructor() { window.live++; }
        terminate() { if (!this.stopped) window.live--; this.stopped=true; }
        postMessage({init,gpu,cacheOnly}) {
          if (this.stopped) throw Error('Dead worker');
          if (init) {
            window.requests.push([gpu,cacheOnly]);
            this.device = gpu?'webgpu':'wasm';
            if (window.mode==='broken' || (gpu && window.mode==='restart'))
              return this.onmessage({data:{error:'init failed'}});
          }
          this.onmessage({data:init?{ready:this.device}:{device:this.device,text:'private'}});
        }
      };
    }""")
    for mode in ('missing', 'restart', 'gpu', 'broken'):
        result = page.evaluate("""async mode => {
          window.live=0; window.requests=[]; window.mode=mode;
          window.adapterInfo=async()=>({available:mode!=='missing'});
          try { return await benchmark(true); } catch(e) { return e.message; }
        }""", mode)
        assert page.evaluate('window.live') == 0
        if mode == 'broken':
            assert result == 'init failed'
            continue
        assert len(result['runs']) == 4
        assert 'private' not in page.inner_text('#result')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        calls = []
        for cached in (False, False, True, True):
            calls.append([mode != 'missing', cached])
            if mode == 'restart':
                calls.append([False, cached])
        assert page.evaluate('window.requests') == calls
        for row in result['runs']:
            assert row['ready'] == ('webgpu' if mode == 'gpu' else 'wasm')
            assert len(row['samples']) == 7
    browser.close()
