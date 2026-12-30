#!/usr/bin/env python3
"""NW etki puani. Kurulu paketten (NW_RUN) her genel icin birim, savunma, ekonomi, super silah ve gelistirme puani.
    NW_RUN=<Run> python3 -B puan.py <cikti klasoru> [--olcek <olcek.json>]     olcek yoksa bu kurulumdan yazilir (once/sonra ayni olcekle)
Birim:  E = 100 x G / F        G = karekok(DPS x CAN) x (menzil/150)^0,5 x (hiz/30)^0,2      F = fiyat + 20 x uretim saniyesi
  DPS  hedefi oldurme suresinden (motorun kendi aritmetigi: Tools/Balance/unitmatrix.py), siniftaki butun birimlere karsi ortalama
  CAN  can / butun ordularin silah karisimina karsi ortalama zirh carpani; ucakta yalniz ucagi vurabilen silahlar sayilir
"""
import os, sys, csv, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from veri import *
SINIF = ('piyade', 'hafif', 'agir', 'hava', 'bina')
W_SINIF = {'piyade': .20, 'hafif': .20, 'agir': .30, 'hava': .15, 'bina': .15}
W_GENEL = {'unite': .50, 'gelistirme': .15, 'savunma': .12, 'ekonomi': .15, 'super': .08}
SN_KR, MENZIL_US, HIZ_US, BUTCE = 20.0, 0.5, 0.2, 40000.0
SURU_PAYI = 0.5          # HordeUpdate ek bonusu savasin yarisinda acik sayilir (5 birim yan yana sarti)
USTE = 0.25              # hava ussune donen ucak, sortinin ancak dortte birinde vurulabilir (yaklasik 6 sn / 26 sn)
KAHRAMAN = ('ColonelBurton', 'JarmenKell', 'BlackLotus', 'TurkiyeInfantryCommando')
INTIHAR = 9999.0
def govde(t): return D.things[t.variations[0]] if t.variations else t
def fiyat(t): return D.per_man(t.name, t.cost) if t.cost else 0.0
def sure(t): return t.btime / D.per_order(t.name)
def sinif(b):
    if 'AIRCRAFT' in b.kinds: return 'hava'
    if 'STRUCTURE' in b.kinds: return 'bina'
    if 'INFANTRY' in b.kinds: return 'piyade'
    if 'VEHICLE' in b.kinds: return 'agir' if b.unconditioned('armor') in ('tankarmor', 'dragontankarmor') and b.health() >= 300 else 'hafif'
def alan(t, mod, k):
    return [v for m, fl in t.mods.values() if m == mod for kk, v in fl if kk == k and v]
def yuk(b):
    """icindekiler: dogan ya da hazir gelen askerler [(ad, sayi)]"""
    r = []
    for v in alan(b, 'transportcontain', 'initialpayload'): r.append((v[0].lower(), int(v[1]) if len(v) > 1 else 1))
    if 'SPAWNS_ARE_THE_WEAPONS' in b.kinds or b.name.endswith('NexuS') or 'MOB_NEXUS' in b.kinds:
        ad = [v[0].lower() for v in alan(b, 'spawnbehavior', 'spawntemplatename')]; n = [int(v[0]) for v in alan(b, 'spawnbehavior', 'spawnnumber')]
        if ad and n: r += [(a, n[0] / len(ad)) for a in ad]
    return [(a, n) for a, n in r if a in D.things]
def md(b, own): return degis((b.name.lower(),), frozenset(own)) if own else {}
def F(b, own=frozenset(), suru=True):
    f = um.fighter(D, b, set(own), bool(own), 0); m = md(b, own)
    if m: f = f._replace(health=f.health * m.get('health', 1), speed=f.speed * m.get('speed', 1))
    if suru and any(m == 'hordeupdate' for m, _ in b.mods.values()):
        # surude (HordeUpdate, 5 birim) oldugu kabul edilir; milliyetcilik/fanatizm AIUpdate.cpp:8184-8216
        ek = ['HORDE'] + (['NATIONALISM'] if 'upgrade_nationalism' in own else []) + (['FANATICISM'] if 'upgrade_fanaticism' in own else [])
        f = f._replace(bonus=tuple(dict.fromkeys(f.bonus + tuple(ek))))
    return f
