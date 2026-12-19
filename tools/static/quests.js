'use strict';
{
const K = {story: 'Сюжет', side: 'Дополнительное', contract: 'Заказ', treasure: 'Сокровища', gear: 'Снаряжение'}, $ = i => document.getElementById(i);
$('q-ch').append(...[...new Set(QUESTS.map(q => q[5]))].map(t => el('option', {textContent: t, value: t})));
$('q-kind').append(...Object.entries(K).map(([v, t]) => el('option', {value: v, textContent: t})));
let by = -1, dir = 1;
const draw = () => {
  const n = norm($('q-name').value), c = $('q-ch').value, k = $('q-kind').value, a = +$('q-from').value || 0, b = +$('q-to').value || 999, h = $('q-hide').checked;
  let L = QUESTS.filter(q => norm(q[0]).includes(n) && (!c || q[5] === c) && (!k || q[4] === k) && (!(a || b < 999) || (q[2] && q[2] >= a && q[2] <= b)) && !(h && done[q[1]]));
  if (by >= 0) L = L.slice().sort((x, y) => dir * (by ? (x[2] ?? 999) - (y[2] ?? 999) : x[0].localeCompare(y[0], 'ru')));
  $('q-count').textContent = `Показано: ${L.length}. Пройдено всего: ${QUESTS.filter(q => done[q[1]]).length} из ${QUESTS.length}.`;
  $('q-body').replaceChildren(...L.map(q => {
    const i = el('input', {type: 'checkbox', checked: !!done[q[1]]}); i.setAttribute('aria-label', 'Пройдено: ' + q[0]);
    const tr = el('tr', {className: done[q[1]] ? 'off' : ''}, el('td', {}, i), el('td', {}, el('a', {href: `g/${q[1]}.html`, textContent: q[0]})), el('td', {textContent: q[3]}), el('td', {textContent: K[q[4]]}), el('td', {textContent: q[5]}), el('td', {}, q[6] ? el('a', {href: `map.html#${q[6]}/q-${q[1]}`, textContent: 'Показать'}) : ''));
    i.onchange = () => { setDone(q[1], i.checked); tr.className = i.checked ? 'off' : ''; if (h) draw(); }; return tr;
  }));
};
$('qf').oninput = draw; $('qf').onsubmit = e => e.preventDefault();
document.querySelectorAll('.qt [data-s]').forEach(b => { b.onclick = () => { const s = +b.dataset.s; dir = by === s ? -dir : 1; by = s; draw(); }; });
draw();
}
