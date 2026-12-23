"""Offline browser checks: no real Turnstile, D1 or external requests."""
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'feedback.js').read_text()
ORIGIN = 'https://readysetcitizen.github.io'
ENDPOINT = 'https://readysetcitizen-bugs.alexandervidev.workers.dev/report'
MOCK = """window.turnstile = {
  ready() { throw Error('Remove async/defer before using turnstile.ready()'); },
  render(element, options) { element.append(document.createElement('iframe')); window.verificationOptions = options; return 'mock-widget'; },
  reset() { window.verificationOptions.callback('mock-token-fresh'); }
};
const callback = new URL(document.currentScript.src).searchParams.get('onload');
if (!callback || typeof window[callback] !== 'function') throw Error('Missing API onload callback');
setTimeout(() => window[callback](), 50);"""

with sync_playwright() as pw:
    opts = {'args': ['--no-sandbox']}
    if os.environ.get('CHROMIUM_PATH'):
        opts['executable_path'] = os.environ['CHROMIUM_PATH']
    elif Path('/usr/bin/chromium').exists():
        opts['executable_path'] = '/usr/bin/chromium'
    browser = pw.chromium.launch(**opts)
    for enabled, width, dark in [(False, 360, False), (True, 320, True), (True, 1280, False)]:
        origin = ORIGIN if enabled else 'https://site.test'
        p = browser.new_page(viewport={'width': width, 'height': 720}, permissions=['clipboard-write'])
        sent = []
        page_errors = []
        p.on('pageerror', lambda error: page_errors.append(str(error)))
        cors = {'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Methods': 'POST, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type'}
        def route(req):
            url = req.request.url
            if url == origin + '/':
                req.fulfill(body='<html><body><nav class="side-nav"><a data-nav="practicePanel" aria-current="page">Practice</a></nav></body></html>', content_type='text/html')
            elif url.startswith('https://challenges.cloudflare.com/turnstile/v0/api.js'):
                req.fulfill(body=MOCK, content_type='application/javascript')
            elif url == ENDPOINT:
                if req.request.method == 'OPTIONS':
                    req.fulfill(status=204, headers=cors)
                else:
                    sent.append(req.request.post_data_json)
                    req.fulfill(status=503 if len(sent)==1 else 429 if len(sent)==2 else 201,
                                body=json.dumps({'ok':len(sent)>2, 'id':'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee'}),
                                content_type='application/json', headers=cors)
            else:
                req.abort()
        p.route('**/*', route)
        p.goto(origin + '/')
        if dark:
            p.evaluate("document.documentElement.dataset.theme = 'dark'")
        p.add_script_tag(content=SOURCE)
        p.get_by_role('button', name='Report a bug').click()
        expect(p.get_by_role('dialog')).to_be_visible()
        assert p.locator('textarea').count() == 1 and p.locator('select,input[type=email]').count() == 0
        p.fill('textarea', 'Synthetic test only')
        submit = p.locator('[type=submit]')
        status = p.get_by_role('status')
        if enabled:
            p.wait_for_function('Boolean(window.verificationOptions)')
            expect(p.locator('#bugVerification iframe')).to_have_count(1)
            assert p.evaluate('window.verificationOptions.appearance') == 'always'
            assert p.evaluate('window.verificationOptions.size') == ('compact' if width == 320 else 'flexible')
            submit.click()
            expect(status).to_contain_text('Verifying')
            assert not sent
            p.evaluate("window.verificationOptions.callback('mock-token')")
            expect(status).to_contain_text('could not confirm')
            expect(p.locator('textarea')).to_have_value('Synthetic test only')
            submit.click()
            expect(status).to_contain_text('Too many or repeated reports')
            expect(status).to_contain_text('2 minutes')
            expect(p.locator('textarea')).to_have_value('Synthetic test only')
            submit.click()
            expect(status).to_contain_text('✓ Report sent successfully. Thank you! Keep this report ID for deletion requests: aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee')
            expect(status).to_have_attribute('data-state', 'success')
            expect(p.locator('#feedbackNotice')).to_have_text('Do not include personal or immigration information.')
            p.evaluate("window.verificationOptions['error-callback']()")
            expect(status).to_contain_text('Report sent successfully')
            expect(p.locator('textarea')).to_have_value('')
            assert len(sent) == 3
            assert sent[0] == {'message':'Synthetic test only','section':'practicePanel','token':'mock-token'}
            assert sent[1]['token'] == 'mock-token-fresh'
        else:
            submit.click()
            expect(status).to_contain_text('Nothing was sent')
            assert not sent
        p.keyboard.press('Escape')
        expect(p.get_by_role('dialog')).not_to_be_visible()
        assert not page_errors, page_errors
        p.close()
    browser.close()
print('Offline feedback UI: local draft, mobile/desktop, verification, retry and success passed')