def yaricap(w, s):
    r = w.get('primarydamageradius', 0.0)
    return 1 + min(2.0, r / 20) if s == 'piyade' else 1 + min(1.0, r / 40) if s in ('hafif', 'agir') else 1.0
class Olcek:
    """hedef listesi ve silah karisimi: once kurulumdan alinir, iki olcumde de ayni kalir"""
    def __init__(s, d): s.d = d; s.h = {k: [(D.things[n], can, zirh, ag) for n, can, zirh, ag in v] for k, v in d['hedef'].items()}
def olcek_yap():
    hedef = collections.defaultdict(dict)
    for s in SIRA:
        for n in units[s] + binalar[s]:
            b = govde(D.things[n]); k = sinif(b)
            if not k or b.health() <= 0 or b.health() > 6000 or n.startswith('fake') or '_fake' in n or D.things[n].cost <= 0: continue
            a = (k, b.unconditioned('armor'), b.health()); hedef[k].setdefault(a, [b.name.lower(), b.health(), b.unconditioned('armor'), 0.0]); hedef[k][a][3] += 1
    d = {'hedef': {k: list(v.values()) for k, v in hedef.items()}}
    kar = {0: collections.Counter(), 1: collections.Counter()}
    for s in SIRA:
        for n in units[s]:
            t = D.things[n]; b = govde(t)
            for w in (b.unconditioned('weapon') or {}).values():
                w = D.weapons.get(w or '')
                if not w or not um.DUMMY_DAMAGE <= w['damage'] < INTIHAR or w['type'] in um.NOT_HEALTH_DAMAGE: continue
                per = (w['damage'] * max(w['clip'], 1) / max((max(w['clip'], 1) - 1) * sum(w['delay']) / 2 + max(w['reload'], sum(w['delay']) / 2), 1))
                if w['anti_ground']: kar[0][w['type']] += per ** .5
                if w['anti_air']: kar[1][w['type']] += per ** .5
    for i, k in kar.items(): d['silah%d' % i] = {x: v / sum(k.values()) for x, v in sorted(k.items())}
    n = [t for s in SIRA for t in units[s]]; hv = sum(any(w and D.weapons[w]['anti_air'] and D.weapons[w]['damage'] >= 1 for w in (govde(D.things[t]).unconditioned('weapon') or {}).values()) for t in n)
    d['ucaksavar_payi'] = hv / len(n)
    return d
def birak(w, zirh, k, own):
    """silahin yere biraktigi sey: olunce/patlayinca hasar (bomba) + alan (ates, zehir, isima). Alanda kalis: canli 2 sn, yapi 8 sn (varsayim)"""
    d = 0.0; ar = D.armors[zirh] if zirh else {'DEFAULT': 1.0}
    x = lambda q: q['damage'] * (1.0 if q['type'] in um.UNRESISTED else ar.get(q['type'], ar['DEFAULT'])) if q['type'] not in um.NOT_HEALTH_DAMAGE else 0.0
    for a in {w.get('fireocl'), w.get('projectiledetonationocl')} - {None}:
        for o, n in OCL.get(a.lower(), []):
            o = D.things.get(o.lower())
            if not o: continue
            for m, fl in o.mods.values():
                g = dict(fl)
                if m == 'fireweaponwhendeadbehavior' and not g.get('triggeredby') and g.get('deathweapon'):
                    q = D.weapons.get(g['deathweapon'][0].lower())
                    if q and q['damage'] < INTIHAR: d += n * x(q) * yaricap(q, k)
                if m == 'fireweaponupdate' and g.get('weapon'):
                    q = D.weapons.get(g['weapon'][0].lower())
                    if q and q['damage'] < INTIHAR: d += n * x(q) * (8 if k == 'bina' else 2) * GS / max(sum(q['delay']) / 2, q['reload'], 1)
    m0 = D.things.get(w['projectile'] or '')
    for m, fl in (m0.mods.values() if m0 and own else ()):       # mermiye gelistirmeyle eklenen patlama (zehirli mermi, kara napalm)
        g = dict(fl); T = [u.lower() for u in g.get('triggeredby', [])]
        if m == 'fireweaponwhendeadbehavior' and T and g.get('deathweapon') and (all if g.get('requiresalltriggers', ['no'])[0].lower() == 'yes' else any)(u in own for u in T) and not any(u.lower() in own for u in g.get('conflictswith', [])):
            q = D.weapons.get(g['deathweapon'][0].lower())
            if q and q['damage'] < INTIHAR:
                d += x(q) * yaricap(q, k)
                if q.get('fireocl'): d += birak(dict(fireocl=q['fireocl'], projectile=None), zirh, k, ())
    return d
