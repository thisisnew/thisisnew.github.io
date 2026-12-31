// 대문을 클릭하면 시바견이 그 자리로 뛰어간다. 좌표는 hero-scene.svg 의 칸(188x132) 단위라 화면 폭이 바뀌어도 맞는다.
(() => {
  const hero = document.querySelector('.hero'), scene = document.querySelector('.hero-scene'), dog = document.querySelector('.hero-dog');
  if (!hero || !scene || !dog) return;
  const W = 34, H = 30, HOME = {x: 149, y: 47}, GROUND = 91, SPEED = 150, still = matchMedia('(prefers-reduced-motion:reduce)');
  let at = {...HOME}, left = false, legs = [], leg = null, start = 0, next = null, frame = 0;
  hero.classList.add('playable');

  const place = () => { dog.style.transform = `translate(${(at.x - HOME.x) / W * 100}%,${(at.y - HOME.y) / H * 100}%)${left ? ' scaleX(-1)' : ''}`; };
  const run = (x, y) => ({x, y, time: Math.max(.12, Math.hypot(x - at.x, y - at.y) / SPEED), lift: 0});
  const hop = (x, y, lift, time) => ({x, y, time, lift});
  const onBox = () => at.y < GROUND - 8;

  // 지금 자리에서 목적지까지 뛰어내리기, 달리기, 뛰어오르기를 이어 붙인다.
  function plan(goal) {
    legs = [];
    const from = {...at}, add = step => { legs.push(step); at = {x: step.x, y: step.y}; };
    if (onBox()) {
      if (goal.home) add(hop(HOME.x, HOME.y, 12, .4));
      else add(hop(at.x + (goal.x < at.x ? -1 : 1) * Math.min(32, Math.abs(goal.x - at.x)), GROUND, 14, .5));
    }
    if (goal.home) {
      if (!onBox()) {
        const side = HOME.x + (at.x > HOME.x ? 30 : -32);
        if (Math.abs(at.x - HOME.x) > 34) add(run(side, GROUND));
        add(hop(HOME.x, HOME.y, 16, .5));
      }
    } else {
      if (Math.hypot(goal.x - at.x, goal.y - at.y) > 1) add(run(goal.x, goal.y));
      if (goal.jump) add(hop(goal.x, goal.y, 14, .4));
    }
    const end = {...at}; at = from;
    return end;
  }
  function step(now) {
    if (!leg) {
      if (next) { const goal = next; next = null; plan(goal); }
      leg = legs.shift();
      if (!leg) { frame = 0; left = false; dog.classList.remove('run', 'air'); place(); return; }
      leg.from = {...at}; start = now;
      if (Math.abs(leg.x - at.x) > 1) left = leg.x < at.x;
      dog.classList.add('run'); dog.classList.toggle('air', leg.lift > 0);
    }
    const t = Math.min(1, (now - start) / 1000 / leg.time);
    at = {x: leg.from.x + (leg.x - leg.from.x) * t, y: leg.from.y + (leg.y - leg.from.y) * t - leg.lift * 4 * t * (1 - t)};
    // 달리는 중에 다른 곳을 누르면 바로 방향을 바꾸고, 공중이면 내려온 뒤에 바꾼다.
    if (t === 1) { at = {x: leg.x, y: leg.y}; leg = null; } else if (next && !leg.lift) leg = null;
    place();
    frame = requestAnimationFrame(step);
  }
  function go(goal) {
    if (still.matches) { at = plan(goal); legs = []; left = false; place(); return; }
    next = goal;
    if (!frame) frame = requestAnimationFrame(step);
  }
  hero.addEventListener('click', e => {
    if (e.target.closest('a,button') || String(getSelection())) return;
    const box = scene.getBoundingClientRect(), area = hero.getBoundingClientRect(), unit = box.width / 188;
    if (!unit) return;
    const x = (e.clientX - box.left) / unit, y = (e.clientY - box.top) / unit;
    if (x > 146 && x < 187 && y > 44 && y < 115) return go({home: true});
    const min = (area.left - box.left) / unit, max = (area.right - box.left) / unit - W;
    go({x: Math.max(min, Math.min(max, x - W / 2)), y: Math.max(GROUND - 3, Math.min(GROUND + 9, y - H + 3)), jump: y < 85});
  });
  // 창을 줄여 화면 밖으로 밀려나면 상자 위로 돌려놓는다.
  addEventListener('resize', () => {
    const box = dog.getBoundingClientRect(), area = hero.getBoundingClientRect();
    if (!frame && box.width && (box.left < area.left - 2 || box.right > area.right + 2)) { at = {...HOME}; place(); }
  });
})();
