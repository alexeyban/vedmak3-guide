"""Stage 3: build/guide.html + map data -> site/ (static pages, works from file://)."""
import copy, html, json, math, re, shutil
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString
from PIL import Image
from mapdata import MAPS, LEGEND, POWER, SIGNS
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent; B = ROOT/'build'; S = ROOT/'site'; G = S/'g'; IMG = S/'img'
for d in (G, IMG, S/'data', S/'assets'): d.mkdir(parents=True, exist_ok=True)
for f in (ROOT/'tools/static').iterdir(): shutil.copy(f, S/'assets'/f.name)
P = {int(k): v for k, v in json.loads((ROOT/'tools/placements.json').read_text()).items()}
TM = json.loads((B/'tiles.json').read_text())
REG = {'white':'Белый Сад','velen':'Велен и Новиград','skellige':'Скеллиге','kaer':'Каэр Морхен','toussaint':'Туссент'}
E = html.escape
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 'a b v g d e e zh z i j k l m n o p r s t u f h c ch sh sch  y  e yu ya'.split(' ')))
def slug(t): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', ''.join(TR.get(c, c) for c in t.lower()))).strip('-')[:60] or 'x'
clean = lambda t: re.sub(r'\s+', ' ', t).strip()

soup = BeautifulSoup((B/'guide.html').read_text('utf8'), 'lxml'); body = soup.body
# ---------- tidy ----------
DROP = re.compile(r'media/image(4|5|6|230|231|236)(-c\d+)?\.')
for im in body.find_all('img'):
    if DROP.search(im['src']): im.decompose()
for t in body.find_all(attrs={'data-custom-style': True}):
    s = t['data-custom-style']
    if s.startswith('clr'): del t['data-custom-style']; t['class'] = {'0070C0':'c-blue','0000FF':'c-blue','FF0000':'c-red','00B050':'c-green','FFC000':'c-gold'}[s[3:]]
    else: t.unwrap()
for h in body.find_all(re.compile('^h[1-6]$')):
    for a in h.find_all('span', class_=re.compile('^c-')): a.unwrap()
    for a in h.find_all('strong'): a.unwrap()
for c in body.find_all('colgroup'):
    cols = [re.search(r'width: (\d+)%', x.get('style','')) for x in c.find_all('col')]
    c.parent['data-c'] = ' '.join(m[1] if m else '0' for m in cols); c.decompose()
NOTE = [('warn', r'внимание|баг|осторожно'), ('key', r'важно|обязательно'), ('fate', r'последстви'), ('fact', r'интересно|факт|кстати|пасхал'), ('tip', r'совет|подсказ|примечан|напомин')]
for t in body.find_all('table'):
    rows = t.find_all('tr', recursive=True)
    cells = t.find_all(['th','td'])
    if len(cells) and max(len(r.find_all(['th','td'], recursive=False)) for r in rows) == 1 and not t.find_parent('table'):
        d = soup.new_tag('aside'); txt = clean(t.get_text())[:40].lower()
        d['class'] = 'note ' + next((k for k, p in NOTE if re.match(p, txt)), 'plain')
        for c in cells:
            if clean(c.get_text()) or c.find('img'):
                q = soup.new_tag('div'); q.extend(list(c.contents)); d.append(q)
        t.replace_with(d) if d.contents else t.decompose()
        continue
    if not clean(t.get_text()) and not t.find('img'): t.decompose(); continue
    head = t.find('thead')
    if head:
        hc = head.find_all('th'); words = [clean(x.get_text()) for x in hc]
        real = all(w and len(w) < 34 for w in words) and not head.find('img') and len(words) > 1 and all(x.find('strong') for x in hc)
        if not real:
            for x in hc: x.name = 'td'
            head.unwrap()
for x in body.find_all(['p','blockquote','li','ul','ol','div']):
    if not clean(x.get_text()) and not x.find('img') and not x.find(id=True) and not x.get('id'): x.decompose()
# ---------- bookmarks Word kept, pandoc lost ----------
ids = {t['id']: t for t in body.find_all(id=True)}
def by_head(txt, n=0): return [h for h in body.find_all(re.compile('^h[2-6]$')) if clean(h.get_text()) == clean(txt)][n]['id']
ALIAS = {'_Вопрос_жизни_и_2': by_head('Вопрос жизни и смерти (ур. 12)'), '_Избранник_богов_(ур._1': by_head('Избранник богов (ур. 17)'),
 '_Va_faill,_Elaine_1': next(i for i in ids if 'elaine' in i), '_Последняя_услуга_(ур._2': by_head('Последняя услуга (ур. 28)'),
 '_Меч_Беренгара_(ур._1': next(i for i in ids if i.startswith('меч-беренгара')), '_Школы_Кота_Мастерское': by_head('Школы Кота Мастерское')}