def oldur(b0, f, b, can, zirh, k, own):
    """surekli catismada bir hedefe dusen kare: (oldurmeye yeten atis) x (sarjor + doldurma ortalamasi); en iyi silah"""
    best = None
    for sl in um.WEAPON_SLOTS:
        if not f.weapons.get(sl) or sl in getattr(b0, 'elle', ()): continue
        w = D.weapons[f.weapons[sl]]
        if w['damage'] >= INTIHAR: continue
        p = um.shot_pattern(w, b, D.armors, zirh, can, f.bonus, D.global_bonus, ('PLAYER_UPGRADE',) if w['name'] in f.projectiles else ())
        if not p: continue
        m = md(b0, own)
        if m:
            q = m.get('rateoffire', 1); c = math.ceil(p.clip * m['clip'] - 1e-6) if m.get('clip') and p.clip else p.clip
            p = p._replace(damage=p.damage * m.get('damage', 1), delay=p.delay / q, reload=p.reload / q, clip=c)
        ek = md(b0, own).get('damage', 1) * birak(w, zirh, k, own) if w['anti_ground'] and k != 'hava' else 0.0
        h = (p.damage if w['damage'] >= um.DUMMY_DAMAGE else 0.0) * yaricap(w, k) + ek
        if h <= 0: continue
        T = ((p.clip - 1) * p.delay + p.reload) / p.clip if p.clip > 0 else p.delay
        n = max(1.0, can / h) if yaricap(w, k) > 1 else max(1, math.ceil(can / h - 1e-4))
        x = n * max(T, 1.0)
        if best is None or x < best[0]: best = (x, w, w['range'] * md(b0, own).get('range', 1))
    return best
ORT = {}
def dps(b, f, k, O, own=frozenset()):
    m0 = tuple(sorted(md(b, own).items()))
    """k sinifina karsi saniyede hasar; yuk askerleriyle"""
    key = (b.name, tuple(sorted((x, y or '') for x, y in f.weapons.items())), f[1:], k, m0)
    if key in ORT: return ORT[key]
    top = ag = 0.0; men = 0.0; menw = 0.0
    for h, can, zirh, a in O.h[k]:
        r = oldur(b, f, h, can, zirh, k, own); ag += a
        if r: v = a * can / (r[0] / GS); top += v; men += v * r[2]; menw += v
    ORT[key] = (top / ag, men / menw if menw else 0.0); return ORT[key]
def dayanma(b, f, O, hava=False):
    kar = O.d['silah1' if hava else 'silah0']; ar = D.armors[f.armor] if f.armor else {'DEFAULT': 1.0}
    c = sum(p * (1.0 if x in um.UNRESISTED else ar.get(x, ar['DEFAULT'])) for x, p in kar.items())
    return f.health / max(c, .02) / (O.d['ucaksavar_payi'] ** .5 if hava else 1.0)
