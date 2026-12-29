# Dört simge (100x80, kendi çizimimiz): Yeni Nesil Motorlar 1-3, Saha Tamiri. python simge.py <çıktı NWAbd1Simge.tga>. Lisans: GPL-3.0-or-later.
import math,sys
from PIL import Image,ImageDraw,ImageFilter
S=4;W,H=100*S,80*S;t=Image.new('RGB',(256,256));P=lambda *q:[(x*S,y*S) for x,y in q]
def zemin(a,b):
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):k=y/H;d.line([(0,y),(W,y)],fill=tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3)))
    return im
def parla(im,f,r,renk):
    m=Image.new('L',(W,H));f(ImageDraw.Draw(m));return Image.composite(Image.new('RGB',(W,H),renk),im,m.filter(ImageFilter.GaussianBlur(r*S)))
def motor(n):
    im=zemin((44,60,84),(16,20,30));u=26+9*n                  # alev boyu kademeyle uzar
    for g,r,k in((13,3.4,(210,70,20)),(9,1.8,(255,160,50)),(5,1.0,(150,200,255)),(2.4,.5,(245,250,255))):
        im=parla(im,lambda d:d.polygon(P((58,38-g),(58,38+g),(58-u*(.6+g/33),38)),fill=255),r,k)
    d=ImageDraw.Draw(im);d.polygon(P((96,22),(74,20),(58,25),(58,51),(74,56),(96,54)),fill=(108,116,124),outline=(40,46,52))
    for i in range(5):x=62+i*7;d.line(P((x,24-i*.8),(x,52+i*.8)),fill=(74,82,90),width=S)
    d.rectangle(P((74,20),(77,56)),fill=(148,156,162));d.ellipse(P((54.5,25),(61.5,51)),fill=(58,50,46),outline=(150,140,128),width=S)
    for i in range(n):
        x=8+i*13;d.polygon(P((x,74),(x+5.5,66),(x+11,74),(x+11,78),(x+5.5,70),(x,78)),fill=(255,206,70),outline=(70,50,10))
    return im
def tamir():
    im=zemin((104,112,98),(52,54,42));d=ImageDraw.Draw(im)
    d.polygon(P((10,60),(16,50),(80,50),(90,60),(84,70),(18,70)),fill=(70,72,52),outline=(30,32,24));d.polygon(P((30,50),(36,40),(62,40),(68,50)),fill=(92,94,68),outline=(30,32,24))
    for x in range(22,84,12):d.ellipse(P((x-5,58),(x+5,68)),fill=(44,44,36),outline=(110,112,86),width=S)
    a=math.radians(-42);c,s=math.cos(a),math.sin(a);R=lambda *q:P(*[(50+x*c-y*s,34+x*s+y*c) for x,y in q])          # İngiliz anahtarı
    ana=[(-32,-4.5),(18,-4.5),(22,-10),(34,-10),(29,-3.5),(29,3.5),(34,10),(22,10),(18,4.5),(-32,4.5)]
    d.polygon(R(*[(x+1.6,y+2.2) for x,y in ana]),fill=(24,24,20));d.polygon(R(*ana),fill=(206,210,212),outline=(60,64,66))
    q=R((-32,0))[0];d.ellipse((q[0]-7*S,q[1]-7*S,q[0]+7*S,q[1]+7*S),fill=(206,210,212),outline=(60,64,66));d.ellipse((q[0]-3*S,q[1]-3*S,q[0]+3*S,q[1]+3*S),fill=(70,74,62));d.line(R((-24,-1.5),(18,-1.5)),fill=(248,250,250),width=S)
    for x,y in((78,20),(84,30),(72,30)):im=parla(im,lambda e:e.polygon(P((x,y-7),(x+1.4,y-1.4),(x+7,y),(x+1.4,y+1.4),(x,y+7),(x-1.4,y+1.4),(x-7,y),(x-1.4,y-1.4)),fill=255),.5,(255,226,130))
    return im
for i,im in enumerate((motor(1),motor(2),motor(3),tamir())):t.paste(im.resize((100,80),Image.LANCZOS),(i%2*102,i//2*82))
t.save(sys.argv[1])
