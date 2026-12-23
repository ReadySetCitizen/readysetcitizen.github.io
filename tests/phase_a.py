"""Contrast and browser-capability regressions without live devices or learner data."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch()
    p = b.new_page()
    p.add_init_script("""for(const name of ['SpeechRecognition','webkitSpeechRecognition'])
        Object.defineProperty(window,name,{value:undefined});""")
    p.route('**/*', lambda r: r.fulfill(body=Path('index.html').read_text(),
        content_type='text/html') if r.request.is_navigation_request() else r.abort())
    p.goto('https://study.test/')
    p.click('#welcomeContinue')
    p.evaluate("""()=>{
        changeVersion(2008); $('profileZip').value='92508';
        selectState('CA',false);selectDistrict('39');saveSetup();
        showPage('notebook');
        $('nbNeeds').open=$('nbCorrected').open=true;
    }""")
    assert p.evaluate("!browserSpeech && !$('moonOption').hidden && canRecognize")
    for width in (320, 1280):
        p.set_viewport_size({'width':width,'height':800})
        for theme in ('light','dark'):
            p.evaluate('t => document.documentElement.dataset.theme=t', theme)
            p.wait_for_timeout(400)
            ratios = p.locator('#notebook .nb-empty:visible').evaluate_all("""nodes=>{
                const lum=color=>{
                    const [r,g,b]=color.match(/[0-9.]+/g).slice(0,3).map(x=>{
                        x/=255; return x<=0.04045?x/12.92:((x+.055)/1.055)**2.4;
                    });
                    return .2126*r+.7152*g+.0722*b;
                };
                return nodes.map(node=>{
                    let parent=node;
                    while(getComputedStyle(parent).backgroundColor==='rgba(0, 0, 0, 0)')
                        parent=parent.parentElement;
                    const a=lum(getComputedStyle(node).color),b=lum(getComputedStyle(parent).backgroundColor);
                    return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);
                });
            }""")
            print(theme,width,ratios)
            assert len(ratios)==2 and min(ratios)>=4.5
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    b.close()