def ek_dayanma(b, own):
    """kendini onarma (10 sn'lik catisma) ve hedef yaniltma fisegi (EvasionRate): (ek can, carpan)"""
    c, x = 0.0, 1.0
    for m, fl in b.mods.values():
        g = dict(fl)
        if not any(u.lower() in own for u in g.get('triggeredby', [])): continue
        if m == 'autohealbehavior' and not g.get('radius'): c += um.real(g['healingamount'][0]) / (um.real(g['healingdelay'][0]) / 1000) * 10
        if m == 'countermeasuresbehavior': x = 1 / (1 - um.percent(g['evasionrate'][0]))
    return c, x
def bedel_x(s, t, own):
    """CostModifierUpgrade: genelin yapilarindaki modul, tetigi alinmissa, KindOf'un HEPSI tutan birime (Player.cpp:5304, isKindOfMulti)"""
    x = 1.0; gor = set()
    for b in binalar[s]:
        for m, fl in D.things[b].mods.values():
            if m != 'costmodifierupgrade': continue
            g = dict(fl)
            if not any(u.lower() in own for u in g.get('triggeredby', [])): continue
            k = (frozenset(g['effectkindof']), g['percentage'][0])
            if k in gor: continue
            gor.add(k)
            if k[0] <= set(t.kinds): x *= 1 + um.percent(k[1])
    return x
def takili(s, b):
    """birim basina satin alinan silahli parca ya da silah: Gatling kulesi, dron, 2. silah -> [(yukseltme kumesi, nesneler, bedel)]"""
    r = [(frozenset(), (), 0.0)]
    for m, fl in b.mods.values():
        g = dict(fl)
        for u in g.get('triggeredby', []):
            u = u.lower()
            if u not in research[s] or upg.get(u, {}).get('tip') != 'OBJECT': continue
            if m == 'objectcreationupgrade' and g.get('upgradeobject'):
                o = [D.things[x.lower()] for x, _ in OCL.get(g['upgradeobject'][0].lower(), []) if x.lower() in D.things]
                o = [x for x in o if any(w and 1 <= D.weapons[w]['damage'] < INTIHAR for w in (x.unconditioned('weapon') or {}).values())]
                if o: r.append((frozenset([u]), tuple(o[:1]), upg[u]['bedel']))
            elif m in ('weaponsetupgrade', 'weaponbonusupgrade'): r.append((frozenset([u]), (), upg[u]['bedel']))
    return r
def ussu(f): return any(w and D.weapons[w]['reload_type'] == 'RETURN_TO_BASE' for w in f.weapons.values())
def etki(s, t, own, O):
    """birim -> ({sinif: E}, parcalar); takilabilir parcalardan her sinif icin en iyisi"""
    b = govde(t); sil = any(w and D.weapons[w]['damage'] < INTIHAR and (D.weapons[w]['damage'] >= 1 or D.weapons[w].get('fireocl')) and D.weapons[w]['type'] not in um.NOT_HEALTH_DAMAGE | {'HAZARD_CLEANUP'} for w in F(b, own).weapons.values())
    V = [etki1(s, t, own | a, O, ek, c) for a, ek, c in (takili(s, b) if sil else takili(s, b)[:1])]
    if not any(V[0][0].values()): return V[0]          # kendi silahi olmayan (tamir, saglik) araca dron savas puani yazdirmaz
    return {k: max(v[0][k] for v in V) for k in V[0][0]}, V[0][1]
def etki1(s, t, own, O, ek=(), ekb=0.0):
    b = govde(t); hd = lambda x: any(m == 'hordeupdate' for m, _ in x.mods.values())
    A = etki2(s, t, own, O, ek, ekb, True)
    if not hd(b) and not any(hd(D.things[a]) for a, _ in yuk(b)): return A
    B = etki2(s, t, own, O, ek, ekb, False); q = SURU_PAYI
    return {k: A[0][k] ** q * B[0][k] ** (1 - q) for k in A[0]}, B[1]
