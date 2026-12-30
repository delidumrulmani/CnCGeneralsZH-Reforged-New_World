"""Görev 6-7 doğal arazi + yerleşim: plan yerlesim67.py, kütüphane arazi.py."""
import math, os, sys
import numpy as np, arazi, dekor
import nwharita as n
from nwharita import dxy
from yerlesim67 import PLAN
dekor.EK_OLCU.update(AmericaPatriotBattery=(12, 12), AmericaFireBase=(26, 26))
OZET = {}
ANA = {'06': {'Guney': 'TwoLaneOld2Snow', 'Ana_Kuzey': 'TwoLaneOld2Snow', 'Ana_Bati': 'GravelRoadSnow'},
       '07': {'Kuzey': 'TwoLaneOld2Snow', 'Bati': 'DirtRoadSnow', 'Dogu': 'GravelRoadSnow'}}
KOY = ['FarmHouse', 'GermanTownHouse1', 'GermanTownHouse2', 'MogadishuHouse01', 'MogadishuHouse05', 'MogadishuHouse06']
def duzluk(p):
    """sokak ve park çevresi: köy düzlüğü"""
    r = []
    for k in p['cekirdek'] + p['mezra']:
        for (x0, y0), (x1, y1) in zip(k['sokak'][1:-1], k['sokak'][2:]): r.append((min(x0, x1) - 1.6, max(x0, x1) + 2.6, min(y0, y1) - 1.3, max(y0, y1) + 1.8))
        if 'park' in k: x, y = k['park']; r.append((x - 1, x + 2, y - 1, y + 2))
    return r + [(x - .5, x + 1.5, y - .5, y + 1.5) for x, y, _ in p['tekev']] + [(x - 1.2, x + 2.2, y - .8, y + 1.8) for x, y in p['tarla']]
def yerlestir(ar, p):
    """köy alanını kendi yumuşatılmış eğimine indirir (eğim kalır, tümsek gider): evler havada kalmasın"""
    from scipy import ndimage
    D = np.clip(ndimage.gaussian_filter((ar.D > .3).astype(float), 3.5) * 1.35, 0, 1); D[ar.K] = 0; z = ar.h.hgt.astype(float)
    hedef = 62 + .22 * (ndimage.gaussian_filter(z, 8) - 62) + .15 * (z - ndimage.gaussian_filter(z, 3)); ar._yaz_yukseklik(z * (1 - D) + hedef * D)
def sirtla(ar):
    """tepe düzlüklerini doğal sırta oturtur: tepe, ana yoldan uzağa (yan tepeler) ya da kuzey-güney (orta tepeler) uzanan düzensiz bir
    burnun üstünde kalır; yalnız kilitsiz köşeler değişir (düzlük ve patika aynen)"""
    from scipy import ndimage
    h = ar.h; z = h.hgt.astype(float); g = arazi.dalgali(ar.tohum + 40, 9, kivrim=2)
    for x0, x1, y0, y1 in h.tepeler:
        ax, bx, ay, by = x0 * n.S + n.B, (x1 + 1) * n.S + n.B, (n.DH - y1 - 1) * n.S + n.B, (n.DH - y0) * n.S + n.B
        ust = float(z[ay + 1, ax + 1]); dx0, dx1 = ax - ar.XX, ar.XX - bx; dy = np.maximum(np.maximum(ay - ar.YY, ar.YY - by), 0); orta = 7 < (x0 + x1) / 2 < 12
        sol, sag = (1, 1) if orta else ((.42, 1) if x0 < 9 else (1, .42))
        dx = np.maximum(np.maximum(dx0 * sol, dx1 * sag), 0); u = np.hypot(dx, dy * (.6 if orta else .85)) * (.72 + .6 * g)
        z = np.where(ar.K, z, np.maximum(z, ust - 5.2 * np.maximum(u - .6, 0)))
    y = ndimage.gaussian_filter(z, 1.1); ar._yaz_yukseklik(np.where(ar.K, z, y))
