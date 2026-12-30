# cin2 katmanının portre ve düğmeleri: ucak/gorsel.py'nin sahnesi, bu modellerin kamera ayarıyla. Yalnız kendi modellerimizin render'ı. Lisans: GPL-3.0-or-later.
# Kullanım: python -I gorsel.py <çıktı klasörü> <model> [<model> ...]
import os, re
YENI = {'NWHelix': ((86, -52, 34), (1, 0, 9), 62, 30, (-4, 8), ('TURRETFX03',)), 'NWH6': ((76, -50, 40), (0, 0, 5), 66, 40, (-6, 16), ('LANDINGGEAR',)),
        'NWGenisUs': ((-190, -250, 170), (-10, 0, 2), 62, 0, (0, 0), ()), 'NWYesil': ((98, -78, 52), (0, 0, 21), 50, 0, (0, 0), ())}
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ucak', 'gorsel.py'), encoding='utf8').read()
s, n = re.subn(r'(?s)^AYAR = \{.*?\)\}\n', 'AYAR = YENI\n', s, flags=re.M); assert n == 1
exec(compile(s, 'gorsel', 'exec'))
