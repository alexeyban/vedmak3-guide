'use strict';
{
const got = store.get('w3-cards'), $ = i => document.getElementById(i), id = c => c[1] + '|' + c[2] + '|' + c[0];
$('c-grp').append(...[...new Set(CARDS.map(c => c[0]))].map(t => el('option', {value: t, textContent: t})));
const count = L => { $('c-count').textContent = `Показано: ${L}. Собрано ${CARDS.filter(c => got[id(c)]).length} из ${CARDS.length}.`; };
const draw = () => {
  const n = norm($('c-name').value), g = $('c-grp').value, h = $('c-hide').checked;
  const L = CARDS.filter(c => (!g || c[0] === g) && norm(c[1] + ' ' + c[2] + ' ' + c[5].replace(/<[^>]*>/g, '')).includes(n) && !(h && got[id(c)]));
  count(L.length);
  $('cards').replaceChildren(...L.map(c => {
    const d = el('div'), i = el('input', {type: 'checkbox', checked: !!got[id(c)]}), where = el('div'); where.innerHTML = c[5];
    const num = /\d/.test(c[3]) ? `Сила ${c[3]}. ` : '';
    d.append(el('b', {textContent: c[1]}), el('small', {textContent: `${c[2]}. ${num}В игре: ${c[4]}. ${c[0]}`}), where, el('label', {}, i, 'Собрана'));
    const li = el('li', {className: got[id(c)] ? 'got' : ''}, c[6] ? el('img', {src: 'img/' + c[6], alt: '', loading: 'lazy'}) : el('span'), d);
    i.onchange = () => { if (i.checked) got[id(c)] = 1; else delete got[id(c)]; store.set('w3-cards', got); li.className = i.checked ? 'got' : ''; if (h) draw(); else count(L.length); };
    return li;
  }));
};
$('cf').oninput = draw; $('cf').onsubmit = e => e.preventDefault(); draw();
}