def etki2(s, t, own, O, ek=(), ekb=0.0, suru=True):
    b = govde(t); f = F(b, own, suru); hava = 'AIRCRAFT' in b.kinds; bina = 'STRUCTURE' in b.kinds
    ed = ek_dayanma(b, own); H = dayanma(b, f._replace(health=f.health + ed[0]), O, hava) * ed[1] / (USTE if ussu(f) else 1); ic = [(D.things[a], n) for a, n in yuk(b)]
    if ic:
        nex = 'MOB_NEXUS' in b.kinds
        H = (0 if nex else H) + sum(n * dayanma(a, F(a, own, suru), O) for a, n in ic)
    pm = degis((t.name.lower(),), frozenset(own)) if own else {}; M = fiyat(t) * bedel_x(s, t, own) * pm.get('cost', 1); M = (5 * math.ceil(M / 5 - 1e-6) if pm.get('cost') else M) + ekb; P = M + SN_KR * sure(t) * pm.get('buildtime', 1); V = (max(f.speed, 5) / 30) ** HIZ_US if not bina else 1.0
    r = {}; dp = {}; mn = 0
    for k in SINIF:
        if bina and k == 'bina': continue
        q, m = dps(b, f, k, O, own)
        for a, n in ic + [(x, 1) for x in ek]:
            q2, m2 = dps(a, F(a, own, suru), k, O, own); q += n * q2; m = max(m, m2)
        dp[k] = q; mn = max(mn, m)
        r[k] = 100 * math.sqrt(q * H) * (m / 150) ** MENZIL_US * V / P * 10 if q > 0 and m > 0 else 0.0
    return r, dict(dps=dp, can=f.health, dayanma=H, menzil=mn, hiz=f.speed, fiyat=M, sure=sure(t))
def tek(r): return math.prod(max(r[k], 1e-9) ** W_SINIF[k] for k in r) if r else 0
def genel_e(r):
    """tek sayi: siniflarin agirlikli ortalamasi (bir sinifa vuramayan birim sifir yerine o sinifta 0 alir)"""
    return sum(W_SINIF[k] * v for k, v in r.items())
def savasan(s):
    r = []
    for n in units[s]:
        t = D.things[n]; b = govde(t)
        if t.cost <= 0 or b.health() <= 0 or any(x.lower() in n for x in KAHRAMAN) or 'DOZER' in b.kinds or 'HARVESTER' in b.kinds: continue
        r.append(t)
    return r
TOP = (.5, .3, .2)
def ordu(s, own, O, ayr=None):
    es = [(t.name, etki(s, t, own, O)[0]) for t in ordular[s]]; U = 1.0
    for k in SINIF:
        v = sorted(((r[k], n) for n, r in es), reverse=True)[:3]
        S = sum(a * x[0] for a, x in zip(TOP, v)); U *= max(S, .01) ** W_SINIF[k]
        if ayr is not None: ayr[k] = (S, [n for _, n in v])
    return U
def savunma(s, own, O):
    kara = hava = 0
    for n in binalar[s]:
        t = D.things[n]
        if t.cost <= 0 or 'FS_BASE_DEFENSE' not in t.kinds: continue
        r, _ = etki(s, t, own, O)
        kara = max(kara, r['piyade'] * .3 + r['hafif'] * .3 + r['agir'] * .4); hava = max(hava, r['hava'])
    return max(kara, .01) ** .65 * max(hava, .01) ** .35
def sayi(t, mod, k, y=0.0):
    v = alan(t, mod, k); return um.real(v[0][0]) if v else y
