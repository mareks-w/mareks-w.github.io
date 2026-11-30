(() => {
  const preference = window.matchMedia('(prefers-color-scheme: dark)');
  let choice;

  try {
    choice = localStorage.getItem('site-theme');
  } catch {
    // The toggle still works for this page when storage is unavailable.
  }

  function applyTheme() {
    const dark = choice ? choice === 'dark' : preference.matches;
    document.documentElement.dataset.theme = dark ? 'dark' : 'light';
    const button = document.querySelector('.theme-toggle');
    if (button) {
      const label = dark ? 'Switch to light mode' : 'Switch to dark mode';
      button.setAttribute('aria-label', label);
      button.title = label;
    }
  }

  applyTheme();
  preference.addEventListener('change', applyTheme);
  document.addEventListener('DOMContentLoaded', () => {
    const button = document.querySelector('.theme-toggle');
    if (!button) return;
    applyTheme();
    button.hidden = false;
    button.addEventListener('click', () => {
      choice = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      applyTheme();
      try {
        localStorage.setItem('site-theme', choice);
      } catch {
        // Keep the current page in the selected theme.
      }
    });
  });
})();
