if ('IntersectionObserver' in window) {
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      if (!motion.matches && window.scrollY > 0) {
        entry.target.closest('[data-section]').classList.add('is-arriving');
      }
    }
  }, { rootMargin: '0px 0px -24% 0px' });

  for (const heading of document.querySelectorAll('[data-section] .section-heading')) {
    observer.observe(heading);
  }
}
