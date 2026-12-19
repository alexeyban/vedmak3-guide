"""Stage 2: stitch the guide's maps into one zoomable base per region and cut Leaflet tiles."""
import json, math, shutil, sys
from pathlib import Path
import cv2, numpy as np
from mapdata import MAPS, POWER
ROOT = Path(__file__).resolve().parent.parent; MED = ROOT/'build/docx/word/media'; OUT = ROOT/'site/tiles'; PV = ROOT/'build/preview'
PV.mkdir(parents=True, exist_ok=True)
P = {int(k): v for k, v in json.loads((ROOT/'tools/placements.json').read_text()).items()}
img = lambda n: cv2.imread(str(next(MED.glob(f'image{n}.*'))))
# region: base image, scale, canvas rect in base px, overlays (image, crop rect in image px or None, clean digits half-box)
CFG = {
 'velen': (409, 4, (0,0,1090,1206), [(271,(8,8,2321,2018),(30,24)), (427,(8,420,1785,1280),(16,14)), (427,(8,8,1255,600),(16,14)), (951,(55,55,1640,1310),(22,18)), (413,(0,0,1058,1095),(26,20))]),
 'skellige': (776, 4, (0,0,1210,1111), [(602,None,None),(605,None,None),(609,None,None),(611,None,None),(612,None,None),(607,(0,0,1440,925),None),(550,(50,50,1660,1362),(26,20)),(554,(35,35,1680,1160),(28,20)),(562,(40,475,1240,1440),(34,26))]),
 'toussaint': (1499, 4, (0,0,1092,1229), []),
 'white': (237, 2, (0,0,976,925), [(3,(20,20,955,1130),(34,30))]),
 'kaer': (864, 2, (-150,0,1075,1520), []),
}
def clean(im, n, box):
    if not box or n not in MAPS: return im
    mask = np.zeros(im.shape[:2], np.uint8); bx, by = box
    for _, x, y in MAPS[n][4]:
        y0, y1, x0, x1 = max(0,y-by), y+by, max(0,x-bx), x+bx
        mask[y0:y1, x0:x1] |= ((im[y0:y1, x0:x1].max(2) < 48)*255).astype(np.uint8)
    return cv2.inpaint(im, cv2.dilate(mask, np.ones((3,3)), iterations=2), 4, cv2.INPAINT_TELEA)
def unred(im, n):
    """paint out the red rings and digits drawn around places of power"""
    mask = np.zeros(im.shape[:2], np.uint8); i = im.astype(int)
    red = (i[...,2] > 185) & (i[...,1] < 85) & (i[...,0] < 90)
    for _, x, y in POWER[n][1]:
        y0, x0 = max(0,y-82), max(0,x-36); mask[y0:y+34, x0:x+36] |= (red[y0:y+34, x0:x+36]*255).astype(np.uint8)
    return cv2.inpaint(im, cv2.dilate(mask, np.ones((3,3)), iterations=2), 4, cv2.INPAINT_TELEA)
def lay(C, W, im, T, S, org, rect, feather, match=True):
    h, w = im.shape[:2]; x0, y0, x1, y1 = rect or (0,0,w,h)
    a = np.zeros((h, w), np.float32); a[y0:y1, x0:x1] = 1
    A = np.array(T, float); A = S*A; A[:,2] -= S*np.array(org)
    s = math.hypot(A[0,0], A[1,0]); f = max(2, feather/s)
    a = cv2.copyMakeBorder(a, 1,1,1,1, cv2.BORDER_CONSTANT, value=0)
    a = np.clip(cv2.distanceTransform((a>0).astype(np.uint8), cv2.DIST_L2, 5)/f, 0, 1)[1:-1,1:-1]
    H, WW = C.shape[:2]
    if s < 1:  # avoid aliasing when shrinking
        k = 1/s; im = cv2.GaussianBlur(im, (0,0), k*.35)
    L = cv2.warpAffine(im, A, (WW,H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    m = cv2.warpAffine(a, A, (WW,H), flags=cv2.INTER_LINEAR)
    if match:
        z = (m > .9) & (W > .5)
        if z.sum() > 5000:
            for c in range(3):
                u, v = L[...,c][z], C[...,c][z]; g = np.clip(v.std()/(u.std()+1e-3), .75, 1.25)
                L[...,c] = (L[...,c]-u.mean())*g + v.mean()
    m3 = m[...,None]; C[:] = C*(1-m3) + np.clip(L,0,255)*m3; W[:] = np.maximum(W, m)
meta = {}
cv2.imwrite(str(PV/'hero.jpg'), clean(img(951), 951, (22,18))[52:1310, 52:1642])
for r, (b, S, (cx0,cy0,cx1,cy1), ov) in CFG.items():
    W_, H_ = (cx1-cx0)*S, (cy1-cy0)*S
    C = np.full((H_, W_, 3), (38,48,44), np.float32); W = np.zeros((H_, W_), np.float32)
    I = [[1,0,0],[0,1,0]]
    if r == 'kaer':  # in-game screenshots: only the map window in the middle is usable
        kk = sorted((n for n,p in P.items() if p['t'].startswith('kaer') and p['w']>=1600 and p['cov']>.1 and n not in (812,864,822,823,829,834)), key=lambda n: P[n]['cov'])
        for n in kk:
            p = P[n]; im = img(n); h, w = im.shape[:2]
            lay(C, W, im, p['T'], S, (cx0,cy0), (int(w*.17),int(h*.22),int(w*.83),int(h*.74)), 90)
        print('kaer screens', kk)
    base = unred(img(b), b); lay(C, W, base, I, S, (cx0,cy0), None, 60 if r=='kaer' else 1, r=='kaer')
    if r == 'kaer': p=P[812]; lay(C, W, clean(img(812),812,(22,18)), p['T'], S, (cx0,cy0), (16,52,634,728), 24)
    for n, rect, box in ov:
        if n not in P: print('no placement', n); continue
        im = img(n); im = clean(im, n, box); lay(C, W, im, P[n]['T'], S, (cx0,cy0), rect, 45)
    C = np.clip(C,0,255).astype(np.uint8)
    cv2.imwrite(str(PV/f'{r}.jpg'), cv2.resize(C, None, fx=1500/max(C.shape[:2]), fy=1500/max(C.shape[:2]), interpolation=cv2.INTER_AREA))
    cv2.imwrite(str(PV/f'{r}_full.jpg'), C)
    zmax = math.ceil(math.log2(max(W_,H_)/256)); n = 0
    for z in range(zmax+1):
        k = 2**(zmax-z); D = C if k == 1 else cv2.resize(C, (math.ceil(W_/k), math.ceil(H_/k)), interpolation=cv2.INTER_AREA)
        for y in range(0, D.shape[0], 256):
            for x in range(0, D.shape[1], 256):
                t = D[y:y+256, x:x+256]; q = np.full((256,256,3), (38,48,44), np.uint8); q[:t.shape[0], :t.shape[1]] = t
                d = OUT/r/str(z); d.mkdir(parents=True, exist_ok=True)
                cv2.imwrite(str(d/f'{x//256}_{y//256}.webp'), q, [cv2.IMWRITE_WEBP_QUALITY, 80]); n += 1
    meta[r] = dict(S=S, org=[cx0,cy0], w=W_, h=H_, zmax=zmax); print(r, W_, H_, 'tiles', n)
(ROOT/'build/tiles.json').write_text(json.dumps(meta))
