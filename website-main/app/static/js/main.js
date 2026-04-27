/* =============================================
   THE KRONOS MUSEUM — main.js
   ============================================= */

/**
 * Load the shared footer component into #footer-placeholder
 */
function loadFooter() {
  fetch('/footer')
    .then(res => {
      if (!res.ok) throw new Error('Footer not found');
      return res.text();
    })
    .then(html => {
      const placeholder = document.getElementById('footer-placeholder');
      if (placeholder) placeholder.innerHTML = html;
    })
    .catch(() => {
      console.warn('footer.html could not be loaded — make sure it exists in the same directory.');
    });
}

/**
 * Sticky header: add .scrolled class once user scrolls past the hero fold
 */
function initStickyHeader() {
  const header = document.querySelector('.site-header');
  if (!header) return;

  const onScroll = () => {
    if (window.scrollY > 80) {
      header.classList.add('scrolled');
    } else {
      header.classList.remove('scrolled');
    }
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll(); // run once on load
}

/**
 * Scroll-reveal: fade elements in when they enter the viewport
 */
function initScrollReveal() {
  const targets = document.querySelectorAll(
    '.info-card, .timeline-item, .two-col, .section-header-centered, .cta-btn'
  );

  if (!targets.length) return;

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('revealed');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: '0px 0px -40px 0px' }
  );

  targets.forEach((el, i) => {
    el.classList.add('reveal-target');
    // stagger cards inside grids
    if (el.classList.contains('info-card') || el.classList.contains('timeline-item') || el.classList.contains('cta-btn')) {
      el.style.transitionDelay = `${(i % 4) * 80}ms`;
    }
    observer.observe(el);
  });
}

/**
 * Marquee duplication: repeat the band-divider text so the loop is seamless
 */
function initMarquee() {
  const span = document.querySelector('.band-divider span');
  if (!span) return;
  const original = span.textContent;
  // Repeat several times so there's always text visible during the scroll loop
  span.textContent = (original + '   ').repeat(6);
}

/**
 * Active nav link highlighting based on scroll position
 */
function initActiveNav() {
  const sections = document.querySelectorAll('section[id]');
  const navLinks = document.querySelectorAll('.site-nav a[href^="#"]');

  if (!sections.length || !navLinks.length) return;

  const onScroll = () => {
    let current = '';
    sections.forEach(section => {
      const top = section.offsetTop - 140;
      if (window.scrollY >= top) current = section.id;
    });

    navLinks.forEach(link => {
      link.classList.toggle('active', link.getAttribute('href') === `#${current}`);
    });
  };

  window.addEventListener('scroll', onScroll, { passive: true });
}

/**
 * Inject scroll-reveal CSS once (avoids a separate file dependency)
 */
function injectRevealStyles() {
  const style = document.createElement('style');
  style.textContent = `
    .reveal-target {
      opacity: 0;
      transform: translateY(24px);
      transition: opacity 0.65s ease, transform 0.65s ease;
    }
    .reveal-target.revealed {
      opacity: 1;
      transform: translateY(0);
    }
    .site-nav a.active {
      color: var(--gold-light);
    }
  `;
  document.head.appendChild(style);
}

/* ── Boot ── */
document.addEventListener('DOMContentLoaded', () => {
  injectRevealStyles();
  loadFooter();
  initStickyHeader();
  initScrollReveal();
  initMarquee();
  initActiveNav();
});