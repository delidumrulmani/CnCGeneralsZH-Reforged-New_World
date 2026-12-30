"""Zero Hour .map okuma/yazma (CkMp chunk biçimi). Kaynak: repo DataChunk.cpp, WHeightMapEdit.cpp, Scripts.cpp, SidesList.cpp."""
import struct
from bigtool import load_map

class R:
    def __init__(s,b,p,toc): s.b=b; s.p=p; s.toc=toc
    def i(s): v=struct.unpack_from('<i',s.b,s.p)[0]; s.p+=4; return v
    def f(s): v=struct.unpack_from('<f',s.b,s.p)[0]; s.p+=4; return v
    def by(s): v=s.b[s.p]; s.p+=1; return v
    def raw(s,n): v=s.b[s.p:s.p+n]; s.p+=n; return v
    def a(s): n=struct.unpack_from('<H',s.b,s.p)[0]; s.p+=2; return s.raw(n).decode('latin1')
    def u(s): n=struct.unpack_from('<H',s.b,s.p)[0]; s.p+=2; return s.raw(2*n).decode('utf-16le')
    def nk(s): v=s.i(); return s.toc[v>>8]
    def dict(s):
        n=struct.unpack_from('<H',s.b,s.p)[0]; s.p+=2; d=[]
        for _ in range(n):
            kt=s.i(); k=s.toc[kt>>8]; t=kt&0xff
            v={0:s.by,1:s.i,2:s.f,3:s.a,4:s.u}[t]()
            if t==0: v=bool(v)
            d.append((k,t,v))
        return d
    def chunk(s):
        cid,ver,sz=struct.unpack_from('<IHi',s.b,s.p); s.p+=10
        return s.toc[cid],ver,s.p+sz

