#!/usr/bin/env python3
"""Ozet sayfasi: python3 html.py <once.json> <sonra.json> <resim klasoru> <cikti.html>   (once = etki.py ciktisi, ilk hal; ayni dosya iki kez verilebilir)
   Resim: <klasor>/<ButtonImage adi>.png|jpg|webp varsa sayfaya gomulur; yoksa yerinde dosya adi yazan kutu durur. Sonradan resim ekleyip yeniden kosmak yeter."""
import sys, json, os, base64, re
A, B, RES, CIK = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4]
KIL = [re.compile(l.strip()) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kilit.txt'), encoding='utf8') if l.strip() and l[0] != '#']
AD = {'America': 'ABD', 'AmericaAirForceGeneral': 'ABD Uçak', 'AmericaLaserGeneral': 'ABD Lazer', 'AmericaSuperWeaponGeneral': 'ABD Süper Silah', 'China': 'Çin', 'ChinaTankGeneral': 'Çin Tank', 'ChinaInfantryGeneral': 'Çin Piyade', 'ChinaNukeGeneral': 'Çin Nükleer', 'GLA': 'GLA', 'GLAToxinGeneral': 'GLA Toksin', 'GLADemolitionGeneral': 'GLA Yıkım', 'GLAStealthGeneral': 'GLA Gizlilik', 'Turkiye': 'Türkiye'}
ALAN = {'health': 'can', 'damage': 'hasar', 'range': 'menzil', 'speed': 'hız', 'clip': 'mühimmat', 'cost': 'fiyat', 'buildtime': 'üretim süresi', 'rateoffire': 'atış hızı'}
SIN = {'piyade': 'piyade', 'hafif': 'hafif araç', 'agir': 'ağır araç', 'hava': 'uçak', 'bina': 'bina'}
G = []; res = {}
for f in sorted(os.listdir(RES)) if os.path.isdir(RES) else []:
    a, u = os.path.splitext(f)
    if u.lower() in ('.png', '.jpg', '.jpeg', '.webp'): res[a.lower()] = f"data:image/{'jpeg' if u.lower() in ('.jpg', '.jpeg') else u[1:].lower()};base64," + base64.b64encode(open(os.path.join(RES, f), 'rb').read()).decode()
istenen = {}
def oneri(e, f0, x):
    """dagilim onerisi; sinir OZGUN fiyattan +-%15. Takim dengesini bozacak yondeyse bunu soyler"""
    p = e.get('oneri')
    if p is None or abs(p) < 5: return ''
    yon = 'dağılıma göre güçlü' if p > 0 else 'dağılıma göre zayıf'
    if any(k.fullmatch(e['id']) for k in KIL): return f'Fiyatı istek listesinde sabit ({yon}); değişirse can ya da atış hızı değişmeli.' if abs(p) > 15 else ''
    y = 5 * round(max(f0 * .85, min(f0 * 1.15, e['fiyat'] * (1 + p / 100))) / 5)
    if abs(y / e['fiyat'] - 1) < .04: return f'Fiyat sınırına (±%15) geldi, {yon}.' if abs(p) > 10 else ''
    t = f"Fiyat {e['fiyat']} → {y} ({yon})"
    return t + ('; takım zaten güçlü, ancak başka birim pahalanırsa' if y < e['fiyat'] and x > 3 else '; takım zaten zayıf, ancak başka birim ucuzlarsa' if y > e['fiyat'] and x < -3 else '')
def guclu(e):
    p = e['per']
    if not any(p.values()): return ('', '')
    s = sorted(p, key=p.get); return ', '.join(SIN[k] for k in reversed(s[-2:]) if p[k] > 0), ', '.join(SIN[k] + (' (vuramaz)' if p[k] == 0 else '') for k in s[:2])
for s, r in B.items():
    o = {e['id']: e for e in A.get(s, r)['ogeler']}; U = []; L = []
    for e in r['ogeler']:
        f0 = o.get(e['id'], e)['fiyat']; g, z = guclu(e); istenen[e['resim']] = 1
        U.append(dict(i=e['id'], a=e['ad'], t=e['tur'], f=e['fiyat'], f0=f0, e=e['etki'], p=e.get('puan'), h=e.get('hedef'), tip=e['tip'], r=e['resim'], g=g, z=z, o=oneri(e, f0, r['sapma']), c=e['can'], v=e['hiz'], m=e['menzil'], gl=e.get('gelir')))
    for x in r['gelistirmeler']:
        ar, ek = [], []
        for _, m in x['mod']:
            for k, v in m.items():
                t = f"{ALAN[k]} {'+' if v > 0 else '−'}%{abs(round(100 * v, 1)):g}"; (ar if (v > 0) != (k in ('cost', 'buildtime')) else ek).append(t)
        p = [q.strip() for q in x['ozet'].split('\\n') if q.strip()]; ne = ' '.join(q for q in p if not re.match(r'(Artı|Eksi|Bedel)', q)); istenen[x['resim']] = 1
        L.append(dict(i=x['id'], a=x['ad'], b=x['bedel'], n='birim başına' if x['tip'] == 'OBJECT' else 'bir kez', d=x['duzey'], e=x['etki'], net=x['net'], r=x['resim'], ne=ne, ar=', '.join(dict.fromkeys(ar)), ek=', '.join(dict.fromkeys(ek)), s=x['secilen']))
    G.append(dict(s=s, a=AD.get(s, s), t0=A.get(s, r)['tavan'], x0=A.get(s, r)['sapma'], t=r['tavan'], x=r['sapma'], para=r['para'], ordu=r['ordu'], sav=r['savunma'], sup=r['super'], nd=r['normal'], u=U, l=L))
V = json.dumps(dict(g=G, r={k: v for k, v in res.items() if k in {q.lower() for q in istenen}}), ensure_ascii=False).replace('</', '<\\/')
H = '''<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ETKİ özeti</title><style>
:root{--z:#f4f3ee;--y:#23281f;--k:#fff;--c:#d5d3c7;--s:#66705a;--v:#4d6b2f;--n:#a3431f}@media(prefers-color-scheme:dark){:root{--z:#171a14;--y:#e7e8df;--k:#20241c;--c:#3a4033;--s:#a2aa94;--v:#9cc06c;--n:#e58a62}}
*{box-sizing:border-box}body{margin:0;background:var(--z);color:var(--y);font:15px/1.5 "Segoe UI",system-ui,sans-serif}main{max-width:1180px;margin:auto;padding:24px 16px 64px}h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:32px 0 8px}p{max-width:75ch;margin:6px 0}
small,.s{color:var(--s);font-size:13px}.kay{overflow-x:auto}table{border-collapse:collapse;width:100%;background:var(--k)}th,td{padding:7px 9px;border-bottom:1px solid var(--c);text-align:left;vertical-align:top}th{font-size:13px;color:var(--s);font-weight:600;white-space:nowrap}th button{all:unset;cursor:pointer}th button:focus-visible,.sec button:focus-visible{outline:2px solid var(--v)}
.r{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}.res{width:60px;height:48px;object-fit:cover;display:grid;place-items:center;border:1px solid var(--c);font-size:15px;font-weight:600;color:var(--s);overflow:hidden;word-break:break-all;text-align:center}img.res{border:0}
.sec{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}.sec button{font:inherit;padding:6px 12px;border:1px solid var(--c);background:var(--k);color:inherit;cursor:pointer}.sec button[aria-pressed=true]{background:var(--v);color:var(--z);border-color:var(--v)}.ar{color:var(--v)}.ek{color:var(--n)}
.cub{position:relative;height:10px;background:var(--c);min-width:140px}.cub i{position:absolute;top:0;bottom:0;background:var(--v)}.cub b{position:absolute;left:50%;top:-3px;bottom:-3px;width:1px;background:var(--y)}.cub i.f{background:var(--n)}svg{display:block;max-width:100%;background:var(--k)}</style>
<main><h1>ETKİ özeti</h1><p>ETKİ, bir birimin takımının kazanmasına kattığı güçtür. Oyun başında her takım 0'dır; tablodaki tavan, 30 dakikada üretilebilecek en yüksek toplamdır ve takımlarda birbirine yakın olmalıdır.</p>
<p class="s">Sayılar oyun dosyalarından hesaplandı, maçla ölçülmedi. Gizlilik, keşif, general güçleri ve oyuncu becerisi hesaba girmez.</p>
<h2>Generaller</h2><div class="kay"><table id="gt"></table></div><div class="sec" id="sec"></div><div id="ic"></div></main>
<script>const V=__V__;const $=x=>document.getElementById(x),n=x=>x==null?'':Math.round(x).toLocaleString('tr'),k=x=>String(x??'').replace(/[&<>"]/g,c=>'&#'+c.charCodeAt()+';'),yz=x=>(x>0?'+':x<0?'−':'')+'%'+Math.abs(x).toLocaleString('tr');
const res=(r,a)=>{const v=V.r[(r||'').toLowerCase()];return v?`<img class="res" alt="" src="${v}">`:`<div class="res" aria-hidden="true">${k(String(a||'').split(/\\s+/).map(q=>q[0]).join('').slice(0,3))}</div>`};
const cub=x=>`<div class="cub"><i class="${x>0?'':'f'}" style="${x>0?'left:50%':'right:50%'};width:${Math.min(50,Math.abs(x)*2)}%"></i><b></b></div>`;
$('gt').innerHTML='<tr><th>General<th class="r">Önce<th class="r">Şimdi<th class="r">Ortalamadan sapma<th><th class="r">Ordu<th class="r">Savunma<th class="r">Süper silah<th class="r">30 dk para</tr>'+V.g.map(g=>`<tr><td>${g.a}<td class="r">${n(g.t0)} <small>${yz(g.x0)}</small><td class="r">${n(g.t)}<td class="r">${yz(g.x)}<td>${cub(g.x)}<td class="r">${n(g.ordu)}<td class="r">${n(g.sav)}<td class="r">${n(g.sup)}<td class="r">${n(g.para)}</tr>`).join('');
let sr={};function tab(id,sut,sat){const q=sr[id];if(q){sat=[...sat].sort((a,b)=>{const x=a[q[0]],y=b[q[0]];return (x==null?1:y==null?-1:typeof x=='number'?x-y:String(x).localeCompare(String(y),'tr'))*q[1]})}
return `<div class="kay"><table><tr>${sut.map(c=>`<th class="${c[3]||''}">${c[1]?`<button data-t="${id}" data-a="${c[1]}">${c[0]}${q&&q[0]==c[1]?(q[1]>0?' ▲':' ▼'):''}</button>`:c[0]}`).join('')}</tr>${sat.map(x=>`<tr>${sut.map(c=>`<td class="${c[3]||''}">${c[2](x)}`).join('')}</tr>`).join('')}</table></div>`}
function egri(g){const P=g.u.filter(x=>x.h!=null).map(x=>x.p),E=720,Y=150,x=p=>40+(p-5)/90*(E-60),bin=Array(18).fill(0);P.forEach(p=>bin[Math.max(0,Math.min(17,Math.floor((p-5)/5)))]++);const m=Math.max(...bin,P.length*5*.0266);
let d='';for(let p=5;p<=95;p+=1){const v=P.length*5*Math.exp(-((p-50)**2)/450)/(15*Math.sqrt(2*Math.PI));d+=(d?'L':'M')+x(p)+' '+(Y-20-v/m*(Y-40))}
return `<svg viewBox="0 0 ${E} ${Y}" role="img" aria-label="Takım içi puan dağılımı ve normal eğri">${bin.map((b,i)=>`<rect x="${x(5+i*5)+1}" width="${(E-60)/18-2}" y="${Y-20-b/m*(Y-40)}" height="${b/m*(Y-40)}" fill="var(--v)" opacity=".55"/>`).join('')}<path d="${d}" fill="none" stroke="var(--n)" stroke-width="2"/>${[20,35,50,65,80].map(p=>`<text x="${x(p)}" y="${Y-5}" font-size="11" text-anchor="middle" fill="var(--s)">${p}</text>`).join('')}</svg>`}
let sec=0;function ciz(){const g=V.g[sec];$('sec').innerHTML=V.g.map((x,i)=>`<button data-g="${i}" aria-pressed="${i==sec}">${x.a}</button>`).join('');const R=['',null,x=>res(x.r,x.a)],bs=x=>x.t!='bina';
const birim=[R,['Birim','a',x=>k(x.a)+`<br><small>${k(({agir:'ağır araç',hafif:'hafif araç',hava:'uçak'})[x.t]||x.t)}${x.c?`, can ${n(x.c)}`:''}${x.gl?`, gelir ${x.gl}/sn`:''}</small>`],['Fiyat','f',x=>n(x.f)+(x.f0!=x.f?`<br><small>önce ${n(x.f0)}</small>`:''),'r'],['ETKİ','e',x=>x.e.toLocaleString('tr')+(x.tip=='destek'?'<br><small>varsayım</small>':''),'r'],['Puan','p',x=>x.p==null?'':x.p.toLocaleString('tr')+(x.h!=null?`<br><small>hedef ${x.h.toLocaleString('tr')}</small>`:''),'r'],['Avantaj',null,x=>`<span class="ar">${k(x.g)}</span>`],['Dezavantaj',null,x=>`<span class="ek">${k(x.z)}</span>`],['Öneri','o',x=>k(x.o)]];
const gel=[R,['Geliştirme','a',x=>k(x.a)+`<br><small>${k(x.ne)}</small>`],['Bedel','b',x=>n(x.b)+`<br><small>${x.n}</small>`,'r'],['ETKİ','e',x=>x.e.toLocaleString('tr'),'r'],['Ücret düşünce','net',x=>x.net.toLocaleString('tr'),'r'],['Avantaj',null,x=>`<span class="ar">${k(x.ar)||'yetenek'}</span>`],['Dezavantaj',null,x=>`<span class="ek">${k(x.ek)||'tanımlı değil'}</span>`]];
const o=g.u.filter(x=>x.o&&x.h!=null).sort((a,b)=>Math.abs(b.p-b.h)-Math.abs(a.p-a.h)).slice(0,6);
$('ic').innerHTML=`<h2>${g.a}: takım içi dağılım</h2><p>Çubuklar savaş birimlerinin puanı, eğri istenen normal dağılımdır. Uyum ${g.nd.toLocaleString('tr')} (1 tam uyum).</p>${egri(g)}<h2>Öneriler</h2>${o.length?`<ul>${o.map(x=>`<li><b>${k(x.a)}</b> (puan ${x.p.toLocaleString('tr')}, hedef ${x.h.toLocaleString('tr')}): ${k(x.o)}`).join('')}</ul>`:'<p>Belirgin sapan birim yok.</p>'}<h2>Birimler</h2>${tab('b',birim,g.u.filter(bs))}<h2>Binalar</h2>${tab('y',birim,g.u.filter(x=>!bs(x)))}<h2>Geliştirmeler</h2><p class="s">ETKİ, bütün orduya katkısıdır; ücreti ordudan eksilince kalan yandaki sütundadır.</p>${tab('l',gel,g.l)}`}
document.onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.g)sec=+b.dataset.g;else if(b.dataset.t){const q=sr[b.dataset.t];sr[b.dataset.t]=[b.dataset.a,q&&q[0]==b.dataset.a?-q[1]:1]}ciz()};ciz()</script></html>'''.replace('__V__', V)
open(CIK, 'w', encoding='utf8').write(H); eks = sorted(x for x in istenen if x and x.lower() not in res)
open(os.path.join(os.path.dirname(os.path.abspath(CIK)), 'resim-listesi.txt'), 'w').write('\n'.join(sorted(x for x in istenen if x)) + '\n'); print(f'{len(G)} general, {len(istenen)} resim adi, {len(res)} gomulu, {len(eks)} bekliyor; {len(H) // 1024} KB')
