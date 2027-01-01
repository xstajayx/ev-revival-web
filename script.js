(() => {
  const pageName = window.location.pathname.split('/').pop() || 'index.html';
  const sharedNavLinks = [
    { href: '/ev-revival-local.html', label: 'Local project & installer' },
    { href: '/ev-revival-local.html#features', label: 'Features' },
    { href: '/support.html', label: 'Local help' },
    { href: '/help-legal.html', label: 'Help & Legal' },
    { href: 'https://jworldcreations.com/', label: 'JWorld Creations' }
  ];

  const buildNavMarkup = () => sharedNavLinks.map((link) => {
    const current = !link.href.includes('#') && pageName === new URL(link.href, location.href).pathname.split('/').pop() ? ' aria-current=\"page\"' : '';
    return `<a href=\"${link.href}\"${current}>${link.label}</a>`;
  }).join('');

  document.querySelectorAll('.desktop-nav').forEach((desktopNav) => {
    desktopNav.innerHTML = buildNavMarkup();
  });

  document.querySelectorAll('.drawer-links').forEach((drawerLinks) => {
    drawerLinks.innerHTML = buildNavMarkup();
  });

  // The installer HTML and all flashing files remain unchanged. This note
  // distinguishes the independent Local project from the retired Cloud service.
  if (pageName === 'ev-revival-local.html') {
    const note = document.createElement('p');
    note.className = 'container';
    note.setAttribute('role', 'note');
    note.textContent = 'EV Revival Cloud has closed. This separate Local project and installer remain available.';
    document.querySelector('header')?.after(note);
  }
  const drawer = document.querySelector('[data-drawer]');
  const menuBtn = document.querySelector('[data-menu-open]');
  const closeBtn = document.querySelector('[data-menu-close]');
  const backToTop = document.querySelector('[data-back-top]');

  if (menuBtn && drawer) {
    menuBtn.setAttribute('aria-expanded', 'false');
    menuBtn.addEventListener('click', () => {
      drawer.classList.add('open');
      drawer.setAttribute('aria-hidden', 'false');
      menuBtn.setAttribute('aria-expanded', 'true');
      closeBtn?.focus();
    });
  }

  const closeDrawer = () => {
    if (!drawer) return;
    drawer.classList.remove('open');
    drawer.setAttribute('aria-hidden', 'true');
    menuBtn?.setAttribute('aria-expanded', 'false');
    menuBtn?.focus();
  };

  if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
  // In-page Local links must close the drawer as well as full navigations.
  document.querySelectorAll('.drawer-links a').forEach(link => link.addEventListener('click', closeDrawer));
  if (drawer) {
    document.addEventListener('keydown', (event) => {
      if (!drawer.classList.contains('open')) return;
      if (event.key === 'Escape') {
        event.preventDefault();
        closeDrawer();
      }
      if (event.key === 'Tab') {
        const controls = [...drawer.querySelectorAll('button, a[href]')];
        const first = controls[0];
        const last = controls.at(-1);
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last?.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first?.focus();
        }
      }
    });
    drawer.addEventListener('click', (e) => {
      if (e.target === drawer) closeDrawer();
    });
  }

  document.querySelectorAll('[data-copy]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const value = btn.getAttribute('data-copy');
      try {
        await navigator.clipboard.writeText(value);
        const original = btn.textContent;
        btn.textContent = 'Copied';
        setTimeout(() => (btn.textContent = original), 1300);
      } catch {
        btn.textContent = 'Copy failed';
      }
    });
  });

  const onScroll = () => {
    if (!backToTop) return;
    backToTop.classList.toggle('show', window.scrollY > 500);
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  if (backToTop) {
    backToTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
    });
  }

  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('./sw.js', { updateViaCache: 'none' }).catch(() => {
        // keep silent to avoid noisy UI when offline or unsupported
      });
    });
  }
})();
