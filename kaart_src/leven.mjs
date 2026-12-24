// Source of ../assets/leven.js. Build in this folder:
// npm i d3-geo topojson-client world-atlas esbuild && npx esbuild leven.mjs --bundle --minify --format=iife --outfile=../assets/leven.js
// Wereldbol naast de tijdlijn. Zonder script blijft de hele tijdlijn leesbaar.
import { geoOrthographic, geoPath, geoGraticule10, geoInterpolate, geoDistance } from 'd3-geo';
import { feature } from 'topojson-client';
import land from 'world-atlas/land-110m.json';
const doos = document.querySelector('.bol');
if (doos) {
  doos.hidden = false;
  const doek = doos.querySelector('canvas'), plek = doos.querySelector('.bol-plek'), c = doek.getContext('2d');
  const aarde = feature(land, land.objects.land), raster = geoGraticule10();
  const rustig = matchMedia('(prefers-reduced-motion: reduce)');
  const punt = s => s.split(',').map(Number);
  const M = [...document.querySelectorAll('.moment')].map(el => ({
    el, ll: punt(el.dataset.ll), zoom: +el.dataset.zoom, naam: el.dataset.plek,
    ook: (el.dataset.ook || '').split(';').filter(Boolean).map(punt)
  }));
  const lijst = document.querySelector('.momenten'), vol = document.createElement('div'), PUNT = 32;
  vol.className = 'lijn-vol'; vol.setAttribute('aria-hidden', 'true'); lijst.prepend(vol);
  const THUIS = [5.12, 52.09];
  let maat = 0, nu = -1, stand = { ll: M[0].ll, zoom: M[0].zoom, boog: 1 }, loop = 0;
  const pr = geoOrthographic().clipAngle(90).precision(.4), pad = geoPath(pr, c);
  const kop = document.querySelector('.kop');
  function meet() {
    doos.style.top = innerWidth > 760 ? '' : (kop ? kop.offsetHeight - 1 : 0) + 'px';
    const w = doek.clientWidth, d = Math.min(devicePixelRatio || 1, 2);
    if (!w) return;
    maat = w; doek.width = doek.height = Math.round(w * d); c.setTransform(d, 0, 0, d, 0, 0); teken();
  }
  function stip(ll, r, vol) {
    if (geoDistance(ll, stand.ll) > 1.5) return;
    const [x, y] = pr(ll); if (Math.hypot(x - maat / 2, y - maat / 2) > maat / 2 - 2) return;
    c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = vol; c.fill(); c.lineWidth = 1.5; c.strokeStyle = '#F7F4EE'; c.stroke();
  }
  function boog(a, b, t, kleur, dik) {
    const f = geoInterpolate(a, b), n = 48, p = []; for (let i = 0; i <= n * t; i++) p.push(f(i / n));
    if (p.length < 2) return;
    c.beginPath(); pad({ type: 'LineString', coordinates: p }); c.strokeStyle = kleur; c.lineWidth = dik; c.stroke();
  }
  function teken() {
    if (!maat) return;
    const R = maat / 2 - 2, klein = maat < 200;
    c.clearRect(0, 0, maat, maat); c.save();
    c.beginPath(); c.arc(maat / 2, maat / 2, R, 0, 7); c.fillStyle = '#DCE3DD'; c.fill(); c.clip();
    pr.translate([maat / 2, maat / 2]).scale(R * stand.zoom).rotate([-stand.ll[0], -stand.ll[1]]);
    c.beginPath(); pad(raster); c.strokeStyle = 'rgba(70,96,79,.13)'; c.lineWidth = .7; c.stroke();
    c.beginPath(); pad(aarde); c.fillStyle = '#F7F4EE'; c.fill(); c.strokeStyle = '#A9B5AB'; c.lineWidth = .8; c.stroke();
    const m = M[nu] || M[0];
    if (!klein) M.slice(0, nu).forEach(o => { if (geoDistance(o.ll, THUIS) > .08) boog(THUIS, o.ll, 1, 'rgba(70,96,79,.28)', 1); });
    if (geoDistance(m.ll, THUIS) > .08) boog(THUIS, m.ll, stand.boog, '#46604F', klein ? 1.6 : 2.4);
    m.ook.forEach(q => boog(THUIS, q, stand.boog, '#46604F', klein ? 1 : 1.6));
    M.slice(0, nu + 1).forEach(o => stip(o.ll, klein ? 2.2 : 3.6, 'rgba(70,96,79,.75)'));
    m.ook.forEach(q => stip(q, klein ? 3 : 5, '#46604F'));
    stip(m.ll, klein ? 5 : 8.5, '#211F1B');
    c.restore();
    c.beginPath(); c.arc(maat / 2, maat / 2, R, 0, 7); c.strokeStyle = '#A9B5AB'; c.lineWidth = 1; c.stroke();
  }
  function naar(i) {
    if (i === nu) return;
    nu = i; const m = M[i]; plek.textContent = m.naam;
    M.forEach((o, k) => { o.el.classList.toggle('geweest', k < i); o.el.classList.toggle('nu', k === i); });
    cancelAnimationFrame(loop);
    if (rustig.matches) { stand = { ll: m.ll, zoom: m.zoom, boog: 1 }; return teken(); }
    const van = { ...stand }, weg = geoInterpolate(van.ll, m.ll), ver = geoDistance(van.ll, m.ll), duur = 500 + 500 * Math.min(ver, 2), t0 = performance.now();
    (function stap(t) {
      const k = Math.min(1, Math.max(0, (t - t0) / duur)), s = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      const dip = ver > .3 ? Math.sin(Math.PI * s) * .12 : 0;
      stand = { ll: ver ? weg(s) : m.ll, zoom: van.zoom + (m.zoom - van.zoom) * s - dip, boog: s };
      teken(); if (k < 1) loop = requestAnimationFrame(stap);
    })(t0);
  }
  let wacht = false;
  function kijk() {
    wacht = false;
    const lijn = innerWidth > 760 ? innerHeight * .42 : doos.getBoundingClientRect().bottom + 130;
    let i = 0; M.forEach((m, j) => { if (m.el.getBoundingClientRect().top + PUNT <= lijn) i = j; });
    const begin = vol.getBoundingClientRect().top, eind = M[M.length - 1].el.getBoundingClientRect().top + PUNT;
    vol.style.height = Math.max(0, Math.min(lijn, eind) - begin) + 'px';
    naar(i);
  }
  addEventListener('scroll', () => { if (!wacht) { wacht = true; requestAnimationFrame(kijk); } }, { passive: true });
  addEventListener('resize', () => { meet(); kijk(); });
  meet(); kijk();
}
