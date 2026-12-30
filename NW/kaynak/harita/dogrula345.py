"""Görev 3-5 denetimi:  python3 dogrula345.py <çıktı> <Run> [ortak.str ...]
dogrula.denetle + bayrak/sayaç/betik/durum adları, yapılarla birlikte yol erişimi, yerleşim çakışması, devriye döngüsü, betik benzetimi."""
import math, os, re, sys
sys.dont_write_bytecode = True
import numpy as np
import dogrula_temel as d, nwharita as n, dekor, dekor_olcu
import etiketler345
from mapfmt import read_map
from scriptdefs import PT
from scriptdefs import KOD
dekor.EK_OLCU.update(dekor_olcu.OLCU)
d.YARICAP.update({'AmericaInfantryPathfinder': 10})
BIRIM = re.compile(r'Infantry|Vehicle|(?<!Fuel)Tank|Dozer')
DURUM = set(re.findall(r'"(\w+)"', open(KOD + '/GameEngine/Source/Common/System/ObjectStatusTypes.cpp', encoding='latin1').read()))

def benzet(betikler, son=60000):
    """dogrula.zaman_cizelgesi'nin sayaç, bayrak, NAMED_KILL ve yinelenen betik bilen hâli. Mühendis kapıda, oyuncu birimi depoda değil sayılır."""
    betikler = __import__('mapfmt').zorlukta(betikler)
    say, geri, bay, olu, olay, yazi = {}, set(), {}, set(), [], []; durum = {b['name']: [bool(b['active']), 0] for b in betikler}; ph = 0
    for f in range(son):
        adim = (ph + 150 + 99) // 100 - (ph + 99) // 100; ph = (ph + 150) % 100
        for k in geri: say[k] = max(-1, say[k] - adim)
        def dogru(c):
            v = [q[1] for q in c[2]]; s = v[0][2] if v else ''
            if c[1] == 'COUNTER':
                x = say.get(s, 0); return {0: x < v[2][0], 1: x <= v[2][0], 2: x == v[2][0], 3: x >= v[2][0], 4: x > v[2][0], 5: x != v[2][0]}[v[1][0]]
            return {'CONDITION_TRUE': lambda: True, 'TIMER_EXPIRED': lambda: s in geri and say[s] < 1, 'FLAG': lambda: bool(bay.get(s, 0)) == bool(v[1][0]),
                    'TEAM_DESTROYED': lambda: s in olu, 'NAMED_DESTROYED': lambda: s in olu, 'NAMED_INSIDE_AREA': lambda: s.startswith('Muhendis'),
                    'NAMED_OWNED_BY_PLAYER': lambda: True}.get(c[1], lambda: False)()
        for b in betikler:
            du = durum[b['name']]
            if not du[0] or f < du[1]: continue
            if b['delay']: du[1] = f + b['delay'] * 20
            if not any(all(dogru(c) for c in o) for o in b['ors']): continue
            if b['oneshot']: du[0] = False
            olay.append((f, b['name']))
            for _, ad, ps in b['act']:
                v = [q[1] for q in ps]; s = v[0][2] if v else ''
                if ad == 'SET_MILLISECOND_TIMER': say[s] = math.ceil(v[1][1] * 30 - 1e-4); geri.add(s)
                elif ad == 'SET_COUNTER': say[s] = v[1][0]
                elif ad == 'INCREMENT_COUNTER': say[v[1][2]] = say.get(v[1][2], 0) + v[0][0]
                elif ad == 'DECREMENT_COUNTER': say[v[1][2]] = say.get(v[1][2], 0) - v[0][0]
                elif ad == 'SET_FLAG': bay[s] = v[1][0]
                elif ad in ('TEAM_KILL', 'NAMED_KILL'): olu.add(s)
                elif ad == 'SHOW_MILITARY_CAPTION': yazi.append((f, s))
                elif ad in ('VICTORY', 'DEFEAT'): return olay, yazi, ad, say
    return olay, yazi, None, say