def ekonomi(s, own):
    """birincil: ikmal araci (depo 250 ve 500 uzakta) bir yilda degil 300 saniyede kendi bedeline gore getirisi; ikincil: bitmeyen gelir. ikisi de 1000 kredi basina kredi/sn"""
    bir = iki = 0.0
    for n in units[s]:
        t = D.things[n]
        for mod in ('chinookaiupdate', 'supplytruckaiupdate', 'workeraiupdate'):
            k = sayi(t, mod, 'maxboxes')
            if not k: continue
            f = um.fighter(D, t, set(own), bool(own), 0); g = 0
            for d in (250, 500):
                T = sayi(t, mod, 'supplycenteractiondelay') / 1000 + k * sayi(t, mod, 'supplywarehouseactiondelay') / 1000 + 2 * d / max(f.speed, 1)
                boost = sayi(t, mod, 'upgradedsupplyboost') if {'upgrade_americasupplylines', 'upgrade_glaworkershoes'} & set(own) else 0
                g += (k * 75 + boost) / T / 2
            # merkez bedelinin dortte biri araca yazilir: bir merkez en az dort araca yeter (varsayim)
            mrk = min((D.things[b].cost for b in binalar[s] if 'FS_SUPPLY_CENTER' in D.things[b].kinds and 'FS_FAKE' not in D.things[b].kinds), default=1500)
            bir = max(bir, g / (t.cost * bedel_x(s, t, own) + mrk / 4 / (1 if t.cost > 400 else 3)) * 1000)
    for n in binalar[s]:
        t = D.things[n]; c = t.cost
        if 'fake' in n: continue          # sahte bina para vermez (ActualMoney = No)
        if alan(t, 'autodepositupdate', 'depositamount') and c: iki = max(iki, sayi(t, 'autodepositupdate', 'depositamount') / (sayi(t, 'autodepositupdate', 'deposittiming') / 1000) / c * 1000)
        if n.endswith('supplydropzone'): iki = max(iki, 6 * 250 / 120 / c * 1000)
        if alan(t, 'internethackcontain', 'slots'):
            for h in units[s]:
                x = D.things[h]; a = sayi(x, 'hackinternetaiupdate', 'regularcashamount')
                if a:
                    y = sayi(t, 'internethackcontain', 'slots'); q = a / (sayi(x, 'hackinternetaiupdate', 'cashupdatedelayfast') / 1000)
                    iki = max(iki, y * q / (c + y * x.cost) * 1000)
    return bir ** .65 * max(iki, .5) ** .35
# Parcacik isini 10 sn boyunca oyuncunun surdugu yolda ilerler: etkin yaricap 100 sayilir (varsayim; kendi yaricapi ~40)
# super silah: toplam en cok hasar (yapiya), yaricap, dolum sn. ParticleUplinkCannonUpdate alanlari; WeaponObjects.ini NeutronMissile Blast6; ObjectCreationList.ini SUPERWEAPON_ScudStorm 9 x ScudStormDamageWeapon; NWTayfunBlastWeapon x 3
SUPER = {'particle': (4000, 100, 240), 'nuclear': (3500, 210, 360), 'scudstorm': (9 * 500, 200, 300), 'tayfun': (3 * 1200, 200, 300)}
def super_(s):
    b = 0
    for n in binalar[s]:
        t = D.things[n]
        if 'FS_SUPERWEAPON' not in t.kinds: continue
        for k, (h, r, d) in SUPER.items():
            if k in n: b = max(b, h ** .5 * (r / 100) ** .5 / (d / 60) / (t.cost + SN_KR * t.btime) * 1000)
    return b
ordular = {s: savasan(s) for s in SIRA}
def arastirma(s): return sorted(u for u in research[s] if upg.get(u, {}).get('tip') == 'PLAYER' and upg[u]['bedel'] > 0)
def zincir(u):
    r = {u}
    while upg.get(u, {}).get('gerek'): u = upg[u]['gerek']; r.add(u)
    return frozenset(r)
def etkili(s, O):
    """ordu puanini degistiren gelistirmeler"""
    b0 = {t.name: etki(s, t, frozenset(), O)[0] for t in ordular[s]}
    return [u for u in arastirma(s) if any(etki(s, t, zincir(u), O)[0] != b0[t.name] for t in ordular[s])]
