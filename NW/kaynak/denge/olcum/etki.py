#!/usr/bin/env python3
"""ETKI degeri (istek.md son madde). NW_RUN=<kurulu Run> python3 -B etki.py <cikti.json> [--olcek olcek.json] [--olcek-yaz olcek.json]
   Takim ETKI'si: baslangicta 0. 30 dakikada (2700 oyun sn, %150 hiz) kazanilan butun paranin en verimli kullanimiyla uretilebilen toplam = TAVAN.
     para   = 10.000 + ikmal geliri (en cok 60.000) + bitmeyen gelir (5.000 kr yatirim) - 12.000 altyapi
     TAVAN  = ordu (%85) + savunma (%15) + super silah vuruslari; gelistirmeler ancak ordu toplamini artiriyorsa alinir
   Birim ETKI'si: o birimin tek basina kattigi savas gucu (puan.py G, rol agirlikli); toplanabilir. Yalniz 1 olcek: ilk kurulumun takim ortalamasi 10.000.
   Puan (0-100 arasi gosterge): 50 + 15 x (takim icindeki verim sapmasi). Kirpilmaz: 100'e yigilma olmaz."""
import sys, os, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puan import *
T30, ALTYAPI, KASA, IKMAL_TAVAN, YATIRIM = 2700.0, 12000.0, 10000.0, 60000.0, 5000.0
def gelirler(s, own=frozenset()):
    bir = iki = 0.0; kay = (None, None)
    for n in units[s]:
        t = D.things[n]
        for mod in ('chinookaiupdate', 'supplytruckaiupdate', 'workeraiupdate'):
            k = sayi(t, mod, 'maxboxes')
            if not k: continue
            f = F(t, own); g = 0
            for d in (250, 500):
                T = sayi(t, mod, 'supplycenteractiondelay') / 1000 + k * sayi(t, mod, 'supplywarehouseactiondelay') / 1000 + 2 * d / max(f.speed, 1)
                g += (k * 75 + (sayi(t, mod, 'upgradedsupplyboost') if {'upgrade_americasupplylines', 'upgrade_glaworkershoes'} & set(own) else 0)) / T / 2
            mrk = min((D.things[b].cost for b in binalar[s] if 'FS_SUPPLY_CENTER' in D.things[b].kinds and 'FS_FAKE' not in D.things[b].kinds), default=1500); GEL[t.name] = g
            x = g / (t.cost * degis((n,), own).get('cost', 1) + mrk / 4 / (1 if t.cost > 400 else 3)) * 1000
            if x > bir: bir = x; kay = (t.name, kay[1])
    for n in binalar[s]:
        t = D.things[n]; c = t.cost; x = 0
        if 'FS_FAKE' in t.kinds or 'fake' in n: continue          # sahte Black Market para vermez (ActualMoney = No)
        if alan(t, 'autodepositupdate', 'depositamount') and c: q = sayi(t, 'autodepositupdate', 'depositamount') / (sayi(t, 'autodepositupdate', 'deposittiming') / 1000); x = q / c * 1000; GEL[t.name] = q
        if n.endswith('supplydropzone'): x = 6 * 250 / 120 / c * 1000; GEL[t.name] = 12.5
        if alan(t, 'internethackcontain', 'slots'):
            for h in units[s]:
                w = D.things[h]; a = sayi(w, 'hackinternetaiupdate', 'regularcashamount')
                if a: y = sayi(t, 'internethackcontain', 'slots'); q = a / (sayi(w, 'hackinternetaiupdate', 'cashupdatedelayfast') / 1000); GEL[w.name] = q; x = y * q / (c + y * w.cost) * 1000
        if x > iki: iki = x; kay = (kay[0], t.name)
    return bir, iki, kay
GEL = {}; KODLU = set()
def para30(s, own=frozenset()):
    b, i, _ = gelirler(s, own); return KASA + min(IKMAL_TAVAN, b * 4 * (T30 - 200)) + max(0, i * YATIRIM / 1000 * (T30 - 800) - YATIRIM) - ALTYAPI
def super30(s):
    """(ETKI kredisi, bedel): atis basina degeri 4000 kr'lik yikim olcegi"""
    b = (0, 0)
    for n in binalar[s]:
        t = D.things[n]
        if 'FS_SUPERWEAPON' in t.kinds:
            for k, (h, r, d) in SUPER.items():
                if k in n:
                    v = 4000 * (h / 4000) ** .5 * (r / 100) ** .5 * int((T30 - 900) / d) * .5         # yarisi bosa gider (varsayim)
                    if v - t.cost > b[0] - b[1]: b = (v, t.cost)
    return b
def ordu30(s, own, M, O, h=None):
    c = sum(upg[u]['bedel'] for u in own) if h is None else h; sv, sb = super30(s); K = max(0, M - c - sb)
    return .85 * K * ordu(s, own, O), .15 * K * savunma(s, own, O), sv * VO[0]
