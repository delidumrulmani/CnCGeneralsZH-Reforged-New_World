"""Üretilen haritaları geri okuyup denetler:  python3 dogrula.py <harita klasörü> <Run klasörü> [ortak.str ...]
<Run>: INIZH.big'in bulunduğu klasör (yalnız adlar okunur)."""
import math, os, re, sys
import numpy as np
from bigtool import big_list
from mapfmt import read_map, write_map
import nwharita as n
from scriptdefs import A, C, PT
from arazi import yol_adlari                       # KATALOG'u da genişletir
from dekor import KATALOG, engel_hucreleri, yol_denetimi

def ea_adlari(run):
    d, o = big_list(os.path.join(run, 'INIZH.big')); r = {}
    for ad, (a, s) in o.items():
        if not ad.lower().endswith('.ini'): continue
        for m in re.finditer(r'^(Object|ObjectReskin|Science|CommandButton|CommandSet|Terrain)\s+(\S+)', d[a:a + s].decode('latin1'), re.M):
            r.setdefault('Object' if m[1] == 'ObjectReskin' else m[1], set()).add(m[2])
    r['Yol'] = yol_adlari(run); return r
def str_oku(yol):
    t = open(yol, encoding='utf-8').read()
    return dict(re.findall(r'^([A-Z]+:\S+)\s*\n"([^"]*)"\s*\nEND', t.replace('\r\n', '\n'), re.M))
YARICAP = {'GLAInfantryRebel': 10, 'GLAInfantryTunnelDefender': 10, 'AmericaVehicleHumvee': 14, 'AmericaTankCrusader': 15,
           'GLAVehicleRocketBuggy': 13, 'ChinaVehicleTroopCrawler': 22, 'ChinaTankBattleMaster': 13, 'GLAVehicleTechnical': 15}

def zaman_cizelgesi(betikler, son=40000):
    """ScriptEngine: %150 hızda kare başına 1 ya da 2 (ort. 1,5) 30 Hz adımı; sayaç < 1 olunca dolar."""
    betikler = __import__('mapfmt').zorlukta(betikler)
    sayac, bayrak, dolu, olay = {}, set(), set(), []
    durum = {b['name']: dict(aktif=bool(b['active']), deger=0) for b in betikler}; phase = 0
    for f in range(son):
        adim = (phase + 150 + 99) // 100 - (phase + 99) // 100; phase = (phase + 150) % 100
        for k in sayac: sayac[k] = max(-1, sayac[k] - adim)
        for b in betikler:
            d = durum[b['name']]
            if not d['aktif'] or f < d['deger']: continue
            if b['delay']: d['deger'] = f + b['delay'] * 20
            def dogru(c):
                p = c[2][0][1][2] if c[2] else ''
                return {'CONDITION_TRUE': lambda: True, 'TIMER_EXPIRED': lambda: sayac.get(p, 1) < 1,
                        'FLAG': lambda: p in bayrak, 'TEAM_DESTROYED': lambda: p in dolu}.get(c[1], lambda: False)()
            if not any(all(dogru(c) for c in o) for o in b['ors']): continue
            d['aktif'] = False
            for _, ad, ps in b['act']:
                if ad == 'SET_MILLISECOND_TIMER': sayac[ps[0][1][2]] = math.ceil(ps[1][1][1] * 30 - 1e-4)
                elif ad == 'SET_FLAG': bayrak.add(ps[0][1][2])
                elif ad == 'TEAM_KILL': dolu.add(ps[0][1][2])
                elif ad == 'VICTORY': olay.append((f, b['name'])); return olay
            olay.append((f, b['name']))
    return olay

