(function () {
  "use strict";

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const html = document.documentElement;

  /* ======================================================================
     Language (中 / EN)
     ====================================================================== */

  function setLang(lang) {
    html.setAttribute("data-lang", lang);
    html.setAttribute("lang", lang === "zh" ? "zh-Hans" : "en");
    try { localStorage.setItem("eon-lang", lang); } catch (e) {}
    document.title = lang === "zh" ? html.dataset.titleZh : html.dataset.titleEn;

    document.querySelectorAll(".lang [data-l]").forEach((b) => {
      const on = b.dataset.l === lang;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-checked", String(on));
    });

    // Chinese visitors land straight in the China storefront; everyone else gets the
    // universal link, which Apple redirects to their own storefront.
    document.querySelectorAll("[data-href-en]").forEach((a) => {
      a.href = lang === "zh" ? a.dataset.hrefZh : a.dataset.hrefEn;
    });
  }

  // The language dropdown: opens from the globe button, closes on a choice, a click
  // elsewhere or Escape.
  const langBox = document.querySelector(".lang");
  const langToggle = langBox && langBox.querySelector(".lang-toggle");

  function setLangMenu(open) {
    if (!langBox) return;
    langBox.classList.toggle("is-open", open);
    langToggle.setAttribute("aria-expanded", String(open));
  }

  if (langToggle) {
    langToggle.addEventListener("click", (e) => {
      e.stopPropagation();
      const open = !langBox.classList.contains("is-open");
      setLangMenu(open);
      if (open) (langBox.querySelector("[data-l].is-active") || langBox.querySelector("[data-l]")).focus();
    });
    document.addEventListener("click", (e) => {
      if (!langBox.contains(e.target)) setLangMenu(false);
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && langBox.classList.contains("is-open")) {
        setLangMenu(false);
        langToggle.focus();
      }
    });
  }

  document.querySelectorAll(".lang [data-l]").forEach((b) => {
    b.addEventListener("click", () => {
      setLang(b.dataset.l);
      setLangMenu(false);
    });
  });
  setLang(html.getAttribute("data-lang") === "zh" ? "zh" : "en");

  /* ======================================================================
     Night sky + moon phases
     ======================================================================
     The moon is drawn like the app icon: a smooth ivory disc, teal light on one edge
     and amber on the other, with a dark disc sliding slowly across it — the crescent
     thins and fills on a long loop, a nod to billing cycles.

     ?phase=0.5 freezes it (0 thinnest crescent · 1 nearly full). */

  const canvas = document.querySelector(".sky");
  const ctx = canvas.getContext("2d");
  const mode = canvas.dataset.moon === "corner" ? "corner" : "hero";
  const CYCLE_MS = 36000;
  const GOLD = [252, 228, 180];
  const BLUE = [170, 212, 216];
  const pinned = parseFloat(new URLSearchParams(location.search).get("phase"));
  const pinnedPhase = Number.isFinite(pinned) ? Math.min(1, Math.max(0, pinned)) : null;

  let W = 0, H = 0, DPR = 1;
  let stars = [];
  let geo = { cx: 0, cy: 0, r: 1 };
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
  let meteor = null, nextMeteorAt = 4000;

  // Tiny deterministic RNG so the stars are the same on every visit.
  function rng(seed) {
    return () => {
      seed = (seed * 16807) % 2147483647;
      return (seed - 1) / 2147483646;
    };
  }

  function computeGeometry() {
    if (mode === "corner") {
      // Doc pages: a small moon in the top-right corner, clear of the content card.
      const r = Math.max(28, Math.min(72, Math.min(W, H) * 0.075));
      geo = { cx: W - r * 2.1, cy: r * 1.9 + 72, r };
    } else if (W < 720) {
      // Phones: a small moon tucked in the top-right corner, clear of the headline.
      const r = Math.max(30, W * 0.085);
      geo = { cx: W - r * 1.9, cy: r * 2.2 + 64, r };
    } else {
      // Upper right, off the copy, so the headline reads against clean sky.
      const r = Math.max(54, Math.min(118, Math.min(W, H) * 0.1));
      geo = { cx: W * 0.83, cy: Math.max(r * 1.6 + 70, H * 0.26), r };
    }
  }

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth;
    H = window.innerHeight;
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);

    const rand = rng(7);
    const count = Math.round((W * H) / 4200);
    stars = Array.from({ length: count }, () => ({
      x: rand() * W,
      y: rand() * H,
      r: rand() * rand() * 1.5 + 0.25,
      a: rand() * 0.6 + 0.15,
      tw: rand() * 0.0025 + 0.0005,
      off: rand() * Math.PI * 2,
      depth: rand() * 0.6 + 0.2,
      warm: rand() < 0.3,
    }));

    computeGeometry();
  }

  function drawStars(t, px, py) {
    for (const s of stars) {
      const a = s.a * (0.55 + 0.45 * Math.sin(t * s.tw + s.off));
      ctx.fillStyle = s.warm ? `rgba(${GOLD}, ${a})` : `rgba(${BLUE}, ${a})`;
      ctx.beginPath();
      ctx.arc(s.x + px * s.depth, s.y + py * s.depth, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // An occasional shooting star.
  function drawMeteor(t) {
    if (reduceMotion || pinnedPhase !== null) return;
    if (!meteor && t > nextMeteorAt) {
      const fromLeft = Math.random() < 0.5;
      meteor = {
        x: fromLeft ? Math.random() * W * 0.4 : W * (0.6 + Math.random() * 0.4),
        y: Math.random() * H * 0.35,
        vx: (fromLeft ? 1 : -1) * (0.55 + Math.random() * 0.3),
        vy: 0.28 + Math.random() * 0.18,
        born: t,
        life: 1100,
      };
    }
    if (!meteor) return;
    const age = (t - meteor.born) / meteor.life;
    if (age >= 1) {
      meteor = null;
      nextMeteorAt = t + 6000 + Math.random() * 9000;
      return;
    }
    const d = age * meteor.life;
    const x = meteor.x + meteor.vx * d;
    const y = meteor.y + meteor.vy * d;
    const n = Math.hypot(meteor.vx, meteor.vy);
    const tx = x - (meteor.vx / n) * 120;
    const ty = y - (meteor.vy / n) * 120;
    const fade = Math.sin(age * Math.PI);
    const g = ctx.createLinearGradient(tx, ty, x, y);
    g.addColorStop(0, "rgba(246, 241, 230, 0)");
    g.addColorStop(1, `rgba(246, 241, 230, ${0.75 * fade})`);
    ctx.strokeStyle = g;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(tx, ty);
    ctx.lineTo(x, y);
    ctx.stroke();
  }

  // phase 0..1 → how far the dark disc sits from the moon's centre, in radii.
  // 0 leaves a thin crescent, 1 leaves it nearly full.
  const shadowDistance = (phase) => 0.42 + phase * 0.86;

  function drawMoon(phase, ox, oy) {
    const { r } = geo;
    const cx = geo.cx + ox;
    const cy = geo.cy + oy;
    const lit = Math.min(1, Math.max(0, (phase - 0.05) / 0.95));

    // Halo: teal on the left edge, amber on the right, like the icon.
    const teal = ctx.createRadialGradient(cx - r * 0.35, cy + r * 0.1, r * 0.6, cx - r * 0.35, cy + r * 0.1, r * 2.6);
    teal.addColorStop(0, `rgba(${BLUE}, ${0.16 + lit * 0.1})`);
    teal.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = teal;
    ctx.fillRect(cx - r * 3.2, cy - r * 3.2, r * 6.4, r * 6.4);
    const warm = ctx.createRadialGradient(cx + r * 0.2, cy + r * 0.2, r * 0.8, cx, cy, r * 3.4);
    warm.addColorStop(0, `rgba(${GOLD}, ${0.1 + lit * 0.08})`);
    warm.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = warm;
    ctx.fillRect(cx - r * 3.6, cy - r * 3.6, r * 7.2, r * 7.2);

    // The disc: ivory, brightest toward the lower left.
    const disc = ctx.createRadialGradient(cx - r * 0.35, cy + r * 0.3, r * 0.05, cx - r * 0.1, cy + r * 0.1, r * 1.1);
    disc.addColorStop(0, "#fffdf7");
    disc.addColorStop(0.5, "#f6eedf");
    disc.addColorStop(0.85, "#e8d7b6");
    disc.addColorStop(1, "#d6bf94");
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fillStyle = disc;
    ctx.fill();

    // Rim light: teal on the left, warm on the right.
    const rim = ctx.createLinearGradient(cx - r, cy, cx + r, cy);
    rim.addColorStop(0, "rgba(169, 214, 218, 0.95)");
    rim.addColorStop(0.45, "rgba(255, 255, 255, 0)");
    rim.addColorStop(1, "rgba(252, 214, 160, 0.7)");
    ctx.strokeStyle = rim;
    ctx.lineWidth = Math.max(1, r * 0.03);
    ctx.stroke();

    // The dark disc, coming in from the upper right. Slightly deeper parallax than
    // the moon, so the two feel apart.
    const d = shadowDistance(phase) * r;
    const sr = r * 0.8;
    const sx = cx + d * Math.SQRT1_2 + ox * 0.35;
    const sy = cy - d * Math.SQRT1_2 + oy * 0.35;
    const shade = ctx.createRadialGradient(sx - sr * 0.3, sy + sr * 0.3, sr * 0.1, sx, sy, sr);
    shade.addColorStop(0, "#26201b");
    shade.addColorStop(1, "#110f0d");
    ctx.beginPath();
    ctx.arc(sx, sy, sr, 0, Math.PI * 2);
    ctx.fillStyle = shade;
    ctx.shadowColor = "rgba(0, 0, 0, 0.55)";
    ctx.shadowBlur = r * 0.18;
    ctx.fill();
    ctx.shadowBlur = 0;
    // A faint warm edge where the moonlight catches it.
    const edge = ctx.createLinearGradient(sx - sr, sy + sr, sx + sr * 0.2, sy - sr * 0.2);
    edge.addColorStop(0, "rgba(252, 228, 180, 0.22)");
    edge.addColorStop(1, "rgba(252, 228, 180, 0)");
    ctx.strokeStyle = edge;
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  function phaseAt(t) {
    // Eases back and forth between a thin crescent and a nearly full moon, starting
    // as a crescent.
    return pinnedPhase ?? (1 - Math.cos((t / CYCLE_MS) * Math.PI * 2)) / 2 * 0.85 + 0.15;
  }

  function render(t) {
    pointer.x += (pointer.tx - pointer.x) * 0.05;
    pointer.y += (pointer.ty - pointer.y) * 0.05;
    const phase = phaseAt(t);

    ctx.clearRect(0, 0, W, H);
    drawStars(t, pointer.x * -10, pointer.y * -10);
    drawMeteor(t);
    drawMoon(phase, pointer.x * 14, pointer.y * 14);
  }

  function loop(t) {
    render(t);
    requestAnimationFrame(loop);
  }

  function renderStill() {
    // A still crescent, like the icon.
    const still = pinnedPhase ?? 0.45;
    ctx.clearRect(0, 0, W, H);
    drawStars(0, 0, 0);
    drawMoon(still, 0, 0);
  }

  resize();
  window.addEventListener("resize", () => {
    resize();
    if (reduceMotion) renderStill();
  });

  if (!reduceMotion && window.matchMedia("(pointer: fine)").matches) {
    window.addEventListener("pointermove", (e) => {
      pointer.tx = e.clientX / W - 0.5;
      pointer.ty = e.clientY / H - 0.5;
    });
  }

  if (reduceMotion) renderStill();
  else requestAnimationFrame(loop);

  /* ======================================================================
     Stat count-up (home page)
     ====================================================================== */

  const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3);

  function format(value, decimals, suffix) {
    return value.toFixed(decimals) + suffix;
  }

  function countUp(el, index) {
    const target = parseFloat(el.dataset.target);
    const decimals = parseInt(el.dataset.decimals || "0", 10);
    const suffix = el.dataset.suffix || "";

    if (reduceMotion) {
      el.textContent = format(target, decimals, suffix);
      return;
    }

    const duration = 1500 + index * 80;
    const delay = 480 + index * 90;

    setTimeout(() => {
      const start = performance.now();
      const tick = (now) => {
        const t = Math.min((now - start) / duration, 1);
        el.textContent = format(target * easeOutCubic(t), decimals, suffix);
        if (t < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }, delay);
  }

  const values = Array.from(document.querySelectorAll(".stat-value"));
  if (values.length) {
    if ("IntersectionObserver" in window) {
      const io = new IntersectionObserver(
        (entries, observer) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            countUp(entry.target, values.indexOf(entry.target));
            observer.unobserve(entry.target);
          });
        },
        { threshold: 0.25 }
      );
      values.forEach((el) => io.observe(el));
    } else {
      values.forEach(countUp);
    }
  }

  /* ======================================================================
     Copy buttons (Contact page)
     ====================================================================== */

  document.querySelectorAll("[data-copy]").forEach((btn) => {
    const original = btn.innerHTML;
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.copy);
      } catch (e) {
        const ta = document.createElement("textarea");
        ta.value = btn.dataset.copy;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
      }
      btn.classList.add("is-copied");
      btn.innerHTML = '<span class="en">Copied</span><span class="zh">已复制</span> <i class="fa-solid fa-check" aria-hidden="true"></i>';
      setTimeout(() => {
        btn.classList.remove("is-copied");
        btn.innerHTML = original;
      }, 1800);
    });
  });

  /* ======================================================================
     Mobile menu
     ====================================================================== */

  const burger = document.querySelector(".burger");
  const menu = document.getElementById("mobile-menu");
  const overlay = document.querySelector(".menu-overlay");

  function setMenu(open) {
    burger.setAttribute("aria-expanded", String(open));
    menu.hidden = !open;
    overlay.hidden = !open;
    document.body.classList.toggle("menu-open", open);
  }

  burger.addEventListener("click", () => {
    setMenu(burger.getAttribute("aria-expanded") !== "true");
  });

  overlay.addEventListener("click", () => setMenu(false));

  menu.addEventListener("click", (event) => {
    if (event.target.closest("a")) setMenu(false);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && burger.getAttribute("aria-expanded") === "true") {
      setMenu(false);
      burger.focus();
    }
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 720 && burger.getAttribute("aria-expanded") === "true") {
      setMenu(false);
    }
  });
})();