VO = [200.0]       # ortalama verim: super silah kredisini ETKI'ye cevirir (olcekte yazilir)
def en_iyi(s, O, M):
    own = frozenset(); en = sum(ordu30(s, own, M, O)); aday = etkili(s, O); al = []
    while True:
        b = None
        for u in aday:
            if u in own or upg[u]['gerek'] and upg[u]['gerek'] not in own: continue
            # zincirin sonuna kadar bak: ilk kademe tek basina az kazandirabilir
            z = [u]
            while True:
                nx = [v for v in SONRAKI.get(z[-1], []) if v in aday]
                if not nx: break
                z.append(nx[0])
            for i in range(1, len(z) + 1):
                q = own | set(z[:i]); v = sum(ordu30(s, q, M, O))
                if v > en * 1.001 and (b is None or v > b[0]): b = (v, q, z[:i])
        if not b: return own, en, al
        en, own = b[0], b[1]; al += b[2]
def olcek_kur():
    d = olcek_yap(); O = Olcek(d); VO[0] = st.mean(ordu(s, frozenset(), O) for s in SIRA); d['verim'] = VO[0]
    d['carpan'] = 10000 / st.mean(en_iyi(s, O, para30(s))[1] for s in SIRA); return d
AD = re.compile(r'^(AFG|AirF|Lazr|SupW|Tank|Infa|Nuke|Chem|Demo|Slth)_'); yalin = lambda n: AD.sub('', n)
def metinler():
    M = {}
    for p in ('Data/Patch.str', 'Data/Turkish/Generals.str'):
        e = None; g = []
        for l in (Path(RUN) / p).read_text(encoding='utf-8-sig').replace('\r', '').split('\n'):
            t = l.strip()
            if e is None:
                if t and not t.startswith('//'): e, g = t.lower(), []
            elif t == 'END': M[e] = ' '.join(g).strip().strip('"'); e = None
            else: g.append(t)
    return M
def ingilizce(n):
    x = re.sub(r'^(America|China|GLA|Turkiye)(Infantry|Vehicle|Tank|Jet)?', '', yalin(n)); return re.sub(r'(?<=[a-z0-9])(?=[A-Z])', ' ', x) or n
# istek.md'de parantez icindeki kodlar yalniz bizim referansimiz: gorunen metinde gecemez (SOZLESME, 28 Aralik)
KOD = re.compile(r'\b(F-?(14|16|18|22)|YF-? ?2[23]|SR-71|M1128|M551|M88A2|BMP-1|Type 86|H-6|B-?1|B-?52|B-?2)\b')
def kodsuz(x):
    ref = {'BMP-1': 'Hafif Tank', 'Type 86': 'Hafif Tank', 'F-16': 'Viper'}
    return ref.get(x, re.sub(r'\s+', ' ', KOD.sub('', x)).strip() or x)
