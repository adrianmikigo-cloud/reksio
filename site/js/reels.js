(() => {
  'use strict';

  const data = window.REKSIO_DATA;
  if (!data) return;
  const grid = document.getElementById('reelGrid');
  const filters = [...document.querySelectorAll('.filter')];
  const resultCount = document.getElementById('resultCount');
  const loadMore = document.getElementById('loadMore');
  const moreCount = document.getElementById('moreCount');
  const pageSize = 6;
  let visibleLimit = pageSize;
  let activeFilter = 'all';
  const dialog = document.getElementById('playerDialog');
  const video = document.getElementById('playerVideo');
  const title = document.getElementById('playerTitle');
  const description = document.getElementById('playerDescription');
  const number = document.getElementById('playerNumber');
  const position = document.getElementById('playerPosition');
  const download = document.getElementById('playerDownload');
  const menu = document.getElementById('mainNav');
  const menuToggle = document.getElementById('menuToggle');
  const header = document.getElementById('siteHeader');
  let current = 0;
  let returnFocus = null;

  const icon = (name) => `<svg aria-hidden="true"><use href="#i-${name}"></use></svg>`;
  const pad = (value) => String(value).padStart(2, '0');

  function card(reel) {
    const item = document.createElement('article');
    item.className = 'reel-card';
    item.dataset.category = reel.category;
    item.innerHTML = `<button class="reel-preview" type="button" data-open="${reel.id}" aria-label="Odtwórz ${reel.label}"><img src="${reel.poster}" alt="${reel.label}" width="1080" height="1920" loading="lazy"><span class="card-top"><span>${reel.number} /</span><span class="category-chip">${reel.categoryLabel.toUpperCase()}</span></span><span class="card-play">${icon('play')}</span><span class="card-bottom"><span>${reel.tag}</span><span class="card-duration">${reel.duration}</span></span></button><div class="card-info"><div><h3>${reel.title}<span>.</span></h3><p>1080 × 1920 / MP4</p></div><a class="card-download" href="${reel.video}" download="reksio-${reel.id}.mp4" aria-label="Pobierz ${reel.title} w formacie MP4">${icon('download')}</a></div>`;
    return item;
  }

  data.reels.forEach((reel) => grid.append(card(reel)));
  const cards = [...grid.querySelectorAll('.reel-card')];

  function reelWord(count) {
    if (count === 1) return 'ROLKA';
    const last = count % 10;
    const lastTwo = count % 100;
    return last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14) ? 'ROLKI' : 'ROLEK';
  }

  function renderGallery() {
    const matches = cards.filter((item) => activeFilter === 'all' || item.dataset.category === activeFilter);
    cards.forEach((item) => { item.hidden = !matches.includes(item); });
    matches.forEach((item, index) => { item.hidden = index >= visibleLimit; });
    const remaining = Math.max(0, matches.length - visibleLimit);
    loadMore.hidden = remaining === 0;
    loadMore.setAttribute('aria-expanded', String(visibleLimit > pageSize));
    moreCount.textContent = String(remaining);
    resultCount.textContent = `${pad(matches.length)} ${reelWord(matches.length)}`;
  }

  function setFilter(value) {
    activeFilter = value;
    visibleLimit = pageSize;
    filters.forEach((filter) => {
      const active = filter.dataset.filter === value;
      filter.classList.toggle('active', active);
      filter.setAttribute('aria-pressed', String(active));
    });
    renderGallery();
  }

  filters.forEach((filter) => filter.addEventListener('click', () => setFilter(filter.dataset.filter)));
  loadMore.addEventListener('click', () => { visibleLimit += pageSize; renderGallery(); });
  renderGallery();

  function loadReel(index, autoplay = true) {
    current = (index + data.reels.length) % data.reels.length;
    const reel = data.reels[current];
    title.innerHTML = `${reel.title}<span>.</span>`;
    description.textContent = reel.description;
    number.textContent = `${reel.number} / ${pad(data.reels.length)}`;
    position.textContent = `${reel.number} / ${pad(data.reels.length)}`;
    download.href = reel.video;
    download.download = `reksio-${reel.id}.mp4`;
    video.poster = reel.poster;
    video.setAttribute('aria-label', reel.label);
    video.pause();
    video.src = reel.video;
    video.load();
    if (autoplay) video.play().catch(() => {});
  }

  function openReel(id, trigger) {
    const index = data.reels.findIndex((reel) => reel.id === id);
    if (index < 0) return;
    returnFocus = trigger || document.activeElement;
    loadReel(index, false);
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
    document.body.classList.add('player-open');
    video.play().catch(() => {});
    document.getElementById('playerClose').focus({ preventScroll: true });
  }

  function closeReel() {
    if (typeof dialog.close === 'function') dialog.close();
    else { dialog.removeAttribute('open'); cleanup(); }
  }

  function cleanup() {
    video.pause();
    document.body.classList.remove('player-open');
    if (returnFocus && typeof returnFocus.focus === 'function') returnFocus.focus({ preventScroll: true });
    returnFocus = null;
  }

  document.addEventListener('click', (event) => {
    const trigger = event.target.closest('[data-open]');
    if (trigger) openReel(trigger.dataset.open, trigger);
  });

  document.getElementById('playerClose').addEventListener('click', closeReel);
  document.getElementById('playerPrevious').addEventListener('click', () => loadReel(current - 1));
  document.getElementById('playerNext').addEventListener('click', () => loadReel(current + 1));
  dialog.addEventListener('click', (event) => { if (event.target === dialog) closeReel(); });
  dialog.addEventListener('close', cleanup);
  dialog.addEventListener('cancel', () => { video.pause(); });

  document.addEventListener('keydown', (event) => {
    if (dialog.open) {
      if (event.target !== video && event.key === 'ArrowLeft') { event.preventDefault(); loadReel(current - 1); }
      if (event.target !== video && event.key === 'ArrowRight') { event.preventDefault(); loadReel(current + 1); }
      if (event.key === 'Escape' && typeof dialog.close !== 'function') closeReel();
    }
    if (event.key === 'Escape' && menu.classList.contains('open')) closeMenu(true);
  });

  function closeMenu(returnToToggle = false) {
    menu.classList.remove('open');
    menuToggle.setAttribute('aria-expanded', 'false');
    menuToggle.setAttribute('aria-label', 'Otwórz menu');
    menuToggle.innerHTML = icon('menu');
    document.body.classList.remove('menu-open');
    if (returnToToggle) menuToggle.focus();
  }

  menuToggle.addEventListener('click', () => {
    if (menu.classList.contains('open')) { closeMenu(); return; }
    menu.classList.add('open');
    menuToggle.setAttribute('aria-expanded', 'true');
    menuToggle.setAttribute('aria-label', 'Zamknij menu');
    menuToggle.innerHTML = icon('close');
    document.body.classList.add('menu-open');
  });
  menu.querySelectorAll('a').forEach((link) => link.addEventListener('click', () => closeMenu()));
  document.addEventListener('click', (event) => {
    if (menu.classList.contains('open') && !menu.contains(event.target) && !event.composedPath().includes(menuToggle)) closeMenu();
  });
  window.addEventListener('resize', () => { if (window.innerWidth > 720 && menu.classList.contains('open')) closeMenu(); }, { passive: true });
  window.addEventListener('scroll', () => header.classList.toggle('scrolled', window.scrollY > 12), { passive: true });
  header.classList.toggle('scrolled', window.scrollY > 12);

  // --- Ruch: wejście strony i odsłanianie sekcji -------------------------
  // Klasa .motion-on włącza animacje w CSS. Dokładamy ją tylko wtedy, gdy
  // system nie prosi o ograniczony ruch i gdy jest IntersectionObserver —
  // inaczej treść zostaje widoczna od razu, bez żadnego ukrywania.
  const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const canAnimate = !prefersReduced && 'IntersectionObserver' in window;
  if (canAnimate) {
    document.documentElement.classList.add('motion-on');
    const revealer = new IntersectionObserver((entries, self) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-revealed');
        self.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.15 });
    document.querySelectorAll('[data-reveal]').forEach((element) => revealer.observe(element));
  }

  // --- Pasek przewijany: pauza na żądanie, poza ekranem i przy ograniczeniu ruchu
  const ticker = document.querySelector('.ticker');
  const tickerToggle = document.getElementById('tickerToggle');
  if (ticker && tickerToggle) {
    if (prefersReduced) {
      tickerToggle.hidden = true; // przy wyłączonym ruchu nie ma czego zatrzymywać
    } else {
      tickerToggle.addEventListener('click', () => {
        const paused = ticker.classList.toggle('is-paused');
        tickerToggle.setAttribute('aria-pressed', String(paused));
        tickerToggle.setAttribute('aria-label', paused ? 'Wznów przewijany pasek' : 'Zatrzymaj przewijany pasek');
        tickerToggle.innerHTML = icon(paused ? 'play' : 'pause');
      });
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(([entry]) => {
          ticker.classList.toggle('is-offscreen', !entry.isIntersecting);
        }, { threshold: 0 }).observe(ticker);
      }
    }
  }

  if ('IntersectionObserver' in window) {
    const navLinks = [...menu.querySelectorAll('a[href^="#"]')];
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        navLinks.forEach((link) => {
          const active = link.getAttribute('href') === `#${entry.target.id}`;
          link.classList.toggle('active', active);
          if (active) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-20% 0px -65% 0px', threshold: 0 });
    ['start', 'rolki', 'efekty', 'logo'].forEach((id) => observer.observe(document.getElementById(id)));
  }

  document.querySelectorAll('[data-social]').forEach((link) => {
    const href = data.club[link.dataset.social];
    if (href) link.href = href;
  });
  document.getElementById('year').textContent = new Date().getFullYear();
  document.getElementById('heroCount').innerHTML = `<i></i> ${data.reels.length} ANIMACJI`;
  document.getElementById('artTotal').textContent = pad(data.reels.length);
  document.getElementById('filterTotal').textContent = pad(data.reels.length);
})();
