// Sticky header: turns into a solid bar once the page is scrolled
const navBar = document.querySelector('.nav');
if (navBar) {
  const onScroll = () => navBar.classList.toggle('is-scrolled', scrollY > 40);
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();
}

// Menu overlay
const menu = document.getElementById('menu');
const openBtn = document.getElementById('menuOpen');
const closeBtn = document.getElementById('menuClose');
if (menu && openBtn && closeBtn) {
  const setMenu = (v) => {
    menu.classList.toggle('open', v);
    menu.setAttribute('aria-hidden', String(!v));
    openBtn.setAttribute('aria-expanded', String(v));
    document.body.style.overflow = v ? 'hidden' : '';
    (v ? closeBtn : openBtn).focus();
  };
  openBtn.addEventListener('click', () => setMenu(true));
  closeBtn.addEventListener('click', () => setMenu(false));
  menu.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && menu.classList.contains('open')) setMenu(false); });
}

// Services coverflow (homepage)
const cf = document.getElementById('cf');
if (cf) {
  const cards = [...cf.querySelectorAll('.cf-card')];
  const bgs = [...document.querySelectorAll('#cfBg img')];
  const dots = [...cf.querySelectorAll('.cf-dot')];
  const n = cards.length;
  const nameEl = document.getElementById('cfName'), countEl = document.getElementById('cfCount');
  const thumb = document.getElementById('cfThumb'), link = document.getElementById('cfLink');
  let active = 0;
  const render = () => {
    cards.forEach((c, i) => {
      let d = i - active;
      if (d > n / 2) d -= n;
      if (d < -n / 2) d += n;
      c.style.setProperty('--d', d);
      c.style.setProperty('--ad', Math.abs(d));
      c.style.zIndex = 10 - Math.abs(d);
      c.classList.toggle('is-active', d === 0);
      c.tabIndex = d === 0 ? 0 : -1;
      c.setAttribute('aria-hidden', String(d !== 0));
    });
    bgs.forEach((b, i) => b.classList.toggle('on', i === active));
    dots.forEach((b, i) => b.setAttribute('aria-current', String(i === active)));
    const c = cards[active];
    nameEl.textContent = c.dataset.name;
    countEl.textContent = `${active + 1} of ${n}`;
    thumb.src = c.dataset.thumb;
    link.href = c.getAttribute('href');
    link.setAttribute('aria-label', `View ${c.dataset.name}`);
  };
  const go = (i) => { active = (i + n) % n; render(); };
  document.getElementById('cfPrev').addEventListener('click', () => go(active - 1));
  document.getElementById('cfNext').addEventListener('click', () => go(active + 1));
  dots.forEach((b, i) => b.addEventListener('click', () => go(i)));
  // Clicking a side card brings it to the front instead of following its link
  let dragged = false;
  cards.forEach((c, i) => c.addEventListener('click', (e) => {
    if (dragged || i !== active) { e.preventDefault(); if (!dragged) go(i); }
  }));
  // Swipe / drag
  const stage = document.getElementById('cfStage');
  let x0 = null;
  stage.addEventListener('pointerdown', (e) => { x0 = e.clientX; dragged = false; });
  stage.addEventListener('pointerup', (e) => {
    if (x0 === null) return;
    const dx = e.clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) { dragged = true; go(active + (dx < 0 ? 1 : -1)); setTimeout(() => { dragged = false; }, 0); }
  });
  cf.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') { e.preventDefault(); go(active + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(active - 1); }
  });
  render();
}

// Quote forms: open the visitor's email app with the request filled in
document.querySelectorAll('.js-quote').forEach((form) => {
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const f = new FormData(form);
    const body = `Name: ${f.get('name')}\nPhone: ${f.get('phone')}\nAddress: ${f.get('address') || ''}\nService: ${f.get('service')}\n\n${f.get('details') || ''}`;
    location.href = `mailto:Robleslawnservicee@gmail.com?subject=${encodeURIComponent('Quote request: ' + f.get('service'))}&body=${encodeURIComponent(body)}`;
  });
});

