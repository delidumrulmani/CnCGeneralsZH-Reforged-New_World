"""Kurulu paketin (Run) son INI'sini oyunun yukleme sirasiyla okur. Atis aritmetigi: Reforged Tools/Balance/unitmatrix.py (GPL v3, salt okunur)."""
import sys, os, re
sys.dont_write_bytecode = True
RUN = os.environ['NW_RUN']          # paketin kurulu oldugu Run
EA = os.environ['NW_EA']            # EA INI kopyasi (Data/INI)
REF = os.environ.get('NW_REF', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..'))   # reforged koku (Tools/Balance)
os.environ['ZHR_RUN_DIR'] = RUN
sys.path.insert(0, REF + '/Tools/Balance')
import unitmatrix as um
from pathlib import Path
um.CODE_DATA = Path(RUN) / 'Data'          # Reforged'un ozgun dosyalari degil, paketin yazdigi dosyalar okunur
um.ticks_per_game_second(20)                # atislar ag hizinda: 20 kare = 1 oyun saniyesi
GS = 20.0
um.OWN_FACTION_SIDES.add('Turkiye')
um.PATCH_FILES = ('Data/INI/BalanceReforged.ini', 'Data/INI/FixesReforged.ini', 'Data/INI/SmallMapReforged.ini', 'Data/INI/TalentsReforged.ini')
_i, _a, _add, _d = um.Thing.__init__, um.Thing.apply, um.Thing.add_module, um.Thing.drop_module
def init(s, n): _i(s, n); s.btime = 0.0; s.mods = {}; s.f = {}; s.pre = []
def apply(s, ch, multi, weapons=None):
    for line, nested in ch:
        k, v = um.field(line)
        if nested is None and v: s.f[k] = v
        if k == 'prerequisites': s.pre = [um.field(l) for l, _ in nested or ()]
    _a(s, ch, multi, weapons)
    if 'buildtime' in s.f: s.btime = um.real(s.f['buildtime'][0])
def add(s, key, value, nested):
    _add(s, key, value, nested)
    if len(value) > 1: s.mods[value[1].lower()] = (value[0].lower(), [um.field(l) for l, _ in nested or ()])
def drop(s, tag): _d(s, tag); s.mods.pop(tag.lower(), None)
um.Thing.__init__, um.Thing.apply, um.Thing.add_module, um.Thing.drop_module = init, apply, add, drop
_w = um.apply_weapon
def aw(w, ch):
    _w(w, ch)
    for l, _ in ch:
        k, v = um.field(l)
        if k in ('primarydamageradius', 'secondarydamage', 'secondarydamageradius', 'scatterradius', 'weaponspeed'): w[k] = um.real(v[0])
        elif k in ('fireocl', 'projectiledetonationocl') and v: w[k] = v[0]
um.apply_weapon = aw
class Files(um.GameFiles):
    def _fork_loose(s, path):
        r = []
        for k in (RUN, EA):
            p = Path(k) / path
            if p.is_file(): r.append(p); continue
            q = Path(k)                       # buyuk/kucuk harf ayrimi olmadan
            for x in path.split('/'):
                q = next((y for y in q.iterdir() if y.name.lower() == x.lower()), None) if q and q.is_dir() else None
            if q: r.append(q)
        return r
    def list_dir(s, d):
        f = {}
        for k in (EA, RUN):
            r = Path(k) / d
            if r.is_dir():
                for p in r.rglob('*'):
                    if p.suffix.lower() == '.ini': f[p.relative_to(r).as_posix().lower()] = d + '/' + p.relative_to(r).as_posix()
        return sorted(f.values(), key=lambda p: ('/' in p[len(d) + 1:], p.lower().replace('/', '\\')))
    def text(s, path):
        t = super().text(path)
        if path.endswith('/Locomotor.ini'):   # paketin ve Reforged'un yeni hareket takimlari
            for b in ('BalanceReforged.ini', 'FixesReforged.ini', 'TalentsReforged.ini'):
                t += '\n' + '\n'.join(re.findall(r'^Locomotor .*?^End', super().text('Data/INI/' + b).replace('\r', ''), re.S | re.M))
        return t
# elle secilen silahlar (AutoChooseSources = SECONDARY NONE): lazer guduum, ates duvari... puana girmez
_as = um.Thing.add_set
def add_set(s, kind, ch, multi, weapons):
    _as(s, kind, ch, multi, weapons)
    if kind == 'weapon':
        for l, _ in ch:
            k, v = um.field(l)
            if k == 'autochoosesources' and len(v) > 1 and v[1].upper() == 'NONE' and v[0].upper() != 'PRIMARY': s.elle = getattr(s, 'elle', frozenset()) | {v[0].upper()}
um.Thing.add_set = add_set
files = Files(); D = um.GameData(files)
# mermi birakan silahlar: ObjectCreationList -> nesne -> onun hasar silahi
OCL = {}
for _p in ('Data/INI/ObjectCreationList.ini', 'Data/INI/ObjectCreationListReforged.ini'):
    for _b in re.split(r'(?m)^(?=ObjectCreationList\s)', re.sub(r';[^\n]*', '', files.text(_p).replace('\r', ''))):
        _m = re.match(r'ObjectCreationList\s+(\S+)', _b)
        if _m:
            r = [(x, 1) for l in re.findall(r'(?im)^\s*ObjectNames\s*=\s*(.*)$', _b) for x in l.split()]
            c = [int(x) for x in re.findall(r'(?im)^\s*Count\s*=\s*(\d+)', _b)]
            if len(c) == len(r): r = [(x, n) for (x, _), n in zip(r, c)]
            r += [(x, int(n or 1)) for x, n in re.findall(r'(?im)^\s*Payload\s*=\s*(\S+)[ \t]*(\d+)?', _b)]
            OCL[_m[1].lower()] = r
for t in D.things.values():
    t.command_sets = t.command_sets[:1] + [v[0].lower() for m, fl in t.mods.values() if m == 'commandsetupgrade' for k, v in fl if k in ('commandset', 'commandsetalt') and v]
sides, _, starts = um.playable_sides(files, {})
SIRA = sorted(sides, key=lambda x: sides[x]['order'])
upg = {}
for p in ('Data/INI/Upgrade.ini', 'Data/INI/UpgradeReforged.ini'):
    for kw, a, ch in um.ini_blocks(files.text(p)):
        if kw.lower() != 'upgrade': continue
        u = upg.setdefault(a[0].lower(), {'ad': a[0], 'tip': 'PLAYER', 'bedel': 0.0, 'sure': 0.0, 'grup': None, 'duzey': 0, 'gerek': None, 'mod': [], 'etiket': None, 'resim': None})
        if any(um.field(l)[0] == 'unitmodifier' for l, _ in ch): u['mod'] = []          # son yazan kalir
        for l, _ in ch:                         # v2 motor alanlari (SOZLESME.md)
            m = re.match(r'\s*UnitModifier\s*=\s*Targets:(\S+)\s*(.*)$', l, re.I)
            if m: u['mod'].append((m[1].lower().split(','), {k.lower(): float(v) / 100 for k, v in re.findall(r'(\w+):([-+]?[\d.]+)%', m[2])}))
        for k, v in (um.field(l) for l, _ in ch):
            v = [x for x in v if x != '=']
            if k == 'type': u['tip'] = v[0].upper()
            elif k == 'modifiergroup': u['grup'] = v[0].lower()
            elif k == 'modifierlevel': u['duzey'] = int(v[0])
            elif k == 'requiresupgrade': u['gerek'] = v[0].lower()
            elif k == 'displayname': u['etiket'] = v[0]
            elif k == 'buttonimage' and v: u['resim'] = v[0]
            elif k == 'buildcost': u['bedel'] = um.real(v[0])
            elif k == 'buildtime' and v: u['sure'] = um.real(v[0])
# kademe zinciri: dugme NextLevelButton ile acilir; L1'i arastirabilen taraf ust kademeleri de alir
SONRAKI = {}
for u, x in upg.items():
    if x['gerek']: SONRAKI.setdefault(x['gerek'], []).append(u)
units, research, binalar = {}, {}, {}
for s in SIRA:
    research[s] = set(); units[s] = sorted(D.reachable(starts[s], research[s]))
    sen, todo = set(), [n.lower() for n in starts[s]]
    while todo:                               # kurulabilen yapilar
        n = todo.pop()
        if n in sen or n not in D.things: continue
        sen.add(n)
        for c in D.things[n].command_sets:
            for b in D.command_sets.get(c, ()):
                if b.get('command', [''])[0].upper() in ('UNIT_BUILD', 'DOZER_CONSTRUCT') and 'object' in b: todo.append(b['object'][0].lower())
    for u in list(research[s]):
        yig = [u]
        while yig: yig += [v for v in SONRAKI.get(yig.pop(), []) if v not in research[s] and not research[s].add(v)]
    binalar[s] = sorted(n for n in sen if 'STRUCTURE' in D.things[n].kinds)

def degis(adlar, own, _k={}):
    """UnitModifier toplami: ayni grupta yalniz en yuksek duzey; gruplar TOPLANIR (motor: UpgradeTemplate::addUnitModifiers), sonuc 1 + toplam. adlar: birim ve sablonu"""
    key = (adlar, own)
    if key in _k: return _k[key]
    grup = {}
    for u in own:
        x = upg.get(u)
        if x and x['mod']:
            g = x['grup'] or u
            if g not in grup or grup[g][0] < x['duzey']: grup[g] = (x['duzey'], x)
    r = {}
    for _, x in grup.values():
        for hed, d in x['mod']:
            if any(a == h or h.endswith('*') and a.startswith(h[:-1]) for a in adlar for h in hed):
                for k, v in d.items(): r[k] = max(.1, r.get(k, 1.0) + v)
    _k[key] = r; return r
