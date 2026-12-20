"""Split HTML into translation units. Inline markup becomes numbered placeholders: <1>..</1>, <2/>."""
import re
from bs4 import BeautifulSoup, NavigableString, Comment, Doctype
INLINE = {'strong','em','b','i','u','a','span','br','img','sub','sup','small','mark','s','del','kbd'}
CYR = re.compile('[а-яёА-ЯЁ]')
SKIP = {'script','style'}
def is_inline(n): return isinstance(n, NavigableString) or (n.name in INLINE and all(is_inline(c) for c in n.children))
def runs(root):
    """Yield lists of consecutive inline nodes that contain Russian text."""
    if root.name in SKIP: return
    cur, out = [], []
    for c in list(root.children):
        if isinstance(c, (Comment, Doctype)): continue
        if is_inline(c): cur.append(c)
        else:
            out.append(cur); cur = []; out.append(c)
    out.append(cur)
    for r in out:
        if not isinstance(r, list): yield from runs(r); continue
        while r and ws(r[0]): r = r[1:]
        while r and ws(r[-1]): r = r[:-1]
        if not r or not CYR.search(''.join(text(x) for x in r)): continue
        if len(r) == 1 and not isinstance(r[0], NavigableString): yield from runs(r[0])
        else: yield r
def text(n): return str(n) if isinstance(n, NavigableString) else n.get_text()
def ws(n): return (isinstance(n, NavigableString) and not n.strip()) or getattr(n, 'name', '') == 'br'
def encode(nodes):
    """nodes -> (unit text, [elements])"""
    els = []
    def go(n):
        if isinstance(n, NavigableString): return re.sub(r'\s+', ' ', str(n)).replace('<', '‹').replace('>', '›')
        els.append(n); k = len(els)
        if n.name in ('br','img') or not text(n).strip() and not n.find('img'): return f'<{k}/>'
        return f'<{k}>' + ''.join(go(c) for c in n.children) + f'</{k}>'
    return re.sub(r'\s+', ' ', ''.join(go(n) for n in nodes)).strip(), els
def tags(s): return sorted(re.findall(r'</?\d+/?>', s))
def decode(s, els, soup):
    """translated unit -> list of nodes, reusing the original elements' attributes"""
    root = []; stack = [(None, root)]
    for tok in re.split(r'(</?\d+/?>)', s):
        if not tok: continue
        m = re.fullmatch(r'<(/?)(\d+)(/?)>', tok)
        if not m: stack[-1][1].append(NavigableString(tok.replace('‹', '<').replace('›', '>'))); continue
        if m[1]:
            k, kids = stack.pop()
            if k != m[2]: raise ValueError('nesting ' + s)
            o = els[int(k)-1]; e = soup.new_tag(o.name, attrs=dict(o.attrs)); [e.append(c) for c in kids]; stack[-1][1].append(e)
        elif m[3]: 
            o = els[int(m[2])-1]; e = soup.new_tag(o.name, attrs=dict(o.attrs)); stack[-1][1].append(e)
        else: stack.append((m[2], []))
    if len(stack) != 1: raise ValueError('unclosed ' + s)
    return root
