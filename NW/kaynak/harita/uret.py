"""Yedi Kosova haritasını üretir:  python -B uret.py <çıktı klasörü>
Her grup ayrı süreçte çalışır: etiket tabloları birbirine karışmasın."""
import os, subprocess, sys

if __name__ == '__main__':
    burasi = os.path.dirname(os.path.abspath(__file__)); cikti = os.path.abspath(sys.argv[1])
    for ad in ('uret12', 'uret345', 'uret67'):           # ortak-ek.str ve kampanya-parca.ini gruba özgü: ayrı klasör
        subprocess.run([sys.executable, '-B', os.path.join(burasi, ad + '.py'), os.path.join(cikti, ad[4:])], check=True)
