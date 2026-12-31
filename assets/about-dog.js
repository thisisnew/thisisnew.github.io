// 소개 페이지 맨 위를 클릭하면 시바견이 그 자리로 뛰어간다. 대문(hero-dog.js)과 달리 상자가 없어 땅 위만 달린다.
(() => {
  const field = document.querySelector('.about-page .profile'), dog = field && field.querySelector('.profile-dog');
  if (!dog) return;
  const SPEED = 420, GROUND = 124, still = matchMedia('(prefers-reduced-motion:reduce)');
  let at = {x: 0, y: 0}, goal = null, left = false, jump = null, last = 0, frame = 0;
  field.classList.add('playable');

  const place = (lift = 0) => { dog.style.transform = `translate(${at.x}px,${at.y - lift}px)${left ? ' scaleX(-1)' : ''}`; };
  function step(now) {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    if (jump !== null) { // 뛰어오르는 중이면 내려온 뒤에 다음 목적지로 간다
      jump += dt / .42;
      if (jump < 1) { place(42 * 4 * jump * (1 - jump)); frame = requestAnimationFrame(step); return; }
      jump = null;
    }
    if (!goal) { frame = 0; left = false; dog.classList.remove('run', 'air'); place(); return; }
    const dx = goal.x - at.x, dy = goal.y - at.y, far = Math.hypot(dx, dy), move = SPEED * dt;
    if (Math.abs(dx) > 1) left = dx < 0;
    if (far <= move) {
      at = {x: goal.x, y: goal.y};
      if (goal.jump) jump = 0;
      goal = null;
    } else at = {x: at.x + dx / far * move, y: at.y + dy / far * move};
    dog.classList.add('run'); dog.classList.toggle('air', jump !== null);
    place();
    frame = requestAnimationFrame(step);
  }
  field.addEventListener('click', e => {
    if (e.target.closest('a,button') || String(getSelection())) return;
    const area = field.getBoundingClientRect(), x = e.clientX - area.left - dog.offsetLeft - dog.offsetWidth / 2;
    const fromBottom = area.bottom - e.clientY, home = area.height - dog.offsetTop - dog.offsetHeight;
    const to = {
      x: Math.max(-dog.offsetLeft, Math.min(area.width - dog.offsetWidth - dog.offsetLeft, x)),
      y: Math.max(-6, Math.min(20, home - fromBottom + 6)),
      jump: fromBottom > GROUND, // 땅보다 위를 누르면 그 아래로 가서 뛰어오른다
    };
    if (still.matches) { at = to; place(); return; }
    goal = to;
    if (!frame) { last = performance.now(); frame = requestAnimationFrame(step); }
  });
  // 창 폭이 바뀌면 화면 밖에 남지 않게 처음 자리로 돌려놓는다.
  let width = innerWidth;
  addEventListener('resize', () => { if (innerWidth !== width) { width = innerWidth; goal = null; jump = null; at = {x: 0, y: 0}; if (!frame) place(); } });
})();
