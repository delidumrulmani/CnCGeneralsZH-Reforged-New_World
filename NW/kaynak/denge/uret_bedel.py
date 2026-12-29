#!/usr/bin/env python3
"""NW/denge/bedel katmani: var olan gelistirmelere kademe ve dezavantaj (UnitModifier; yeni motor gerekir).
   python3 -B uret_bedel.py <Run (kurulu, bu katman haric)> <EA kok> <NW/denge>      tablo: tablo.py · tavanlar: tavan.txt (olcum/tavan.py)
   Paket degisince yeniden kosulur: hedefler, dugmeler ve silinecek modul etiketleri kurulu halden bulunur."""
import sys, os, re, json, math, collections
B = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path[:0] = [B, os.path.join(B, '../../../test')]; import db
from tablo import *
RUN, EA, CIK = sys.argv[1:4]; D = db.yukle(RUN, EA); O = D.objs; TT = D.t; UYARI = []; RAPOR = {}
TAV = json.load(open(B + '/tavan.txt')) if os.path.exists(B + '/tavan.txt') else {}
for _u, _x in TAVAN_ELLE.items(): TAV[_u] = {n: _x for n in O if re.fullmatch(r'(AirF_|Chem_|Demo_|Slth_)?GLATank(Scorpion|BMP1)', n)}
SIL_ELEME = re.compile(r'^(CINE_|GC_)')
tetik = lambda ic: next((x[1:] for x in ic if x[0] == 'TriggeredBy'), [])
silahlar = lambda o: {t[2] for w in o.ws for t in w if t[0] == 'Weapon' and len(t) > 2 and t[2] != 'None'}
mermi = lambda w: db.alan(TT['Weapon'].get(w, []), 'ProjectileObject')
ATICI = collections.defaultdict(set)
for n, o in O.items():
    for w in silahlar(o):
        p = mermi(w)
        if p: ATICI[p].add(n)
UST = collections.defaultdict(set)                  # sasi -> satilan sablon, dogan asker -> ana birim
for n, o in O.items():
    for v in o.f.get('BuildVariations', []): UST[v].add(n)
    for m, ic in o.mod.values():
        if m == 'SpawnBehavior':
            for t in ic:
                if t[0] == 'SpawnTemplateName': UST[t[1]].add(n)
fiyatli = lambda n: float(O[n].g('BuildCost', '0') or 0) > 0
def hedef(u):
    """(etkiyi alan nesneler, fiyati artan nesneler)"""
    h = set()
    if u in ELLE:
        for x in ELLE[u]:
            if x[0] == '@': s, k = x[1:].split(); h |= {n for n, o in O.items() if o.g('Side') == s and k in o.kind and 'HULK' not in o.kind and fiyatli(n)}
            elif x[0] == '*': h |= {n for n in O if re.fullmatch(r'(AFG_|AirF_|Lazr_|SupW_|Tank_|Infa_|Nuke_|Chem_|Demo_|Slth_)?' + x[1:], n)}
            else: h |= {x} & set(O)
    for n, o in O.items():
        if u in ELLE and u != 'Upgrade_AmericaSupplyLines': break
        for m, ic in o.mod.values():
            if u in tetik(ic) and m not in ('SubObjectsUpgrade', 'ModelConditionUpgrade', 'GrantScienceUpgrade', 'CommandSetUpgrade', 'ObjectCreationUpgrade') or u in tetik(ic) and m == 'ObjectCreationUpgrade' and TABLO[u][0] == N:
                h |= ATICI[n] if 'PROJECTILE' in o.kind else {n}
    # goruntu, sinema, enkaz ve mucadele kopyalari haric; insaatci ve kahraman yavaslar ama pahalanmaz sayilmaz: hepsi ayni
    h = {n for n in h if not re.match(r'(CINE_|GC_|Boss_)', n) and not re.search('Hulk|Debris|Rubble|_Cinematic', n) and 'PROJECTILE' not in O[n].kind and 'MINE' not in O[n].kind}
    f = set()
    for n in h:
        yig = [n]; gor = set()
        while yig:
            x = yig.pop()
            if x in gor: continue
            gor.add(x)
            if fiyatli(x) and not x.startswith(('GC_', 'Boss_', 'CINE_')): f.add(x)
            yig += UST[x]
    return sorted(h), sorted(f)
def satir(ad, deg):
    """hedef listesi 900 karakteri asmayacak satirlara bolunur (INI satir siniri 1028: INI.h:65)"""
    r = []; b = []; ek = ' '.join(f'{k}:{v:g}%' for k, v in deg)
    for n in ad:
        if b and len(','.join(b + [n])) + len(ek) > 880: r.append(b); b = []
        b.append(n)
    if b: r.append(b)
    return ''.join(f"  UnitModifier = Targets:{','.join(x)} {ek}\n" for x in r)
