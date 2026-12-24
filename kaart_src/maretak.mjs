// Draws the Nigeria map for /bittere-maretak/ and writes ../bittere_maretak_sectie.html.
// Run in this folder: npm i world-atlas topojson-client d3-geo d3-shape && node maretak.mjs
import fs from 'fs';import {feature} from 'topojson-client';import {geoMercator,geoPath} from 'd3-geo';import {line,curveCatmullRom} from 'd3-shape';
const topo=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const all=feature(topo,topo.objects.countries).features;
const ng=all.find(f=>f.id==='566'), rest={type:'FeatureCollection',features:all.filter(f=>['204','562','120','148','768','288','854','226'].includes(f.id))};
const f1=s=>s.replace(/\d+\.\d+/g,x=>(+x).toFixed(1).replace(/\.0$/,''));
const W=600,H1=400,Y2=412,H2=370;
const p1=geoMercator().fitExtent([[40,14],[W-40,H1-20]],ng).clipExtent([[0,0],[W,H1]]);
const box=[[7.05,10.28],[9.05,11.27]];
const p2=geoMercator().fitExtent([[0,Y2],[W,Y2+H2]],{type:'MultiPoint',coordinates:box});
const P1=ll=>p1(ll).map(v=>+v.toFixed(1)),P2=ll=>p2(ll).map(v=>+v.toFixed(1));
const lagos=P1([3.38,6.5]),kadA=P1([7.44,10.52]),kad=P2([7.44,10.52]),zar=P2([7.71,11.08]),kau=P2([8.15,10.65]),sam=P2([8.68,10.41]);
// places around Zaria are spread out by hand, not to scale
const near=(dx,dy)=>[+(zar[0]+dx).toFixed(1),+(zar[1]+dy).toFixed(1)];
const pt={4:zar,5:near(62,-34),6:near(-78,44),7:near(-112,-4),8:near(112,-2)};
const S=JSON.parse(fs.readFileSync('maretak_haltes.json'));
const ln=line().curve(curveCatmullRom.alpha(.5));
const leg=(n,pts,c='')=>`<path class="traject${c}" data-n="${n}" d="${f1(ln(pts))}"/>`;
const mid=(a,b,o)=>[(a[0]+b[0])/2+o[0],(a[1]+b[1])/2+o[1]];
const mark=(n,[x,y],l)=>{const s=S[n-1];return `<a class="punt${s.echt?'':' roman'}" href="#halte-${n}" data-n="${n}" aria-label="${n}. ${s.naam}"><circle class="raak" cx="${x}" cy="${y}" r="19"/><circle class="stip" cx="${x}" cy="${y}" r="11"/><text class="cijfer" x="${x}" y="${y+4}">${n}</text>${l?`<text class="naam" x="${x+l[0]}" y="${y+l[1]}" text-anchor="${l[2]}">${l[3]||s.kort||s.naam}</text>`:''}</a>`};
const terug=mid(sam,zar,[34,-34]);
const a=p1([box[0][0],box[1][1]]),b=p1([box[1][0],box[0][1]]);
const legs=leg(2,[lagos,[lagos[0]+10,lagos[1]-27]])+leg(3,[[lagos[0]+10,lagos[1]-27],mid(lagos,kadA,[-22,-22]),kadA],' boot')
 +leg(4,[kad,mid(kad,zar,[-8,4]),zar])+leg(5,[zar,pt[5]])+leg(6,[zar,mid(zar,pt[6],[4,8]),pt[6]])+leg(7,[pt[6],pt[7]])+leg(8,[zar,pt[8]])
 +leg(9,[zar,mid(zar,kau,[-14,10]),kau])+leg(10,[kau,mid(kau,sam,[0,-10]),sam])+leg(11,[sam,terug,zar]);
const svg=`<svg class="kaart" viewBox="0 0 ${W} ${Y2+H2}" role="group" aria-label="Kaart van Nigeria met daaronder de omgeving van Zaria, met de haltes uit het boek">
<rect class="zee" width="${W}" height="${H1}"/><path class="buren" d="${f1(geoPath(p1)(rest))}"/><path class="land" d="${f1(geoPath(p1)(ng))}"/>
<text class="landnaam" x="425" y="120">Nigeria</text><text class="water" x="82" y="${H1-22}">Golf van Guinee</text>
<rect class="kader" x="${a[0].toFixed(1)}" y="${a[1].toFixed(1)}" width="${(b[0]-a[0]).toFixed(1)}" height="${(b[1]-a[1]).toFixed(1)}"/>
<path class="zoom" d="M${a[0].toFixed(1)} ${b[1].toFixed(1)}L0 ${Y2}H${W}L${b[0].toFixed(1)} ${b[1].toFixed(1)}Z"/>
<rect class="veld" y="${Y2}" width="${W}" height="${H2}"/>
${legs}
${mark(1,lagos,[0,31,'middle','Lagos'])}${mark(2,[lagos[0]+10,lagos[1]-27])}${mark(3,kadA)}
${mark(3,kad,[16,6,'start'])}${mark(4,zar,[0,-19,'middle','Zaria'])}${mark(5,pt[5],[17,5,'start','Kubanni'])}${mark(6,pt[6],[-18,6,'end','ziekenhuis'])}${mark(7,pt[7],[-4,-19,'middle','Tudun Katafawa'])}${mark(8,pt[8],[17,6,'start','spoorbrug'])}${mark(9,kau,[-17,5,'end','Kauru'])}${mark(10,sam,[-2,33,'middle'])}${mark(11,terug,[17,2,'start','overval'])}
<g class="schaal" transform="translate(24 ${Y2+H2-22})"><path d="M0 -5V0H${(p2([8,10.7])[0]-p2([8-25/109.4,10.7])[0]).toFixed(1)}V-5"/><text x="0" y="-11">25 km</text></g></svg>`;
const lijst=S.map((s,i)=>`<li id="halte-${i+1}" data-n="${i+1}"${s.echt?'':' class="roman"'}><a href="#halte-${i+1}"><span class="nr">${i+1}</span><span class="halte-naam">${s.naam}</span></a>
<p>${s.t}</p>${s.echt?`<div class="echt"><h4>In het echt</h4><p>${s.echt}</p></div>`:''}</li>`).join('\n');
fs.writeFileSync('../bittere_maretak_sectie.html',fs.readFileSync('maretak_sectie.html','utf8').replace('KAART',()=>svg).replace('HALTES',()=>lijst));
