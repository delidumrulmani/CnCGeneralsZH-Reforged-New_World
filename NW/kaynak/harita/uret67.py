"""Kosova 6-7'yi üretir:  python3 -B uret67.py <çıktı klasörü> [dekorsuz]
haritalar/<ad>/ · test-haritalar/<ad>_T/ · ortak-ek.str · kampanya-parca.ini · onizleme/<ad>.png"""
import os, sys, kare_plani
import etiketler67, gorev_kosova06, gorev_kosova07
from nwharita import BURASI, YASAK_BOY
GOREVLER = [(gorev_kosova06, '06', etiketler67.K06), (gorev_kosova07, '07', etiketler67.K07)]
def oku(ad): return open(os.path.join(BURASI, ad), encoding='ascii').read()
def kampanya():
    r = ['; Kosova 6-7: kosova.ini icindeki Campaign GEN_USA blogunun sonuna girer.',
         "; Mission05 blogunda 'NextMission Mission06' satiri olmali. Mission07 son gorevdir: NextMission yok."]
    for g, no, _ in GOREVLER:
        r += ['  Mission Mission%s' % no, '    Map Maps\\%s\\%s.map' % (g.AD, g.AD)] + (['    NextMission Mission07'] if no == '06' else [])
        r += ['    ObjectiveLine0 GUI:Objectives:'] + ['    ObjectiveLine%d LOAD:NW_K%s_%d' % (i, no, i) for i in (1, 2, 3)]
        r += ['    UnitNames0 OBJECT:Ranger', '    UnitNames1 MAP:NW_YuzbasiMehmet', '    UnitNames2 OBJECT:FireBase',
              '    LocationNameLabel MAP:NW_Kosovo%s' % no, '    VoiceLength = 0', '  END']
    return ('\r\n'.join(r) + '\r\n').encode('ascii')
def main(cikti, dekorlu=True):
    dek = {}
    if dekorlu: import dogal67; dek = dogal67.DEKOR
    hs = {}
    for g, no, metin in GOREVLER:
        for kok, ek, test in (('haritalar', '', False), ('test-haritalar', '_T', True)):
            ad = g.AD + ek; d = os.path.join(cikti, kok, ad)
            h = g.uret(os.path.join(d, ad + '.map'), test=test, dekor=dek.get(no))
            ini = oku('map_bas_%s.ini' % no) + oku('map_ortak.ini') + kare_plani.ini(no)
            assert all('Object NW_InsaYasagi%d\n' % k in ini for k in YASAK_BOY)
            assert '\nGameData' not in ini, 'GameData blogu haritayi bos yukletir'
            open(os.path.join(d, 'map.ini'), 'wb').write(ini.replace('\n', '\r\n').encode('ascii'))
            open(os.path.join(d, 'map.str'), 'wb').write(etiketler67.str_yaz(metin))
            if not test: hs[g.AD] = h; print(h.izgara())
    open(os.path.join(cikti, 'ortak-ek.str'), 'wb').write(etiketler67.str_yaz(etiketler67.ortak_ek()))
    open(os.path.join(cikti, 'kampanya-parca.ini'), 'wb').write(kampanya())
    if dekorlu:
        import arazi
        for g, no, _ in GOREVLER:
            y = os.path.join(cikti, 'haritalar', g.AD, g.AD + '.map'); nk = dogal67.kameralar(no, hs[g.AD])
            arazi.onizleme(y, os.path.join(cikti, 'onizleme', g.AD + '.png'), noktalar=nk)
            print(arazi.goruntu_kopyasi(y, os.path.join(cikti, 'goruntu-haritalar'), nk))
    return hs
if __name__ == '__main__': main(sys.argv[1], 'dekorsuz' not in sys.argv[2:])