def put(i, start, tag=('p','h4','h5','h6','li','blockquote','aside')):
    for t in body.find_all(tag):
        if clean(t.get_text()).startswith(start):
            a = soup.new_tag('a', id=slug(i)); t.insert(0, a); ids[slug(i)] = a; ALIAS[i] = slug(i); return
    print('bookmark text not found', i)
WED = ['партейку','свинопас','башмачок','пожиратель_ог','посиделки','король_т','за_здор','старая_печь']
put('_III._Отравленный_серебряный','Возможность разжиться этим чертежом'); put('_"Цири-императрица" ','Цири-императрица'); put('_"Цири-ведьмачка" ','Цири-ведьмачка')
put('_Улучшенные_перчатки','Наш путь лежит к небольшой деревушке')
for i, st in zip(WED, ['Подойдя к столу, мы тут же','Забава заключается в том','Тут все просто','У родителей невесты беда','Одно из необязательных «забавных»','Ещё одно необязательное «забавное»','Какая же свадьба без выпивки','Оказывается Витольд']): put(i, st)
wed = iter(WED)
for a in body.find_all('a', href=True):
    h = a['href']
    if h == '\\l': a['href'] = '#' + next(wed)
    elif 'КАМЕННЫЕ_СЕРДЦА' in h: a['href'] = '#dlc-каменные-сердца'
    elif 'КРОВЬ_И' in h: a['href'] = '#dlc-кровь-и-вино'
    elif 'Карабела' in h: a['href'] = '#' + next(i for i in ids if 'карабела' in i.lower())
    elif 'Цири-ведьмачка' in h: a['href'] = '#_"Цири-ведьмачка" '
    if a['href'].startswith('#') and a['href'][1:] in ALIAS: a['href'] = '#' + ALIAS[a['href'][1:]]
# ---------- split into pages ----------
def kind(h3):
    t = h3.lower()
    return ('story' if 'сюжетн' in t else 'side' if 'дополн' in t else 'contract' if 'заказ' in t else 'treasure' if 'сокровищ' in t else 'gear' if 'снаряж' in t else 'power' if 'места силы' in t else 'other')
CHREG = ['', 'white', '', 'velen', 'velen', 'skellige', 'kaer', '', '', '', 'velen', 'toussaint', '', '', '']
NICE = {'ВЕЛЕН - НИЧЕЙНАЯ ЗЕМЛЯ':'Велен, ничейная земля','КОРОЛЕВСКИЙ ЗАМОК В ВЫЗИМЕ':'Королевский замок в Вызиме','ОСТРОВА СКЕЛЛИГЕ':'Острова Скеллиге','КАЭР МОРХЕН':'Каэр Морхен','БЕЛЫЙ САД':'Белый Сад','DLC КАМЕННЫЕ СЕРДЦА':'DLC «Каменные сердца»','DLC КРОВЬ И ВИНО':'DLC «Кровь и вино»'}
chapters, pages, used = [], [], set()
def page(title, level, ch, sec=None):
    t = clean(title); lv = re.search(r'\(\s*(?:ур\.?\s*)?(\d+)(?:\s*[-–]\s*(\d+))?\s*(?:ур\.?)?\s*\)', t) if re.search(r'ур', t) else None
    name = clean(re.sub(r'\(\s*(?:ур|\d+\s*ур)[^)]*\)', '', t)) or t
    base = slug((ch['name'] + ' ' if level > 2 else '') + (sec['name'] + ' ' if level == 3 else '') + name) if level > 2 else slug(name)
    u = base; n = 2
    while u in used: u = f'{base}-{n}'; n += 1
    used.add(u)
    p = dict(u=u, t=name, full=t, lv=int(lv[1]) if lv else None, lvt=(lv[1] + ('–'+lv[2] if lv[2] else '')) if lv else '', level=level, ch=ch, sec=sec, nodes=[], kids=[], name=name)
    pages.append(p); return p
ch = sec = cur = None
for n in list(body.children):
    if isinstance(n, NavigableString):
        continue
    if n.name == 'h2':
        raw = clean(n.get_text()); ic = n.find('img'); ic = ic and ic['src']
        ch = page(NICE.get(raw, raw.capitalize() if raw.isupper() else raw), 2, dict(name='')); ch['ch'] = ch; ch['icon'] = ic; ch['i'] = len(chapters); ch['reg'] = CHREG[len(chapters)]; ch['hid'] = n['id']; chapters.append(ch); sec = None; cur = ch; continue
    if n.name == 'h3':
        t = clean(n.get_text()).replace('Дополниетльные', 'Дополнительные'); cur = sec = page(t, 3, ch, dict(name='')); sec['kind'] = kind(t); sec['hid'] = n['id']; ch['kids'].append(sec); continue
    if n.name == 'h4' and 'достижения' not in ch['t'].lower():
        cur = page(n.get_text(), 4, ch, sec); cur['hid'] = n['id']; (sec or ch)['kids'].append(cur)
        cur['kind'] = 'gwent' if 'коллекцию карт' in cur['t'] else (sec['kind'] if sec else 'other'); continue
    if cur is None:  # logo before the first chapter
        continue
    cur['nodes'].append(n)
