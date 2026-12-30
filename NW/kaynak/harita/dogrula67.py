"""Görev 6-7 denetimi:  python3 -B dogrula67.py <çıktı> <Run>   dogrula.py'yi genişletir (sayaç, bayrak, alan ve bina benzetimi; yol erişimi)."""
import math, os, re, sys
import etiketler67, dogrula_temel67 as d, gorev_kosova06 as g6, gorev_kosova07 as g7
import nwharita as n, dekor
import arazi
d.YARICAP.update(AmericaVehicleComanche=20, ChinaJetMIG=14, GLAVehicleScudLauncher=14, Tank_ChinaTankBattleMaster=13)
dekor.EK_OLCU.update(AmericaPatriotBattery=(12, 12), AmericaFireBase=(26, 26))
KIY = [lambda a, b: a < b, lambda a, b: a <= b, lambda a, b: a == b, lambda a, b: a >= b, lambda a, b: a > b, lambda a, b: a != b]
def benzet(betikler, wp, alanlar, son=60000, olenler=(), yikim=None, insaat=(0, 0)):
    """Betik motorunun kaba benzetimi. insaat: [ilk, son) kareleri arasında yarım yapı var. olenler: {kare: ad}; yikim: {kare: tepe wp adı} (Patriot kaybı)"""
    betikler = __import__('mapfmt').zorlukta(betikler)
    say, zam, bay, dolu, olu, pat, olay, para = {}, set(), set(), set(), set(), set(), [], 0; faz = 0; canli = set()
    durum = {b['name']: [bool(b['active']), 0] for b in betikler}; olenler = dict(olenler); yikim = dict(yikim or {}); var = {'SiloMilo': 0}
    ic = lambda al: sum(1 for w in pat if al[0] <= wp[w][0] <= al[1] and al[2] <= wp[w][1] <= al[3])
    for f in range(son):
        adim = (faz + 150 + 99) // 100 - (faz + 99) // 100; faz = (faz + 150) % 100
        for k in zam: say[k] = max(-1, say[k] - adim)
        if f in olenler: olu.add(olenler[f]); olay.append((f, 'ÖLDÜ ' + olenler[f]))
        if f in yikim: pat.discard(yikim[f]); olay.append((f, 'YIKILDI ' + yikim[f]))
        for b in betikler:
            s = durum[b['name']]
            if not s[0] or f < s[1]: continue
            if b['delay']: s[1] = f + b['delay'] * 20
            def dogru(c):
                a, p = c[1], [q[1] for q in c[2]]
                if a == 'CONDITION_TRUE': return True
                if a == 'TIMER_EXPIRED': return p[0][2] in zam and say[p[0][2]] < 1
                if a == 'FLAG': return (p[0][2] in bay) == bool(p[1][0])
                if a == 'COUNTER': return KIY[p[1][0]](say.get(p[0][2], 0), p[2][0])
                if a == 'TEAM_DESTROYED': return p[0][2] in dolu
                if a == 'NAMED_DESTROYED': return p[0][2] in olu
                if a == 'NAMED_OWNED_BY_PLAYER': return True
                if a == 'PLAYER_HAS_COMPARISON_UNIT_TYPE_IN_TRIGGER_AREA': return KIY[p[1][0]](ic(alanlar[p[4][2]]), p[2][0])
                if a == 'TEAM_SOME_HAVE_OBJECT_STATUS': return insaat[0] <= f < insaat[1]
                if a in ('TEAM_INSIDE_AREA_PARTIALLY', 'UNIT_HEALTH', 'TEAM_OUTSIDE_AREA_ENTIRELY'): return False
                if a == 'TEAM_HAS_UNITS': return p[0][2] in canli and p[0][2] not in dolu
                raise KeyError(a)
            ok = any(all(dogru(c) for c in o) for o in b['ors'])
            for _, ad, ps in (b['act'] if ok else b['actf']):
                p = [q[1] for q in ps]
                if ad == 'SET_MILLISECOND_TIMER': say[p[0][2]] = math.ceil(p[1][1] * 30 - 1e-4); zam.add(p[0][2])
                elif ad == 'STOP_TIMER': zam.discard(p[0][2])
                elif ad == 'SET_COUNTER': say[p[0][2]] = p[1][0]
                elif ad == 'INCREMENT_COUNTER': say[p[1][2]] = say.get(p[1][2], 0) + p[0][0]
                elif ad == 'DECREMENT_COUNTER': say[p[1][2]] = say.get(p[1][2], 0) - p[0][0]
                elif ad == 'SET_FLAG': (bay.add if p[1][0] else bay.discard)(p[0][2])
                elif ad == 'CREATE_REINFORCEMENT_TEAM': canli.add(p[0][2])
                elif ad == 'TEAM_KILL': dolu.add(p[0][2]); olu |= {'SiloMilo'} if p[0][2] == 'Dalga15_Milo' else set()
                elif ad == 'CREATE_UNNAMED_ON_TEAM_AT_WAYPOINT': pat.add(p[2][2])
                elif ad == 'PLAYER_GIVE_MONEY': para += p[1][0]
                elif ad in ('VICTORY', 'DEFEAT'): olay.append((f, ad)); return olay, para
            if ok:
                if b['oneshot']: s[0] = False
                if b['name'] not in ('Ikmal', 'Insaat_Durumu'): olay.append((f, b['name']))
    return olay, para