class W:
    def __init__(s): s.out=bytearray(); s.names={}; s.order=[]; s.stack=[]
    def id(s,name):
        if name not in s.names: s.names[name]=len(s.names)+1; s.order.append(name)
        return s.names[name]
    def i(s,v): s.out+=struct.pack('<i',v)
    def f(s,v): s.out+=struct.pack('<f',v)
    def by(s,v): s.out+=struct.pack('<B',v&0xff)
    def raw(s,b): s.out+=b
    def a(s,t): b=t.encode('latin1'); s.out+=struct.pack('<H',len(b))+b
    def u(s,t): b=t.encode('utf-16le'); s.out+=struct.pack('<H',len(b)//2)+b
    def nk(s,name): s.i((s.id(name)<<8)|3)
    def dict(s,d):
        s.out+=struct.pack('<H',len(d))
        for k,t,v in d:
            s.i((s.id(k)<<8)|t)
            {0:lambda v:s.by(1 if v else 0),1:s.i,2:s.f,3:s.a,4:s.u}[t](v)
    def open(s,name,ver):
        s.out+=struct.pack('<IH',s.id(name),ver); s.stack.append(len(s.out)); s.out+=b'\xff\xff\0\0'
    def close(s):
        p=s.stack.pop(); struct.pack_into('<i',s.out,p,len(s.out)-p-4)
    def finish(s):
        h=bytearray(b'CkMp')+struct.pack('<i',len(s.order))
        for name in reversed(s.order):   # oyun listeyi başa ekleyerek yazar
            b=name.encode('latin1'); h+=bytes([len(b)])+b+struct.pack('<I',s.names[name])
        return bytes(h+s.out)

# ---------- okuyucu: tüm haritayı Python yapısına ----------
def read_map(data):
    b=load_map(data)
    assert b[:4]==b'CkMp'
    n=struct.unpack_from('<i',b,4)[0]; p=8; toc={}
    for _ in range(n):
        L=b[p]; nm=b[p+1:p+1+L].decode('latin1'); p+=1+L
        toc[struct.unpack_from('<I',b,p)[0]]=nm; p+=4
    r=R(b,p,toc); m={'_order':[]}
    while r.p<len(b):
        name,ver,end=r.chunk(); m['_order'].append(name)
        fn=PARSERS.get(name)
        if fn: m[name]=(ver,fn(r,ver,end))
        else: m[name]=(ver,r.raw(end-r.p))
        assert r.p==end,(name,r.p,end)
    return m

def p_height(r,ver,end):
    w,h,bs=r.i(),r.i(),r.i(); nb=r.i(); bnd=[(r.i(),r.i()) for _ in range(nb)]
    n=r.i(); return dict(w=w,h=h,border=bs,bounds=bnd,data=r.raw(n))
def p_blend(r,ver,end):
    n=r.i(); d={}
    for k in ('tile','blend','extra','cliff'): d[k]=r.raw(2*n)
    d['n']=n; d['cliffstate']=None; d['rest']=r.raw(end-r.p)  # ayrıntı: blend_detail()
    return d
def p_world(r,ver,end): return r.dict()
def p_objects(r,ver,end):
    objs=[]
    while r.p<end:
        nm,v,e=r.chunk(); assert nm=='Object'
        o=dict(x=r.f(),y=r.f(),z=r.f(),angle=r.f(),flags=r.i(),name=r.a(),props=r.dict())
        assert r.p==e; objs.append(o)
    return objs
def p_param(r):
    t=r.i()
    if t==16: return (t,(r.f(),r.f(),r.f()))   # COORD3D
    return (t,(r.i(),r.f(),r.a()))
def p_cond(r,e):
    t=r.i(); k=r.nk(); n=r.i(); ps=[p_param(r) for _ in range(n)]; return (t,k,ps)
def p_script(r,e):
    s=dict(name=r.a(),comment=r.a(),ccomment=r.a(),acomment=r.a(),active=r.by(),oneshot=r.by(),
           easy=r.by(),normal=r.by(),hard=r.by(),sub=r.by(),delay=r.i(),ors=[],act=[],actf=[])
    while r.p<e:
        nm,v,ce=r.chunk()
        if nm=='OrCondition':
            ands=[]
            while r.p<ce:
                n2,v2,e2=r.chunk(); assert n2=='Condition',n2; ands.append(p_cond(r,e2)); assert r.p==e2
            s['ors'].append(ands)
        elif nm in('ScriptAction','ScriptActionFalse'):
            a=p_cond(r,ce); (s['act'] if nm=='ScriptAction' else s['actf']).append(a)
        else: raise Exception(nm)
        assert r.p==ce
    return s
def p_scriptlist(r,e):
    items=[]
    while r.p<e:
        nm,v,ce=r.chunk()
        if nm=='Script': items.append(('S',p_script(r,ce)))
        elif nm=='ScriptGroup':
            g=dict(name=r.a(),active=r.by(),sub=r.by(),scripts=[])
            while r.p<ce:
                n2,v2,e2=r.chunk(); assert n2=='Script'; g['scripts'].append(p_script(r,e2))
            items.append(('G',g))
        else: raise Exception(nm)
        assert r.p==ce
    return items
def p_sides(r,ver,end):
    sides=[]
    for _ in range(r.i()):
        d=r.dict(); bl=[]
        for _ in range(r.i()):
            bl.append(dict(bname=r.a(),tname=r.a(),x=r.f(),y=r.f(),z=r.f(),angle=r.f(),built=r.by(),
                           rebuilds=r.i(),script=r.a(),health=r.i(),whiner=r.by(),unsell=r.by(),repair=r.by()))
        sides.append(dict(dict=d,build=bl))
    teams=[r.dict() for _ in range(r.i())]
    lists=[]
    nm,v,e=r.chunk(); assert nm=='PlayerScriptsList'
    while r.p<e:
        n2,v2,e2=r.chunk(); assert n2=='ScriptList'; lists.append(p_scriptlist(r,e2))
    return dict(sides=sides,teams=teams,scripts=lists)
def p_poly(r,ver,end):
    out=[]
    for _ in range(r.i()):
        t=dict(name=r.a(),layer=r.a() if ver>=4 else '',id=r.i(),water=r.by(),river=r.by(),rstart=r.i())
        t['pts']=[(r.i(),r.i(),r.i()) for _ in range(r.i())]; out.append(t)
    return out
def p_wplinks(r,ver,end): return [(r.i(),r.i()) for _ in range(r.i())]
PARSERS={'HeightMapData':p_height,'BlendTileData':p_blend,'WorldInfo':p_world,'ObjectsList':p_objects,
         'SidesList':p_sides,'PolygonTriggers':p_poly,'WaypointsList':p_wplinks}

# ---------- yazıcı ----------
def w_param(w,p):
    t,v=p; w.i(t)
    if t==16: [w.f(x) for x in v]
    else: w.i(v[0]); w.f(v[1]); w.a(v[2])
def w_cond(w,c):
    t,k,ps=c; w.i(t); w.nk(k); w.i(len(ps)); [w_param(w,p) for p in ps]
def w_script(w,s):
    w.open('Script',2)
    for k in('name','comment','ccomment','acomment'): w.a(s[k])
    for k in('active','oneshot','easy','normal','hard','sub'): w.by(s[k])
    w.i(s['delay'])
    for ands in s['ors']:
        w.open('OrCondition',1)
        for c in ands: w.open('Condition',4); w_cond(w,c); w.close()
        w.close()
    for a in s['act']: w.open('ScriptAction',2); w_cond(w,a); w.close()
    for a in s['actf']: w.open('ScriptActionFalse',2); w_cond(w,a); w.close()
    w.close()
def write_map(m):
    w=W()
    for name in m['_order']:
        ver,d=m[name]; w.open(name,ver)
        if name=='HeightMapData':
            for k in('w','h','border'): w.i(d[k])
            w.i(len(d['bounds'])); [ (w.i(x),w.i(y)) for x,y in d['bounds']]
            w.i(len(d['data'])); w.raw(d['data'])
        elif name=='BlendTileData':
            w.i(d['n']); [w.raw(d[k]) for k in('tile','blend','extra','cliff')]; w.raw(d['rest'])
        elif name=='WorldInfo': w.dict(d)
        elif name=='ObjectsList':
            for o in d:
                w.open('Object',3); w.f(o['x']); w.f(o['y']); w.f(o['z']); w.f(o['angle']); w.i(o['flags']); w.a(o['name']); w.dict(o['props']); w.close()
        elif name=='SidesList':
            w.i(len(d['sides']))
            for s in d['sides']:
                w.dict(s['dict']); w.i(len(s['build']))
                for b in s['build']:
                    w.a(b['bname']); w.a(b['tname']); w.f(b['x']); w.f(b['y']); w.f(b['z']); w.f(b['angle']); w.by(b['built'])
                    w.i(b['rebuilds']); w.a(b['script']); w.i(b['health']); w.by(b['whiner']); w.by(b['unsell']); w.by(b['repair'])
            w.i(len(d['teams'])); [w.dict(t) for t in d['teams']]
            w.open('PlayerScriptsList',1)
            for lst in d['scripts']:
                w.open('ScriptList',1)
                for kind,it in lst:
                    if kind=='S': w_script(w,it)
                    else:
                        w.open('ScriptGroup',2); w.a(it['name']); w.by(it['active']); w.by(it['sub'])
                        [w_script(w,s) for s in it['scripts']]; w.close()
                w.close()
            w.close()
        elif name=='PolygonTriggers':
            w.i(len(d))
            for t in d:
                w.a(t['name']);
                if ver>=4: w.a(t['layer'])
                w.i(t['id']); w.by(t['water']); w.by(t['river']); w.i(t['rstart']); w.i(len(t['pts']))
                for p in t['pts']: [w.i(c) for c in p]
        elif name=='WaypointsList':
            w.i(len(d)); [(w.i(a),w.i(b)) for a,b in d]
        else: w.raw(d)
        w.close()
    return w.finish()

def zorlukta(betikler, z=None):
    """Yalnız verilen zorlukta (easy, normal, hard) çalışan betikler; verilmezse NW_ZORLUK ortam değişkeni, o da yoksa zor."""
    import os; z = z or os.environ.get('NW_ZORLUK', 'hard'); return [b for b in betikler if b[z]]