for p in pages:
    p.setdefault('kind', 'other')
    if p['level'] == 4 and p['lv'] is None and p['sec'] and p['sec']['kind'] == 'story' and p['ch']['i'] in (7,8,9): pass
QUEST = {'story','side','contract','treasure','gear'}
for p in pages: p['quest'] = p['level'] == 4 and p['kind'] in QUEST and p['ch']['i'] not in (8, 9, 12, 13, 14)
where = {}
for p in pages:
    if 'hid' in p: where[p['hid']] = (p, '')
    for n in p['nodes']:
        for t in ([n] if n.get('id') else []) + n.find_all(id=True): where[t['id']] = (p, t['id'])
CARD = {}  # map anchors -> image number
for num, m in MAPS.items():
    for a in m[2]: CARD[a] = num
PLAN = {num: m[0] for num, m in MAPS.items()}
# ---------- images ----------
jobs, dims = {}, {}
def num_of(src): m = re.search(r'image(\d+)(-c\d+)?\.', src); return int(m[1]), bool(m[2])
def webp(src, big=1600):
    f = src.split('/')[-1]; o = Path(f).stem + '.webp'; jobs[o] = max(big, jobs.get(o, 0)); jobs[(o, 'src')] = f; return o
def convert(o):
    f = B/'media'/jobs[(o, 'src')]; im = Image.open(f); im = im.convert('RGBA' if im.mode in ('P','RGBA','LA') else 'RGB')
    if im.mode == 'RGBA' and im.getchannel('A').getextrema()[0] == 255: im = im.convert('RGB')
    if im.width > jobs[o]: im = im.resize((jobs[o], round(im.height*jobs[o]/im.width)), Image.LANCZOS)
    if not (IMG/o).exists(): im.save(IMG/o, 'WEBP', quality=90 if im.width < 200 else 80, method=4)
    dims[o] = im.size
for im in body.find_all('img'): im['data-o'] = webp(im['src'])
for num in MAPS:
    f = next((B/'docx/word/media').glob(f'image{num}.*')); webp('media/'+f.name, 4000)
for c in chapters:
    if c.get('icon'): webp(c['icon'])
with ThreadPoolExecutor(12) as ex: list(ex.map(convert, [k for k in jobs if isinstance(k, str)]))
# ---------- map pins ----------
def base_xy(n, x, y): T = P[n]['T']; return T[0][0]*x+T[0][1]*y+T[0][2], T[1][0]*x+T[1][1]*y+T[1][2]
def world(r, bx, by): m = TM[r]; return [round((bx-m['org'][0])*m['S'], 1), round((by-m['org'][1])*m['S'], 1)]
OVERVIEW = set(MAPS) | set(POWER) | {40,41,602,605,607,609,611,612}
pins = []  # quest screenshots located on the region map
for p in pages:
    sub = ''
    flat = [x for n in p['nodes'] for x in [n] + n.find_all(True)]
    for t in flat:
        if re.match('h[4-6]$', t.name or ''): sub = clean(t.get_text())
        if t.name != 'img': continue
        n, cropped = num_of(t['src'])
        if n not in P or n in OVERVIEW: continue
        q = P[n]; r = q['t'].split(':')[0]; w, h = q['w'], q['h']; x0, y0, x1, y1 = q['bb']
        photo = q['cov'] < .14 and n in {795,796,797,798,799,800,916,917,918,919,920,921,922,926,948,1010,1048,1203,1209,1210}
        if not photo: x0, y0, x1, y1 = w*.06, h*.06, w*.94, h*.94
        if not photo and w == 1920 and h == 1080: x0, y0, x1, y1 = w*.15, h*.2, w*.85, h*.77
        c = world(r, *base_xy(n, (x0+x1)/2, (y0+y1)/2)); a = world(r, *base_xy(n, x0, y0)); b = world(r, *base_xy(n, x1, y1))
        near = next((k for k in pins if k['p'] is p and k['sub'] == sub and k['r'] == r and math.dist(k['c'], c) < 30), None)
        t['data-pin'] = f'{r}/i{n}'
        if near: near['alt'].append(n); t['data-pin'] = f"{r}/i{near['n']}"; continue
        pins.append(dict(n=n, r=r, c=c, box=a+b, p=p, sub=sub if sub != p['full'] else '', o=t['data-o'], k=p['kind'], alt=[]))