// Running numbers: count up when the facts row scrolls into view
const reveals = document.querySelectorAll('[data-reveal]');
if (reveals.length) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const count = (el) => {
    const to = +el.dataset.to, from = +(el.dataset.from || 0), dur = +(el.dataset.dur || 1600);
    if (reduce) { el.textContent = to; return; }
    const t0 = performance.now();
    const tick = (t) => {
      const p = Math.min(1, (t - t0) / dur);
      el.textContent = Math.round(from + (to - from) * (1 - Math.pow(1 - p, 4)));
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  reveals.forEach((r) => {
    r.classList.add('is-armed');
    r.querySelectorAll('[data-to]').forEach((el) => { el.textContent = el.dataset.from || 0; });
  });
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.classList.add('is-in');
      e.target.querySelectorAll('[data-to]').forEach((el, i) => setTimeout(() => count(el), i * 140));
      io.unobserve(e.target);
    });
  }, { threshold: 0.5 });
  reveals.forEach((r) => io.observe(r));
}

// Hero: grass blades falling and blowing in the wind on each side of the rider
const blades = document.getElementById('heroBlades');
if (blades && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const colors = ['#9fb352', '#87a446', '#bdb866', '#6f9440', '#a8bd5e', '#c9bf72'];
  const rand = (a, b) => a + Math.random() * (b - a);
  const WIND = -1; // breeze blows right-to-left across the scene
  const blade = (o) => {
    const depth = Math.random();                       // 0 = far, 1 = close
    const t = (o.windy ? rand(5, 9) : rand(4, 8)) - depth * 1.5;
    const vars = [
      `--x:${rand(o.x0, o.x1).toFixed(2)}%`, `--y:${rand(o.y0, o.y1).toFixed(2)}%`,
      `--t:${t.toFixed(2)}s`, `--d:${(-rand(0, t)).toFixed(2)}s`,
      `--fall:${Math.round(o.H * rand(o.f0, o.f1))}px`,
      `--dx:${Math.round(o.windy ? WIND * rand(220, 520) : rand(-50, 50))}px`,
      `--lift:${Math.round(o.windy ? rand(20, 70) : 0)}px`,
      `--r0:${Math.round(rand(-90, 90))}deg`, `--r1:${Math.round(o.windy ? rand(-720, -180) : rand(-360, 360))}deg`,
      `--o:${(0.45 + depth * 0.45).toFixed(2)}`, `--sw:${Math.round(rand(8, 24))}px`,
      `--s:${rand(0.8, 2).toFixed(2)}s`, `--tt:${(o.windy ? rand(0.5, 1.2) : rand(0.8, 2.2)).toFixed(2)}s`,
      `--w:${(4 + depth * 10).toFixed(1)}px`, `--b:${depth > 0.85 ? 1.6 : depth < 0.2 ? 0.7 : 0}px`,
      `--c:${colors[Math.floor(Math.random() * colors.length)]}`,
    ].join(';');
    return `<span class="blade${o.windy ? ' windy' : ''}" style="${vars}"><i><svg viewBox="0 0 4 24"><path d="M2 0C3.7 7 3.5 15 2.3 24 1 15 .3 7 2 0Z"/></svg></i></span>`;
  };
  const build = () => {
    const H = blades.clientHeight;
    const mobile = innerWidth < 700;
    // [count, options] per group; left side is wider and busier
    const groups = mobile ? [
      [6, { x0: 0, x1: 22, y0: -5, y1: 30, f0: 0.4, f1: 0.7 }],
      [6, { x0: 10, x1: 45, y0: 0, y1: 40, f0: 0.15, f1: 0.4, windy: true }],
      [6, { x0: 78, x1: 100, y0: -5, y1: 30, f0: 0.4, f1: 0.7 }],
      [6, { x0: 85, x1: 110, y0: 0, y1: 40, f0: 0.15, f1: 0.4, windy: true }],
    ] : [
      [14, { x0: 12, x1: 43, y0: -8, y1: 22, f0: 0.3, f1: 0.5 }],
      [20, { x0: 22, x1: 50, y0: -4, y1: 38, f0: 0.12, f1: 0.35, windy: true }],
      [12, { x0: 76, x1: 93, y0: -8, y1: 28, f0: 0.4, f1: 0.7 }],
      [14, { x0: 82, x1: 104, y0: -4, y1: 40, f0: 0.12, f1: 0.38, windy: true }],
    ];
    let html = '';
    groups.forEach(([n, o]) => { for (let i = 0; i < n; i++) html += blade({ ...o, H }); });
    blades.innerHTML = html;
  };
  build();
  let rt;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(build, 250); });
}
