#!/usr/bin/env python3
"""Son denge ayari: takimlarin 30 dakikalik ETKI tavanini birbirine yaklastirir; yalniz birim/savunma/ikmal fiyati, birim basina en cok %15, 25 kredilik adim.
   NW_RUN=<bedel katmani kurulu Run> python3 -B ayar.py <olcek.json> <fiyat.txt> [bant % = 6]      kilitliler: kilit.txt
   Esit kazancta, birimi takiminin normal dagilimindaki yerine yaklastiran degisiklik secilir. Sonda gereksiz degisiklikler geri alinir."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from etki import *
d = json.load(open(sys.argv[1])); VO[0] = d['verim']; O = Olcek(d); BANT = float(sys.argv[3]) / 100 if len(sys.argv) > 3 else .06; SINIR = .15
KIL = [re.compile(l.strip()) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kilit.txt'), encoding='utf8') if l.strip() and l[0] != '#']
kilitli = lambda n: any(k.fullmatch(n) for k in KIL)
OWN = {s: en_iyi(s, O, para30(s))[0] for s in SIRA}; top = lambda s: sum(ordu30(s, OWN[s], para30(s), O)) * d['carpan']
TAB = tablo(O, d['carpan']); YER = {(s, e['id']): e.get('hedef', e.get('puan', 50)) - e.get('puan', 50) for s in SIRA for e in TAB[s]['ogeler']}
ADA = {}
for s in SIRA:
    A = [D.things[n] for n in units[s] + binalar[s]]
    ADA[s] = [t for t in A if t.cost > 0 and not kilitli(t.name) and 'fake' not in t.name.lower() and (t in ordular[s] or 'FS_BASE_DEFENSE' in t.kinds or t.name in GEL)]
F0 = {t.name: t.cost for s in SIRA for t in ADA[s]}; T = {s: top(s) for s in SIRA}; B0 = dict(T); dur = set()
def bant(T): o = st.mean(T.values()); return max(abs(x / o - 1) for x in T.values())
for _ in range(800):
    o = st.mean(T.values()); K = [s for s in SIRA if s not in dur and abs(T[s] / o - 1) > BANT]
    if not K: break
    s = max(K, key=lambda s: abs(T[s] / o - 1)); yon = 1 if T[s] > o else -1; b = None
    for t in ADA[s]:
        c = t.cost; y = c + (25 if c < 1500 else 50) * yon
        if abs(y / F0[t.name] - 1) > SINIR + 1e-9: continue
        t.cost = y; v = top(s); t.cost = c; g = (T[s] - v) * yon
        if g <= 1: continue
        g = g / (abs(y - c) / c) * (1.15 if c != F0[t.name] else 1) * (1.25 if YER.get((s, t.name), 0) * yon < 0 else 1)
        if b is None or g > b[0]: b = (g, t, y, v)
    if not b: dur.add(s); print(f'{s}: +-%15 sinirinda hareket kalmadi, {100 * (T[s] / o - 1):+.1f}%'); continue
    b[1].cost = b[2]; T[s] = b[3]
sin = max(BANT, bant(T)) + .001
L = sorted((abs(t.cost / F0[t.name] - 1), t.name, s, t) for s in SIRA for t in ADA[s] if t.cost != F0[t.name])
for _, _, s, t in L:
    c, v = t.cost, T[s]; t.cost = F0[t.name]; T[s] = top(s)
    if bant(T) > sin: t.cost, T[s] = c, v
o0, o = st.mean(B0.values()), st.mean(T.values()); F = {t.name: int(t.cost) for s in SIRA for t in ADA[s] if t.cost != F0[t.name]}
for s in SIRA: print('%-26s %+6.1f%% -> %+5.1f%%  %s' % (s, 100 * (B0[s] / o0 - 1), 100 * (T[s] / o - 1), ' '.join(f'{yalin(t.name)} {F0[t.name]:g}>{t.cost:g}' for t in ADA[s] if t.cost != F0[t.name])))
json.dump(F, open(sys.argv[2], 'w'), indent=1); print(len(F), 'fiyat degisikligi; bant +-%.1f%%' % (100 * bant(T)))