# ---------- legends of the numbered maps ----------
def fixlinks(t, frm):
    for a in t.find_all('a', href=True):
        h = a['href']
        if h.startswith('#'):
            k = h[1:]
            if k in CARD:
                num = CARD[k]; m = re.findall(r'\d+', a.get_text()); a['href'] = f"../map.html#plan/{PLAN[num]}" + (f'/{m[-1]}' if m else ''); a['class'] = 'onmap'
                if m and frm: back[(num, m[-1])].append(frm)
            elif k in where: p, i = where[k]; a['href'] = p['u'] + '.html' + (f'#{i}' if i else '')
            else: lost.append(h); a.unwrap()
        elif h.startswith('file:') or h == '\\l': lost.append(h); a.unwrap()
        elif h.startswith('http'): a['rel'] = 'noopener'; a['target'] = '_blank'
back, lost = defaultdict(list), []
legend = {}
for num in MAPS:
    L = {k: [v] for k, v in LEGEND.get(num, {}).items()}
    im = next((i for i in body.find_all('img') if num_of(i['src'])[0] == num), None)
    if im is None: print('map picture missing', num); continue
    top = im
    while top.parent is not None and top.parent.name != 'body' and not any(top is n for p in pages for n in p['nodes']): top = top.parent
    owner = next(p for p in pages for n in p['nodes'] if n is top); i = [k for k, n in enumerate(owner['nodes']) if n is top][0]
    want = {k for k, _, _ in MAPS[num][4]}
    for n in owner['nodes'][i+1:i+13]:
        if n.find('img') and n.name != 'table' and L: break
        for c in (n.find_all(['td','th']) or ([n] if n.name in ('p','aside') else n.find_all(['li','p']))):
            for part in re.split(r'(?=<br)', c.decode_contents()):
                x = BeautifulSoup('<p>' + part, 'lxml'); s = clean(x.get_text()); m = re.match(r'^(?:(\d+)\.|●)\s*-?\s*(.+)', s)
                if m and m[1] and m[1] in want | {'24'} and m[1] not in L and len(s) < 160:
                    y = x.body or x; fixlinks(y, None); txt = ''.join(str(z) for z in (y.p or y).contents); L[m[1]] = [clean(re.sub(r'^\s*(<strong>)?\s*\d+\.\s*', r'\1', txt))]
        if want <= set(L): break
    legend[num] = {k: v[0] for k, v in L.items()}; miss = want - set(L)
    if miss: print('no legend text', num, MAPS[num][1], sorted(miss))
    extra = set(L) - want
    if extra: print('legend without point', num, MAPS[num][1], {k: BeautifulSoup(L[k][0],'lxml').get_text() for k in extra})
# ---------- render ----------
KIND = {'story':'Сюжетное задание','side':'Дополнительное задание','contract':'Ведьмачий заказ','treasure':'Поиски сокровищ','gear':'Снаряжение','gwent':'Гвинт','power':'Места Силы','other':''}
def head(title, depth, desc='', extra=''):
    r = '../'*depth
    return f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title>