def gelistirme(s, O):
    """butceden (40.000) alinacak en iyi siralama: her adimda ordu x (kalan butce payi) en cok artiran; artirmayan alinmaz"""
    own = frozenset(); harc = 0.0; en = ordu(s, own, O); U0 = en; al = []; aday = etkili(s, O)
    while True:
        b = None
        for u in aday:
            if u in own or upg[u]['gerek'] and upg[u]['gerek'] not in own: continue
            v = ordu(s, own | {u}, O) * (1 - (harc + upg[u]['bedel']) / BUTCE)
            if v > en * 1.0005 and (b is None or v > b[0]): b = (v, u)
        if not b: break
        en, u = b; own |= {u}; harc += upg[u]['bedel']; al.append(upg[u]['ad'])
    return en / U0, al, harc, own
def hesapla(O):
    G = {}
    for s in SIRA:
        ay = {}; U = ordu(s, frozenset(), O, ay); g, al, h, own = gelistirme(s, O)
        G[s] = dict(unite=U, gelistirme=g, savunma=savunma(s, frozenset(), O), ekonomi=ekonomi(s, frozenset()), super=super_(s), alinan=al, harcama=h, sinif=ay)
    return G
def topla(G, ref=None):
    """her bilesen 13 genelin (once kurulumundaki) geometrik ortalamasina bolunur; toplam agirlikli geometrik ortalama"""
    ref = ref or {k: math.exp(sum(math.log(G[s][k]) for s in G) / len(G)) for k in W_GENEL}
    for s in G: G[s]['pay'] = {k: 100 * G[s][k] / ref[k] for k in W_GENEL}; G[s]['toplam'] = math.prod(G[s]['pay'][k] ** w for k, w in W_GENEL.items())
    return ref
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    yol = sys.argv[sys.argv.index('--olcek') + 1] if '--olcek' in sys.argv else os.path.join(out, 'olcek.json')
    if '--olcek' in sys.argv: d = json.load(open(yol))
    else: d = olcek_yap()
    O = Olcek(d); G = hesapla(O); ref = topla(G, d.get('ref'))
    if '--olcek' not in sys.argv: d['ref'] = ref; json.dump(d, open(yol, 'w'), indent=0)
    with open(os.path.join(out, 'birimler.csv'), 'w', newline='', encoding='utf8') as fh:
        c = csv.writer(fh); c.writerow('genel birim sinif fiyat uretim_sn can dayanma menzil hiz dps_piyade dps_hafif dps_agir dps_hava dps_bina E_piyade E_hafif E_agir E_hava E_bina E'.split())
        for s in SIRA:
            for t in ordular[s] + [D.things[n] for n in binalar[s] if D.things[n].cost > 0 and ('FS_BASE_DEFENSE' in D.things[n].kinds)]:
                r, p = etki(s, t, frozenset(), O); z = lambda v: round(v, 1)
                c.writerow([s, t.name, sinif(govde(t)), z(p['fiyat']), z(p['sure']), z(p['can']), z(p['dayanma']), z(p['menzil']), z(p['hiz'])] + [z(p['dps'].get(k, 0)) for k in SINIF] + [z(r.get(k, 0)) for k in SINIF] + [z(genel_e(r))])
    json.dump({s: {k: v for k, v in G[s].items()} for s in G}, open(os.path.join(out, 'genel.json'), 'w'), indent=1)
    o = sum(G[s]['toplam'] for s in G) / len(G)
    print('%-26s %7s %7s %7s %7s %7s | %7s %6s' % ('genel', 'unite', 'gelist', 'savun', 'ekon', 'super', 'TOPLAM', 'sapma'))
    for s in SIRA: p = G[s]['pay']; print('%-26s %7.1f %7.1f %7.1f %7.1f %7.1f | %7.1f %+5.1f%%' % (s, p['unite'], p['gelistirme'], p['savunma'], p['ekonomi'], p['super'], G[s]['toplam'], 100 * (G[s]['toplam'] / o - 1)))
    for s in SIRA: print(s, {k: (round(v[0], 1), v[1]) for k, v in G[s]['sinif'].items()}); print('   ', G[s]['alinan'], round(G[s]['gelistirme'], 3))
