"""Run last: every source paragraph is on the Russian site, every link and image resolves, English pages mirror the Russian ones."""
import re, collections, json, zipfile
from pathlib import Path
from urllib.parse import unquote
from bs4 import BeautifulSoup
R = Path(__file__).resolve().parent.parent; S = R/'site'
doc = (R/'build/docx/word/document.xml').read_text('utf8')
n = lambda t: re.sub(r'[\W_]+', '', t.lower())
src = []
import html
for p in re.findall(r'<w:p[ >].*?</w:p>', doc, flags=re.S):
    t = html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', p)))
    if n(t): src.append(t)
pages = {f: BeautifulSoup(f.read_text('utf8'), 'lxml') for f in S.rglob('*.html')}
big = ''.join(n(s.get_text()) for f, s in pages.items() if f.parent == S/'g')
miss = [t for t in src if n(t) not in big]
print('paragraphs in source', len(src), 'not found verbatim', len(miss)); [print('  -', m[:150]) for m in miss[:40]]
ids = {f: {t['id'] for t in s.find_all(id=True)} for f, s in pages.items()}
M = json.loads((S/'data/map.js').read_text('utf8')[len('window.MAPDATA='):-1]); pins = {f"{p[0]}/i{p[10]}" for p in M['pins']} ; qs = {f"{p[0]}/q-{p[6]}" for p in M['pins']}
bad = collections.Counter(); nl = ni = 0
for f, s in pages.items():
    for a in s.find_all('a', href=True):
        h = unquote(a['href']); nl += 1
        if re.match(r'(https?|mailto):', h): continue
        u, _, frag = h.partition('#'); t = (f.parent/u).resolve() if u else f
        if not t.exists(): bad['no file '+h] += 1; continue
        if t.name == 'map.html' and frag:
            k = frag.split('/'); ok = (k[0]=='plan' and k[1] in M['plans'] and (len(k)<3 or k[2] in {x[0] for x in M['plans'][k[1]]['pts']})) or frag in pins or frag in qs or (k[0] in M['reg'] and (len(k)==1 or k[1]=='power'))
            if not ok: bad['map '+frag+' in '+f.name] += 1
        elif frag and frag not in ids.get(t, set()): bad['no anchor '+h+' in '+f.name] += 1
    for i in s.find_all(['img','script']):
        if i.get('src'):
            ni += 1
            if not (f.parent/i['src']).exists(): bad['no src '+i['src']] += 1
print('links', nl, 'sources', ni, 'broken', sum(bad.values())); [print('  ', k, v) for k, v in bad.most_common(40)]
# English: same pages, same structure, no Russian left
cyr = re.compile('[а-яёА-ЯЁ]')
for f, s in pages.items():
    if f.is_relative_to(S/'en'): continue
    e = pages.get(S/'en'/f.relative_to(S))
    if e is None: print('no English page', f.name); continue
    for t in ('a', 'img', 'p', 'li', 'h2', 'h3', 'td'):
        if len(s.find_all(t)) != len(e.find_all(t)): print('English differs', f.name, t, len(s.find_all(t)), len(e.find_all(t)))
    e.find('a', class_='lang').decompose()
    if cyr.search(str(e)): print('Russian left in en', f.name, cyr.findall(str(e))[:3])
for f in (S/'en').rglob('*.js'):
    t = f.read_text('utf8'); left = [x for x in re.findall(r'"([^"]*)"', t) if cyr.search(x) and len(x) > 1 and not (f.name == 'cards.js' and x.count('|') == 2)]
    if left: print('Russian left in en', f.name, left[:5])
used = {Path(i['src']).name for s in pages.values() for i in s.find_all('img')}; med = {m for m in re.findall(r'media/(image\d+)', (R/'build/guide.html').read_text('utf8'))}
gone = [m for m in med if not any(u == m+'.webp' or u.startswith(m+'-c') for u in used)]; print('source pictures', len(med), 'not shown', sorted(gone))
