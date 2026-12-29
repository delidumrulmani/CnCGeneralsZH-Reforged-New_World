#!/usr/bin/env python3
"""NW/unite/cin katmani: Cin fiyatlari, tek namlulu Gatling Topu, Propaganda Merkezi yayini, Cin Piyade'nin bina hoparlorleri.
   python3 -B uret_ini.py <Run: bu katman KURULU OLMADAN> <EA INI koku> <cikti NW/unite> [fiyat.json]     Lisans: GPL-3.0-or-later.
   Sayilar ve kumeler oteki katmanlarin son halinden turetilir; Cin nesnelerini degistiren katmandan sonra yeniden kosulur."""
import json,os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','test'))
import db
from uret_hoparlor_yer import YER
RUN,EA,CIK=sys.argv[1:4];D=db.yukle(RUN,EA);BTN,CS,UP,WE=(D.t[k] for k in('CommandButton','CommandSet','Upgrade','Weapon'))
assert 'Upgrade_NWIkinciSilah' not in UP,'cin katmani zaten kurulu'
F={}
def yaz(d,s):F[d]=F.get(d,'')+s.strip('\n')+'\n\n'
al=lambda b,a:next((t[1] for t in b if t[0]==a and len(t)>1),None)
yuv=lambda x:-int(-round(x,4)//5)*5      # 5'in katina YUKARI
CIN=('China','ChinaTankGeneral','ChinaInfantryGeneral','ChinaNukeGeneral');BOSS='BossGeneral'

# ==== erisilen nesneler ve yukseltmeler ===========================================================
def kumeler(o):
    s=[o.g('CommandSet')]+[t[1] for m,ic in o.mod.values() if m=='CommandSetUpgrade' for t in ic if t[0] in('CommandSet','CommandSetAlt')]
    return [x for x in dict.fromkeys(s) if x in CS]
def gez(taraf):
    p=D.t['PlayerTemplate']['Faction'+taraf];is_=[al(p,'StartingBuilding'),al(p,'StartingUnit0')];gor=[];yuk=[]
    while is_:
        n=is_.pop(0)
        if n in gor or n not in D.objs:continue
        gor.append(n)
        for k in kumeler(D.objs[n]):
            for t in CS[k]:
                b=BTN.get(t[1],[]) if len(t)>1 else [];c=al(b,'Command')
                if c in('UNIT_BUILD','DOZER_CONSTRUCT'):is_.append(al(b,'Object'))
                elif c in('PLAYER_UPGRADE','OBJECT_UPGRADE') and al(b,'Upgrade') not in yuk:yuk.append(al(b,'Upgrade'))
    return gor,yuk
G={x[7:]:gez(x[7:]) for x,p in D.t['PlayerTemplate'].items() if al(p,'PlayableSide')=='Yes'}
ESKI={};LISTE={'tank':[],'asker':[],'oyuncu':[],'nesne':[]}

# ==== fiyatlar ====================================================================================
CINLI=('BlackLotus','TankHunter','Hacker','Redguard','MiniGunner','Overlord','Dragon','Gattling')   # Boss'un Cin kokenli birimleri
s='; ---- Fiyatlar: paletli savas araci %15, Kisla birimi %20 ucuz; 5 krediye YUKARI yuvarlanir. Dozer savas araci degildir ----'
for t in CIN+(BOSS,):
    for n in G[t][0]:
        o=D.objs[n];k=o.kind
        if 'STRUCTURE' in k or t==BOSS and not any(c in n for c in CINLI):continue
        if 'INFANTRY' in k:tur,c=('asker',.8)
        elif 'DOZER' not in k and 'AIRCRAFT' not in k and any(m in('W3DTankDraw','W3DOverlordTankDraw') for m,_ in o.mod.values()):tur,c=('tank',.85)
        else:continue
        e=int(float(o.g('BuildCost')));y=yuv(e*c);LISTE[tur].append((n,e,y));s+=f'\nObject {n}\n  BuildCost = {y}\nEnd\n'
yaz('TalentsReforged.ini','; Unite/cin: Cin taraflari. kaynak/cin/uret_ini.py uretti; elle duzenlemeyin.\n'+s)
disari={u for t in G if t not in CIN+(BOSS,) for u in G[t][1]};s='';ORTAK='Upgrade_InfantryCaptureBuilding'
for u in dict.fromkeys(u for t in CIN for u in G[t][1]):
    e=int(float(al(UP[u],'BuildCost') or 0));tur='nesne' if al(UP[u],'Type')=='OBJECT' else 'oyuncu'
    if u in disari:
        assert u==ORTAK,u
        LISTE[tur].append(('Upgrade_NWCinEleGecir',e,yuv(e*1.25)));continue
    LISTE[tur].append((u,e,yuv(e*1.25)));s+=f'\nUpgrade {u}\n  BuildCost = {yuv(e*1.25)}\nEnd\n'
yaz('UpgradeReforged.ini','; Unite/cin: Cin yukseltmeleri %25 pahali. kaynak/cin/uret_ini.py uretti; elle duzenlemeyin.\n'+s)

# ==== Bina Ele Gecirme: ABD, GLA ve Turkiye ile ortak yukseltme; Cin'e ozel pahali kopya ==========
ec=LISTE['oyuncu'][[x[0] for x in LISTE['oyuncu']].index('Upgrade_NWCinEleGecir')][2]
yaz('UpgradeReforged.ini',f'''; Ele Gecirme her tarafin ortak yukseltmesidir. Cin dugmesi bu kopyayi arastirir; bitince Kisla, ozgun yukseltmeyi veren
; gorunmez bir nesne yaratir (TalentsReforged). Askerler ve dugmeler ozgun yukseltmeye bakmayi surdurur.
Upgrade Upgrade_NWCinEleGecir
'''+''.join(f'  {t[0]:<14}= {dict(BuildCost=ec,DisplayName="UPGRADE:NWCinEleGecir").get(t[0]," ".join(t[1:]))}\n' for t in UP[ORTAK])+'End')
yaz('ObjectCreationListReforged.ini','''; Unite/cin: yukseltmelerin yarattigi gorunmez yardimcilar. kaynak/cin/uret_ini.py uretti.
ObjectCreationList OCL_NWCinEleGecir
  CreateObject
    ObjectNames = NWCinEleGecirVeren
    Count       = 1
    Disposition = LIKE_EXISTING
  End
End''')
SIL=''.join(f'  RemoveModule {t}\n' for t in('ModuleTag_01','ModuleTag_SubliminalParts'))
BOS='''  AddModule
    Draw = W3DModelDraw ModuleTag_01_Unite
      DefaultConditionState
        Model = NONE
      End
    End
  End
'''
yaz('TalentsReforged.ini','''; ---- Ele Gecirme'nin Cin kopyasi: Kisla -> gorunmez nesne -> ozgun yukseltme -> nesne silinir ----
; ConflictsWith sart: verilen yukseltme butun modulleri yeniden dolasir (Player::onUpgradeCompleted), modul ise ancak isi bitince
; "yapildi" sayilir (UpgradeMux::giveSelfUpgrade); o olmasa Kisla kendini sonsuz kez tetiklerdi.
ObjectReskin NWCinEleGecirVeren ChinaTankOverlordPropagandaTower
End

Object NWCinEleGecirVeren
  KindOf              = NO_COLLIDE UNATTACKABLE CLICK_THROUGH IGNORED_IN_GUI
  VisionRange         = 0
  ShroudClearingRange = 0
'''+SIL+BOS+'''  RemoveModule ModuleTag_03
  RemoveModule ModuleTag_04
  AddModule
    Behavior = GrantUpgradeCreate ModuleTag_Ver_Unite
      UpgradeToGrant = Upgrade_InfantryCaptureBuilding
      ExemptStatus   = UNDER_CONSTRUCTION
    End
  End
  AddModule
    Behavior = LifetimeUpdate ModuleTag_Omur_Unite
      MinLifetime = 100
      MaxLifetime = 100
    End
  End
End
'''+''.join(f'''
Object {o}
  AddModule
    Behavior = ObjectCreationUpgrade ModuleTag_EleGecir_Unite
      TriggeredBy   = Upgrade_NWCinEleGecir
      ConflictsWith = Upgrade_InfantryCaptureBuilding
      UpgradeObject = OCL_NWCinEleGecir
    End
  End
End
''' for o in [n for t in CIN for n in G[t][0] if n.endswith('ChinaBarracks')]))
KUME={}
def kume(k):return KUME.setdefault(k,{int(t[0]):t[1] for t in CS[k] if len(t)>1})
yeni_dugme=''
for i,b in enumerate(dict.fromkeys(t[1] for x in CIN for n in G[x][0] if n.endswith('ChinaBarracks') for k in kumeler(D.objs[n]) for t in CS[k] if al(BTN[t[1]],'Upgrade')==ORTAK)):
    yb='NW_'+b;yeni_dugme+=f'\nCommandButton {yb}\n'+''.join(f'  {t[0]:<17}= {" ".join(t[1:]) if t[0]!="Upgrade" else "Upgrade_NWCinEleGecir"}\n' for t in BTN[b])+'End\n'
    for x in CIN:
        for n in G[x][0]:
            for k in kumeler(D.objs[n]) if n.endswith('ChinaBarracks') else ():
                h=kume(k)
                for j in [j for j,v in h.items() if v==b]:
                    h[j]=yb;assert 15 not in h;h[15]=b      # 15-18 ekrana cikmaz (ControlBar.h:455); bilgisayar oyuncu ozgun adla buradan alir

# ==== Gatling Topu ================================================================================
TOP=[n for t in CIN+(BOSS,) for n in G[t][0] if n.endswith('GattlingCannon')]
YZ={}
def tek(w):
    if w not in YZ:
        YZ[w]=f'NW{w}Tek';dm=float(al(WE[w],'PrimaryDamage'))*.6
        yaz('WeaponReforged.ini',f'Weapon {YZ[w]}\n'+''.join(f'  {t[0]:<24}= {" ".join(t[1:]) if t[0]!="PrimaryDamage" else round(dm,2)}\n' for t in WE[w])+'End')
    return YZ[w]
yaz('WeaponReforged.ini','; Unite/cin: tek namlulu Gatling Topu; hasar %60, oteki alanlar ozgunle ayni (Zincirli Makineliler carpani dahil). uret_ini.py uretti.')
def cizim(o):
    """EA ciziminin ayni durumlari; 2. Silah'tan once ikinci namlu gizli, atis yalniz birinci namludan."""
    D_,cur=[],None;ust=[]
    for t in o.mod['ModuleTag_01'][1]:
        if cur is None:
            if t[0] in('DefaultConditionState','ConditionState'):cur=(t[0],t[1:],[])
            elif t[0]=='AliasConditionState':D_.append((t[0],t[1:],None))      # kendinden onceki duruma baglanir; sira korunur
            else:assert t[0]=='OkToChangeModelColor',t;ust.append(t)
        elif t[0]=='End':D_.append(cur);cur=None
        else:cur[2].append(t)
    var=D_[0][2];s='  RemoveModule ModuleTag_01\n  AddModule\n    Draw = W3DModelDraw ModuleTag_01_Unite\n'+''.join(f'      {t[0]} = {" ".join(t[1:])}\n' for t in ust)
    for iki in(0,1):
        for tur,kos,al_ in D_:
            if iki and 'PARTIALLY_CONSTRUCTED' in kos:continue      # yapim surerken yukseltme olmaz; AWAITING kalir, SOLD onun takma adidir
            k=list(kos)+['WEAPONSET_PLAYER_UPGRADE']*iki
            if al_ is None:s+='      AliasConditionState = '+' '.join(k)+'\n';continue
            adl={t[0] for t in al_}
            tam=al_+[t for t in var if t[0] not in adl]*iki        # durumlar Default'u miras alir; ikinci takimda acik yazilir
            s+='      '+('DefaultConditionState' if tur[0]=='D' and not iki else 'ConditionState = '+' '.join(k))+'\n'
            for t in tam:
                if t[0] in('WeaponFireFXBone','WeaponMuzzleFlash') and not iki:t=t[:2]+[t[2]+'01']
                s+=f'        {t[0]} = {" ".join(t[1:])}\n'
            s+='        ShowSubObject = BARRELS02 HOUSECOLOR02\n' if iki else '        HideSubObject = BARRELS02 HOUSECOLOR02 MUZZLEFX02\n' if tur[0]=='D' else ''
            s+='      End\n'
    return s+'    End\n  End\n'
s=''
for n in TOP:
    o=D.objs[n];ws=o.ws[0];assert len(o.ws)==1;w1=''
    for t in ws:
        if t[0]=='Conditions':continue
        w1+=f'    {t[0]} = {" ".join(t[1:])}\n'
    w0=w1
    for w in [t[2] for t in ws if t[0]=='Weapon']:w0=w0.replace(w+'\n',tek(w)+'\n')
    assert o.g('UpgradeCameo2') in(None,'None')
    s+=f'''
Object {n}
  BuildCost     = 600
  UpgradeCameo2 = Upgrade_NWIkinciSilah
  WeaponSet
    Conditions = None
{w0}  End
  WeaponSet
    Conditions = PLAYER_UPGRADE
{w1}  End
{cizim(o)}  AddModule
    Behavior = WeaponSetUpgrade ModuleTag_IkinciSilah_Unite
      TriggeredBy = Upgrade_NWIkinciSilah
    End
  End
End
'''
yaz('TalentsReforged.ini','; ---- Gatling Topu: tek namlu, 600 kredi, %40 az hasar; 2. Silah (500) eski gucu ve ikinci namluyu getirir ----'+s)
yaz('UpgradeReforged.ini','''Upgrade Upgrade_NWIkinciSilah
  DisplayName   = UPGRADE:NWIkinciSilah
  Type          = OBJECT
  BuildTime     = 10.0
  BuildCost     = 500
  ButtonImage   = SSOLGattling
  ResearchSound = GattlingTankVoiceUpgrade
End''')
for n in TOP:
    for k in kumeler(D.objs[n]):h=kume(k);assert h.setdefault(1,'NW_Command_IkinciSilah')=='NW_Command_IkinciSilah'

# ==== yayin yapan yardimci nesne ==================================================================
kul=dict((t[0],t[1:]) for t in D.objs['ChinaSpeakerTower'].mod['ModuleTag_06'][1])
yaz('TalentsReforged.ini','''; ---- Hoparlor yayini: PropagandaTowerBehavior yukseltmeyle acilamaz; yayini binaya bagli gorunmez bir nesne yapar ----
; Insansiz arac kalibi: bina olunce ya da satilinca SlavedUpdate onu sahipsiz birakir, PhysicsBehavior yere inince siler; bina el
; degistirirse o da gecer. Menzil, hiz ve oranlar Hoparlor Kulesi'nden. Bonuslar toplanmaz: kosul bitidir (effectLogic), sifa tek
; kaynaktan sayilir (attemptHealingFromSoleBenefactor).
ObjectReskin NWHoparlorYayin ChinaTankOverlordPropagandaTower
End

Object NWHoparlorYayin
  KindOf              = DRONE NO_COLLIDE UNATTACKABLE NO_SELECT CLICK_THROUGH IGNORED_IN_GUI
  VisionRange         = 0
  ShroudClearingRange = 0
'''+SIL+BOS+'''  RemoveModule ModuleTag_03
  AddModule
    Behavior = AIUpdateInterface ModuleTag_03_Unite
      AutoAcquireEnemiesWhenIdle = No
    End
    Locomotor = SET_NORMAL DroneLocomotor
  End
  AddModule
    Behavior = PhysicsBehavior ModuleTag_Fizik_Unite
      Mass                    = 50.0
      KillWhenRestingOnGround = Yes
      AllowBouncing           = No
    End
  End
  AddModule
    Behavior = SlavedUpdate ModuleTag_Bagli_Unite
      GuardMaxRange = 0
    End
  End
  ReplaceModule ModuleTag_04
    Behavior = PropagandaTowerBehavior ModuleTag_04_Unite
'''+''.join(f'      {a:<29} = {" ".join(kul[a])}\n' for a in('Radius','DelayBetweenUpdates','HealPercentEachSecond','UpgradeRequired','UpgradedHealPercentEachSecond'))+'''      PulseFX                       = FX_OverlordPropagandaTowerPropagandaPulse
      UpgradedPulseFX               = FX_OverlordPropagandaTowerSubliminalPulse
    End
  End
End''')
yaz('ObjectCreationListReforged.ini','''ObjectCreationList OCL_NWHoparlorYayin
  CreateObject
    Offset                = X:0 Y:0 Z:20
    ObjectNames           = NWHoparlorYayin
    IgnorePrimaryObstacle = Yes
    Disposition           = LIKE_EXISTING
    Count                 = 1
    RequiresLivePlayer    = Yes
  End
End''')
yaz('TalentsReforged.ini','; ---- Propaganda Merkezi: Bilincalti Mesajlar arastirilinca Hoparlor Kulesi gibi yayin yapar ----'+''.join(f'''
Object {n}
  AddModule
    Behavior = ObjectCreationUpgrade ModuleTag_Yayin_Unite
      TriggeredBy   = Upgrade_ChinaSubliminalMessaging
      UpgradeObject = OCL_NWHoparlorYayin
    End
  End
End
''' for n in [n for t in CIN for n in G[t][0] if n.endswith('ChinaPropagandaCenter')]))

# ==== Cin Piyade: her binaya hoparlor =============================================================
EK=dict(zip(('CommandCenter','PowerPlant','InternetCenter','Barracks','Airfield','SupplyCenter','PropagandaCenter','Bunker','GattlingCannon','NuclearMissileLauncher','WarFactory'),YER))
yaz('UpgradeReforged.ini','''Upgrade Upgrade_NWHoparlor
  DisplayName   = UPGRADE:NWHoparlor
  Type          = OBJECT
  BuildTime     = 10.0
  BuildCost     = 250
  ButtonImage   = SSOLSpeaker
  ResearchSound = SpeakerTowerSelect
End''')
s='';IN=G['ChinaInfantryGeneral'][0]
kullanan={}
for n,o in D.objs.items():
    for k in kumeler(o):kullanan.setdefault(k,set()).add(n)
DEG={}
for n in IN:
    o=D.objs[n]
    if 'STRUCTURE' not in o.kind or n.endswith('SpeakerTower'):continue
    b=n[len('Infa_China'):];m=EK.pop(b);cam=next(i for i in range(1,6) if o.g(f'UpgradeCameo{i}') in(None,'None') and not(b=='GattlingCannon' and i==2))
    govde='';ekset=''
    for k in kumeler(o):
        yk=k
        if k in KUME and k.startswith('ChinaGatt') or not kullanan[k]<={x for x in D.objs if x.startswith('Infa_')}:yk='NWInfa_'+k;h=KUME[yk]=dict(kume(k));
        else:h=kume(k)
        if b=='Bunker':continue
        j=11 if 11 not in h else max(i for i in range(1,11) if i not in h);h[j]='NW_Command_Hoparlor'
        if yk!=k:DEG[k]=yk
    if b=='Bunker':          # 14 yuva dolu: kule kurulana dek "Dur"un yerinde durur, kurulunca eski kume geri gelir
        a,z='NWInfa_ChinaBunkerCommandSet','Infa_ChinaBunkerCommandSetUpgrade';assert kumeler(o)==[z];KUME[a]=dict(kume(z));assert KUME[a][13]=='Command_Stop';KUME[a][13]='NW_Command_Hoparlor'
        KUME.pop(z);govde+=f'  CommandSet    = {a}\n';DEG2={z:a}
        ekset=f'''  AddModule
    Behavior = CommandSetUpgrade ModuleTag_HoparlorKume_Unite
      CommandSet  = {z}
      TriggeredBy = Upgrade_NWHoparlor
    End
  End
'''
    else:
        DEG2=DEG
        if o.g('CommandSet') in DEG:govde+=f'  CommandSet    = {DEG[o.g("CommandSet")]}\n'
    for t,(mm,ic) in o.mod.items():
        if mm=='CommandSetUpgrade' and any(x[1] in DEG2 for x in ic if x[0]=='CommandSet'):
            govde+=f'  ReplaceModule {t}\n    Behavior = CommandSetUpgrade {t}_Unite\n'+''.join(f'      {x[0]} = {DEG2.get(x[1],x[1])}\n' for x in ic)+'    End\n  End\n'
    s+=f'''
Object {n}
  UpgradeCameo{cam} = Upgrade_NWHoparlor
{govde}{ekset}  AddModule
    Draw = W3DModelDraw ModuleTag_HoparlorCiz_Unite
      OkToChangeModelColor = Yes
      DefaultConditionState
        Model = NONE
      End
      ConditionState = RIDER8
        Model = {m}
      End
      ConditionState = RIDER8 SOLD
        Model = NONE
      End
    End
  End
  AddModule
    Behavior = ModelConditionUpgrade ModuleTag_HoparlorGor_Unite
      TriggeredBy   = Upgrade_NWHoparlor
      ConditionFlag = RIDER8
    End
  End
  AddModule
    Behavior = ObjectCreationUpgrade ModuleTag_HoparlorYayin_Unite
      TriggeredBy   = Upgrade_NWHoparlor
      UpgradeObject = OCL_NWHoparlorYayin
    End
  End
End
'''
assert not EK,EK
yaz('TalentsReforged.ini','; ---- Cin Piyade: her binaya hoparlor. Kule ayri cizimdir (RIDER8 kosulu binalarda bostur); yayini NWHoparlorYayin yapar ----'+s)

# ==== dugmeler, kumeler ===========================================================================
yaz('CommandSetReforged.ini','; Unite/cin: dugmeler ve kumeler. Kume yeniden yazilinca butunuyle degisir. kaynak/cin/uret_ini.py uretti.'+yeni_dugme+''.join(f'''
CommandButton NW_Command_{a}
  Command          = OBJECT_UPGRADE
  Upgrade          = Upgrade_NW{a}
  Options          = OK_FOR_MULTI_SELECT
  TextLabel        = CONTROLBAR:UpgradeNW{a}
  ButtonImage      = {r}
  ButtonBorderType = UPGRADE
  DescriptLabel    = CONTROLBAR:ToolTipUpgradeNW{a}
End
''' for a,r in(('IkinciSilah','SSOLGattling'),('Hoparlor','SSOLSpeaker')))+''.join(f'\nCommandSet {k}\n'+''.join(f'  {i:<2} = {h[i]}\n' for i in sorted(h))+'End\n' for k,h in KUME.items()))
os.makedirs(f'{CIK}/cin/ini-ek',exist_ok=True)
for d in F:open(f'{CIK}/cin/ini-ek/{d}','w',newline='\n').write(F[d].rstrip()+'\n')
if len(sys.argv)>4:json.dump(LISTE,open(sys.argv[4],'w'),indent=0)
print({d:len(s) for d,s in F.items()},{k:len(v) for k,v in LISTE.items()},len(KUME),'kume')
