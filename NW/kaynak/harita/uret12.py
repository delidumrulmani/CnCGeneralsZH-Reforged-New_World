"""Kosova 1-2'yi üretir:  python3 uret12.py <çıktı klasörü>
  haritalar/<ad>/            pakete girer
  test-haritalar/<ad>_T/     yalnız ölçüm: yenilgi kapalı, dalgalar süre sonunda ölür; pakete ve git'e GİRMEZ
  goruntu-haritalar/<ad>_G/  yalnız ekran görüntüsü: düşmansız, açık harita, 6 kamera noktası; kareler.json. Pakete GİRMEZ
  onizleme/<ad>.png          kuşbakışı renkli önizleme
  ortak-ek.str               ceviri/ortak.str'ye eklenecek etiketler
Başka makinede: NW_KOD=<reforged>/GeneralsMD/Code (betik tabloları oradan okunur; varsayılan bu deponun kendisi)."""
import os, sys, kare_plani
import arazi, etiketler, gorev_kosova01, gorev_kosova02
from nwharita import BURASI, YASAK_BOY

GOREVLER = [(gorev_kosova01, 'map_bas_01.ini', etiketler.K01), (gorev_kosova02, 'map_bas_02.ini', etiketler.K02)]
# görüntü kopyasının kamera noktaları (tasarım birimi: sütun, satır)
KAMERA = {'Kosovo01_FirstStand': [(8.75, 19.0), (12.6, 11.6), (3.2, 14.6), (10, 5), (13, 23.4), (10, 30)],
          'Kosovo02_SchoolShield': [(8.6, 20.2), (11, 8.4), (9.5, 36.6), (3.6, 9.6), (17, 24), (15.6, 6.4)]}
def oku(ad): return open(os.path.join(BURASI, ad), encoding='ascii').read()

def main(cikti):
    for g, bas, metin in GOREVLER:
        for kok, ek, test in (('haritalar', '', False), ('test-haritalar', '_T', True)):
            ad = g.AD + ek; d = os.path.join(cikti, kok, ad)
            h = g.uret(os.path.join(d, ad + '.map'), test=test)
            ini = oku(bas) + oku('map_ortak.ini') + kare_plani.ini(bas[8:10])
            assert '\nGameData' not in ini and all('Object NW_InsaYasagi%d\n' % k in ini for k in YASAK_BOY)
            open(os.path.join(d, 'map.ini'), 'wb').write(ini.replace('\n', '\r\n').encode('ascii'))
            open(os.path.join(d, 'map.str'), 'wb').write(etiketler.str_yaz(metin))
        y = os.path.join(cikti, 'haritalar', g.AD, g.AD + '.map'); arazi.onizleme(y, os.path.join(cikti, 'onizleme', g.AD + '.png'), K=.8)
        arazi.goruntu_kopyasi(y, os.path.join(cikti, 'goruntu-haritalar'), [arazi.n.dxy(*p) for p in KAMERA[g.AD]])
    open(os.path.join(cikti, 'ortak-ek.str'), 'wb').write(etiketler.str_yaz(etiketler.ortak_ek()))
if __name__ == '__main__': main(sys.argv[1])
