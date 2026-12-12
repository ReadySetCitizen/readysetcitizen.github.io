"""Run with python tests/feedback.py. All traffic is intercepted."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

source = Path('feedback.js').read_text()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for enabled in [False, True]:
        p = browser.new_page(viewport={'width': 360, 'height': 720}, permissions=['clipboard-write'])
        sent = []
        def route(req):
            if req.request.url == 'https://site.test/':
                req.fulfill(body='<a data-nav="practicePanel" aria-current="page">Practice</a>', content_type='text/html')
            else:
                assert req.request.url == 'https://formspree.io/f/mock'
                sent.append(req.request.post_data)
                req.fulfill(status=500 if len(sent)==1 else 200, json={'ok':True},
                            headers={'Access-Control-Allow-Origin':'*'})
        p.route('**/*', route)
        p.goto('https://site.test/')
        p.add_script_tag(content=source.replace("formId = ''", "formId = 'mock'") if enabled else source)
        p.click('#feedbackOpen')
        p.fill('textarea','Test only')
        submit = p.locator('[type=submit]')
        submit.click()
        status = p.get_by_role('status')
        if enabled:
            expect(status).to_contain_text('could not')
            expect(p.locator('textarea')).to_have_value('Test only')
            submit.click()
            expect(status).to_contain_text('accepted')
            assert len(sent)==2 and 'practicePanel' in sent[0]
        else:
            expect(status).to_contain_text('Nothing was sent')
            assert not sent
        p.keyboard.press('Escape')
        expect(p.locator('#feedbackDialog')).not_to_be_visible()
        p.close()
    print('Feedback draft, failure, retry and acceptance passed')