def altyazi_araligi(betikler, olay):
    """art arda telsiz yazıları: önceki okunmadan yenisi gelenler (kare)"""
    sozler = {b['name']: [p[0][1][2] for _, a, p in b['act'] if a == 'SHOW_MILITARY_CAPTION'] for b in betikler}; r = []; once = None
    for f, ad in olay:
        for e in sozler.get(ad, []):
            if once and f - once[0] < n.yazi_araligi(once[1]) * 20 - 3: r.append((ad, f, 'önceki', once[1], round((f - once[0]) / 20, 1), 'gerek', round(n.yazi_araligi(once[1]), 1)))
            once = (f, e)
    return r
def main(cikti, run):
    EA = d.ea_adlari(run); EA['Object'] |= arazi.yol_adlari(run); kotu = 0; ek = {k: v for k, v in d.str_oku(os.path.join(cikti, 'ortak-ek.str')).items()}
    dd, oo = d.big_list(os.path.join(run, 'INIZH.big')); hep = '\n'.join(dd[a:a + s].decode('latin1') for k, (a, s) in oo.items() if k.lower().endswith('.ini'))
    guc = set(re.findall(r'^SpecialPower\s+(\S+)', hep, re.M)); silah = set(re.findall(r'^Weapon\s+(\S+)', hep, re.M))
    for g in (g6, g7):
        for kok, t in (('haritalar', ''), ('test-haritalar', '_T')):
            yol = os.path.join(cikti, kok, g.AD + t, g.AD + t + '.map'); hata, bilgi, b, hgt = d.denetle(yol, EA, {k: v for k, v in ek.items() if k.startswith('MAP:')})
            ham = d.read_map(open(yol, 'rb').read()); nes = ham['ObjectsList'][1]
            wp = {dict((k, v) for k, _, v in o['props']).get('waypointName'): (o['x'], o['y']) for o in nes}
            al = {p['name']: (min(q[0] for q in p['pts']), max(q[0] for q in p['pts']), min(q[1] for q in p['pts']), max(q[1] for q in p['pts'])) for p in ham['PolygonTriggers'][1]}
            # dogrula.py yalnız zamanlayıcıyı ve haritadaki adlı nesneyi tanır: betikle kurulan sayaç ve betikle doğan adlı birim tanımlıdır
            kurulu = {('COUNTER', p[0][1][2]) for s in b for _, a, p in s['act'] if a == 'SET_COUNTER'} | {('UNIT', p[0][1][2]) for s in b for _, a, p in s['act'] if a == 'CREATE_NAMED_ON_TEAM_AT_WAYPOINT'}
            hata = [x for x in hata if not (isinstance(x, tuple) and len(x) == 3 and isinstance(x[2], str) and x[1:] in kurulu)]
            # hava birimleri dağ üstünde doğabilir: doğuş/yol denetimi yalnız kara takımları için yeniden yapılır
            hata = [x for x in hata if x[0] not in ('doğuş', 'yolu olmayan birim', 'dekor sayısı')] + ([('nesne sınırı', len(nes))] if len(nes) > n.NESNE_SINIR else []); hgt2 = hgt; kara = []
            gec = n.gecilmez_maske(hgt) | dekor.engel_hucreleri(nes)
            for t2 in ham['SidesList'][1]['teams']:
                t2 = {x: z for x, _, z in t2}
                if not t2.get('teamHome') or t2['teamHome'].startswith('Hava_'): continue
                x0, y0 = wp[t2['teamHome']]
                for i in range(1, 8):
                    u = t2['teamUnitType%d' % i]
                    if u == '<none>': continue
                    for j in range(t2['teamUnitMaxCount%d' % i]):
                        x = x0 + 2.25 * j * d.YARICAP[u]; kara.append((t2['teamName'] + '/' + u, (x, y0), (400, 435) if g is g7 else (400, 895)))
                        if not (0 <= x < 800 and 0 <= y0 < 1600) or gec[int(y0 // 10), int(x // 10)]: hata.append(('doğuş', kara[-1]))
                    y0 += 2 * d.YARICAP[u]
            hata += [('yolsuz kara birimi', x) for x in dekor.yol_denetimi(hgt, nes, kara, 0)]
            oran = d.insa_orani(yol); print('   inşa', oran); hata += [('yasak bölgede inşa', k) for k, v in oran.items() if v['kapali_bolgede']]
            for s in b:
                for _, a, ps in s['act']:
                    for q in ps:
                        if q[0] == d.PT['SPECIAL_POWER'] and q[1][2] not in guc: hata.append(('güç yok', q[1][2]))
            ini = open(os.path.join(os.path.dirname(yol), 'map.ini')).read()
            hata += [('silah yok', w) for w in re.findall(r'Weapon\s*=\s*PRIMARY\s+(\S+)', ini) if w not in silah]
            if re.search(r'^GameData', ini, re.M): hata.append('map.ini GameData')
            tn = [dict((k, v) for k, _, v in x) for x in ham['SidesList'][1]['teams']]
            say = lambda pre: sum(x.get('teamUnitMaxCount%d' % i, 0) for x in tn if x['teamName'].startswith(pre) for i in range(1, 8))
            # yol erişimi: arazi + yapı + çit; hedefler tepe/üs
            bx = (400, 435) if g is g7 else (400, 895)
            cift = [(w, wp[w], bx) for w in wp if w and w.startswith('Dogus_')]
            if g is g6: cift += [('Tepe %d' % i, (350, 900), wp['Waypoint_Hill_%d' % i]) for i in range(1, 11)]
            y = dekor.yol_denetimi(hgt, nes, cift); hata += [('yol yok', x) for x in y]
            print('==', g.AD + t, 'HATA' if hata else 'TAMAM', *hata, sep='\n   ' if hata else ' '); kotu += len(hata)
            print('  ', bilgi, '| düşman birimi', say('Dalga'), '| yol çifti', len(cift))
            olay, para = benzet(b, wp, al); aa = altyazi_araligi(b, olay)
            sec = [(f, a) for f, a in olay if re.match(r'(Dalga|Acilis|Zafer|Tepe_|Kalkan|Victory|VICTORY|DEFEAT|Nato|Milo\d|Yaklasti)', a)]
            print('   kareler:', ' '.join('%s=%d' % (a, f) for f, a in sec)); print('   erken altyazı:', aa)
            if t and not any(a == 'VICTORY' for _, a in olay): print('   HATA zafer yok'); kotu += 1
            if not t: # yenilgi yolu
                for ad in ('NW_Karargah', 'Mehmet') if g is g7 else ('NW_Karargah',):
                    o2, _ = benzet(b, wp, al, 8000, {5000: ad}); print('   yenilgi', ad, [x for x in o2 if 'DEFEAT' in x[1] or 'Defeat' in x[1]])
                    if not any(a == 'DEFEAT' for _, a in o2): print('   HATA yenilgi yok'); kotu += 1
            elif g is g6:
                kf = next(f for f, a in olay if a == 'Kalkan_Basla'); o2, _ = benzet(b, wp, al, kf + 3000, {}, {kf + 100: 'Waypoint_Hill_4'})
                print('   kalkan delinince:', [x for x in o2 if x[0] >= kf and re.match('Kalkan|Tepe|YIK|VIC', x[1])])
                if any(a == 'VICTORY' for _, a in o2): print('   HATA eksik tepeyle zafer'); kotu += 1
                o2, _ = benzet(b, wp, al, kf + 6000, insaat=(kf - 500, 10 ** 9)); print('   unutulan temelle:', [x for x in o2 if re.match('Kalkan|Insaat|VIC', x[1])])
                if not any(a == 'VICTORY' for _, a in o2): print('   HATA unutulan temel ilanı kilitliyor'); kotu += 1
    print('TOPLAM HATA', kotu); return kotu
if __name__ == '__main__': sys.exit(bool(main(*sys.argv[1:3])))
