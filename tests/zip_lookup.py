"""Deterministic browser tests for ZIP lookup; no live services or learner data."""
from pathlib import Path
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

html = Path('index.html').read_text(encoding='utf-8').replace('<head>', '<head><meta name="static-site">')
fixture = {'congress': 119, 'validUntil': '2027-01-03T17:00:00Z',
           'matches': {'01001': ['MA-1', 'MA-2'], '99501': ['AK-0']}}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.clock.set_fixed_time(datetime(2026, 12, 12, tzinfo=timezone.utc))
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    def serve(route):
        url = route.request.url
        if url == 'https://study.test/':
            route.fulfill(body=html, content_type='text/html')
        elif url.endswith('/zip-districts-120.json'):
            route.fulfill(json=successor)
        elif url.endswith('/zip-districts.json'):
            route.fulfill(json=fixture)
        elif '/officials/' in url:
            route.fulfill(json={'checkedAt': '2026-12-12T00:00:00Z',
                'data': {'house': {'0': 'Test Member', '1': 'Test One', '2': 'Test Two', '39': 'Test Previous'}}, 'errors': {}})
        else:
            route.abort()
    page.route('**/*', serve)
    page.goto('https://study.test/')
    page.click('#welcomeContinue')
    page.click('nav [data-nav=settingsPanel]')
    assert not page.is_visible('#profileZip')
    page.click('[data-settings-exam="2008"]')
    page.wait_for_function('!refreshBusy')
    assert page.is_visible('#profileZip')
    assert page.input_value('#profileZip') == ''
    previous = page.evaluate('civicProfile.state + civicProfile.district')
    page.fill('#profileZip', '123')
    page.click('#lookupZip')
    assert 'five' in page.inner_text('#zipStatus')
    page.fill('#profileZip', '01001')
    assert not page.is_visible('#stateField') and not page.is_visible('#districtField') and not page.is_visible('#saveSetup')
    page.click('#lookupZip')
    page.wait_for_selector('#zipChoices button')
    assert page.locator('#zipChoices button').count() == 2
    assert not page.is_visible('#stateField') and not page.is_visible('#districtField')
    assert page.is_visible('#manualDistrictFallback')
    assert page.evaluate('civicProfile.state + civicProfile.district') == previous
    page.get_by_role('button', name='Massachusetts · District 2').click()
    page.wait_for_function('!refreshBusy')
    assert page.input_value('#profileState') == 'MA'
    assert page.input_value('#profileDistrict') == '2'
    for year in [2008, 2025]:
        page.evaluate('year=>changeVersion(year)', year)
        page.click('#saveSetup')
        page.click('nav [data-nav=settingsPanel]')
        assert page.evaluate("banks.c.find(x=>currentKey(x)===23).a.includes('Test Two')")
    page.reload()
    page.wait_for_function('!refreshBusy')
    assert page.input_value('#profileZip') == '01001'
    page.fill('#profileZip', '00000')
    page.click('#lookupZip')
    page.wait_for_function("document.querySelector('#zipStatus').textContent.includes('No matching')")
    assert page.evaluate('civicProfile.district') == '2'
    assert page.input_value('#profileState') == '' and not page.is_visible('#districtField')
    assert not page.is_visible('#saveSetup')
    page.fill('#profileZip', '99501')
    page.click('#lookupZip')
    page.get_by_role('button', name='Alaska · At-large').wait_for()
    assert page.evaluate('civicProfile.state') == 'MA'
    assert not page.is_visible('#stateField') and not page.is_visible('#districtField')
    page.get_by_role('button', name='Alaska · At-large').click()
    page.wait_for_function('!refreshBusy')
    assert page.input_value('#profileDistrict') == '0'
    assert page.is_visible('#selectedLocation') and not page.is_visible('#stateField')
    page.click('#lookupZip')
    page.get_by_role('button', name='Alaska · At-large').wait_for()
    page.click('#manualDistrictFallback')
    assert page.is_visible('#stateField') and not page.is_visible('#districtField')
    assert page.input_value('#profileState') == '' and not page.is_visible('#saveSetup')
    page.select_option('#profileState', 'CA')
    assert page.is_visible('#districtField') and not page.is_visible('#saveSetup')
    page.select_option('#profileDistrict', '39')
    assert page.input_value('#profileZip') == '99501' and page.is_visible('#saveSetup')
    page.click('#saveSetup')
    assert page.evaluate('setupReady()')
    page.wait_for_function('!refreshBusy')
    # Keep this tab open through the change of Congress.
    successor = dict(fixture)
    page.clock.set_fixed_time(datetime(2027,1,3,16,59,59,tzinfo=timezone.utc))
    lookup = "async()=>{try{return await zipCandidates('01001')}catch{return null}}"
    assert len(page.evaluate(lookup)) == 2
    page.clock.set_fixed_time(datetime(2027,1,3,17,tzinfo=timezone.utc))
    assert page.evaluate(lookup) is None  # Wrong vintage
    successor = {'congress':120,'validUntil':'2029-01-03T17:00:00Z','matches':{'01001':['MA-1']}}
    assert page.evaluate(lookup) == [{'state':'MA','district':'1'}]
    page.clock.set_fixed_time(datetime(2029,1,3,17,tzinfo=timezone.utc))
    assert page.evaluate(lookup) is None
    page.click('nav [data-nav=settingsPanel]')
    page.click('#lookupZip')
    page.wait_for_function("document.getElementById('zipStatus').textContent.includes('manually')")
    assert page.is_visible('#stateField')
    assert not errors, errors
    browser.close()
print('ZIP lookup fixtures passed')
