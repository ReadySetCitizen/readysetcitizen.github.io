from pathlib import Path
exec(Path('tests/interview.py').read_text().split('with sync_playwright() as pw:')[0])
out=Path(os.environ.get('SCREENSHOT_DIR','/tmp/interview-8.1'));out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page();p.add_init_script(MOCKS);setup(p,2008)
 for width in (320,390,768,1200):
  p.set_viewport_size({'width':width,'height':950})
  for theme in ('light','dark'):
   if p.evaluate("document.documentElement.dataset.theme || 'light'") != theme: p.click('#themeToggle')
   p.click('nav [data-nav=practicePanel]');p.locator('#practice').screenshot(path=str(out/f'practice-{theme}-{width}.png'))
   p.click(NAV);start(p,'sample-a','short');p.locator('#interviewPanel').screenshot(path=str(out/f'interview-{theme}-{width}.png'))
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   for a,c in [('listen','ivListen'),('slow','ivSlow'),('micStart','ivMic')]:
    styles=p.evaluate('''ids=>ids.map(id=>{const s=getComputedStyle(document.getElementById(id));return [s.backgroundColor,s.color,s.minHeight,s.borderRadius]})''',[a,c])
    assert styles[0]==styles[1],(width,theme,a,styles)
   p.click('#ivExit')
 b.close()
print('16 screenshots captured; shared control color, height and radius match in both themes at all four widths')