def denetle(yol, EA, ek_str):
    hata = []; ham = open(yol, 'rb').read(); m = read_map(ham)
    if write_map(m) != ham: hata.append('geri yazım farklı')
    ad = os.path.basename(yol)[:-4]; kl = os.path.dirname(yol)
    hgt = np.frombuffer(m['HeightMapData'][1]['data'], np.uint8).reshape(n.H, n.W)
    nesneler, sl = m['ObjectsList'][1], m['SidesList'][1]
    pr = [{k: v for k, _, v in o['props']} for o in nesneler]
    wp = {p['waypointName']: (o['x'], o['y']) for o, p in zip(nesneler, pr) if 'waypointName' in p}
    adli = {p['objectName'] for p in pr if 'objectName' in p}
    takim = {dict((k, v) for k, _, v in t)['teamName']: {k: v for k, _, v in t} for t in sl['teams']}
    alan = {p['name'] for p in m['PolygonTriggers'][1]}
    etiket = str_oku(os.path.join(kl, 'map.str'))
    for k, v in ek_str.items(): assert etiket.get(k, v) == v, k
    taraf = {v for s in sl['sides'] for k, _, v in s['dict'] if k == 'playerName'}
    # betikler
    betikler = [b for l in sl['scripts'] for _, b in l]; ns = 0; kullanilan = set(); etk = set()
    kurulan = {a[2][0][1][2] for b in betikler for a in b['act'] if a[1] == 'SET_MILLISECOND_TIMER'}
    if len({b['name'] for b in betikler}) != len(betikler): hata.append('yinelenen betik adı')
    for b in betikler:
        for grup, T in ((b['act'] + b['actf'], A), ([c for o in b['ors'] for c in o], C)):
            for en, nm, ps in grup:
                ns += 1; t = T.get(nm)
                if not t or t['enum'] != en or t['params'] != [p[0] for p in ps]: hata.append(('uyumsuz', nm)); continue
                kullanilan.add(nm)
                if nm == 'CAMERA_ENABLE_SLAVE_MODE':       # metin parametresi etiket değil: kare nesnesi + kemik
                    if ps[0][1][2] not in adli or ps[1][1][2] != 'KAMERA': hata.append((b['name'], 'kare nesnesi yok', ps[0][1][2]))
                    continue
                for tip, p in zip(t['pnames'], ps):
                    s = p[1][2]
                    ok = {'TEAM': s in takim, 'UNIT': s in adli, 'WAYPOINT': s in wp, 'TRIGGER_AREA': s in alan, 'SIDE': s in taraf,
                          'OBJECT_TYPE': s in EA['Object'], 'SCIENCE': s in EA['Science'], 'COMMAND_BUTTON': s in EA['CommandButton'],
                          'COUNTER': s in kurulan, 'LOCALIZED_TEXT': s in etiket, 'TEXT_STRING': s in etiket,
                          'WAYPOINT_PATH': any(p2.get('waypointPathLabel1') == s for p2 in pr)}.get(tip, True)
                    if tip in ('LOCALIZED_TEXT', 'TEXT_STRING') or s.startswith('MAP:'):
                        etk.add(s); ok = s in etiket
                    if not ok: hata.append((b['name'], tip, s))
    dw = dict((k, v) for k, _, v in m['WorldInfo'][1]); etk.add(dw['mapName'])
    ini = open(os.path.join(kl, 'map.ini'), encoding='ascii').read()
    etk |= set(re.findall(r'MAP:\w+', ini))
    for e in etk:
        if e not in etiket: hata.append(('etiket yok', e))
    for tur, x in re.findall(r'^(Object|CommandSet)\s+(\S+)', ini, re.M):
        if x not in EA[tur] and not x.startswith('NW_'): hata.append(('map.ini', tur, x))
    if re.search(r'^GameData', ini, re.M): hata.append('map.ini GameData bloğu: harita adını siler, harita yüklenmez')
    yeni_nesne = set(re.findall(r'^Object\s+(NW_\S+)', ini, re.M))
    if 'InitialCameraPosition' not in wp: hata.append('InitialCameraPosition yok')
    # nesne ve birim adları
    yol = [o for o in nesneler if o['flags'] & 6]
    hata += [('Roads.ini adı yok', o['name']) for o in yol if o['name'] not in EA['Yol']]
    for a, b in zip(nesneler, nesneler[1:] + [dict(flags=0, name='')]):              # her POINT1'i aynı türden POINT2 izler (W3DRoadBuffer::addMapObjects)
        if bool(a['flags'] & 2) != bool(b['flags'] & 4) or (a['flags'] & 2 and a['name'] != b['name']): hata.append(('yol çifti bozuk', a['name']))
    tipler = {o['name'] for o in nesneler if not o['name'].startswith('*') and not o['flags'] & 6}
    birim = {t.get('teamUnitType%d' % i) for t in takim.values() for i in range(1, 8)} - {None, '<none>'}
    hata += [('EA verisinde yok', x) for x in tipler | birim if x not in EA['Object'] | yeni_nesne]
    yasak = {x for x in tipler | birim if re.search('Tomahawk|Avenger|Paladin|Marauder|Quad|Scorpion|Inferno|Overlord', x)}
    if yasak: hata.append(('yasak birim', yasak))
    # yollar
    engel = engel_hucreleri(nesneler, n.PW, n.PH); gec = n.gecilmez_maske(hgt) | engel; ic = lambda x, y: 0 <= x < 800 and 0 <= y < 1600
    hedef = next(o for o, p in zip(nesneler, pr) if p.get('objectName') in ('Okul',)) if 'Okul' in adli else next(o for o, p in zip(nesneler, pr) if p.get('objectName') == 'NW_Karargah')
    # yol parçaları hedef yapının içinde biter: orada yalnız uçurum + dekor sayılır; görev yapıları yol_denetimi'nde
    gec_d = n.gecilmez_maske(hgt) | engel_hucreleri([o for o in nesneler if o['name'] in KATALOG], n.PW, n.PH)
    kimlik = {p['waypointID']: p['waypointName'] for p in pr if 'waypointID' in p}
    for x in wp:
        if x.startswith(('Yol_', 'Dogus_', 'Tim_', 'Initial', 'Player_1', 'Waypoint_')) and not ic(*wp[x]): hata.append(('alan dışı', x))
    bagli = {kimlik[a]: kimlik[b] for a, b in m['WaypointsList'][1]}; yollar = {}
    for x in wp:
        if x.startswith('Yol_') and x.endswith('_01'):
            z, uz, kotu = x, 0, 0; say = 1
            while z in bagli:
                p, q = wp[z], wp[bagli[z]]; uz += math.dist(p, q)
                for t in np.linspace(0, 1, 40):
                    px, py = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                    kotu += bool(gec_d[max(0, int(py // 10) - 1):int(py // 10) + 2, max(0, int(px // 10) - 1):int(px // 10) + 2].any())
                z = bagli[z]; say += 1
            toplam = sum(1 for w in wp if w.startswith(x[:-2]))
            if say != toplam or kotu: hata.append(('yol', x, say, toplam, kotu))
            yollar[x[4:-3]] = '%d nokta, %.0f birim, 3 hücre genişlikte engel %d' % (say, uz, kotu)
    # doğuş düzeni (doCreateReinforcements: j*2,25*R doğuya, satır başına 2R kuzeye)
    tasma = []; cift = []
    for tn, t in takim.items():
        if not t.get('teamHome'): continue
        x0, y = wp[t['teamHome']]
        for i in range(1, 8):
            u = t['teamUnitType%d' % i]
            if u == '<none>': continue
            for j in range(t['teamUnitMaxCount%d' % i]):
                x = x0 + 2.25 * j * YARICAP[u]
                if not ic(x, y): tasma.append((tn, u, 'alan dışı'))
                elif gec[int(y // 10), int(x // 10)]: tasma.append((tn, u, 'uçurum'))
                cift.append((tn + '/' + u, (x, y), (hedef['x'], hedef['y']), 0 if YARICAP[u] <= 10 else 1))
            y += 2 * YARICAP[u]
    yolsuz = []
    for r in (0, 1): yolsuz += yol_denetimi(hgt, nesneler, [c[:3] for c in cift if c[3] == r], r)
    if tasma: hata.append(('doğuş', len(tasma), tasma[:4]))
    if yolsuz: hata.append(('yolu olmayan birim', len(yolsuz), yolsuz[:4]))
    dek = [o for o in nesneler if o['name'] in KATALOG and not o['name'].startswith(('Tree', 'Bush'))]
    bitki = sum(o['name'].startswith(('Tree', 'Bush')) for o in nesneler)
    if len(nesneler) > n.NESNE_SINIR: hata.append(('nesne sayısı', len(nesneler)))
    tekil = all(t['teamIsSingleton'] for t in takim.values())
    return hata, dict(betik=len(betikler), eylem_kosul=ns, tur=len(kullanilan), etiket=len(etk), nesne=len(nesneler), yollar=yollar,
                      dogus='%d birim, taşan %d, yolsuz %d' % (len(cift), len(tasma), len(yolsuz)), dekor=len(dek), bitki=bitki, yol_nesnesi=len(yol), kamera=wp.get('InitialCameraPosition'), tekil_takim=tekil), betikler, hgt

def insa_orani(yol):
    """Kurulabilir merkez oranı (10 birimlik ızgara, 8 açı; yasak kutuları, yapılar ve arazi birlikte)"""
    m = read_map(open(yol, 'rb').read()); hgt = np.frombuffer(m['HeightMapData'][1]['data'], np.uint8).reshape(n.H, n.W); obj = m['ObjectsList'][1]
    kutu = np.zeros((n.PH, n.PW), bool)
    for o in obj:
        if o['name'].startswith('NW_InsaYasagi'):
            r = 20 * int(o['name'][13:]); kutu[int(o['y'] - r) // 10:int(o['y'] + r) // 10, int(o['x'] - r) // 10:int(o['x'] + r) // 10] = True
    gx, gy = np.meshgrid(np.arange(5, 800, 10.0), np.arange(5, 1600, 10.0)); kapali = kutu | engel_hucreleri(obj, n.PW, n.PH); r = {}
    for t in n.TABANLAR:
        izin = np.zeros(gx.shape, bool)
        for a in np.arange(8) * math.pi / 8:
            ox, oy = n._ornek(t[2], t[3], 5.0)
            if t[1] == 'daire': k = np.hypot(ox, oy) <= t[2]; ox, oy = ox[k], oy[k]
            x = gx[..., None] + ox * math.cos(a) - oy * math.sin(a); y = gy[..., None] + ox * math.sin(a) + oy * math.cos(a)
            i, j = (x // 10).astype(int), (y // 10).astype(int); ic = (i >= 0) & (i < n.PW) & (j >= 0) & (j < n.PH)
            izin |= n.insa_edilebilir(hgt, t, n.INSA_ESIK, gx, gy, acilar=[a]) & (ic & ~kapali[np.clip(j, 0, n.PH - 1), np.clip(i, 0, n.PW - 1)]).all(-1)
        r[t[0]] = dict(kapali_bolgede=int(izin[kutu].sum()), acik_bolgede=int(izin[~kutu].sum()), acik_hucre=int((~kutu).sum()))
    return r

if __name__ == '__main__':
    kok, run = sys.argv[1:3]; EA = ea_adlari(run); ek = {}
    for y in sys.argv[3:]: ek.update(str_oku(y))
    kotu = 0
    for d in sorted(os.listdir(kok)):
        h, bilgi, b, _ = denetle(os.path.join(kok, d, d + '.map'), EA, {k: v for k, v in ek.items() if k.startswith('MAP:NW_')})
        print('==', d, 'HATA' if h else 'TAMAM', *h, sep='\n   ' if h else ' '); kotu += len(h)
        for k, v in bilgi.items(): print('  ', k, v)
        for k, v in insa_orani(os.path.join(kok, d, d + '.map')).items(): print('   inşa', k, v)
        olay = zaman_cizelgesi(b)
        print('   kareler', ' '.join('%s=%d' % (a, f) for f, a in olay if re.match(r'Dalga\d\d$|Acilis\d|Victory|Zafer', a)))
    sys.exit(bool(kotu))
