// Draws the trip map for /ontstemde-liefde/ and writes ../ontstemde_liefde_sectie.html.
// Run in this folder: npm i world-atlas topojson-client d3-geo d3-shape && node gen.mjs
import fs from 'fs';import {feature} from 'topojson-client';import {geoMercator,geoPath} from 'd3-geo';import {line,curveCatmullRom} from 'd3-shape';
const topo=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-10m.json'));
const nz=feature(topo,topo.objects.countries).features.find(f=>f.id==='554');
const polys=nz.geometry.coordinates.filter(p=>p[0].some(([x,y])=>x>165&&x<179&&y>-48&&y<-34));
const g={type:'Feature',geometry:{type:'MultiPolygon',coordinates:polys}};
const W=600,H=640;
const box={type:'MultiPoint',coordinates:[[170.55,-43.05],[175.1,-40.45]]};
const pr=geoMercator().fitExtent([[0,0],[W,H]],box).clipExtent([[-10,-10],[W+10,H+10]]);
const f1=s=>s.replace(/\d+\.\d+/g,x=>(+x).toFixed(1).replace(/\.0$/,''));
const land=f1(geoPath(pr)(g));
const pi=geoMercator().fitExtent([[6,6],[104,144]],{type:'MultiPoint',coordinates:[[166.3,-47.4],[178.7,-34.3]]});
const mini=f1(geoPath(pi)(g));
const S=JSON.parse(fs.readFileSync('haltes.json'));
const P=ll=>pr(ll).map(v=>+v.toFixed(1));
const ln=line().curve(curveCatmullRom.alpha(.5));
let legs='';
for(let i=1;i<S.length;i++){const pts=[S[i-1].ll,...(S[i].via||[]),S[i].ll].map(P);legs+=`<path class="traject${S[i].boot?' boot':''}" data-n="${i+1}" d="${f1(ln(pts))}"/>`}
let m='';S.forEach((s,i)=>{let [x,y]=P(s.ll);x+=s.mx||0;y+=s.my||0;const [dx,dy,a]=s.l||[15,5,'start'];
m+=`<a class="punt" href="#halte-${i+1}" data-n="${i+1}" aria-label="${i+1}. ${s.naam}"><circle class="raak" cx="${x}" cy="${y}" r="19"/><circle class="stip" cx="${x}" cy="${y}" r="10.5"/><text class="cijfer" x="${x}" y="${y+4}">${i+1}</text>${s.geen?'':`<text class="naam" x="${x+dx}" y="${y+dy}" text-anchor="${a}">${s.kort||s.naam}</text>`}</a>`});
const a=pi([170.55,-40.45]),b=pi([175.1,-43.05]);
const svg=(`<svg class="kaart" viewBox="0 0 ${W} ${H}" role="group" aria-label="Kaart van het noorden van het Zuidereiland met de haltes uit het boek"><path class="land" d="${land}"/><text class="water" x="95" y="150">Tasmanzee</text><text class="water" x="415" y="${H-55}">Grote Oceaan</text>${legs}${m}<g class="mini" transform="translate(${W-120} ${H-318})"><rect class="vlak" width="110" height="150"/><path class="land" d="${mini}"/><rect class="kader" x="${a[0].toFixed(1)}" y="${a[1].toFixed(1)}" width="${(b[0]-a[0]).toFixed(1)}" height="${(b[1]-a[1]).toFixed(1)}"/></g></svg>`);
const lijst=(S.map((s,i)=>`<li id="halte-${i+1}" data-n="${i+1}"><a href="#halte-${i+1}"><span class="nr">${i+1}</span><span class="halte-naam">${s.naam}</span></a><p>${s.t}</p></li>`).join('\n'));
fs.writeFileSync('../ontstemde_liefde_sectie.html',fs.readFileSync('sectie.html','utf8').replace('KAART',()=>svg).replace('HALTES',()=>lijst));
