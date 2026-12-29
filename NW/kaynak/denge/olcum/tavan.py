#!/usr/bin/env python3
"""%30 tavani: her gelistirmenin saniyedeki hasara etkisi (ayni sinifa karsi, once vurabildigi siniflar). NW_RUN=<bedel katmani KURULU OLMAYAN Run> python3 -B tavan.py <olcek.json> <tavan.txt>
   Sadece silah degistiren ve kademelenmeyen gelistirmeler; asan degerler uret_bedel.py'de Damage kismasiyla %30'a iner."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puan import *
O = Olcek(json.load(open(sys.argv[1]))); R = {}; ayr = {}
for s in SIRA:
    A = set(ordular[s]) | {D.things[n] for n in binalar[s]}
    A |= {D.things[a] for t in list(A) for a, _ in yuk(govde(t))}
    for u in research[s]:
        if upg.get(u, {}).get('mod'): continue
        for t in A:
            b = govde(t); o0, o1 = frozenset(), frozenset([u]); f0, f1 = F(b, o0, False), F(b, o1, False); x = w = 0
            for k in SINIF:
                a, c = dps(b, f0, k, O, o0)[0], dps(b, f1, k, O, o1)[0]
                if a > 0: x += W_SINIF[k] * c / a; w += W_SINIF[k]
            if w and x / w > 1.02: ayr.setdefault(upg[u]['ad'], {})[b.name] = round(x / w, 3)
for u, v in ayr.items(): R[u] = max(v.values())
json.dump({u: v for u, v in ayr.items() if R[u] > 1.305}, open(sys.argv[2], 'w'), indent=1)
for u, x in sorted(R.items(), key=lambda x: -x[1]): print('%-40s x%.2f %s' % (u, x, dict(list(ayr[u].items())[:3])))