<meta name="description" content="{E(desc)}"><link rel="icon" href="{r}assets/icon.svg"><link rel="stylesheet" href="{r}assets/site.css">{extra}</head>'''
def bar(depth, on='', page='index.html'):
    r = '../'*depth; N = [('map.html','Карта','map'),('quests.html','Задания','quests'),('gwent.html','Гвинт','gwent'),('g/dostizheniya.html','Достижения','ach')]
    return f'''<a class="skip" href="#main">К содержанию</a><header class="bar"><a class="brand" href="{r}index.html">Ведьмак 3</a><nav aria-label="Разделы">{''.join(f'<a href="{r}{u}"{" aria-current=page" if k==on else ""}>{t}</a>' for u,t,k in N)}</nav><button id="find" type="button" data-root="{r}">Поиск<kbd>/</kbd></button><a class="lang" lang="en" hreflang="en" href="{r}en/{page}">English</a></header>'''
def inner(nodes, p):
    box = BeautifulSoup('<div></div>', 'lxml').div
    for n in nodes: box.append(n)
    for h in box.find_all(re.compile('^h[456]$')):
        h.name = 'h' + str({'h4':2,'h5':2,'h6':3}[h.name]) if p['level'] != 3 or h.name == 'h4' else 'h3'
    for im in box.find_all('img'):
        o = im['data-o']; w, h = dims[o]; m = re.search(r'width:([\d.]+)in', im.get('style','')); css = float(m[1])*96 if m else w
        n, _ = num_of(im['src']); pin = im.get('data-pin')
        small = css < 150
        at = {'src': f'../img/{o}', 'width': w, 'height': h, 'alt': '' if small else p['t'], 'loading': 'lazy'}
        im.attrs = at
        if small: im['class'] = 'ico'; im['style'] = f'width:{round(css)}px'; continue
        im['style'] = f'width:{round(min(max(css*1.12, min(w, 560)), 900))}px'; im['class'] = 'shot'
        if n in MAPS or pin or n in POWER:
            go = f'plan/{PLAN[n]}' if n in MAPS else pin or f'{POWER[n][0]}/power'
            fig = soup.new_tag('span', attrs={'class':'fig'}); im.wrap(fig)
            a = soup.new_tag('a', href=f'../map.html#{go}', attrs={'class':'golink'}); a.string = 'Открыть интерактивную карту' if n in MAPS or n in POWER else 'Показать на карте'; fig.append(a)
    for t in box.find_all('table'):
        c = t.attrs.pop('data-c', None)
        if c and t.find('thead') is None:
            v = c.split(); r0 = t.find('tr')
            for td, w in zip(r0.find_all('td', recursive=False), v):
                if w != '0': td['style'] = f'width:{w}%'
        d = soup.new_tag('div', attrs={'class':'scroll'}); t.wrap(d)
    fixlinks(box, p)
    return box
def shield(p):
    if p['level'] != 2 or not p.get('icon') or DROP.search(p['icon']): return ''
    return f'<img class="shield" src="../img/{Path(p["icon"]).stem}.webp" alt="">'
def childlist(p):
    if not p['kids']: return ''
    o = ''
    for k in p['kids']:
        if k['level'] == 3: o += f'<section class="sec"><h2><a href="{k["u"]}.html">{E(k["t"])}</a></h2>{rows(k["kids"])}</section>'
    if o: return o
    return rows(p['kids'])
def rows(L, r=''):
    if not L: return ''
    return '<ul class="rows">' + ''.join(f'<li data-q="{k["u"]}"><a href="{r}{k["u"]}.html">{E(k["t"])}</a>' + (f'<span class="lv">ур. {k["lvt"]}</span>' if k['lvt'] else '') + '</li>' for k in L) + '</ul>'
order = pages; search = []
npins = Counter(id(k['p']) for k in pins)
for i, p in enumerate(order):
    box = inner(p['nodes'], p); p['text'] = re.sub(r'([«(„]) ', r'\1', re.sub(r' ([,.;:!?)»])', r'\1', clean(box.get_text(' '))))
    heads = [(h['id'], clean(h.get_text()), h.name) for h in box.find_all(['h2','h3']) if h.get('id') and clean(h.get_text())]
    toc = ''
    if len(heads) > 2: toc = '<details class="toc" open><summary>На этой странице</summary><ol>' + ''.join(f'<li class="{n}"><a href="#{E(a)}">{E(t)}</a></li>' for a, t, n in heads) + '</ol></details>'
    cr = '' if p['level'] == 2 else f'<a href="{p["ch"]["u"]}.html">{E(p["ch"]["t"])}</a>' + (f' / <a href="{p["sec"]["u"]}.html">{E(p["sec"]["t"])}</a>' if p['level'] == 4 and p['sec'] else '')
    sib = (p['sec'] or p['ch'])['kids'] if p['level'] == 4 else p['ch']['kids']
    side = ''.join(f'<li data-q="{k["u"]}"><a href="{k["u"]}.html"{" aria-current=page" if k is p else ""}>{E(k["t"])}</a></li>' for k in sib)
    sidet = (p['sec'] or p['ch']) if p['level'] == 4 else p['ch']
    first = next((k for k in pins if k['p'] is p), None)
    meta = ''
    if p['lvt']: meta += f'<span class="lv">Уровень {p["lvt"]}</span>'
    if first: meta += f'<a class="btn" href="../map.html#{first["r"]}/q-{p["u"]}">Места на карте: {npins[id(p)]}</a>'
    if p['quest']: meta += f'<label class="done"><input type="checkbox" id="done" data-q="{p["u"]}"> Пройдено</label>'
    prev, nxt = order[i-1] if i else None, order[i+1] if i+1 < len(order) else None
    pn = '<nav class="pn" aria-label="Соседние страницы">' + (f'<a href="{prev["u"]}.html"><small>Назад</small>{E(prev["t"])}</a>' if prev else '<i></i>') + (f'<a class="n" href="{nxt["u"]}.html"><small>Дальше</small>{E(nxt["t"])}</a>' if nxt else '') + '</nav>'
    all_ch = ''.join(f'<li><a href="{c["u"]}.html"{" aria-current=page" if c is p["ch"] else ""}>{E(c["t"])}</a></li>' for c in chapters)
    doc = head(f'{p["t"]} — Ведьмак 3', 1, p['text'][:160]) + f'<body>{bar(1, "ach" if p["ch"]["u"]=="dostizheniya" else "", f'g/{p["u"]}.html')}<div class="wrap"><aside class="side"><details open><summary><a href="{sidet["u"]}.html">{E(sidet["t"])}</a></summary><ul>{side}</ul></details><details><summary>Все главы</summary><ul>{all_ch}</ul></details></aside><main id="main"><p class="crumb">{cr}</p><h1>{shield(p)}{E(p["t"])}</h1>' + (f'<div class="meta">{meta}</div>' if meta else '') + toc + f'<article>{box.decode_contents()}</article>' + childlist(p) + pn + f'</main></div><script src="../assets/site.js"></script></body></html>'
    (G/(p['u']+'.html')).write_text(doc, 'utf8')
    search.append([p['t'], p['u'], p['ch']['t'] + (' / ' + p['sec']['t'] if p['level'] == 4 and p['sec'] else ''), p['text']])
js = lambda n, v, x: (S/'data'/f).write_text(f'window.{n}={json.dumps(v, ensure_ascii=False, separators=(",",":"))};', 'utf8') if (f := x) else 0
js('SEARCH', search, 'search.js')
# ---------- map data ----------
def backlinks(num, k):
    seen, o = set(), []
    for p in back.get((num, k), []):
        if p['u'] not in seen: seen.add(p['u']); o.append([p['t'], p['u']])
    return o
inset = lambda m: set(m[5].split())
plans, mark = {}, []
for num, m in MAPS.items():
    o = next(k for k in jobs if isinstance(k, str) and re.fullmatch(rf'image{num}\.webp', k)); w, h = dims[o]
    sz = Image.open(next((B/'docx/word/media').glob(f'image{num}.*'))).size; f = w/sz[0]
    L = legend.get(num, {})
    plans[m[0]] = dict(t=m[1], img=o, w=w, h=h, pts=[[k, round(x*f), round(y*f), L.get(k, ''), backlinks(num, k)] for k, x, y in m[4]])
    r = m[3]
    if r and num in P:
        for k, x, y in m[4]:
            if k in inset(m) or k not in L: continue
            mark.append([r, *world(r, *base_xy(num, x, y)), k, L[k], m[0], backlinks(num, k)])
power = []
for n, (r, L) in POWER.items():
    pg = next(p for p in pages for x in p['nodes'] if x.name and any(num_of('media/'+i['src'].split('/')[-1].replace('.webp', '.x'))[0] == n for i in x.find_all('img'))) if 0 else None
    for k, x, y in L: power.append([r, *world(r, x, y), k])
PT = {}
for p in pages:
    if p['level'] == 3 and p['kind'] == 'power':
        r = p['ch']['reg'] or 'velen'; txt = p['text']; i = txt.find('Как попасть')
        for a, b in re.findall(r'(?:^|\s)(\d)\. (.+?)(?=\s\d\. |$)', txt[i:]): PT.setdefault((r, a), (b, p['u']))
power = [[r, x, y, k, *PT.get((r, k), ('', ''))] for r, x, y, k in power]
if any(not q[4] for q in power): print('power without text', [q[:4] for q in power if not q[4]])
signs = []
for r, (s, L) in SIGNS.items():
    for it in L.split(';'):
        xy, nm = it.strip().split(' ', 1); x, y = map(float, xy.split(',')); signs.append([r, *world(r, x/s, y/s), nm])
js('MAPDATA', dict(reg={r: dict(t=REG[r], w=TM[r]['w'], h=TM[r]['h'], z=TM[r]['zmax']) for r in REG}, pins=[[k['r'], *k['c'], k['box'], k['p']['t'], k['sub'], k['p']['u'], k['p']['lvt'], k['k'], k['o'], k['n'], k['p']['ch']['t']] for k in pins], mark=mark, power=power, signs=signs, plans=plans), 'map.js')
# ---------- quests table, gwent, home ----------
Q = [p for p in pages if p['quest']]
first = {id(k['p']): k for k in reversed(pins)}
js('QUESTS', [[p['t'], p['u'], p['lv'], p['lvt'], p['kind'], p['ch']['t'], (first[id(p)]['r'] if id(p) in first else '')] for p in Q], 'quests.js')
(S/'quests.html').write_text(head('Все задания — Ведьмак 3', 0, 'Список заданий с уровнями и отметками о прохождении') + f'''<body>{bar(0,'quests','quests.html')}<main id="main" class="wide"><h1>Все задания</h1><p class="lead">{len(Q)} заданий, заказов, поисков сокровищ и комплектов снаряжения. Отметки о прохождении хранятся в этом браузере.</p>
<form class="filters" id="qf"><label>Название<input type="search" id="q-name" autocomplete="off"></label><label>Где<select id="q-ch"><option value="">Везде</option></select></label><label>Тип<select id="q-kind"><option value="">Любой</option></select></label><label>Уровень от<input type="number" id="q-from" min="1" max="60"></label><label>до<input type="number" id="q-to" min="1" max="60"></label><label class="chk"><input type="checkbox" id="q-hide"> Скрыть пройденные</label></form>
<p id="q-count" role="status"></p><table class="qt"><thead><tr><th>Пройдено</th><th><button type="button" data-s="0">Задание</button></th><th><button type="button" data-s="2">Уровень</button></th><th>Тип</th><th>Где</th><th>Карта</th></tr></thead><tbody id="q-body"></tbody></table></main><script src="data/quests.js"></script><script src="assets/site.js"></script><script src="assets/quests.js"></script></body></html>''', 'utf8')
cards = []
for p in pages:
    f = G/(p['u']+'.html')
    if p['kind'] != 'gwent': continue
    s2 = BeautifulSoup(f.read_text('utf8'), 'lxml'); grp = ''
    for t in s2.article.find_all(['h2','h3','table']):
        if t.name != 'table': grp = clean(t.get_text()); continue
        hd = [clean(x.get_text()) for x in t.find_all('th')]
        if hd[:2] != ['Вид','Название']: continue
        for tr in t.find('tbody').find_all('tr'):
            td = tr.find_all('td')
            if len(td) < 5: continue
            st = td[1].find('strong'); im = td[0].find('img')
            for a in td[4].find_all('a', href=True):
                if a['href'].startswith('../'): a['href'] = a['href'][3:]
                elif not a['href'].startswith('http'): a['href'] = 'g/' + (a['href'] if not a['href'].startswith('#') else p['u'] + '.html' + a['href'])
            for a in td[4].find_all('img'): a['src'] = a['src'].replace('../', '')
            nm = clean(st.get_text() if st else td[1].get_text()); rest = clean(td[1].get_text()).replace(nm, '', 1).strip(' ()')
            cards.append([grp, nm, rest, clean(td[2].get_text()), clean(td[3].get_text()), td[4].decode_contents().strip(), Path(im['src']).name if im else '', p['ch']['t']])
js('CARDS', cards, 'cards.js'); print('cards', len(cards), Counter(c[0] for c in cards))
gw = [p for p in pages if p['kind'] == 'gwent']
(S/'gwent.html').write_text(head('Карты для гвинта — Ведьмак 3', 0, 'Коллекция карт с местами получения') + f'''<body>{bar(0,'gwent','gwent.html')}<main id="main" class="wide"><h1>Коллекция карт для гвинта</h1><p class="lead">Где взять каждую карту базовой игры. Отмечайте собранные: счёт хранится в этом браузере.</p><p class="links">Где искать по областям: {', '.join(f'<a href="g/{p["u"]}.html">{E(p["ch"]["t"])}</a>' for p in gw)}</p>
<form class="filters" id="cf"><label>Название или место<input type="search" id="c-name" autocomplete="off"></label><label>Колода<select id="c-grp"><option value="">Все</option></select></label><label class="chk"><input type="checkbox" id="c-hide"> Только недостающие</label></form><p id="c-count" role="status"></p><ul id="cards"></ul></main><script src="data/cards.js"></script><script src="assets/site.js"></script><script src="assets/gwent.js"></script></body></html>''', 'utf8')
for r in REG:
    if (B/f'preview/{r}_full.jpg').exists():
        im = Image.open(B/f'preview/{r}_full.jpg')
        c = {'velen':(700,2500,3100,3700),'white':(200,500,1800,1300),'skellige':(1700,1200,3700,2200),'kaer':(500,1900,1900,2600),'toussaint':(900,2500,2900,3500)}[r]
        im.crop(c).resize((900,450), Image.LANCZOS).save(IMG/f'reg-{r}.webp', quality=78)
Image.open(B/'preview/hero.jpg').save(IMG/'hero.webp', quality=82)
for k, n, c in [('2', 239, None), ('4', 951, (330,380,1230,830)), ('7', 865, None), ('10', 995, None), ('11', 1195, None)]:
    im = Image.open(B/'preview/hero.jpg') if n == 951 else Image.open(next((B/'docx/word/media').glob(f'image{n}.*'))).convert('RGB')
    if c: im = im.crop(c)
    w, h = im.size; t = min(h, w//2); im.crop((0,(h-t)//2,w,(h-t)//2+t)).resize((900, 450), Image.LANCZOS).save(IMG/f'ch-{k}.webp', quality=80)
def plural(n): return f'{n} ' + ('задание' if n%10==1 and n%100!=11 else 'задания' if n%10 in (2,3,4) and n%100 not in (12,13,14) else 'заданий')
def tile(c):
    nq = [p for p in Q if p['ch'] is c]
    return f'<li><a href="g/{c["u"]}.html">' + (f'<img src="img/' + (f'ch-{c["i"]}' if (IMG/f'ch-{c["i"]}.webp').exists() else f'reg-{c["reg"]}') + '.webp" alt="" width="900" height="450" loading="lazy">') + f'<b>{E(c["t"])}</b>' + (f'<span data-ch="{c["u"]}" data-n="{len(nq)}">{plural(len(nq))}</span>' if nq else '') + '</a></li>'
ORIG = [('Руководство в Steam', 'https://steamcommunity.com/sharedfiles/filedetails/?id=2072242349'),
        ('Автор: Sooll3', 'https://steamcommunity.com/profiles/76561198105336725'),
        ('Документ в Google Документах', 'https://docs.google.com/document/d/102AveBOOlhD4TqdnqkaY9ZfcK3f2GBOB/edit?usp=drive_link&rtpof=true&sd=true'),
        ('Папка на Google Диске', 'https://drive.google.com/drive/folders/1ZgpYmpDCZGMfiRQ2_AP1O-M3RvoW7RiX'),
        ('Папка на Яндекс Диске', 'https://disk.yandex.ru/d/cmqZ-vVNA2Sxyw?w=1')]
chq = {c['u']: [p['u'] for p in Q if p['ch'] is c] for c in chapters}
(S/'index.html').write_text(head('Ведьмак 3: полное руководство и карта', 0, 'Прохождение всех заданий, интерактивная карта, карты гвинта, снаряжение и достижения') + f'''<body class="home">{bar(0)}<main id="main"><section class="hero"><div><h1>Ведьмак 3: Дикая Охота</h1><p>Прохождение каждого задания базовой игры, «Каменных сердец» и «Крови и вина». Сотни мест отмечены на интерактивной карте.</p><p class="cta"><a class="btn big" href="map.html">Открыть карту</a><button class="btn big alt" type="button" data-find>Найти задание или место</button></p></div></section>
<div class="wide"><p class="cont" id="cont" hidden></p><h2>Главы руководства</h2><ul class="tiles">{''.join(tile(c) for c in chapters[1:12] if c['i'] not in (8,9))}</ul>
<h2>Справочник</h2><ul class="plain">{''.join(f'<li><a href="g/{c["u"]}.html">{E(c["t"])}</a></li>' for c in [chapters[0], chapters[8], chapters[9], *chapters[12:]])}<li><a href="gwent.html">Коллекция карт для гвинта</a></li><li><a href="quests.html">Все задания по уровням</a></li></ul>
<h2>Оригинал руководства</h2><ul class="plain">{''.join(f'<li><a href="{E(u)}">{t}</a></li>' for t, u in ORIG)}</ul></div></main>
<footer><div class="wide">Текст и подбор снимков: Sooll3. Источники перечислены в разделе <a href="g/{chapters[14]['u']}.html">«{E(chapters[14]['t'])}»</a>. Неофициальный фанатский материал. «Ведьмак» принадлежит CD PROJEKT RED.</div></footer><script>window.CHQ={json.dumps(chq)}</script><script src="assets/site.js"></script></body></html>''', 'utf8')
(S/'map.html').write_text(head('Интерактивная карта — Ведьмак 3', 0, 'Задания, Места Силы, указатели и отметки на картах всех областей', '<link rel="stylesheet" href="assets/leaflet/leaflet.css">') + f'''<body class="mapp">{bar(0,'map','map.html')}<main id="main"><section class="panel" aria-label="Управление картой"><button id="p-toggle" type="button" aria-expanded="true">Список и фильтры</button><div id="p-body"><h1>Карта</h1><label>Область<select id="m-reg"></select></label><label>Найти на этой карте<input type="search" id="m-q" autocomplete="off"></label><fieldset id="m-layers"><legend>Показывать</legend></fieldset><label class="chk" id="m-hidew"><input type="checkbox" id="m-hide"> Скрыть пройденные</label><p id="m-count" role="status"></p><p id="m-hint" class="hint" hidden>Номера и указатели появятся, когда вы приблизите карту.</p><p class="hint">Метка задания стоит в центре снимка карты из руководства. Жёлтая рамка показывает, какую часть карты он охватывает.</p><ul id="m-list"></ul></div></section><div id="map"></div></main><script src="assets/leaflet/leaflet.js"></script><script src="data/map.js"></script><script src="assets/site.js"></script><script src="assets/map.js"></script></body></html>''', 'utf8')
print('pages', len(pages), 'quests', len(Q), 'pins', len(pins), 'pages with pins', len(npins), 'marks', len(mark), 'signs', len(signs), 'images', len(dims)); print('lost links', Counter(lost))
print('back refs', sum(map(len, back.values())))
