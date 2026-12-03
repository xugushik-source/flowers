#!/usr/bin/env python3
"""Build demo/index.html from sweetybuket/index.html.

The demo is the same SweetyBuket site under its own link, with the demo
contact instead of the shop's numbers, so the link can be sent around
without customers calling the shop. Assets, legal pages and code are
shared with ../sweetybuket/; only the page itself is copied.
Re-run after any change to sweetybuket/index.html:

    python3 scripts/make_sweety_demo.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'sweetybuket' / 'index.html'
OUT = ROOT / 'demo' / 'index.html'

DEMO_TG = '995591244075'
DEMO_DISPLAY = '+995 591 24 40 75'
SHOP_NUMBERS = ['79165896600', '79153735330']

s = SRC.read_text(encoding='utf-8')

def sub(old, new, count=1):
    global s
    if s.count(old) != count:
        raise SystemExit(f'expected {count}x {old!r}, found {s.count(old)}')
    s = s.replace(old, new)

# not a second shop for search engines
sub('<link rel="canonical"', '<meta name="robots" content="noindex, nofollow">\n<link rel="canonical"')

# contacts: demo number only
sub('<a href="tel:+79153735330">+7 915 373-53-30</a>\n', '')
sub('<a href="tel:+79165896600">+7 916 589-66-00</a>', f'<a href="tel:+{DEMO_TG}">{DEMO_DISPLAY}</a>')
sub('https://t.me/+79165896600', f'https://t.me/+{DEMO_TG}', count=2)
sub('"telephone":"+79165896600"', f'"telephone":"+{DEMO_TG}"')

# shared files live in ../sweetybuket/
s = re.sub(r'(?<![/\w])assets/', '../sweetybuket/assets/', s)
s = re.sub(r'href="(politika|soglasie|usloviya)\.html"', r'href="../sweetybuket/\1.html"', s)

# runtime: asset root and order channel
sub('<script src="../sweetybuket/assets/js/images.js',
    "<script>window.SB_BASE = '../sweetybuket/';</script>\n<script src=\"../sweetybuket/assets/js/images.js")
s = re.sub(r'(<script src="\.\./sweetybuket/assets/js/data\.js[^"]*"></script>)',
           r"\1\n<script>LF_DATA.CHANNELS.telegram = '%s'; LF_DATA.CHANNELS.phones = ['%s'];</script>" % (DEMO_TG, DEMO_DISPLAY), s, count=1)

for n in SHOP_NUMBERS:
    if n in s:
        raise SystemExit(f'shop number {n} still in demo page')

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(s, encoding='utf-8')
print('wrote', OUT.relative_to(ROOT))
