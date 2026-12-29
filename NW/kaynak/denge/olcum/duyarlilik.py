"""Varsayimlar degisince bant: NW_RUN=.. python3 -B duyarlilik.py <olcek.json> <cikti.json>  (once ve sonra icin ayri ayri, sonra karsilastirilir)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puan import *
import puan as pm
O = Olcek(json.load(open(sys.argv[1]))); K = {}
V = {'temel': {}, 'menzil us 0,3': dict(MENZIL_US=.3), 'menzil us 0,7': dict(MENZIL_US=.7), 'suru hic': dict(SURU_PAYI=0.), 'suru hep': dict(SURU_PAYI=1.), 'ucak sorti payi 0,5': dict(USTE=.5), 'ucak sorti payi 0,15': dict(USTE=.15), 'zaman 0 kr/sn': dict(SN_KR=0.), 'zaman 40 kr/sn': dict(SN_KR=40.)}
for ad, d in V.items():
    e = {k: getattr(pm, k) for k in d}
    for k, v in d.items(): setattr(pm, k, v)
    pm.ORT.clear(); K[ad] = {s: {k: g[k] for k in W_GENEL} for s, g in pm.hesapla(O).items()}
    for k, v in e.items(): setattr(pm, k, v)
json.dump(K, open(sys.argv[2], 'w'))
