"""Stage 1: full_vedmak3.docx -> build/guide.html + build/media.
Bakes in what pandoc drops: picture crops (a:srcRect) and text colours."""
import re, sys, shutil, subprocess, zipfile
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
B = ROOT / 'build'; X = B / 'docx'; M = B / 'media'
SRC = ROOT / 'full_vedmak3.docx'
if not X.exists():
    X.mkdir(parents=True)
    with zipfile.ZipFile(SRC) as z: z.extractall(X)
M.mkdir(exist_ok=True)
doc = (X / 'word/document.xml').read_text('utf8')
rels = (X / 'word/_rels/document.xml.rels').read_text('utf8')
target = {}
for r in re.findall(r'<Relationship [^>]*>', rels):
    i = re.search(r'Id="([^"]+)"', r)[1]; t = re.search(r'Target="([^"]+)"', r)[1]
    if t.startswith('media/'): target[i] = t[6:]
new, made = [], {}
def crop(m):
    s = m[0]; rid = re.search(r'r:embed="([^"]+)"', s); c = re.search(r'<a:srcRect( [^>]*)/>', s)
    if not (rid and c): return s
    v = {k: int(x) / 1e5 for k, x in re.findall(r'([ltrb])="(-?\d+)"', c[1])}
    l, t, r, b = (max(0, v.get(k, 0)) for k in 'ltrb')
    if max(l, t, r, b) < .004: return s
    f = target[rid[1]]; key = (f, l, t, r, b)
    if key not in made:
        n = len(made) + 1; name = f'{Path(f).stem}-c{n}.png'
        im = Image.open(X / 'word/media' / f); w, h = im.size
        im.crop((round(w*l), round(h*t), round(w*(1-r)), round(h*(1-b)))).save(M / name, compress_level=1)
        made[key] = f'rIdCrop{n}'
        new.append(f'<Relationship Id="rIdCrop{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/>')
    return s.replace(rid[0], f'r:embed="{made[key]}"').replace(c[0], '<a:srcRect/>')
doc = re.sub(r'<pic:blipFill.*?</pic:blipFill>', crop, doc, flags=re.S)
def colour(m):
    p = m[0]; c = re.search(r'<w:color w:val="(0070C0|FF0000|0000FF|00B050|FFC000)"', p)
    if not c or '<w:rStyle' in p: return p
    return p.replace('<w:rPr>', f'<w:rPr><w:rStyle w:val="clr{c[1]}"/>', 1)
doc = re.sub(r'<w:rPr>.*?</w:rPr>', colour, doc, flags=re.S)
st = (X / 'word/styles.xml').read_text('utf8')
st = st.replace('</w:styles>', ''.join(f'<w:style w:type="character" w:customStyle="1" w:styleId="clr{c}"><w:name w:val="clr{c}"/></w:style>' for c in ['0070C0','FF0000','0000FF','00B050','FFC000']) + '</w:styles>')
out = B / 'prepared.docx'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_STORED) as z:
    for p in X.rglob('*'):
        if p.is_dir(): continue
        n = str(p.relative_to(X))
        if n.startswith('word/media/'): z.write(p, n)
        elif n == 'word/document.xml': z.writestr(n, doc)
        elif n == 'word/styles.xml': z.writestr(n, st)
        elif n == 'word/_rels/document.xml.rels': z.writestr(n, rels.replace('</Relationships>', ''.join(new) + '</Relationships>'))
        else: z.write(p, n)
    for p in M.glob('*-c*.png'): z.write(p, 'word/media/' + p.name)
for p in (X / 'word/media').iterdir():
    if not (M / p.name).exists(): shutil.copy(p, M / p.name)
subprocess.run(['pandoc', str(out), '-f', 'docx+styles', '-t', 'html', '--wrap=none', '-o', str(B / 'guide.html')], check=True)
print('crops', len(made), 'html', (B / 'guide.html').stat().st_size)
