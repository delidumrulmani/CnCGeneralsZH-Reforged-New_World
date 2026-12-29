#!/usr/bin/env python3
"""NW/denge/fiyat katmani: uret_fiyat.py <Run (-DengeHaric)> <EA kok> <NW/denge>. Girdi: fiyat.txt (olcum/ayar.py). Birim basina en cok %15.
   denge/turkiyesiz: ayni iki uretici, girdisi -TurkiyeHaric -DengeHaric kurulum, ciktisi NW/denge/turkiyesiz (uret_bedel raporunu <cikti>/../kaynak/denge altina yazar)."""
import sys, os, json
B = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(B, '../../../test')); import db
RUN, EA, CIK = sys.argv[1:4]; D = db.yukle(RUN, EA); J = json.load(open(B + '/fiyat.txt')); s = '; NW/denge: son fiyat ayari (en cok %15). kaynak/denge/uret_fiyat.py uretti; elle duzenlemeyin.\n'
for n, f in J.items():
    if n.startswith('Turkiye') and n not in D.objs: continue      # -TurkiyeHaric kurulumu (denge/turkiyesiz)
    e = float(D.objs[n].g('BuildCost'))
    if abs(f / e - 1) > .1501: raise SystemExit(f'{n}: {e:g} -> {f} siniri asiyor')
    s += f'\nObject {n}                    ; {e:g} -> {f}\n  BuildCost = {f}\nEnd\n'
os.makedirs(CIK + '/fiyat/ini-ek', exist_ok=True); open(CIK + '/fiyat/ini-ek/TalentsReforged.ini', 'w', newline='\n').write(s); print(len(J), 'fiyat')
