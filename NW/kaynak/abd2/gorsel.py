# abd2 katmanının portre ve düğmeleri: ucak/gorsel.py'nin sahnesi, bu modellerin kamera ayarıyla. Yalnız kendi modellerimizin render'ı. Lisans: GPL-3.0-or-later.
# Kullanım: python -I gorsel.py <çıktı klasörü> <model> [<model> ...]
import os, re
_J = ('TURRETFX01',)
YENI = {'NWUydu': ((150, -175, 120), (2, 0, 11), 62, 0, (0, 0), ()), 'NWRayTank': ((52, -40, 28), (3, 0, 5), 62, 20, (0, 0), _J), 'NWRayKule': ((44, -36, 26), (1, 0, 7), 58, 20, (0, 0), _J),
        'NWStryker': ((50, -40, 27), (2, 0, 6.5), 62, 20, (0, 0), _J), 'NWSentinel': ((30, -24, 18), (0, 0, 5.2), 58, 20, (0, 0), _J)}
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ucak', 'gorsel.py'), encoding='utf8').read()
s, n = re.subn(r'(?s)^AYAR = \{.*?\)\}\n', 'AYAR = YENI\n', s, flags=re.M); assert n == 1
exec(compile(s, 'gorsel', 'exec'))