UP = CS = OB = ''; TR = []; EN = []
yuz = lambda v: f'{abs(v):g}'.replace('.', ',')
AD = {'Health': ('can', 'health'), 'Damage': ('hasar', 'damage'), 'Range': ('menzil', 'range'), 'Speed': ('hız', 'speed'), 'Clip': ('mühimmat', 'ammo'), 'Cost': ('fiyat', 'cost'), 'BuildTime': ('üretim süresi', 'build time'), 'RateOfFire': ('atış hızı', 'rate of fire')}
def arti_eksi(l):
    return ', '.join(f'{AD[k][0]} yüzde {yuz(v)} {"artar" if v > 0 else "azalır"}' for k, v in l), ', '.join(f'{AD[k][1]} {"up" if v > 0 else "down"} {abs(v):g} percent' for k, v in l)
dugmeler = collections.defaultdict(list); KULLANILAN = {t[1] for c in TT['CommandSet'].values() for t in c if len(t) > 1}
for b, al in TT['CommandButton'].items():
    if b in KULLANILAN and db.alan(al, 'Command') in ('PLAYER_UPGRADE', 'OBJECT_UPGRADE') and db.alan(al, 'Upgrade'): dugmeler[db.alan(al, 'Upgrade')].append(b)
sil = collections.defaultdict(list)
for u, (tur, tad, ead, tetki, eetki, arti, eksi, mod) in TABLO.items():
    if u not in TT['Upgrade']: UYARI.append(f'{u}: pakette yok, atlandi'); continue
    if not dugmeler[u]: UYARI.append(f'{u}: hicbir komut kumesinde dugmesi yok, atlandi'); continue
    if 'UnitModifier' in {t[0] for t in TT['Upgrade'][u]}: UYARI.append(f'{u}: baska katman zaten UnitModifier yazmis, atlandi'); continue
    h, f = hedef(u); c = 1.25 if cin(u) else 1; x = re.sub(r'\W|Upgrade_|_', '', u); eski = float(db.alan(TT['Upgrade'][u], 'BuildCost', '0'))
    if not h and eksi: UYARI.append(f'{u}: hedef bulunamadi'); continue
    if mod == 'XP':
        for n, o in O.items():
            for t, (m, ic) in o.mod.items():
                if m == 'ExperienceScalarUpgrade' and tetik(ic) == [u] and not SIL_ELEME.match(n): sil[n].append(('XP', t, u))
    else:
        for n, o in O.items():
            for t, (m, ic) in o.mod.items():
                if m in mod and u in tetik(ic) and not SIL_ELEME.match(n):
                    if tetik(ic) != [u]: UYARI.append(f'{u}: {n}.{t} baska tetik de tasiyor'); continue
                    sil[n].append(('', t, u))
    # %30 tavani birim birim: asan birimin hasari kisilir (kademelenenlerde eski modul zaten silindi)
    kisma = collections.defaultdict(list)
    for n, x_ in TAV.get(u, {}).items():
        if x_ > 1 + EN_COK / 100 + .005 and tur == T and not mod: kisma[round((1 + EN_COK / 100) / x_ * 100 - 100, 1)].append(n)
    kad = 3 if tur == K else 1; uad = [u] + [f'Upgrade_NW{x}_L{i}' for i in (2, 3)][:kad - 1]; RAPOR[u] = dict(tur=tur, ad=tad, hedef=h, odeyen=f, eski=eski, kademe=[])
    for i in range(kad):
        s = i if tur == K else 2; e = EKSI[s]; pahali = max(FIYAT[s] * c, eski) if tur == T else FIYAT[s] * c
        if u in ISTISNA: e = ISTISNA[u][1]; pahali = ISTISNA[u][0] * c
        art = [(arti, KADEME[s])] if tur == K else [arti] if arti else []
        kot = [(k, e if k in ('Cost', 'BuildTime') else -e) for k in eksi]; birim = [k for k in kot if k[0] not in ('Cost', 'BuildTime')]; para = [k for k in kot if k[0] in ('Cost', 'BuildTime')]
        g = art + birim; m = (satir(h, g) if g else '') + ''.join(satir(sorted(v), [('Damage', k)]) for k, v in sorted(kisma.items())) + (satir(f, para) if para else '')
        UP += f'Upgrade {uad[i]}\n'
        if i: UP += f'  DisplayName   = UPGRADE:NWDenge{x}{i + 1}\n  Type          = PLAYER\n  BuildTime     = {db.alan(TT["Upgrade"][u], "BuildTime", "30.0")}\n  ButtonImage   = {db.alan(TT["Upgrade"][u], "ButtonImage", "SSCompositeArmor")}\n  RequiresUpgrade = {uad[i - 1]}\n'
        if tur != N: UP += f'  BuildCost     = {pahali:g}\n'
        if kad > 1: UP += f'  ModifierGroup = NWDenge{x}\n  ModifierLevel = {i + 1}\n'
        UP += m + 'End\n\n'
        RAPOR[u]['kademe'].append(dict(bedel=pahali if tur != N else eski, arti=art, eksi=kot, kisma={k: sorted(v) for k, v in kisma.items()}))
        at, ae = arti_eksi(art); kt, ke = arti_eksi(kot); no = f' {i + 1}' if kad > 1 else ''
        tt = f'{tetki} \\n ' + (f'Artı: {at} \\n ' if at else '') + (f'Eksi: {kt}' if kt else 'Eksi: bu piyadelerin fiyatı yüzde 3 artar') ; et = f'{eetki} \\n ' + (f'Gain: {ae} \\n ' if ae else '') + (f'Drawback: {ke}' if ke else 'Drawback: this infantry costs 3 percent more')
        lab = f'CONTROLBAR:ToolTipNWDenge{x}{i + 1}'; TR.append((lab, tt)); EN.append((lab, et))
        if i:
            for q, a, b_ in (('UPGRADE:', tad, ead), ('CONTROLBAR:', tad, ead)): TR.append((f'{q}NWDenge{x}{i + 1}', a + no)); EN.append((f'{q}NWDenge{x}{i + 1}', b_ + no))
        for b in dugmeler[u]:
            if not i: CS += f'CommandButton {b}\n  DescriptLabel = {lab}\n' + (f'  NextLevelButton = {b}_L2\n' if kad > 1 else '') + 'End\n\n'
            else:
                al = TT['CommandButton'][b]
                CS += f'CommandButton {b}_L{i + 1}\n  Command       = PLAYER_UPGRADE\n  Upgrade       = {uad[i]}\n' + (f"  Options       = {' '.join(next(t[1:] for t in al if t[0] == 'Options'))}\n" if any(t[0] == 'Options' for t in al) else '') + f'  TextLabel     = CONTROLBAR:NWDenge{x}{i + 1}\n  ButtonImage   = {db.alan(al, "ButtonImage")}\n  ButtonBorderType = UPGRADE\n  DescriptLabel = {lab}\n' + (f'  NextLevelButton = {b}_L3\n' if i == 1 else '') + 'End\n\n'