def kapi_benzet(betikler, senaryo, son=60000):
    """Görev 3'ün mühendis döngüsü: her mühendis 'kapi' | 'uzak' | 'olu'. senaryo: {kare: [(ad, durum)]}; betiğin yarattığı ya da
    yürüttüğü mühendis YOL karede kapıya varır. Dönen: (zafer karesi ya da None, olaylar)"""
    betikler = __import__('mapfmt').zorlukta(betikler)
    YOL, say, geri, bay, olay, ph = 900, {}, set(), {}, [], 0
    m = {'Muhendis_1': 'kapi', 'Muhendis_2': 'kapi'}; varis = {}; durum = {b['name']: [bool(b['active']) and not b['name'].startswith('Test_'), 0] for b in betikler}
    for f in range(son):
        adim = (ph + 150 + 99) // 100 - (ph + 99) // 100; ph = (ph + 150) % 100
        for k in geri: say[k] = max(-1, say[k] - adim)
        for ad, d in senaryo.get(f, []): m[ad] = d; varis.pop(ad, None)
        for ad in [a for a, t in varis.items() if f >= t]: del varis[ad]; m[ad] = 'kapi'
        def dogru(c):
            v = [q[1] for q in c[2]]; s = v[0][2] if v else ''
            if c[1] == 'COUNTER': x = say.get(s, 0); return {1: x <= v[2][0], 3: x >= v[2][0]}[v[1][0]]
            return {'CONDITION_TRUE': lambda: True, 'TIMER_EXPIRED': lambda: s in geri and say[s] < 1, 'FLAG': lambda: bool(bay.get(s, 0)) == bool(v[1][0]),
                    'NAMED_DESTROYED': lambda: m.get(s) == 'olu', 'NAMED_NOT_DESTROYED': lambda: m.get(s, 'olu') != 'olu', 'NAMED_INSIDE_AREA': lambda: m.get(s) == 'kapi'}.get(c[1], lambda: False)()
        for b in betikler:
            du = durum[b['name']]
            if not du[0] or f < du[1]: continue
            if b['delay']: du[1] = f + b['delay'] * 20
            if not any(all(map(dogru, o)) for o in b['ors']): continue
            if b['oneshot']: du[0] = False
            if b['name'] != 'Muhendis_Kapida': olay.append((f, b['name']))
            for _, ad, ps in b['act']:
                v = [q[1] for q in ps]; s = v[0][2] if v else ''
                if ad == 'SET_MILLISECOND_TIMER': say[s] = math.ceil(v[1][1] * 30 - 1e-4); geri.add(s)
                elif ad == 'SET_COUNTER': say[s] = v[1][0]
                elif ad == 'INCREMENT_COUNTER': say[v[1][2]] = say.get(v[1][2], 0) + v[0][0]
                elif ad == 'SET_FLAG': bay[s] = v[1][0]
                elif ad == 'CREATE_NAMED_ON_TEAM_AT_WAYPOINT' and m[s] == 'olu': m[s] = 'uzak'
                elif ad == 'MOVE_NAMED_UNIT_TO' and m.get(s) == 'uzak': varis.setdefault(s, f + YOL)
                elif ad == 'VICTORY': return f, olay
    return None, olay
def kapi_senaryolari():
    """Oyuncunun ya da düşmanın üretebileceği her mühendis durumu, ilerleme sürerken, tek tek ve art arda"""
    D = ('uzak', 'olu'); r = {}
    for a in (*D, 'kapi'):
        for b in (*D, 'kapi'):
            r['1=%s 2=%s' % (a, b)] = {4000: [('Muhendis_1', a), ('Muhendis_2', b)]}
            r['aralıklı 1=%s 2=%s' % (a, b)] = {4000: [('Muhendis_1', a)], 4700: [('Muhendis_2', b)], 9000: [('Muhendis_1', b)], 9900: [('Muhendis_2', a)]}
    r['yedek yoldayken öteki ölür'] = {4000: [('Muhendis_1', 'olu')], 5300: [('Muhendis_2', 'olu')], 7000: [('Muhendis_1', 'olu'), ('Muhendis_2', 'olu')]}
    r['ikisi ölür, ekip gelince biri ölür'] = {4000: [('Muhendis_1', 'olu'), ('Muhendis_2', 'olu')], 5000: [('Muhendis_1', 'olu')], 5100: [('Muhendis_2', 'uzak')]}
    return r

