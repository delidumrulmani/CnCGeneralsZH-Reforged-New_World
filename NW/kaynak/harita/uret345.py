"""Kosova 3-5 üretimi:  python3 uret345.py <çıktı klasörü> [--dekorsuz]"""
import os, sys, kare_plani
sys.dont_write_bytecode = True
import etiketler345 as et
import gorev_kosova03 as g3, gorev_kosova04 as g4, gorev_kosova05 as g5
import dekor345, arazi
from nwharita import BURASI
GOREVLER = [(g3, 'map_bas_03.ini', et.K03, dekor345.k03), (g4, 'map_bas_04.ini', et.K04, dekor345.k04), (g5, 'map_bas_05.ini', et.K05, dekor345.k05)]
oku = lambda ad: open(os.path.join(BURASI, ad), encoding='ascii').read()
KAMPANYA = [('03', g3, 'OBJECT:Ranger', 'MAP:NW_YuzbasiMehmet', 'OBJECT:FireBase'), ('04', g4, 'OBJECT:Ranger', 'MAP:NW_YuzbasiMehmet', 'OBJECT:Humvee'),
            ('05', g5, 'OBJECT:Ranger', 'MAP:NW_YuzbasiMehmet', 'OBJECT:Pathfinder')]

def main(cikti, dekorlu=True):
    haritalar = {}
    for g, bas, metin, dk in GOREVLER:
        for kok, ek, test in (('haritalar', '', False), ('test-haritalar', '_T', True)):
            ad = g.AD + ek; d = os.path.join(cikti, kok, ad)
            h = g.uret(os.path.join(d, ad + '.map'), test=test, dekor=dk if dekorlu else None)
            ini = oku(bas) + oku('map_ortak.ini') + kare_plani.ini(bas[8:10]); assert '\nGameData' not in ini
            open(os.path.join(d, 'map.ini'), 'wb').write(ini.replace('\n', '\r\n').encode('ascii'))
            open(os.path.join(d, 'map.str'), 'wb').write(et.str_yaz(metin))
            if not test:
                haritalar[g.AD] = h
                arazi.goruntu_kopyasi(os.path.join(d, ad + '.map'), os.path.join(cikti, 'goruntu-haritalar'), h.gozler)
                arazi.onizleme(os.path.join(d, ad + '.map'), os.path.join(cikti, 'onizleme', ad + '.png'), noktalar=h.gozler)
    open(os.path.join(cikti, 'ortak-ek.str'), 'wb').write(et.str_yaz(et.EK))
    s = "; Kosova 3-5: kosova.ini'deki Campaign GEN_USA icine, Mission02'den sonra. Mission02'ye 'NextMission Mission03' eklenir.\n" \
        "; Mission05 'NextMission Mission06' gorev 6 blogunu bekler; o yoksa satir silinir.\n"
    for no, g, *birim in KAMPANYA:
        s += '  Mission Mission%s\n    Map Maps\\%s\\%s.map\n    NextMission Mission%02d\n    ObjectiveLine0 GUI:Objectives:\n' % (no, g.AD, g.AD, int(no) + 1)
        s += ''.join('    ObjectiveLine%d LOAD:NW_K%s_%d\n' % (i, no, i) for i in (1, 2, 3)) + ''.join('    UnitNames%d %s\n' % (i, u) for i, u in enumerate(birim))
        s += '    LocationNameLabel %s\n    VoiceLength = 0\n  END\n' % g.ETIKET_AD
    open(os.path.join(cikti, 'kampanya-parca.ini'), 'wb').write(s.replace('\n', '\r\n').encode('ascii'))
    return haritalar
if __name__ == '__main__':
    for ad, h in main(sys.argv[1], '--dekorsuz' not in sys.argv).items(): print(ad, getattr(h, 'dekor_ozet', '')); print(h.izgara() if '--izgara' in sys.argv else '')
