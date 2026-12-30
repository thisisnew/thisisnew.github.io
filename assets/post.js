'use strict';
// 넓은 화면에서 글 오른쪽에 목차를 띄우고 지금 읽는 곳을 표시한다. 없어도 글은 그대로 읽힌다.
document.addEventListener('DOMContentLoaded', () => {
  const main = document.querySelector('body > main:not(.about-page)');
  if (!main) return;

  // 폭을 넘는 표는 표만 옆으로 넘긴다.
  main.querySelectorAll('table').forEach(table => {
    if (table.parentElement.matches('.table-scroll, .grid')) return;
    const wrap = document.createElement('div');
    wrap.className = 'table-scroll';
    table.before(wrap);
    wrap.append(table);
  });

  // 접는 표시는 CSS가 그린다. 글에 적혀 있던 화살표 글자는 겹치므로 뺀다.
  main.querySelectorAll('summary').forEach(summary => {
    const last = summary.lastChild;
    if (last?.nodeType === 3 && /[▾▼]\s*$/.test(last.data)) last.data = last.data.replace(/\s*[▾▼]\s*$/, '');
  });

  // 일부 Kafka 글은 이전·다음 링크 뒤에 본문이 이어진다. 링크를 글 끝으로 옮긴다.
  const move = main.querySelector(':scope > .nav, :scope > nav:not(.toc)');
  if (move && move.nextElementSibling?.matches('section')) main.append(move);

  const heads = [...main.querySelectorAll('h2')].filter(h => !h.closest('details, .toc, .callout'));
  if (heads.length < 3) return;
  const rail = document.createElement('nav');
  rail.className = 'post-rail';
  rail.setAttribute('aria-label', '이 글의 목차');
  const links = heads.map((h, i) => {
    const holder = h.id ? h : h.closest('section[id]');
    if (!holder || holder.querySelectorAll('h2').length > 1) h.id ||= 'h-' + i;
    const a = document.createElement('a');
    a.href = '#' + (h.id || holder.id);
    a.textContent = h.textContent;
    rail.append(a);
    return a;
  });
  main.after(rail);

  let current = null, queued = false;
  const mark = () => {
    queued = false;
    let i = heads.findLastIndex(h => h.getBoundingClientRect().top < innerHeight * .3);
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) i = heads.length - 1;
    const next = links[i] || null;
    if (next === current) return;
    current?.removeAttribute('aria-current');
    next?.setAttribute('aria-current', 'location');
    current = next;
    if (next) rail.scrollTop = next.offsetTop - rail.clientHeight / 2;
  };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, {passive: true});
  mark();
});
