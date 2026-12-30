"""Çizgi roman kareleri: hangi kare hangi sözde çıkar. nwharita.py (betikler, nesneler) ve kare/kareler.py (W3D, doku) aynı tabloyu okur.
Kare kodu: S<sahne>K<kare>; PNG adı sahne_s00_k1.png. Karesi yazılmamış söz son kareyi korur (yalnız DEĞİŞİMLER yazılır).
Bir kare tek haritada kullanılır: K1 kareleri çoğu kez önceki görevin zaferidir."""
ACILIS = {      # görev: [(söz etiketinin sonu, kare)], oynanış sırasıyla
 '01': [('Prolog1', 'S00K1'), ('Prolog4', 'S00K2'), ('Prolog6', 'S00K3'), ('Prolog9', 'S00K4'), ('Hikaye1', 'S01K1'), ('Hikaye2', 'S01K3'), ('Hikaye4', 'S01K1'),
        ('Brifing1', 'S01K2'), ('Mehmet1', 'S01K1'), ('Ahmet2', 'S01K2')],
 '02': [('Hikaye1', 'S02K2'), ('Hikaye2', 'S02K3'), ('Hikaye3', 'S02K2'), ('Elena1', 'S02K3'), ('Brifing2', 'S02K2'), ('Drita1', 'S02K4'), ('Ahmet1', 'S02K2'),
        ('Drita2', 'S02K4'), ('Drita3', 'S02K3')],
 '03': [('Hikaye1', 'S03K2'), ('Hikaye2', 'S03K3'), ('Hikaye3', 'S03K4'), ('Hikaye4', 'S03K2'), ('Brifing1', 'S03K3'), ('Brifing2', 'S03K4'), ('Dren1', 'S03K2'),
        ('Mehmet1', 'S03K3'), ('Selim1', 'S03K4')],
 '04': [('Hikaye1', 'S04K2'), ('Hikaye3', 'S04K3'), ('Hikaye5', 'S04K2'), ('Brifing1', 'S04K3'), ('Brifing2', 'S04K4'), ('Arben1', 'S04K3'), ('Mehmet1', 'S04K4')],
 '05': [('Hikaye1', 'S05K2'), ('Hikaye4', 'S05K4'), ('Brifing1', 'S05K2'), ('Luan1', 'S05K3'), ('Mehmet1', 'S05K4'), ('Selim1', 'S05K3'), ('Mehmet2', 'S05K4')],
 '06': [('Hikaye1', 'S06K4'), ('Hikaye2', 'S06K3'), ('Hikaye4', 'S06K4'), ('Brifing1', 'S06K3'), ('Brifing2', 'S06K4'), ('Mehmet1', 'S06K2'), ('Milorad1', 'S06K3'),
        ('Ahmet1', 'S06K4'), ('Milorad2', 'S06K3')],
 '07': [('Hikaye1', 'S07K4'), ('Hikaye2', 'S07K3'), ('Ahmet1', 'S07K2'), ('Mehmet1', 'S07K4'), ('Ahmet2', 'S07K3'), ('Brifing1', 'S07K2'), ('BrifingYanit1', 'S07K4')],
}
# kamera oyuncunun birliğine döner: bu söz canlı haritada geçer (son açılış sözü; o sözün kendi karesi varsa Hedef). (söz, durak; None = açılış kamerası)
DONUS = {'01': ('Ahmet3', 'Waypoint_Cam_Pan_End'), '02': ('Selim1', None), '03': ('Hedef', None), '04': ('Selim1', None), '05': ('Hedef', None), '06': ('Mehmet2', None), '07': ('Ahmet3', None)}
ZAFER = {'01': [('Zafer', 'S02K1')], '02': [('Zafer1', 'S03K1')], '03': [('Zafer1', 'S04K1')], '04': [('Zafer1', 'S05K1')], '05': [('Zafer1', 'S06K1')], '06': [('Zafer1', 'S07K1')],
         '07': [('Zafer1', 'S08K1'), ('Zafer3', 'S08K2'), ('Zafer5', 'S08K3'), ('Zafer8', 'S08K4')]}
SON_KARE_PAY = {'NW_K07_Zafer8': 4.0}          # kısa son sözün karesi ekranda kalsın (gerçek sn)
HEPSI = ['S%02dK%d' % (s, k) for s, n in enumerate((4, 3, 4, 4, 4, 4, 4, 4, 4)) for k in range(1, n + 1)]
def gorev_kareleri(no):
    """görevin kareleri, ilk görünüş sırasıyla"""
    return list(dict.fromkeys(k for _, k in ACILIS[no] + ZAFER[no]))
YER = {k: i for no in ACILIS for i, k in enumerate(gorev_kareleri(no))}      # kare: haritadaki yükseklik sırası
assert sorted(HEPSI) == sorted(k for no in ACILIS for k in gorev_kareleri(no)), 'her kare tam bir haritada olmalı'

# ---------------------------------------------------------------- sahne geometrisi (W3D ile aynı)
TABAN_Z, ARALIK_Z = 1600.0, 200.0        # levhanın nesneye göre yüksekliği: oyuncu kamerası en çok ~900; uçaklar ~200
UZAKLIK = 60.0                            # kamera levhaya buradan, dik bakar (yakın düzlem 10)
def nesne(k): return 'NW_Kare_' + k
def model(k): return 'NWK' + k            # W3D ve doku adı
KEMIK = 'KAMERA'
def ini(no):
    """map.ini parçası: yalnız bu haritanın kareleri. INERT: inşaya, seçime, hedef aramaya kapalı; kendi çevresini hep açık tutar (levha sisten kararmaz)."""
    r = ['; --- Cizgi roman kareleri (kaynak: kaynak/harita/kare_plani.py, kaynak/kare/kareler.py). Betik kamerayi modelin %s kemigine baglar;' % KEMIK,
         '; levha yerden %d+ birim yukarida ve yalniz yukaridan gorunur. ShroudClearingRange: levhanin altindaki hucreler hep acik, kare kararmaz.' % TABAN_Z]
    for k in gorev_kareleri(no):
        r += ['Object ' + nesne(k), '  AddModule', '    Draw = W3DModelDraw ModuleTag_01', '      DefaultConditionState', '        Model         = ' + model(k),
              '        Animation     = %s.%s' % (model(k), model(k)), '        AnimationMode = LOOP', '      End', '    End', '  End',
              '  KindOf = IMMOBILE INERT NO_COLLIDE NO_SELECT UNATTACKABLE IGNORED_IN_GUI', '  RadarPriority       = NOT_ON_RADAR',
              '  VisionRange         = 0.0', '  ShroudClearingRange = 100.0', '  AddModule', '    Body = ActiveBody ModuleTag_02', '      MaxHealth     = 100.0', '      InitialHealth = 100.0', '    End', '  End',
              '  Geometry            = CYLINDER', '  GeometryMajorRadius = 5.0', '  GeometryMinorRadius = 5.0', '  GeometryHeight      = 5.0', '  GeometryIsSmall     = Yes', 'End', '']
    return '\n'.join(r)
