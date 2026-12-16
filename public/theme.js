(function () {
  document.documentElement.classList.add('js');
  try {
    localStorage.removeItem('theme');
  } catch (e) {}
})();
