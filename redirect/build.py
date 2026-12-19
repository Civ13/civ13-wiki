"""Build the redirect site that replaces the old wiki address.

The wiki moved to https://civ13.github.io/Civ13/wiki/ (source: the wiki/ folder of
Civ13/Civ13). Every page that existed here gets a small page that sends readers,
with their #section, to the same page at the new address. Any other path is handled
by 404.html, which maps /civ13-wiki/<path> to /Civ13/wiki/<path>.

    python3 redirect/build.py [--out redirect-site]
"""
import argparse
import html
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEW = 'https://civ13.github.io/Civ13/wiki/'
OLD_PREFIX = '/civ13-wiki/'

PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>The Civ13 wiki has moved</title>
<link rel="canonical" href="{target}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
<script>location.replace({target_js} + location.search + location.hash);</script>
</head>
<body>
<p>The Civ13 wiki has moved to <a href="{target}">{target}</a>.</p>
</body>
</html>
'''

NOT_FOUND = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>The Civ13 wiki has moved</title>
<meta name="robots" content="noindex">
<script>
var path = location.pathname;
var rest = path.indexOf({old_js}) === 0 ? path.slice({old_len}) : '';
location.replace({new_js} + rest + location.search + location.hash);
</script>
</head>
<body>
<p>The Civ13 wiki has moved to <a href="{new}">{new}</a>.</p>
</body>
</html>
'''


def js(text):
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


def build(out):
    pages = [line.strip() for line in (HERE / 'pages.txt').read_text(encoding='utf-8').splitlines() if line.strip()]
    for page in pages:
        assert page.endswith('.html') and '..' not in page.split('/') and not page.startswith('/'), page
        target = NEW + ('' if page == 'index.html' else page)
        path = out / page
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(PAGE.format(target=html.escape(target), target_js=js(target)), encoding='utf-8')
    (out / '404.html').write_text(NOT_FOUND.format(old_js=js(OLD_PREFIX), old_len=len(OLD_PREFIX), new_js=js(NEW),
                                                   new=html.escape(NEW)), encoding='utf-8')
    (out / '.nojekyll').write_text('', encoding='utf-8')
    print(f'{len(pages)} redirect pages and 404.html in {out}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--out', type=Path, default=Path('redirect-site'))
    args = parser.parse_args()
    build(args.out)
