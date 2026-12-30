// SAHEL EYE AI — Gestion partagée du thème clair/sombre
(function() {
  var toggleBtn = document.getElementById('theme-toggle');
  var themeIcon = document.getElementById('theme-icon');
  var root = document.documentElement;

  try {
    if (localStorage.getItem('sahel-eye-theme') === 'light') {
      root.classList.remove('dark');
      if (themeIcon) themeIcon.textContent = 'dark_mode';
    }
  } catch (e) {}

  if (toggleBtn) {
    toggleBtn.addEventListener('click', function() {
      var isDark = root.classList.toggle('dark');
      if (themeIcon) themeIcon.textContent = isDark ? 'light_mode' : 'dark_mode';
      try { localStorage.setItem('sahel-eye-theme', isDark ? 'dark' : 'light'); } catch (e) {}
    });
  }
})();