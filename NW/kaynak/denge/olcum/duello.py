"""Kucuk duello benzetimi: esit para, tek boyutlu yaklasma, dagitik atis. Olculmus oyun duellolariyla karsilastirma (plan 53-54, test/sonuc/ozet.txt).
   OLCMEZ: arazi, donus, mermi yolu, iskalama, hedef secimi, geri cekilme. python3 -B duello.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puan import *
def atis(b0, f, b, can, zirh, k, uzak):
    """bu uzaklikta en iyi silah: (atis hasari, atis arasi kare, sarjor, doldurma, menzil)"""
    en = None
    for sl in um.WEAPON_SLOTS:
        if not f.weapons.get(sl) or sl in getattr(b0, 'elle', ()): continue
        w = D.weapons[f.weapons[sl]]; p = um.shot_pattern(w, b, D.armors, zirh, can, f.bonus, D.global_bonus, ('PLAYER_UPGRADE',) if w['name'] in f.projectiles else ())
        if not p or w['damage'] >= INTIHAR: continue
        h = (p.damage if w['damage'] >= 1 else 0) + (birak(w, zirh, k, ()) if k != 'hava' and w['anti_ground'] else 0)
        if h <= 0: continue
        T = ((p.clip - 1) * p.delay + p.reload) / p.clip if p.clip else p.delay
        q = (h / max(T, 1), h, max(p.delay, 1), p.clip, max(p.reload, 1), w['range'], w['reload_type'] == 'RETURN_TO_BASE')
        if en is None or q[0] > en[0]: en = q
    return en
def duello(a, n, b, m, uzak=485., own=(frozenset(), frozenset()), sn=95, dagit=1, yavas=1.0, tepki=0):
    """-> (kalan a, toplam can a, kalan b, toplam can b)"""
    T = [D.things[a.lower()], D.things[b.lower()]]; B = [govde(t) for t in T]; f = [F(B[i], own[i]) for i in (0, 1)]; S = [sinif(x) for x in B]
    A = [atis(B[i], f[i], B[1 - i], f[1 - i].health, f[1 - i].armor, S[1 - i], uzak) for i in (0, 1)]
    can = [[f[0].health] * n, [f[1].health] * m]; bek = [[0.0] * n, [0.0] * m]; sar = [[A[i][3] if A[i] else 0] * len(can[i]) for i in (0, 1)]; d = uzak; t = 0
    while t < sn * GS and any(x > 0 for x in can[0]) and any(x > 0 for x in can[1]):
        vur = []
        for i in (0, 1):
            if not A[i]: continue
            if d > A[i][5]: d -= f[i].speed * yavas / GS; continue
            c = [j for j, x in enumerate(can[1 - i]) if x > 0]
            for j, x in enumerate(can[i]):
                if x <= 0: continue
                if bek[i][j] > 0: bek[i][j] -= 1; continue
                if A[i][6] and sar[i][j] < 0: continue
                vur.append((1 - i, c[(j // dagit) % len(c)], A[i][1])); sar[i][j] -= 1; bek[i][j] = A[i][2] - 1
                if A[i][3] and sar[i][j] <= 0: sar[i][j] = -1 if A[i][6] else A[i][3]; bek[i][j] = A[i][4] - 1
        for i, j, h in vur: can[i][j] -= h
        t += 1
    return [sum(x > 0 for x in c) for c in can] + [round(sum(max(x, 0) for x in c)) for c in can] + [t / GS]
# olculen: (kalan a, kalan b) son sayim; kaynak: test/sonuc/ozet.txt gnd*/u6d*
OLCULEN = [('Slth_GLATankBMP1', 4, 'ChinaTankBattleMaster', 3, 3, 0), ('Slth_GLATankBMP1', 4, 'GLATankScorpion', 4, 2, 0), ('Infa_ChinaTankType86', 3, 'GLATankScorpion', 4, 0, 1),
 ('Lazr_AmericaVehicleRailgun', 4, 'ChinaTankOverlord', 3, 0, 1), ('Lazr_AmericaVehicleRailgun', 3, 'AmericaTankCrusader', 4, 0, 1), ('AmericaTankPaladin', 4, 'AmericaTankCrusader', 4, 2, 0),
 ('AmericaTankPaladin', 4, 'AmericaVehicleTomahawk', 3, 3, 0), ('AirF_AmericaTankSheridan', 4, 'AmericaVehicleHumvee', 4, 4, 0), ('AirF_AmericaTankSheridan', 4, 'AmericaTankCrusader', 3, 0, 2),
 ('AmericaTankAvenger', 2, 'AmericaVehicleComancheCobra', 3, 2, 0), ('AmericaTankAvenger', 2, 'ChinaJetMIG', 4, 0, 2)]
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); O = Olcek(d); ok = 0
    for a, n, b, m, x, y in OLCULEN:
        ka, kb, ca, cb, t = duello(a, n, b, m); yon = lambda p, q: (p > q) - (p < q); s = yon(x, y) == yon(ka, kb); ok += s
        print('%-28s %d x %-28s %d  olculen %d-%d  benzetim %d-%d (%d/%d can, %.0f sn) %s' % (a, n, b, m, x, y, ka, kb, ca, cb, t, 'tuttu' if s else 'TUTMADI'))
    print(ok, '/', len(OLCULEN))