def ek_denetim(yol, h):
    hata, m = [], read_map(open(yol, 'rb').read()); O, sl = m['ObjectsList'][1], m['SidesList'][1]
    bet = [b for l in sl['scripts'] for _, b in l]; pr = [{k: v for k, _, v in o['props']} for o in O]
    ps = lambda L, tip: {q[1][2] for x in L for q in x[2] if q[0] == PT[tip]}
    A = [a for b in bet for a in b['act']]; C = [c for b in bet for o in b['ors'] for c in o]
    kur = {a[2][0][1][2] for a in A if a[1] in ('SET_MILLISECOND_TIMER', 'SET_COUNTER')}
    hata += [('sayaç kurulmuyor', x) for x in ps(A, 'COUNTER') | ps(C, 'COUNTER') if x not in kur]
    fl = {a[2][0][1][2] for a in A if a[1] == 'SET_FLAG'}; hata += [('bayrak kurulmuyor', x) for x in ps(C, 'FLAG') if x not in fl]
    hata += [('durum adı', x) for x in ps(C, 'OBJECT_STATUS') if x not in DURUM]
    takim = {v for t in sl['teams'] for k, _, v in t if k == 'teamName'}
    hata += [('sahip takım yok', o['name'], q['originalOwner']) for o, q in zip(O, pr) if q.get('originalOwner') not in takim]
    # zaman sayacı koşulla dolar ama aynı ad hem sayaç hem süre olmasın
    ortak = {a[2][0][1][2] for a in A if a[1] == 'SET_COUNTER'} & {a[2][0][1][2] for a in A if a[1] == 'SET_MILLISECOND_TIMER'}
    if ortak: hata.append(('sayaç/süre çakışması', ortak))
    # yerleşim: birim yapıya, uçuruma; yapı yapıya binmesin
    eng = dekor.engel_hucreleri([o for o in O], n.PW, n.PH); gec = n.gecilmez_maske(h.hgt)
    for o, q in zip(O, pr):
        i, j = int(o['x'] // 10), int(o['y'] // 10); ad = q.get('objectName') or q.get('waypointName') or o['name']
        if BIRIM.search(o['name']) and 'Hanger' not in o['name'] and not o['name'].startswith('*') and (eng[j, i] or gec[j, i]): hata.append(('birim engelde', ad))
    yapi = [(o, q) for o, q in zip(O, pr) if o['name'] in dekor.EK_OLCU and o['name'] != 'FuelTank' or dekor.KATALOG.get(o['name'], (0, 0, ''))[2] == 'yapi']
    for a in range(len(yapi)):
        o = yapi[a][0]; rx, ry = (dekor.EK_OLCU.get(o['name']) or dekor.KATALOG[o['name']][:2]); X, Y = dekor._ayak(o['x'], o['y'], o['angle'], rx, ry)
        i, j = (X // 10).astype(int), (Y // 10).astype(int); ic = (i >= 0) & (i < 80) & (j >= 0) & (j < 160)
        if not ic.all() or gec[j[ic], i[ic]].any(): hata.append(('yapı uçurumda/dışarıda', o['name'], yapi[a][1].get('objectName')))
        z = n.zemin(h.hgt, X, Y)
        if o['name'] in dekor.EK_OLCU and z.max() - z.min() > 4: hata.append(('görev yapısı eğimli zeminde', o['name'], round(float(z.max() - z.min()), 1)))
        for b in range(a + 1, len(yapi)):
            p = yapi[b][0]; sx, sy = (dekor.EK_OLCU.get(p['name']) or dekor.KATALOG[p['name']][:2]); c, s = math.cos(-p['angle']), math.sin(-p['angle'])
            u, v = (X - p['x']) * c - (Y - p['y']) * s, (X - p['x']) * s + (Y - p['y']) * c
            if ((abs(u) <= sx) & (abs(v) <= sy)).any(): hata.append(('yapılar iç içe', o['name'], p['name']))
    if len(O) > n.NESNE_SINIR: hata.append(('nesne sayısı', len(O)))
    # yollar (yapı + uçurum engelleri; yarıçap 1 hücre)
    wp = {q['waypointName']: (o['x'], o['y']) for o, q in zip(O, pr) if 'waypointName' in q}; bas = wp['Player_1_Start']; cift = []
    for ad, hedef in h.dalga_hedef.items(): cift.append(('doğuş ' + ad, wp['Dogus_' + ad], hedef))
    for ad, hedef in getattr(h, 'oyuncu_hedef', {}).items(): cift.append(('oyuncu ' + ad, bas, hedef))
    cift += [('tim ' + w, bas, q) for w, q in wp.items() if w.startswith('Tim_')]
    hata += [('YOL YOK', x) for x in dekor.yol_denetimi(h.hgt, O, cift)]
    tam = eng | gec
    for w, (x, y) in wp.items():
        if w.startswith(('Yol_', 'Devriye_', 'Dogus_', 'Player_', 'Muhendis_')) and tam[max(0, int(y // 10) - 1):int(y // 10) + 2, max(0, int(x // 10) - 1):int(x // 10) + 2].any(): hata.append(('waypoint engelde', w))
    # tetik alanı ilgili noktayı en az 20 birim payla içersin
    al = {t['name']: [f(q[i] for q in t['pts']) for i in (0, 1) for f in (min, max)] for t in m['PolygonTriggers'][1]}
    icinde = lambda a, w: al[a][0] + 20 <= wp[w][0] <= al[a][1] - 20 and al[a][2] + 20 <= wp[w][1] <= al[a][3] - 20
    beklenen = [('Kapi_Alani', w) for w in ('Tim_Muh1', 'Tim_Muh2') if w in wp] + [('Depo_%s' % w[-1], w) for w in wp if w.startswith('Waypoint_Fuel_Depot')] + \
               ([('Ana_Cadde', 'Yol_Kuzey_01'), ('Gar_Caddesi', 'Devriye_B_%02d' % (len([w for w in wp if w.startswith('Devriye_B')]) // 2 + 2))] if 'Ana_Cadde' in al else [])
    hata += [('alan noktayı içermiyor', x) for x in beklenen if not icinde(*x)]
    # dalga/devriye doğrultusunda engel
    kim = {q['waypointID']: q['waypointName'] for q in pr if 'waypointID' in q}; bag = {}
    for a, b in m['WaypointsList'][1]:
        a, b = kim[a], kim[b]; bag[a] = b
        for t in np.linspace(0, 1, 30):
            x, y = wp[a][0] + (wp[b][0] - wp[a][0]) * t, wp[a][1] + (wp[b][1] - wp[a][1]) * t
            if tam[int(y // 10), int(x // 10)]: hata.append(('yol çizgisinde engel', a, b)); break
    for x in [w for w in wp if re.match(r'Devriye_\w_01$', w)]:
        z, k = bag[x], 1
        while z != x and k < 99: z, k = bag[z], k + 1
        if k != sum(w.startswith(x[:-2]) for w in wp): hata.append(('devriye döngüsü kopuk', x))
    return hata, bet, len(cift)

if __name__ == '__main__':
    import tempfile, uret345
    cikti, run = sys.argv[1:3]; EA = d.ea_adlari(run); ek = {}
    for y in sys.argv[3:]: ek.update(d.str_oku(y))
    import arazi; EA['Object'] |= arazi.yol_adlari(run)
    EA['Object'] |= {'NW_InsaYasagi%d' % k for k in n.YASAK_BOY}
    from dogrula import insa_orani                          # kutular + yapılar + arazi
    haritalar = uret345.main(tempfile.mkdtemp()); kotu = 0
    for kok in ('haritalar', 'test-haritalar'):
        for ad in sorted(os.listdir(os.path.join(cikti, kok))):
            yol = os.path.join(cikti, kok, ad, ad + '.map'); h = haritalar[ad.removesuffix('_T')]
            t, bilgi, bet, hgt = d.denetle(yol, EA, {k: v for k, v in ek.items() if k.startswith('MAP:NW_')})
            assert (hgt == h.hgt).all(), 'çıktı eski: yeniden üret'
            t = [x for x in t if not (isinstance(x, tuple) and len(x) == 3 and x[1] == 'COUNTER')]
            t2, bet, yol_say = ek_denetim(yol, h); t += t2; kotu += len(t)
            print('==', kok, ad, 'HATA %d' % len(t) if t else 'TAMAM'); print(*['   ' + str(x) for x in t[:25]], sep='\n')
            print('  ', {k: v for k, v in bilgi.items() if k != 'yollar'}, 'yol çifti', yol_say, bilgi['yollar'])
            if not h.kisit: print('   inşa sınırı yok (üretim yok)')
            else:
                for k, v in insa_orani(yol).items():
                    print('   inşa', k, v); kotu += v['kapali_bolgede']; assert v['kapali_bolgede'] == 0 and v['acik_bolgede'] > 0, k
            olay, yazi, son, say = benzet(bet); ilgi = [(f, a) for f, a in olay if re.match(r'(Dalga\d\d|Acilis\d|Zafer\d|Depo_\d_Al|Batarya_\d_Sustu|Nisanci_\d|Victory|Yuzde|Yakit_Uy|Salvo|Defeat)', a)]
            print('   benzetim', son, ' '.join('%s=%d' % (a, f) for f, a in ilgi))
            if ad.startswith('Kosovo03'):
                sn = {k: kapi_benzet(bet, s)[0] for k, s in kapi_senaryolari().items()}; kilit = [k for k, f in sn.items() if f is None]; kotu += len(kilit)
                print('   mühendis senaryosu %d, zafer kareleri %d-%d' % (len(sn), min(f or 0 for f in sn.values()), max(f or 0 for f in sn.values())), 'HATA KİLİTLENME %s' % kilit if kilit else 'kilitlenme yok')
            for (f, a), (g, b) in zip(yazi, yazi[1:]):
                if g - f < 20 * n.yazi_araligi(a) - 2: print('   yazı üst üste', a, b, g - f, '<', round(20 * n.yazi_araligi(a)))
    sys.exit(bool(kotu))
