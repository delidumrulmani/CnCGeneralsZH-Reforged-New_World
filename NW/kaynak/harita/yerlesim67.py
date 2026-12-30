"""Doğal harita yerleşim planı, görev 6-7. Koordinat: tasarım hücresi (sütun, satır; satır 0 = kuzey), ondalıklı olabilir.
Simetri ve eşit aralık yok: bir yoğun çekirdek, bir seyrek mezra, tek evler, boş nefes alanları."""
PLAN = {
 '06': dict(   # buzul vadisi: iki kuzey yolu, ortada sırt; köy güney girişinde, mezra kuzey sırtının eteğinde
    cekirdek=[dict(ad='Guney koyu', sokak=[(8.6, 34), (6.4, 33.4), (4.6, 34.4), (4, 36), (4.3, 38.6)], ev=9, yikik=.45, park=(6.4, 36), dukkan=2)],
    mezra=[dict(ad='Kuzey mezrasi', sokak=[(6.4, 7), (9, 6.6), (9.3, 7.4), (9.3, 9.2)], ev=4, yikik=.6)],
    tekev=[(13.6, 27.3, .2), (3.3, 23.6, 1), (16.8, 14.6, 0), (15.4, 34.2, 1), (14.2, 37.4, .4), (13.7, 8.2, 1.3)], tarla=[(14.6, 35.8), (15.9, 25.6)],
    orman=[(2, 7, 9), (17.5, 7.5, 9), (1.6, 14.5, 10), (18, 16.5, 9), (2, 25.5, 9), (17.8, 27, 10), (3, 37.5, 8), (17.8, 35.5, 8), (9.6, 14.4, 6)],
    bos=[(9.5, 27.5), (12.5, 8.5)], enkaz=[(8.3, 35.8), (11.3, 31), (6.2, 12.4), (12.3, 15.2)], barikat=[(9.5, 25.6)],
    kamera=['Waypoint_HQ_Pos', (5.6, 35.2), (9, 7.6), 'Waypoint_Hill_5', 'Waypoint_Hill_9', 'Waypoint_Hill_1']),
 '07': dict(   # dar boğaz: çekirdek batı-kuzey kolları arasında, doğuda yıkık mahalle, kuzeyde çiftlikler
    cekirdek=[dict(ad='Bogaz koyu', sokak=[(3, 18), (6, 17.6), (6.3, 19), (6.3, 21.8)], ev=8, yikik=.7, park=(6.6, 15.9), dukkan=3)],
    mezra=[dict(ad='Dogu mahallesi', sokak=[(16, 15), (13.6, 15.4), (13.4, 17), (13.3, 21.6)], ev=6, yikik=.85),
           dict(ad='Bati ciftlikleri', sokak=[(3, 8), (6, 8.5), (6.2, 10), (6.2, 13)], ev=3, yikik=.6)],
    tekev=[(12.6, 5.6, 1), (13, 8.2, 1), (6.4, 6.2, 0), (12.7, 2.2, 1), (6.8, 3, 0), (18.4, 13, 1)], tarla=[(13.2, 10.8)],
    orman=[(1, 5, 8), (18.7, 5, 9), (6.6, 5.3, 6), (.9, 14, 8), (18.8, 23, 9), (1, 23, 8), (13.2, 13, 6), (1, 32, 8), (18.6, 32, 9)],
    bos=[(10.6, 13.5), (9.2, 23)], enkaz=[(4.3, 5.6), (10.4, 8.6), (16.4, 9.4), (3, 16.4), (10.3, 18.6), (15.9, 20.4), (9.2, 21.4)],
    barikat=[(4, 21.8), (14.9, 21.6)],
    kamera=[(9.5, 27.5), (6.4, 18.6), (13.4, 18), (9.6, 8), 'Waypoint_Cam_Bati', 'Waypoint_Boss_Spawn'])}
