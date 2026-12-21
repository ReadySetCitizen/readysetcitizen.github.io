"""Generate the optional test page using the same fixed-question grader as Practice."""
import json
from pathlib import Path

def render():
    source = Path('index.html').read_text(encoding='utf8')
    template = Path('tools/speech-check.template.html').read_text(encoding='utf8')
    def between(start, end):
        i = source.index(start)
        return source[i:source.index(end, i)]
    def array(marker):
        return json.JSONDecoder().raw_decode(source.split(marker, 1)[1])[0]
    items = {f"c{x['n']}": x for x in array('civics=') if x['n'] in (9,21,22,39,82)}
    items.update({x['id']: x for x in array('const civics2025=') if x['id'] in ('c107','c115')})
    if len(items) != 7:
        raise ValueError('Trial question set changed')
    parts = [
        'const items=' + json.dumps(items) + ';',
        between('const concepts=', 'const $=id=>document.getElementById'),
        between('function gradeCurrent(', 'const districtCounts='),
        between('const seedCA=', '\n'),
        between('const micDeviceKey=', '\n'),
        between('function micConstraints(', '\n'),
    ]
    return template.replace('/* SHARED_GRADER */', '\n'.join(parts))

if __name__ == '__main__':
    Path('_site/speech-check.html').write_text(render(), encoding='utf8')
