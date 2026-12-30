# Taarruz katmanının portre ve düğmeleri: ucak/gorsel.py'nin sahnesi, bu modellerin kamera ayarıyla. Yalnız kendi modellerimizin render'ı. Lisans: GPL-3.0-or-later.
# Kullanım: python -I gorsel.py <çıktı klasörü> <model> [<model> ...]
import os, re
_J = ('BURNERFX01', 'BURNERFX02', 'BURNERFX03', 'BURNERFX04', 'LANDINGGEAR')
YENI = {'NWKomur': ((78, -88, 62), (0, 0, 16), 58, 0, (0, 0), ()), 'NWGaz': ((86, -92, 58), (0, -1, 13), 62, 0, (0, 0), ()), 'NWBombUs': ((-190, -250, 170), (-14, 0, 2), 62, 0, (0, 0), ()),
        'NWQuad': ((15, -12, 8), (0, 0, .1), 62, 20, (0, 10), ('TURRETFX01', 'DRNARMR01')), 'NWB1': ((76, -50, 40), (.5, 0, 5), 72, 40, (-6, 18), _J), 'NWB52': ((84, -56, 44), (0, 0, 5), 72, 40, (-6, 16), _J), 'NWSr72': ((62, -40, 34), (1, 0, 4.4), 74, 40, (-6, 20), _J)}
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ucak', 'gorsel.py'), encoding='utf8').read()
s, n = re.subn(r'(?s)^AYAR = \{.*?\)\}\n', 'AYAR = YENI\n', s, flags=re.M); assert n == 1
exec(compile(s, 'gorsel', 'exec'))