def tablo(O, c):
    M = metinler(); R = {}; KODLU.clear()
    dug = {}
    for b in [q for cs in D.command_sets.values() for q in cs]:
        if b.get('upgrade'): dug.setdefault(b['upgrade'][0].lower(), b)
    for s in SIRA:
        P = para30(s); own, top, al = en_iyi(s, O, P); a, sa, su = ordu30(s, own, P, O); b, i, kay = gelirler(s); oge = []
        gor = set(); ort = []
        for n in units[s] + binalar[s]:
            t = D.things[n]; g = govde(t)
            if t.cost <= 0 or g.health() <= 0 or n.startswith('fake') or '_fake' in n or t.name in gor: continue
            gor.add(t.name); bina = 'STRUCTURE' in t.kinds; r, p = etki(s, t, frozenset(), O); v = genel_e(r) if not bina else .65 * (r['piyade'] * .3 + r['hafif'] * .3 + r['agir'] * .4) + .35 * r['hava']
            F1 = p['fiyat'] + SN_KR * p['sure']; ad = M.get((t.display or '').lower()); ad = re.sub(r'&', '', ad) if ad and bina else ingilizce(t.name) if not ad else re.sub('&', '', ad)
            if KOD.search(ad): KODLU.add(f'{t.name}: {ad}')
            e = dict(id=t.name, ad=kodsuz(ad), tur='bina' if bina else sinif(g), fiyat=round(p['fiyat']), sure=round(p['sure'], 1), can=round(p['can']) if p['can'] < 90000 else None, hiz=round(p['hiz']), menzil=round(p['menzil']), resim=(t.f.get('buttonimage') or t.f.get('selectportrait') or [''])[0], per={k: round(x) for k, x in r.items()})
            if v > 0: e.update(etki=round(v * F1 * c, 1), verim=v, tip='savas'); ort.append((e, v, bina))
            elif t.name in GEL: e.update(etki=round((GEL[t.name] * 900 - p['fiyat']) * VO[0] * c, 1), tip='ekonomi', gelir=round(GEL[t.name], 1))
            else: e.update(etki=round(F1 * VO[0] * c, 1), tip='destek')
            oge.append(e)
        # takim ici dagilim: yalniz savas birimleri (kahraman haric), ln verim
        S = [(e, math.log(v)) for e, v, bina in ort if not bina and not any(k.lower() in e['id'].lower() for k in KAHRAMAN)]
        mu, sd = st.mean(x for _, x in S), st.pstdev([x for _, x in S]) or 1; S.sort(key=lambda x: x[1]); N = st.NormalDist(); q = [N.inv_cdf((k + .5) / len(S)) for k in range(len(S))]
        z = [(x - mu) / sd for _, x in S]; nd = sum(x * y for x, y in zip(z, q)) / math.sqrt(sum(x * x for x in z) * sum(y * y for y in q))
        for (e, x), qq in zip(S, q): e['puan'] = round(50 + 15 * (x - mu) / sd, 1); e['hedef'] = round(50 + 15 * qq, 1); e['oneri'] = 100 * (math.exp(x - (mu + sd * qq)) - 1)
        for e, v, bina in ort:
            if 'puan' not in e: e['puan'] = round(50 + 15 * (math.log(v) - mu) / sd, 1)
        gel = []; A0 = {t.name: genel_e(etki(s, t, frozenset(), O)[0]) for t in ordular[s]}
        for u in sorted(research[s]):
            x = upg.get(u)
            if not x or x['bedel'] <= 0 and not x['mod'] or 'fakecommandset' in u or 'realcommandset' in u or 'becomereal' in u: continue
            zn = zincir(u); q = {}
            for t in ordular[s]:
                y = genel_e(etki(s, t, zn, O)[0]) / A0[t.name] - 1 if A0[t.name] else 0
                if abs(y) > .002: q[t.name] = round(100 * y, 1)
            net = sum(ordu30(s, zn, P, O)) - sum(ordu30(s, frozenset(), P, O)); bk = sum(upg[w]['bedel'] for w in zn); brut = sum(ordu30(s, zn, P, O, 0)) - sum(ordu30(s, frozenset(), P, O, 0)); bt = dug.get(u, {})
            ozet = M.get((bt.get('descriptlabel') or [''])[0].lower(), ''); ad = M.get((bt.get('textlabel') or [x['etiket'] or ''])[0].lower()) or M.get((x['etiket'] or '').lower()) or x['ad']
            if KOD.search(ozet + ad): KODLU.add(f"{x['ad']}: {ad} / {ozet[:60]}")
            gel.append(dict(id=x['ad'], ad=kodsuz(re.sub('&', '', ad)), bedel=round(x['bedel']), tip=x['tip'], duzey=x['duzey'], resim=x['resim'] or (bt.get('buttonimage') or [''])[0], ozet=re.sub(r'  +', ' ', KOD.sub('', ozet)), birim=q, etki=round(brut * c, 1), net=round(net * c, 1), secilen=u in own,
                            mod=[(len(h), d) for h, d in x['mod']]))
        R[s] = dict(para=round(P), tavan=round(top * c), ordu=round(a * c), savunma=round(sa * c), super=round(su * c), alinan=[upg[u]['ad'] for u in al], ikmal=kay[0], gelir=kay[1], normal=round(nd, 3), sapma_ln=round(sd, 3), ogeler=oge, gelistirmeler=gel)
    o = st.mean(R[s]['tavan'] for s in R)
    for s in R: R[s]['sapma'] = round(100 * (R[s]['tavan'] / o - 1), 1)
    return R
if __name__ == '__main__':
    A = sys.argv
    if '--olcek' in A: d = json.load(open(A[A.index('--olcek') + 1])); VO[0] = d['verim']
    else: d = olcek_kur()
    if '--olcek-yaz' in A: json.dump(d, open(A[A.index('--olcek-yaz') + 1], 'w'))
    R = tablo(Olcek(d), d['carpan']); json.dump(R, open(A[1], 'w', encoding='utf8'), ensure_ascii=False)
    print('%-26s %7s %7s %7s %7s %7s %7s | normal' % ('takim', 'para', 'ordu', 'savunma', 'super', 'TAVAN', 'sapma'))
    for s in SIRA: r = R[s]; print('%-26s %7d %7d %7d %7d %7d %+6.1f%% | %.3f %s' % (s, r['para'], r['ordu'], r['savunma'], r['super'], r['tavan'], r['sapma'], r['normal'], r['alinan']))
    if KODLU: print('GORUNEN METINDE REFERANS KODU:', *sorted(KODLU), sep='\n   ')
    eks = sorted({g['id'] for r in R.values() for g in r['gelistirmeler'] if not any(v < 0 and k not in ('cost', 'buildtime') or v > 0 and k in ('cost', 'buildtime') for _, m in g['mod'] for k, v in m.items())})
    print('UnitModifier dezavantaji olmayan gelistirme:', len(eks), *eks)
