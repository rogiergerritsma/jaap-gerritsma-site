// Koppelt de kaart aan de lijst met haltes. Zonder script werken de links ook.
(function () {
  var kaart = document.querySelector('.kaart');
  if (!kaart) return;
  var punten = kaart.querySelectorAll('.punt');
  var haltes = document.querySelectorAll('.haltes li');
  var gekozen = 0;
  function kies(n) {
    gekozen = n === gekozen ? 0 : n;
    kaart.classList.toggle('kiest', gekozen > 0);
    kaart.querySelectorAll('.traject').forEach(function (t) { t.classList.toggle('gedaan', +t.dataset.n <= gekozen); });
    [punten, haltes].forEach(function (lijst) {
      lijst.forEach(function (e) { e.classList.toggle('aan', +e.dataset.n === gekozen); });
    });
  }
  punten.forEach(function (p) {
    p.addEventListener('click', function (e) {
      e.preventDefault();
      kies(+p.dataset.n);
      if (gekozen) document.getElementById('halte-' + gekozen).scrollIntoView({
        block: window.innerWidth > 760 ? 'nearest' : 'center',
        behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'
      });
    });
  });
  haltes.forEach(function (h) {
    h.querySelector('a').addEventListener('click', function (e) { e.preventDefault(); kies(+h.dataset.n); });
  });
})();
