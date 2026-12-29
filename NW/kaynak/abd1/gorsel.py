# v2-abd1 katmanının portre ve düğmeleri: ucak/gorsel.py'nin sahnesi, bu modellerin kamera ayarıyla. Yalnız kendi modellerimizin render'ı. Lisans: GPL-3.0-or-later.
# Kullanım: python -I gorsel.py <çıktı klasörü> <model> [<model> ...]
import os, re
_J = ('BURNERFX01', 'BURNERFX02', 'LANDINGGEAR', 'TANKUP01', 'WEAPONA05')
YENI = {'NWF14': ((66, -46, 38), (0, 0, 5.4), 76, 40, (-6, 20), _J), 'NWF18': ((62, -44, 34), (-.6, 0, 5.8), 76, 40, (-6, 20), _J), 'NWYf': ((64, -44, 40), (.6, 0, 5.2), 74, 40, (-6, 20), _J),
        'NWHercules': ((50, -40, 26), (3.6, 0, 8.6), 52, 0, (0, 0), ())}
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ucak', 'gorsel.py'), encoding='utf8').read()
s, n = re.subn(r'(?s)^AYAR = \{.*?\)\}\n', 'AYAR = YENI\n', s, flags=re.M); assert n == 1
if os.environ.get('KARE'): s = s.replace('sc.frame_set(3)', 'sc.frame_set(%d)' % int(os.environ['KARE']))
exec(compile(s, 'gorsel', 'exec'))
