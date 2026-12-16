(function () {
  var root = document.documentElement;
  root.classList.add('js');
  try {
    localStorage.removeItem('theme');
    var t = sessionStorage.getItem('theme');
    if (t === 'dark' || t === 'light') root.setAttribute('data-theme', t);
  } catch (e) {}
})();
