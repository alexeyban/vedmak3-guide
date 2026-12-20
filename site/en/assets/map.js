'use strict';
{
const D = MAPDATA, $ = i => document.getElementById(i);
const G = {story: '<path d="M6 1h4L9 10H7zM6.5 12h3v3h-3z"/>', side: '<path d="M6 1h4L9 10H7zM6.5 12h3v3h-3z"/>', contract: '<path d="M2 1l3 1-1 13zM7 1l3 1-1 13zM12 1l3 1-1 13z"/>', treasure: '<path d="M1 6c0-3 2-4 4-4h6c2 0 4 1 4 4v1H9V6H7v1H1zM1 8h6v2h2V8h6v6H1z"/>', gear: '<path d="M14 1l1 3-8 8-2-2zM2 8l6 6-1 1-2-2-3 3-1-1 3-3-3-3z"/>', gwent: '<path d="M3 1h10v14H3zm2 2v6h6V3z"/>', power: '<path d="M8 0l3 4v8H5V4zM2 13h12v2H2z"/>', other: '<path d="M8 2a6 6 0 100 12A6 6 0 008 2z"/>', sign: '<path d="M7 1h2v2h5l2 2-2 2H9v8H7z"/>'};
const NAME = {story: 'Main quests', side: 'Secondary quests', contract: 'Witcher contracts', treasure: 'Treasure', gear: 'Gear', gwent: 'Gwent cards', other: 'Other', power: 'Places of Power', mark: 'Numbers from the guide maps', sign: 'Signposts'};
const face = (k, t = '') => `<span class="pin k-${k}">${k === 'mark' ? t : `<svg viewBox="0 0 16 16" aria-hidden="true">${G[k]}</svg>`}</span>`;
const map = L.map('map', {crs: L.CRS.Simple, zoomSnap: .125, zoomDelta: .75, wheelPxPerZoomLevel: 90, attributionControl: false, zoomControl: false, maxBoundsViscosity: .6});
L.control.zoom({position: 'topright', zoomInTitle: 'Zoom in', zoomOutTitle: 'Zoom out'}).addTo(map);
let cur, Z, items = [], base, group = L.layerGroup().addTo(map), frame;
const at = (x, y) => map.unproject([x, y], Z);
const off = new Set(store.get('w3-layers').off || []);
const opts = (t, L) => { const g = el('optgroup', {label: t}); g.append(...L.map(([v, n]) => el('option', {value: v, textContent: n}))); return g; };
$('m-reg').append(opts('Regions', Object.entries(D.reg).map(([k, r]) => [k, r.t])), opts('Local maps', Object.entries(D.plans).map(([k, p]) => ['plan/' + k, p.t])));
const links = L => { const u = el('ul'); u.append(...L.map(([t, s]) => el('li', {}, el('a', {href: `g/${s}.html`, textContent: t})))); return u; };
const rich = (h, tag = 'div') => { const d = el(tag); d.innerHTML = h; d.querySelectorAll('a[href]').forEach(a => { const v = a.getAttribute('href'); a.href = v.startsWith('../') ? v.slice(3) : /^(https?:|#)/.test(v) ? v : 'g/' + v; a.removeAttribute('class'); }); return d; };
const plain = h => { const d = document.createElement('template'); d.innerHTML = h; return d.content.textContent; };
const view = {
  pin: p => { const [, , , , t, sub, u, lv, k, img, , ch] = p, d = el('div'), c = el('input', {type: 'checkbox', checked: !!done[u]});
    c.onchange = () => { setDone(u, c.checked); refresh(); };
    d.append(el('b', {className: 't', textContent: t})); if (sub) d.append(el('p', {textContent: sub}));
    d.append(el('p', {}, el('small', {textContent: (NAME[k] || '') + (lv ? `, level ${lv}` : '') + `. ${ch}`})), el('a', {className: 'btn', href: `g/${u}.html`, textContent: 'Open walkthrough'}));
    if (['story', 'side', 'contract', 'treasure', 'gear'].includes(k)) d.append(el('label', {className: 'chk'}, c, 'Completed'));
    d.append(el('img', {src: '../img/' + img, alt: 'Map screenshot from the guide', loading: 'lazy'})); return d; },
  mark: (n, h, bl, plan) => { const d = el('div'); const b = rich(h || 'No caption in the guide', 'b'); b.className = 't'; d.append(b); if (bl.length) d.append(el('p', {textContent: 'Mentioned in:'}), links(bl)); if (plan) d.append(el('p', {}, el('a', {href: `#plan/${plan}/${n}`, textContent: `No. ${n} on the map "${D.plans[plan].t}"`}))); return d; },
  power: p => { const d = el('div'); d.append(el('b', {className: 't', textContent: 'Place of Power'}), el('p', {textContent: p[4]}), el('a', {href: `g/${p[5]}.html`, textContent: 'All Places of Power in this region'})); return d; },
};
const add = (k, id, x, y, title, note, body, cls = '', txt = '', extra = {}) => {
  const w = k === 'mark' ? 30 : k === 'sign' ? 18 : 28, m = L.marker(at(x, y), {icon: L.divIcon({className: 'pw ' + (cls || k === 'sign' || (k === 'mark' && extra.far) ? 'zoomed' : ''), html: face(k, txt), iconSize: [w, w]}), title, alt: title, keyboard: true, zIndexOffset: {sign: -600, mark: -300, power: 200}[k] || 0});
  if (body) m.bindPopup(body, {maxWidth: 312, minWidth: 280, maxHeight: Math.max(260, innerHeight * .6)}); else m.bindTooltip(title, {direction: 'top', offset: [0, -8]});
  const it = {k, id, m, title, note, key: norm(title + ' ' + note), xy: [x, y], ...extra}; items.push(it);
  if (extra.box) m.on('popupopen', () => { frame?.remove(); frame = L.rectangle([at(extra.box[0], extra.box[1]), at(extra.box[2], extra.box[3])], {color: '#ffd21c', weight: 2, fill: false, interactive: false}).addTo(map); }).on('popupclose', () => { frame?.remove(); });
  return it;
};
const visible = it => !off.has(it.k) && !($('m-hide').checked && it.u && done[it.u]) && (!$('m-q').value.trim() || it.key.includes(norm($('m-q').value.trim())));
const refresh = () => {
  const L0 = items.filter(visible), on = new Set(L0);
  items.forEach(i => { const h = group.hasLayer(i.m); if (on.has(i) && !h) group.addLayer(i.m); if (!on.has(i) && h) group.removeLayer(i.m); i.m.getElement()?.classList.toggle('gone', !!(i.u && done[i.u])); });
  $('m-count').textContent = L0.length ? `On the map: ${L0.length}` : 'Nothing matches. Turn on more layers or shorten the search.';
  $('m-list').replaceChildren(...L0.filter(i => i.k !== 'sign' || $('m-q').value.trim()).slice(0, 400).map(i => { const b = el('button', {type: 'button'}); b.innerHTML = face(i.k, i.txt); b.append(el('span', {}, i.title, el('small', {textContent: i.note}))); b.onclick = () => { if (innerWidth < 761) toggle(false); go(i); }; return el('li', {}, b); }));
};
const go = i => { off.delete(i.k); const lc = document.querySelector(`#m-layers [value=${i.k}]`); if (lc) lc.checked = true; if (!visible(i)) { $('m-q').value = ''; $('m-hide').checked = false; } refresh();
  map.setView(at(...i.xy), Math.max(map.getZoom(), cur.startsWith('plan/') ? Z : Z - 1), {animate: false}); i.m.openPopup(); i.m.openTooltip(); document.querySelectorAll('.hit').forEach(e => e.classList.remove('hit')); i.m.getElement()?.classList.add('hit'); };
const layers = () => {
  const ks = Object.keys(NAME).filter(k => items.some(i => i.k === k)), f = $('m-layers'); f.querySelectorAll('label').forEach(x => x.remove());
  f.append(...ks.map(k => { const c = el('input', {type: 'checkbox', value: k, checked: !off.has(k)}); const l = el('label', {}, c); l.insertAdjacentHTML('beforeend', face(k, '1')); l.append(NAME[k], el('i', {textContent: items.filter(i => i.k === k).length})); c.onchange = () => { if (c.checked) off.delete(k); else off.add(k); store.set('w3-layers', {off: [...off]}); refresh(); }; return l; }));
};
const open = id => {
  if (cur === id) return; cur = id; map.closePopup(); group.clearLayers(); base?.remove(); frame?.remove(); items = []; $('m-q').value = '';
  const plan = id.startsWith('plan/') && D.plans[id.slice(5)], r = plan || D.reg[id];
  Z = plan ? 3 : r.z; const fit = Math.log2(Math.min(map.getSize().x / r.w, map.getSize().y / r.h)) + Z;
  map.setMaxBounds(null); map.options.minZoom = fit - .3; map.options.maxZoom = Z + 2; map.fire('zoomlevelschange'); const b = L.latLngBounds(at(0, r.h), at(r.w, 0));
  base = plan ? L.imageOverlay('../img/' + r.img, b) : L.tileLayer(`../tiles/${id}/{z}/{x}_{y}.webp`, {minZoom: 0, maxZoom: Z + 2, maxNativeZoom: Z, minNativeZoom: 0, noWrap: true, bounds: b}); base.addTo(map); map.setView(b.getCenter(), fit - .03, {animate: false}); map.setMaxBounds(b.pad(.3));
  if (plan) r.pts.forEach(([n, x, y, h, bl]) => add('mark', n, x, y, `${n}. ${plain(h) || 'no caption'}`, r.t, () => view.mark(n, h, bl), '', n, {txt: n}));
  else {
    D.signs.filter(s => s[0] === id).forEach(([, x, y, t]) => add('sign', t, x, y, t, 'Signpost', null));
    D.mark.filter(s => s[0] === id).forEach(([, x, y, n, h, pl, bl]) => add('mark', pl + n, x, y, plain(h), `No. ${n}, ${D.plans[pl].t}`, () => view.mark(n, h, bl, pl), '', n, {txt: n, far: 1}));
    D.pins.filter(s => s[0] === id).forEach(p => add(p[8], 'i' + p[10], p[1], p[2], p[5] ? `${p[4]}: ${p[5]}` : p[4], (p[7] ? `lvl ${p[7]}, ` : '') + p[11], () => view.pin(p), '', '', {u: p[6], box: p[3]}));
    D.power.filter(s => s[0] === id).forEach(p => add('power', 'p' + p[3], p[1], p[2], 'Place of Power: ' + (p[4].match(/\b(Quen|Axii|Igni|Aard|Yrden)\b/)?.[1] || p[3]), p[4].slice(0, 90) + '…', () => view.power(p)));
  }
  $('m-reg').value = id; $('m-hidew').hidden = !!plan; layers(); refresh();
};
const far = () => { const f = !cur?.startsWith('plan/') && map.getZoom() < Z - 1.6; $('map').classList.toggle('far', f); $('m-hint').hidden = !f; };
map.on('zoomend', far); 
const route = () => {
  let h; try { h = decodeURIComponent(location.hash.slice(1)); } catch { h = ''; }
  const p = h.split('/'); let id = 'velen', sub;
  if (p[0] === 'plan' && D.plans[p[1]]) { id = 'plan/' + p[1]; sub = p[2]; } else if (D.reg[p[0]]) { id = p[0]; sub = p[1]; }
  if (cur !== id) open(id); far();
  if (!sub) return;
  if (sub === 'power') { const P = items.filter(i => i.k === 'power'); off.delete('power'); layers(); refresh(); if (P.length) { map.fitBounds(L.latLngBounds(P.map(i => i.m.getLatLng())).pad(.2), {animate: false}); } return; }
  if (sub.startsWith('q-')) { const Q = items.filter(i => i.u === sub.slice(2)); if (Q.length > 1) { Q.forEach(i => off.delete(i.k)); layers(); refresh(); map.fitBounds(L.latLngBounds(Q.map(i => i.m.getLatLng())).pad(.4), {animate: false, maxZoom: Z}); Q.forEach(i => i.m.getElement()?.classList.add('hit')); return; } if (Q[0]) go(Q[0]); return; }
  const it = items.find(i => i.id === sub); if (it) { off.delete(it.k); layers(); go(it); }
};
const toggle = s => { $('p-body').hidden = !s; $('p-toggle').setAttribute('aria-expanded', s); map.invalidateSize(); };
$('p-toggle').onclick = () => toggle($('p-body').hidden);
if (innerWidth < 761) toggle(false);
$('m-reg').onchange = e => { location.hash = e.target.value; };
$('m-q').oninput = refresh; $('m-hide').onchange = refresh;
map.setView([0, 0], 0); addEventListener('hashchange', route); route();
}
