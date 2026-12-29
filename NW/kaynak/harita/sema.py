"""Kuşbakışı şema (denetim için, pakete girmez)"""
import os, math
import numpy as np
from PIL import Image, ImageDraw
from nwharita import *
def ciz(h, yol, ad, K=6):
    RENK = {0: (225, 230, 235), 1: (150, 115, 80), 2: (110, 105, 100), 3: (95, 135, 100), 4: (180, 180, 190)}
    tc = h.ctex[B:B + PH, B:B + PW]; hp = (h.hgt.astype(float) * HSCALE)[B:B + PH, B:B + PW]; gy, gx = np.gradient(hp)
    im = np.zeros((PH, PW, 3)); 
    for k, c in RENK.items(): im[tc == k] = c
    im *= np.clip(1 + (-gx - gy) * .05, .5, 1.3)[..., None]; im[gecilmez_maske(h.hgt)] *= .6
    i = Image.fromarray(im.clip(0, 255).astype(np.uint8)[::-1]).resize((PW * K, PH * K), 0); d = ImageDraw.Draw(i)
    p = lambda x, y: (x / CELL * K, (PH - y / CELL) * K)
    try: from dekor import KATALOG, EK_OLCU
    except ImportError: KATALOG, EK_OLCU = {}, {}
    for o in h.objects:
        n = o['name']; x, y, a = o['x'], o['y'], o['angle']
        if n.startswith('*'):
            w = next(v for k, _, v in o['props'] if k == 'waypointName')
            if not w.startswith(('Yol_', 'Tim_')): d.ellipse([*(q - 3 for q in p(x, y)), *(q + 3 for q in p(x, y))], fill=(200, 0, 160)); d.text(p(x + 5, y), w.replace('Waypoint_', ''), fill=(120, 0, 90))
            continue
        if n.startswith(('Tree', 'Bush')): c, r = (40, 100, 50), (3, 3)
        else:
            r = EK_OLCU.get(n) or KATALOG.get(n, (6, 6))[:2]; biz = n.startswith(('America', 'ChinaInf')); c = (40, 80, 210) if biz else (150, 40, 30)
        cs, s = math.cos(a), math.sin(a)
        d.polygon([p(x + u * cs - v * s, y + u * s + v * cs) for u, v in ((-r[0], -r[1]), (r[0], -r[1]), (r[0], r[1]), (-r[0], r[1]))], fill=c)
    for e in h.dalga_yollari.values(): d.line([p((x + .5) * 40, (DH - y - .5) * 40) for x, y in e], fill=(220, 30, 30), width=2)
    os.makedirs(os.path.dirname(yol), exist_ok=True); i.save(yol)