for u, b in YALNIZ_BEDEL.items():          # dezavantaji oteki katmanda, bedeli burada; UnitModifier satiri yazilmaz (motor oncekileri silerdi)
    if u in TT['Upgrade'] and dugmeler[u] and float(db.alan(TT['Upgrade'][u], 'BuildCost', '0')) < b: UP += f'Upgrade {u}\n  BuildCost     = {b}\nEnd\n\n'
# ust kademe dugmesi once tanimlanmali: _L3, _L2, sonra ilk dugme
BL = re.findall(r'(?ms)^CommandButton .*?^End\n', CS); sira = lambda b: {'3': 0, '2': 1}.get((re.match(r'CommandButton \S+_L([23])\n', b) or ' 9')[1], 2); CS = '\n'.join(sorted(BL, key=sira))
for n, l in sorted(sil.items()):
    s = f'Object {n}\n'
    for q, t, u in l:
        if q == 'XP': s += f'  ReplaceModule {t}\n    Behavior = ExperienceScalarUpgrade {t}_NWDenge\n      TriggeredBy = {u}\n      AddXPScalar = 0.30\n    End\n  End\n'
        else: s += f'  RemoveModule {t}\n'
    OB += s + 'End\n\n'
bil = set(TT['Upgrade']); eksik = [u for u in bil if not any(t[0] in ('UnitModifier', 'SalvageLevel') for t in TT['Upgrade'][u]) and u not in TABLO and u not in HARIC and u in dugmeler and any(b in {t[1] for c in TT['CommandSet'].values() for t in c if len(t) > 1} for b in dugmeler[u])]
def yaz(y, s):
    p = os.path.join(CIK, y); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8', newline='\n').write(s.rstrip('\n') + '\n')
bas = '; NW/denge: var olan gelistirmelere kademe ve dezavantaj. kaynak/denge/uret_bedel.py uretti; elle duzenlemeyin. Yeni motor gerekir (UnitModifier).\n\n'
yaz('bedel/ini-ek/UpgradeReforged.ini', bas + UP); yaz('bedel/ini-ek/CommandSetReforged.ini', bas + CS); yaz('bedel/ini-ek/TalentsReforged.ini', bas + OB)
for ad, l in (('ortak', EN), ('turkce', TR)): yaz(f'ceviri/{ad}.str', '// NW/denge: kaynak/denge/uret_bedel.py uretti; elle duzenlemeyin\n\n' + ''.join(f'{a}\n"{b}"\nEND\n\n' for a, b in l))
json.dump(RAPOR, open(CIK + '/../kaynak/denge/bedel-rapor.txt', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print(f'{len(RAPOR)} gelistirme ({sum(r["tur"] == K for r in RAPOR.values())} kademeli), modul kaldirilan/degisen nesne {len(sil)}')
for w in UYARI: print('  uyari', w)
for u in sorted(eksik): print('  TABLODA YOK:', u, db.alan(TT['Upgrade'][u], 'BuildCost'))
