// Radiospeler op de homepage (BG-80): één bestand, echte golfvorm, twee delen om naar te springen.
(function () {
  const speler = document.querySelector('.radiospeler');
  if (!speler) return;
  const audio = speler.querySelector('audio');
  const golf = speler.querySelector('.golf');
  const knop = speler.querySelector('.grootspeel');
  const tijd = speler.querySelector('.tijd');
  const delen = Array.from(speler.querySelectorAll('.delen button'));
  const duur = parseFloat(speler.dataset.duur);
  const mmss = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
  let peaks = [];
  try { peaks = JSON.parse(speler.dataset.golf); } catch (e) {}
  // Aantal balken past zich aan de breedte aan (ca. 5 px per balk), zodat ze op een telefoon niet tot haarlijnen krimpen.
  const n = Math.max(24, Math.min(peaks.length, Math.floor(golf.clientWidth / 5)));
  for (let k = 0; k < n; k++) {
    const a = Math.floor(k * peaks.length / n), b = Math.max(a + 1, Math.floor((k + 1) * peaks.length / n));
    const p = Math.max(...peaks.slice(a, b));
    const i = document.createElement('i'); i.style.height = Math.round(p * 100) + '%'; golf.appendChild(i);
  }
  const balken = golf.querySelectorAll('i');
  tijd.textContent = '0:00 / ' + mmss(duur);
  const speel = () => audio.play().catch(() => {});
  knop.addEventListener('click', () => audio.paused ? speel() : audio.pause());
  golf.addEventListener('click', e => {
    const r = golf.getBoundingClientRect();
    audio.currentTime = (e.clientX - r.left) / r.width * duur; speel();
  });
  delen.forEach(b => b.addEventListener('click', () => { audio.currentTime = parseFloat(b.dataset.start); speel(); }));
  audio.addEventListener('play', () => speler.classList.add('speelt'));
  audio.addEventListener('pause', () => speler.classList.remove('speelt'));
  audio.addEventListener('timeupdate', () => {
    const t = audio.currentTime, k = Math.floor(t / duur * balken.length);
    balken.forEach((b, i) => b.classList.toggle('af', i < k));
    tijd.textContent = mmss(t) + ' / ' + mmss(duur);
    delen.forEach((b, i) => {
      const volgende = delen[i + 1] ? parseFloat(delen[i + 1].dataset.start) : Infinity;
      b.classList.toggle('actief', t >= parseFloat(b.dataset.start) && t < volgende);
    });
  });
})();
