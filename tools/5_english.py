"""Stage 5: Russian site/ + tools/en/*.json -> site/en/ (same pages, shared pictures, tiles and styles)."""
import json, re, shutil, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString
from segment import runs, encode, decode, CYR
R = Path(__file__).resolve().parent; S = R.parent/'site'; O = S/'en'
for d in ('g', 'data', 'assets'): (O/d).mkdir(parents=True, exist_ok=True)
rd = lambda f: json.loads((R/'en'/f).read_text('utf8'))
NAMES, UI, TEXT, JS = rd('names.json'), rd('ui.json'), rd('text.json'), rd('js.json')
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 'a b v g d e e zh z i j k l m n o p r s t u f h c ch sh sch  y  e yu ya'.split(' ')))
lat = lambda s: ''.join(TR.get(c, c) for c in s.lower())
missing = set()
KNOWN = {**NAMES, **UI}
def tr(s):
    k = re.sub(r'\s+', ' ', s).strip()
    if not CYR.search(k): return s
    if k in UI: return UI[k]
    if k in NAMES: return NAMES[k]
    if m := re.fullmatch(r'ур\. (.+)', k): return 'lvl ' + m[1]
    if (m := re.fullmatch(r'Уровень (\S+)', k)): return 'Level ' + m[1]
    if m := re.fullmatch(r'Места на карте: (\d+)', k): return f'Places on the map: {m[1]}'
    if m := re.fullmatch(r'<1/><2>(.+)</2><3>(\d+) задани\w+</3>', k): return f'<1/><2>{tr(m[1])}</2><3>{m[2]} quest{"s" * (m[2] != "1")}</3>'
    if m := re.fullmatch(r'(.+) — Ведьмак 3', k): return tr(m[1]) + ' — The Witcher 3'
    if ' / ' in k and all(p in NAMES for p in k.split(' / ')): return ' / '.join(map(tr, k.split(' / ')))
    parts = re.split(r'(</?\d+/?>)', k)  # menus, breadcrumbs, bare links: only known names
    if len(parts) > 1 and all(not CYR.search(x) or x.strip() in KNOWN or re.fullmatch(r'ур\. \S+', x.strip()) for x in parts): return ''.join(x.replace(x.strip(), tr(x.strip())) if CYR.search(x) else x for x in parts)
    if k in TEXT: return TEXT[k]
    missing.add(k); return s
def swap(root, soup):
    for r in list(runs(root)):
        src, els = encode(r); new = decode(tr(src), els, soup)
        a, b = r[0], r[-1]
        if isinstance(a, NavigableString) and str(a)[:1].isspace(): new.insert(0, NavigableString(' '))
        if isinstance(b, NavigableString) and str(b)[-1:].isspace(): new.append(NavigableString(' '))
        for n in new: a.insert_before(n)
        for n in r: n.extract()
def frag(h):  # Russian text -> English HTML
    if not CYR.search(h): return h
    s = BeautifulSoup('<div>' + h + '</div>', 'lxml'); swap(s.div, s); return s.div.decode_contents()
clean = lambda t: re.sub(r'\s+', ' ', t).strip()
def plain(t): return re.sub(r'([(„]) ', r'\1', re.sub(r' ([,.;:!?)»])', r'\1', clean(t)))
def page(f):
    rel = f.relative_to(S); up = '../' * (len(rel.parts) - 1)
    s = BeautifulSoup(f.read_text('utf8'), 'lxml'); swap(s.body, s); s.html['lang'] = 'en'
    s.title.string = tr(s.title.string)
    for t in s.find_all(True):
        for a in ('aria-label', 'alt', 'placeholder', 'title'):
            if t.get(a): t[a] = tr(t[a])
        if t.get('id') and CYR.search(t['id']): t['id'] = lat(t['id'])
        if t.get('href') and '#' in t['href'] and not t['href'].startswith('http'): t['href'] = lat(t['href']) if CYR.search(t['href']) else t['href']
        for a in ('src', 'href'):
            v = t.get(a, '')
            if re.match(re.escape(up) + r'(img/|assets/(?!(site|map|quests|gwent)\.js))', v): t[a] = up + '../' + v[len(up):]
    L = s.find('a', class_='lang'); L['href'] = up + '../' + str(rel); L['hreflang'] = L['lang'] = 'ru'; L.string = 'Русский'
    art = s.article; txt = plain(art.get_text(' ')) if art else ''
    d = s.find('meta', attrs={'name': 'description'}); d['content'] = txt[:160] if art else tr(d['content'])
    (O/rel).write_text(str(s), 'utf8'); return str(rel), txt, missing
def data(f, n): return json.loads((S/'data'/f).read_text('utf8')[len(f'window.{n}='):-1])
def save(f, n, v): (O/'data'/f).write_text(f'window.{n}={json.dumps(v, ensure_ascii=False, separators=(",", ":"))};', 'utf8')
if __name__ == '__main__':
    files = [*S.glob('*.html'), *(S/'g').glob('*.html')]; text = {}
    for old in (O/'g').glob('*.html'):
        if not (S/'g'/old.name).exists(): old.unlink()
    with ProcessPoolExecutor() as ex:
        for rel, t, m in ex.map(page, files, chunksize=8): text[rel] = t; missing |= m
    save('search.js', 'SEARCH', [[tr(t), u, tr(c), text[f'g/{u}.html']] for t, u, c, _ in data('search.js', 'SEARCH')])
    Q = data('quests.js', 'QUESTS')
    for q in Q: q[0], q[5] = tr(q[0]), tr(q[5])
    save('quests.js', 'QUESTS', Q)
    C = data('cards.js', 'CARDS')
    for c in C:
        rid = c[1] + '|' + c[2] + '|' + c[0]  # same key as the Russian page, so both share progress
        for i in (0, 1, 3, 4, 7): c[i] = tr(c[i])
        c[5] = frag(c[5].replace('src="img/', 'src="../img/')); c.append(rid); c[2] = ''
    save('cards.js', 'CARDS', C)
    M = data('map.js', 'MAPDATA'); back = lambda B: [[tr(t), u] for t, u in B]
    for v in M['reg'].values(): v['t'] = tr(v['t'])
    for p in M['pins']: p[4], p[5], p[11] = tr(p[4]), tr(p[5]), tr(p[11])
    for p in M['mark']: p[4], p[6] = frag(p[4]), back(p[6])
    for p in M['power']: p[4] = tr(p[4])
    for p in M['signs']: p[3] = tr(p[3])
    for v in M['plans'].values(): v['t'] = tr(v['t']); v['pts'] = [[*x[:3], frag(x[3]), back(x[4])] for x in v['pts']]
    save('map.js', 'MAPDATA', M)
    for f in ('site.js', 'map.js', 'quests.js', 'gwent.js'):
        j = (R/'static'/f).read_text('utf8')
        for k, v in sorted(JS.items(), key=lambda x: -len(x[0])): j = j.replace(k, v)
        if CYR.search(j): print('untranslated in', f, re.findall(r'.{30}[а-яё]+.{20}', j)[:5])
        (O/'assets'/f).write_text(j, 'utf8')
    print('pages', len(files), 'untranslated units', len(missing)); [print('  -', m[:140]) for m in sorted(missing)[:40]]
    sys.exit(bool(missing))