def kur(h, no):
    p = PLAN[no]
    for ad, e in h.lane_pts.items():            # kütüphane son iki noktası çakışan yolu harita kenarına uzatmıyor: ucu azıcık ilerlet
        if len(e) % 4 == 1: h.lane_pts[ad] = np.vstack([e, e[-1] + (e[-1] - e[-2])])
    boy = getattr(h, 'RAMPA', 0)
    # yolun kenar payındaki uzantısı: eski dağın yüksekliği kilitlenip kanyon oluşmasın
    YY, XX = np.mgrid[0:n.H, 0:n.W]; X, Y = (XX - n.B) * n.CELL, (YY - n.B) * n.CELL; dis = (Y > n.PH * n.CELL - 40) | (Y < 40) | (X < 40) | (X > n.PW * n.CELL - 40)
    for e in h.lane_pts.values():
        q = arazi.Arazi._kenara_uzat(None, [dxy(*u) for u in e[::4]] + [dxy(*e[-1])])
        m = dis & (arazi.poli_uzaklik(X, Y, q)[0] < 65) & (h.hgt > 61); h.hgt[m] = 61
    if h.tepeler: h.RAMPA = -1                  # yalnız tepe düzlüğü ve patika kilitli: rampanın kalanı doğal sırta karışır
    ar = arazi.Arazi(h, tohum=2000 + int(no), sertlik={'06': .9, '07': 1.05}[no], duzluk=duzluk(p)); h.RAMPA = boy
    if h.tepeler: sirtla(ar)
    yerlestir(ar, p)
    ar.ana_yollar(ANA[no])
    for ad in h.lane_pts:                       # tepe patikaları: tepeden ana yola iner
        if ad.startswith('P'):
            q = [dxy(*u) for u in h.lane_pts[ad][::8]][::-1]
            ar.yol(arazi.ornekle(q, 62), 'DirtRoad2', (False, True), yumusat=False, oy=False)
    for k, ana in [(k, 1) for k in p['cekirdek']] + [(k, 0) for k in p['mezra']]:
        s = [dxy(*u) for u in k['sokak']]; m = s[len(s) // 2]
        if 'park' in k: ar.park(*dxy(*k['park']), 48, .4); ar.meydan(*dxy(k['park'][0] + .4, k['park'][1] - 1.6), 34)
        ar.sokak(s, 'GravelRoadSnow' if ana else 'DirtRoad2', yikik=k['yikik'], dukkan=.25 if ana else 0, evler=KOY, sik=(52, 78) if ana else (62, 105),
                 bosluk=0 if ana else .12, merkez=(*m, 210 if ana else 170), arac=.9 if ana else .5, geri=(2, 9))
    for x, y, a in p['tekev']: ar.ev(*dxy(x, y), a + ar.rng.normal(0, .2), ar._can(.4), str(ar.rng.choice(KOY)))
    for x, y in p['tarla']: ar.tarla(*dxy(x, y), 120, 74, ar.rng.normal(0, .3))
    for x, y in p['enkaz']: ar.serp(arazi.YANIK, *dxy(x, y), 45); ar.serp(arazi.MOLOZ, *dxy(x, y), 40, 2)
    for x, y in p['barikat']: ar.barikat(*dxy(x, y), math.pi / 2)
    for ad in (ANA[no] if no == '07' else ('Guney', 'Ana_Kuzey')): ar.yol_izi(ad, (150, 260), son=.7 if no == '07' else .85)
    if h.tepeler:
        for x0, x1, y0, y1 in h.tepeler:
            cx, cy = dxy((x0 + x1) / 2, (y0 + y1) / 2)
            for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)): h.nesne('RoadCone', cx + 24 * sx, cy + 24 * sy)
    OZET[no] = ar.bitir(); print(no, OZET[no])
DEKOR = {no: (lambda h, no=no: kur(h, no)) for no in PLAN}
def kameralar(no, h):
    wp = {v: (o['x'], o['y']) for o in h.objects for k, _, v in o['props'] if k == 'waypointName'}
    return [wp[k] if isinstance(k, str) else dxy(*k) for k in PLAN[no]['kamera']]
