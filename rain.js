/* Home page, first screen: the icons of real subscription services rain down and
   pile up along the bottom of the window (Matter.js does the physics, each icon is a
   plain element moved with a transform).

   - Click / tap anywhere that isn't a link or button: another icon drops in there.
   - The mouse nudges icons as it passes — a soft push, never enough to fling them.
   - Scroll away: the floor gives way and the pile falls out of sight while the layer
     fades. Back at the top, a fresh batch rains in.

   Icons and their pools come from data/rain-icons.json (tools/fetch_rain_icons.py),
   embedded by build_pages.py as data-icons. "zh" icons only join on the Chinese page. */
(function () {
  "use strict";

  const layer = document.querySelector(".rain");
  if (!layer || !window.Matter) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    layer.remove();
    return;
  }

  const { Engine, Bodies, Body, Composite, Sleeping } = Matter;
  const html = document.documentElement;
  const manifest = JSON.parse(layer.dataset.icons || "[]");
  if (!manifest.length) return;

  const STEP = 1000 / 60;
  const FLOOR_GIVES_AT = 60; // px of scroll before the pile drops away

  // Sleeping lets a settled pile go still instead of creeping.
  const engine = Engine.create({ gravity: { x: 0, y: 1.15 }, enableSleeping: true });
  engine.positionIterations = 8;
  engine.velocityIterations = 6;
  const world = engine.world;

  let W = 0, H = 0, S = 60;
  let walls = [], floor = null;
  let floorOn = true;
  const items = [];
  let lastPointer = null;
  let running = false, last = 0, acc = 0;
  let bag = [];

  /* ---------- Icons ---------- */

  function pool() {
    const zh = html.getAttribute("data-lang") === "zh";
    return manifest.filter((m) => m.pool === "all" || (zh && m.pool === "zh"));
  }

  // A shuffled bag, so the same service doesn't come up twice in a row.
  function nextIcon() {
    if (!bag.length) {
      bag = pool().map((m) => m.key);
      for (let i = bag.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [bag[i], bag[j]] = [bag[j], bag[i]];
      }
    }
    return bag.pop();
  }

  function sizes() {
    W = window.innerWidth;
    H = window.innerHeight;
    S = Math.round(Math.min(78, Math.max(44, W * 0.052)));
  }

  // A sparse single row with gaps — the sky stays the star. Clicks can add up to
  // about twice that before the oldest start fading out.
  const batchSize = () => Math.max(6, Math.round((W / S) * 0.8));
  const maxItems = () => Math.round(batchSize() * 2);

  function spawn(x, y, opts = {}) {
    const s = Math.round(S * (0.86 + Math.random() * 0.28));
    const body = Bodies.rectangle(x, y, s, s, {
      chamfer: { radius: s * 0.23 },
      angle: (Math.random() - 0.5) * 1.2,
      restitution: 0.22,
      friction: 0.35,
      frictionAir: 0.012,
      density: 0.0016,
    });
    Body.setVelocity(body, { x: (Math.random() - 0.5) * 3, y: opts.vy ?? Math.random() * 2 });
    Body.setAngularVelocity(body, (Math.random() - 0.5) * 0.12);
    Composite.add(world, body);

    const el = document.createElement("div");
    el.className = "rain-icon" + (opts.pop ? " is-pop" : "");
    el.style.setProperty("--s", s + "px");
    el.style.backgroundImage = `url("assets/rain/${nextIcon()}.webp")`;
    layer.appendChild(el);
    items.push({ body, el, dying: false });
    place(items[items.length - 1]);

    // Too many: the oldest one fades out of the pile.
    const alive = items.filter((it) => !it.dying);
    if (alive.length > maxItems()) retire(alive[0]);
    wake();
  }

  function retire(it) {
    it.dying = true;
    it.el.classList.add("is-out");
    setTimeout(() => remove(it), 420);
  }

  function remove(it) {
    const i = items.indexOf(it);
    if (i < 0) return;
    items.splice(i, 1);
    Composite.remove(world, it.body);
    it.el.remove();
  }

  function rainBatch(delay = 0) {
    const n = batchSize();
    for (let i = 0; i < n; i++) {
      setTimeout(() => {
        if (!floorOn) return;
        const x = S + Math.random() * (W - S * 2);
        spawn(x, -S - Math.random() * H * 0.4, { vy: 2 + Math.random() * 4 });
      }, delay + i * (1400 / n) + Math.random() * 120);
    }
  }

  /* ---------- Walls ---------- */

  function buildWalls() {
    Composite.remove(world, walls.concat(floor ? [floor] : []));
    const t = 200;
    floor = Bodies.rectangle(W / 2, H + t / 2, W * 3, t, { isStatic: true, friction: 0.6 });
    const left = Bodies.rectangle(-t / 2, H / 2 - H, t, H * 4, { isStatic: true });
    const right = Bodies.rectangle(W + t / 2, H / 2 - H, t, H * 4, { isStatic: true });
    walls = [left, right];
    Composite.add(world, floorOn ? walls.concat(floor) : walls);
  }

  function setFloor(on) {
    if (on === floorOn) return;
    floorOn = on;
    if (on) Composite.add(world, floor);
    else Composite.remove(world, floor);
    items.forEach((it) => Sleeping.set(it.body, false));
    wake();
  }

  /* ---------- Loop ---------- */

  function place(it) {
    const { x, y } = it.body.position;
    it.el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) rotate(${it.body.angle.toFixed(3)}rad)`;
  }

  function frame(now) {
    acc += Math.min(now - last, 100);
    last = now;
    while (acc >= STEP) {
      Engine.update(engine, STEP);
      acc -= STEP;
    }
    for (let i = items.length - 1; i >= 0; i--) {
      const it = items[i];
      if (it.body.position.y > H + S * 3) {
        remove(it);
        continue;
      }
      place(it);
    }
    // Nothing left to move (scrolled away, pile gone): stop until something happens.
    if (!items.length && !floorOn) {
      running = false;
      return;
    }
    requestAnimationFrame(frame);
  }

  function wake() {
    if (running) return;
    running = true;
    last = performance.now();
    acc = 0;
    requestAnimationFrame(frame);
  }

  /* ---------- Input ---------- */

  function onScroll() {
    const y = window.scrollY;
    layer.style.opacity = String(Math.max(0, 1 - y / (H * 0.8)));
    if (y > FLOOR_GIVES_AT) setFloor(false);
    else if (y < 4 && !floorOn) {
      setFloor(true);
      // Back at the top: refill if the pile fell away.
      if (items.length < batchSize() * 0.5) rainBatch(150);
    }
  }

  document.addEventListener("click", (e) => {
    if (!floorOn || window.scrollY > H * 0.5) return;
    if (e.target.closest("a, button, input, select, textarea, label, .header, .mobile-menu, .menu-overlay")) return;
    spawn(e.clientX, Math.min(e.clientY, H - S), { pop: true, vy: -2 });
  });

  // The mouse gives icons it passes over a gentle push in the direction it moves.
  // It used to be a solid ball that jumped to the pointer every move: a quick swipe
  // landed it inside the pile and the collision flung icons across the screen.
  const PUSH_RADIUS = 1.1; // × icon size
  const PUSH = 0.16;       // share of the pointer's speed handed on
  const MAX_SPEED = 5;     // px per step, any direction
  const MAX_LIFT = 2.2;    // px per step upward, so nothing gets tossed into the air

  if (window.matchMedia("(pointer: fine)").matches) {
    window.addEventListener("pointermove", (e) => {
      const p = { x: e.clientX, y: e.clientY, t: e.timeStamp };
      const prev = lastPointer;
      lastPointer = p;
      if (!prev || !floorOn || p.t - prev.t > 100) return;
      const dx = p.x - prev.x;
      const dy = p.y - prev.y;
      const R = S * PUSH_RADIUS;
      let touched = false;
      for (const it of items) {
        const b = it.body;
        const ox = b.position.x - p.x;
        const oy = b.position.y - p.y;
        const d = Math.hypot(ox, oy);
        if (d > R) continue;
        const k = (1 - d / R) * PUSH;
        let vx = b.velocity.x + dx * k;
        let vy = b.velocity.y + dy * k;
        const v = Math.hypot(vx, vy);
        if (v > MAX_SPEED) { vx *= MAX_SPEED / v; vy *= MAX_SPEED / v; }
        vy = Math.max(vy, -MAX_LIFT);
        Sleeping.set(b, false);
        Body.setVelocity(b, { x: vx, y: vy });
        Body.setAngularVelocity(b, b.angularVelocity + dx * k * 0.004);
        touched = true;
      }
      if (touched) wake();
    }, { passive: true });
  }

  let resizeTimer = 0;
  window.addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      const oldW = W;
      sizes();
      buildWalls();
      // Keep anything that was off the new right edge inside.
      if (W < oldW) items.forEach((it) => {
        if (it.body.position.x > W - S / 2) Body.setPosition(it.body, { x: W - S, y: it.body.position.y - S });
      });
      wake();
    }, 120);
  });

  window.addEventListener("scroll", onScroll, { passive: true });

  sizes();
  floorOn = window.scrollY <= FLOOR_GIVES_AT;
  buildWalls();
  onScroll();
  // Let the headline land first, then start the rain.
  if (floorOn) rainBatch(650);
})();
