(() => {
  const docEl = document.documentElement;
  const header = document.querySelector('.site-header');
  const progress = document.getElementById('solar-scroll-progress');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let rafId = 0;

  const updateScroll = () => {
    rafId = 0;
    const y = window.scrollY || docEl.scrollTop || 0;
    const max = Math.max(1, docEl.scrollHeight - window.innerHeight);
    if (progress) progress.style.transform = `scaleX(${Math.min(1, Math.max(0, y / max))})`;
    if (header) header.classList.toggle('scrolled', y > 24);
  };

  const onScroll = () => { if (!rafId) rafId = requestAnimationFrame(updateScroll); };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll, { passive: true });
  updateScroll();

  const items = Array.from(document.querySelectorAll('.reveal-up'));
  if (!reduced && 'IntersectionObserver' in window && items.length) {
    docEl.classList.add('motion-ready');
    const reveal = (el) => el.classList.add('is-visible');
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting || entry.boundingClientRect.top < window.innerHeight) {
          reveal(entry.target);
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.04, rootMargin: '0px 0px -20px 0px' });

    items.forEach((el) => {
      if (el.getBoundingClientRect().top < window.innerHeight * 0.94) reveal(el);
      else io.observe(el);
    });

    window.addEventListener('scroll', () => {
      items.forEach((el) => {
        if (!el.classList.contains('is-visible') && el.getBoundingClientRect().top < window.innerHeight * 1.08) {
          reveal(el);
          io.unobserve(el);
        }
      });
    }, { passive: true });
  } else {
    items.forEach((el) => el.classList.add('is-visible'));
  }

  const toggle = document.querySelector('.nav-toggle');
  const drawer = document.getElementById('mobile-nav');
  if (toggle && drawer) {
    const setOpen = (open) => {
      drawer.classList.toggle('is-open', open);
      toggle.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      drawer.setAttribute('aria-hidden', String(!open));
    };
    toggle.addEventListener('click', () => setOpen(!drawer.classList.contains('is-open')));
    drawer.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setOpen(false)));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setOpen(false); });
    window.addEventListener('resize', () => { if (window.innerWidth > 960) setOpen(false); });
  }
})();
