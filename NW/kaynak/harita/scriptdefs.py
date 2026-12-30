import os, re
# Reforged kod agaci (depo ici varsayilan); baska yerdeyse NW_KOD ortam degiskeniyle verilir.
KOD=os.environ.get('NW_KOD',os.path.join(os.path.dirname(os.path.abspath(__file__)),*['..']*3,'GeneralsMD','Code'))
SRC=KOD+'/GameEngine/Source/GameLogic/ScriptEngine/ScriptEngine.cpp'
HDR=KOD+'/GameEngine/Include/GameLogic/Scripts.h'
hdr=open(HDR,encoding='latin1').read(); src=open(SRC,encoding='latin1').read()
def enum_after(marker):
    i=hdr.index(marker); j=hdr.index('{',i); k=hdr.index('}',j); body=hdr[j+1:k]
    body=re.sub(r'//.*','',body); body=re.sub(r'/\*.*?\*/','',body,flags=re.S)
    val=-1; out={}
    for item in body.split(','):
        item=item.strip()
        if not item: continue
        m=re.match(r'(\w+)\s*(?:=\s*(\w+))?',item); nm,v=m.group(1),m.group(2)
        if v is not None: val=int(v) if v.lstrip('-').isdigit() else out[v]
        else: val+=1
        out[nm]=val
    return out
ACT=enum_after('enum ScriptActionType'); COND=enum_after('enum ConditionType'); PT=enum_after('enum ParameterType')
def templates(kind):
    # blokları curTemplate = &m_actionTemplates[ScriptAction::X]; ile ayır
    arr='m_actionTemplates' if kind=='A' else 'm_conditionTemplates'
    cls='ScriptAction' if kind=='A' else 'Condition'
    out={}
    for m in re.finditer(r'curTemplate\s*=\s*&%s\[%s::(\w+)\];(.*?)(?=curTemplate\s*=\s*&|\Z)'%(arr,cls),src,re.S):
        enumname,body=m.group(1),m.group(2)
        im=re.search(r'm_internalName\s*=\s*"(\w+)"',body)
        ps=re.findall(r'm_parameters\[\d+\]\s*=\s*Parameter::(\w+)',body)
        nm=re.search(r'm_numParameters\s*=\s*(\d+)',body)
        out[im.group(1) if im else enumname]=dict(enum=(ACT if kind=='A' else COND)[enumname],params=[PT[p] for p in ps],pnames=ps,n=int(nm.group(1)) if nm else len(ps))
    return out
A=templates('A'); C=templates('C')