/* ======================================================================
   Home showcase: sky dims past the hero, sections reveal, moons count down
   ====================================================================== */

(function () {
  "use strict";
  if (!document.body.classList.contains("home")) return;

  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const html = document.documentElement;

  // Past the first screen the moon steps back so the screenshots read cleanly.
  const sky = document.querySelector(".sky");
  let skyQueued = false;
  function dimSky() {
    skyQueued = false;
    const k = Math.min(window.scrollY / (window.innerHeight * 0.9), 1);
    sky.style.opacity = String(1 - k * 0.86);
    html.classList.toggle("is-scrolled", window.scrollY > 24);
  }
  if (sky) {
    window.addEventListener("scroll", () => {
      if (!skyQueued) { skyQueued = true; requestAnimationFrame(dimSky); }
    }, { passive: true });
    dimSky();
  }

  const reveals = document.querySelectorAll(".reveal");
  if (reduceMotion || !("IntersectionObserver" in window)) {
    reveals.forEach((el) => el.classList.add("is-in"));
  } else {
    const io = new IntersectionObserver((entries, obs) => {
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        e.target.classList.add("is-in");
        obs.unobserve(e.target);
      });
    }, { threshold: 0.18, rootMargin: "0px 0px -6% 0px" });
    reveals.forEach((el) => io.observe(el));
  }

  /* Moon row. Each subscription's moon waxes as its charge gets closer and is full
     on the day ("Today"), then starts over as a new moon — like the app's cards. */
  const row = document.querySelector(".moon-row");
  if (!row) return;
  const items = Array.from(row.querySelectorAll(".moon-item")).map((li) => ({
    li,
    base: parseFloat(li.dataset.days),
    path: li.querySelector(".moon-lit"),
    label: li.querySelector(".moon-days"),
    shown: null,
  }));
  const CYCLE = 15;          // days in the demo loop
  const DAY_MS = 1400;       // one demo day

  function litPath(f) {
    const cx = 20, cy = 20, r = 17;
    if (f >= 0.995) return `M${cx} ${cy - r}A${r} ${r} 0 1 1 ${cx} ${cy + r}A${r} ${r} 0 1 1 ${cx} ${cy - r}Z`;
    const rx = (r * Math.abs(1 - 2 * f)).toFixed(2);
    return `M${cx} ${cy - r}A${r} ${r} 0 0 1 ${cx} ${cy + r}A${rx} ${r} 0 0 ${f < 0.5 ? 0 : 1} ${cx} ${cy - r}Z`;
  }

  function draw(t) {
    const lang = html.getAttribute("data-lang") === "zh" ? "zh" : "en";
    for (const it of items) {
      const d = (((it.base - t) % CYCLE) + CYCLE) % CYCLE;
      const today = d < 1;
      const f = today ? 1 : 0.92 - ((d - 1) / (CYCLE - 1)) * 0.88;
      it.path.setAttribute("d", litPath(f));
      const n = Math.floor(d);
      const key = lang + n;
      if (it.shown !== key) {
        it.shown = key;
        it.label.textContent = today ? row.dataset["today" + (lang === "zh" ? "Zh" : "En")]
          : row.dataset["days" + (lang === "zh" ? "Zh" : "En")].replace("{n}", n);
        it.li.classList.toggle("is-today", today);
      }
    }
  }

  let visible = false, clock = 0, last = null;
  draw(0);
  document.querySelectorAll(".lang [data-l]").forEach((b) => b.addEventListener("click", () => draw(clock)));
  if (reduceMotion) return;

  new IntersectionObserver((entries) => {
    visible = entries[0].isIntersecting;
    if (visible) { last = null; requestAnimationFrame(tick); }
  }).observe(row);

  function tick(now) {
    if (!visible) return;
    if (last !== null) clock += (now - last) / DAY_MS;
    last = now;
    draw(clock);
    requestAnimationFrame(tick);
  }
})();
