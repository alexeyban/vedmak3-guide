'use strict';
const store = {get(k) { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }};
const done = store.get('w3-done');
const setDone = (u, on) => { if (on) done[u] = 1; else delete done[u]; store.set('w3-done', done); paintDone(); };
const paintDone = () => document.querySelectorAll('li[data-q]').forEach(l => l.classList.toggle('isdone', !!done[l.dataset.q]));
const el = (t, p = {}, ...c) => { const e = Object.assign(document.createElement(t), p); e.append(...c); return e; };
const norm = s => s.toLowerCase().replace(/[’‘]/g, "'").normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const findBtn = document.getElementById('find'), ROOT = findBtn.dataset.root;
/* the language link keeps the place on the map */
const lang = document.querySelector('.lang'), langTo = lang?.getAttribute('href');
if (document.getElementById('map')) lang.onclick = () => { lang.href = langTo + location.hash; };
paintDone();
const box = document.getElementById('done');
if (box) { box.checked = !!done[box.dataset.q]; box.onchange = () => setDone(box.dataset.q, box.checked); }
document.querySelector('.side [aria-current]')?.scrollIntoView({block: 'nearest', behavior: 'instant'});
scrollTo({top: location.hash ? scrollY : 0, behavior: 'instant'});
if (matchMedia('(max-width:960px)').matches) document.querySelector('.side details')?.removeAttribute('open');
/* home */
if (window.CHQ) {
  let last = store.get('w3-last-en');
  document.querySelectorAll('[data-ch]').forEach(s => { const n = CHQ[s.dataset.ch].filter(u => done[u]).length; if (n) s.textContent = `${n} of ${s.dataset.n} completed`; });
  if (last.u) { const c = document.getElementById('cont'); c.hidden = false; c.append('You left off here: ', el('a', {href: `g/${last.u}.html`, textContent: last.t})); }
}
if (document.querySelector('article')) store.set('w3-last-en', {u: location.pathname.split('/').pop().replace('.html', ''), t: document.querySelector('h1').textContent});
/* lightbox */
const lb = el('dialog', {id: 'lb'}), lbi = el('img', {alt: ''});
lb.append(lbi, el('button', {className: 'btn', type: 'button', textContent: 'Close'})); document.body.append(lb);
lb.onclick = () => lb.close();
const zoom = src => { lbi.src = src; lb.showModal(); };
document.addEventListener('click', e => { if (e.target.matches?.('img.shot, .leaflet-popup-content img')) zoom(e.target.src); });
/* search */
const sd = el('dialog', {id: 'sd'}), si = el('input', {type: 'search', placeholder: 'Quest, character, place, item', autocomplete: 'off'}), sl = el('ul'), sp = el('p');
si.setAttribute('aria-label', 'Search the guide'); sp.setAttribute('role', 'status'); sd.append(si, sp, sl); document.body.append(sd);
sd.onclick = e => { if (e.target === sd) sd.close(); };
let idx;
const load = () => idx ? Promise.resolve() : new Promise((ok, no) => {
  const s = el('script', {src: ROOT + 'data/search.js'});
  s.onload = () => { idx = SEARCH.map(r => ({t: r[0], u: r[1], c: r[2], x: r[3], nt: norm(r[0]), nx: norm(r[3])})); ok(); }; s.onerror = no; document.head.append(s);
});
const snippet = (r, w) => {
  let i = -1, q = ''; for (q of w) { i = r.nx.indexOf(q); if (i >= 0) break; }
  const s = el('small'); if (i < 0) { s.textContent = r.x.slice(0, 120); return s; }
  const a = Math.max(0, i - 50); s.append((a ? '…' : '') + r.x.slice(a, i), el('mark', {textContent: r.x.slice(i, i + q.length)}), r.x.slice(i + q.length, i + 110) + '…'); return s;
};
let on = -1;
const run = () => {
  const w = norm(si.value).split(/\s+/).filter(x => x.length > 1); sl.replaceChildren(); on = -1;
  if (!w.length) { sp.textContent = 'Type at least two letters.'; return; }
  const phrase = w.join(' '), hits = [];
  for (const r of idx) {
    let s = 0, all = true;
    for (const q of w) { const a = r.nt.includes(q), b = a || r.nx.includes(q); if (!b) { all = false; break; } if (a) s += 50; }
    if (!all) continue;
    if (r.nt === phrase) s += 200; else if (r.nt.startsWith(phrase)) s += 100;
    if (w.length > 1 && r.nx.includes(phrase)) s += 30;
    s += Math.min(20, r.nx.split(w[0]).length - 1); hits.push([s, r]);
  }
  hits.sort((a, b) => b[0] - a[0]);
  sp.textContent = hits.length ? `Pages: ${hits.length}` + (hits.length > 40 ? ', showing the first 40' : '') : 'Nothing found. Try another word or just its beginning.';
  sl.append(...hits.slice(0, 40).map(([, r]) => el('li', {}, el('a', {href: `${ROOT}g/${r.u}.html`}, r.t, el('small', {textContent: r.c}), snippet(r, w)))));
};
si.oninput = () => { if (idx) run(); };
si.onkeydown = e => {
  const L = [...sl.querySelectorAll('a')]; if (!L.length) return;
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); L[on]?.classList.remove('on'); on = (on + (e.key === 'ArrowDown' ? 1 : -1) + L.length) % L.length; L[on].classList.add('on'); L[on].scrollIntoView({block: 'nearest', behavior: 'instant'}); }
  if (e.key === 'Enter') { e.preventDefault(); L[Math.max(0, on)].click(); }
};
const openSearch = () => { sd.showModal(); si.select(); if (!idx) { sp.textContent = 'Loading the index…'; load().then(run, () => { sp.textContent = 'Could not load data/search.js. Check that the whole site folder was copied.'; }); } };
findBtn.onclick = openSearch; document.querySelectorAll('[data-find]').forEach(b => { b.onclick = openSearch; });
addEventListener('keydown', e => { if (e.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName) && !sd.open) { e.preventDefault(); openSearch(); } });
