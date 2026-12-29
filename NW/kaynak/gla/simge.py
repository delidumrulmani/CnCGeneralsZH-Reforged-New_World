# Geliştirme simgeleri (100x80, kendi çizimimiz). python simge.py <NWGlaSimge.tga> <NWYukSimge.tga> <önizleme.png>. Kademe: sağ altta 1-3 altın şerit. Lisans: GPL-3.0-or-later.
import sys,math
from PIL import Image,ImageDraw,ImageFilter
S=4;W,H=100*S,80*S;P=lambda *q:[(x*S,y*S) for x,y in q]
def zemin(a,b):
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):k=y/H;d.line([(0,y),(W,y)],fill=tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3)))
    return im
def parla(im,f,r,renk):
    m=Image.new('L',(W,H));f(ImageDraw.Draw(m));return Image.composite(Image.new('RGB',(W,H),renk),im,m.filter(ImageFilter.GaussianBlur(r*S)))
def serit(im,k):
    d=ImageDraw.Draw(im)
    for i in range(k):
        y=70-i*9;q=[(74,y),(84,y-7),(94,y),(94,y+5),(84,y-2),(74,y+5)];d.polygon(P(*q),fill=(236,186,60),outline=(60,38,8));d.line(P(*q,q[0]),fill=(60,38,8),width=S//2*2)
    return im
def carklar(d,x,y,r,n,renk,ic):
    q=[]
    for i in range(n*4):a=2*math.pi*i/(n*4);k=r if i%4<2 else r*.78;q.append((x+k*math.cos(a),y+k*math.sin(a)))
    d.polygon(P(*q),fill=renk,outline=(34,28,24));d.ellipse(P((x-r*.34,y-r*.34),(x+r*.34,y+r*.34)),fill=ic)
def hurda():
    im=zemin((104,78,48),(40,28,20));d=ImageDraw.Draw(im)
    d.polygon(P((4,70),(18,50),(40,56),(58,46),(80,56),(96,70)),fill=(66,52,40));d.polygon(P((10,60),(26,34),(34,38),(20,64)),fill=(140,124,100),outline=(40,32,26))
    carklar(d,42,40,20,9,(158,146,128),(48,36,28));carklar(d,68,52,13,8,(176,104,56),(48,36,28));d.rectangle(P((60,18),(66,42)),fill=(120,116,110));d.polygon(P((56,20),(58,8),(63,14),(68,8),(70,20)),fill=(150,146,138),outline=(40,34,30));return im
def hedefleme():
    im=zemin((28,56,48),(8,20,18));d=ImageDraw.Draw(im);d.polygon(P((22,58),(30,46),(66,46),(76,58)),fill=(64,82,70));d.polygon(P((38,46),(42,36),(58,36),(62,46)),fill=(76,96,82))
    for r in(27,17):d.ellipse(P((50-r,42-r),(50+r,42+r)),outline=(120,240,160),width=S)
    for a in((14,42,36,42),(64,42,86,42),(50,6,50,28),(50,56,50,78)):d.line(P(a[:2],a[2:]),fill=(120,240,160),width=S)
    return parla(im,lambda d:d.ellipse(P((47,39),(53,45)),fill=255),1,(255,80,50))
def uretim():
    im=zemin((74,92,116),(28,36,50));d=ImageDraw.Draw(im);d.polygon(P((8,70),(8,40),(24,28),(24,40),(40,28),(40,40),(56,28),(56,70)),fill=(116,124,132),outline=(36,42,50))
    for x in(14,30,46):d.rectangle(P((x,50),(x+8,58)),fill=(240,196,90))
    d.rectangle(P((60,20),(68,70)),fill=(96,104,112));parca=lambda x,y:d.ellipse(P((x,y),(x+14,y+14)),fill=(180,186,190));[parca(58+i*7,8-i) for i in(0,1,2)];carklar(d,76,40,15,8,(206,60,52),(44,40,46));return im
def zirh():
    im=zemin((96,100,84),(36,40,32));d=ImageDraw.Draw(im);d.polygon(P((6,66),(30,14),(92,14),(94,66)),fill=(70,78,58),outline=(28,32,24))
    for i in range(3):
        for j in range(4):x=30+j*15-i*7;y=18+i*16;d.polygon(P((x,y),(x+12,y),(x+9,y+13),(x-3,y+13)),fill=(128,136,100),outline=(34,38,28));d.line(P((x+1,y+1),(x+11,y+1)),fill=(178,184,144),width=S)
    im=parla(im,lambda d:d.line(P((2,8),(26,28)),fill=255,width=3*S),1.6,(255,120,40));return parla(im,lambda d:d.ellipse(P((20,22),(34,36)),fill=255),2,(255,220,140))
def fuze(d,x,y,b,renk,a=-28):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));n=lambda *q:P(*[(x+u*c-v*s,y+u*s+v*c) for u,v in q])
    d.polygon(n((-b,-4),(b*.7,-4),(b,0),(b*.7,4),(-b,4)),fill=renk,outline=(30,34,38));d.polygon(n((-b,-4),(-b-6,-11),(-b+9,-4)),fill=(80,86,92));d.polygon(n((-b,4),(-b-6,11),(-b+9,4)),fill=(80,86,92));d.polygon(n((b*.7,-4),(b,0),(b*.7,4)),fill=(196,60,44))
def akilli():
    im=zemin((92,132,172),(40,62,90));im=parla(im,lambda d:d.line(P((0,72),(24,60)),fill=255,width=6*S),2,(255,200,110));d=ImageDraw.Draw(im);fuze(d,46,46,28,(214,218,220))
    for r in(12,8):d.arc(P((80-r,18-r),(80+r,18+r)),0,360,fill=(255,70,50),width=S)
    d.line(P((80,2),(80,34)),fill=(255,70,50),width=S//2);d.line(P((64,18),(96,18)),fill=(255,70,50),width=S//2);return im
def parcacik():
    im=zemin((60,70,96),(26,28,40))
    for r,k in((26,(200,80,30)),(15,(255,170,70)),(7,(255,246,216))):im=parla(im,lambda d:d.ellipse(P((56-r,36-r*.8),(56+r,36+r*.8)),fill=255),3,k)
    d=ImageDraw.Draw(im)
    for i in range(18):a=i*.349;d.line(P((56+20*math.cos(a),36+17*math.sin(a)),(56+34*math.cos(a+.05),36+29*math.sin(a+.05))),fill=(236,220,170),width=S)
    d.polygon(P((4,58),(24,46),(28,51),(8,64)),fill=(150,140,96),outline=(40,36,24));return im
def mermi():
    im=zemin((118,106,78),(48,42,30));d=ImageDraw.Draw(im)
    d.polygon(P((22,72),(22,34),(28,16),(34,8),(40,16),(46,34),(46,72)),fill=(110,124,82),outline=(34,40,24));d.rectangle(P((22,60),(46,65)),fill=(190,130,60));d.polygon(P((28,16),(34,8),(40,16)),fill=(196,190,170));d.line(P((28,34),(28,58)),fill=(158,172,124),width=2*S)
    d.polygon(P((22,40),(12,48),(22,50)),fill=(74,84,56));d.polygon(P((46,40),(56,48),(46,50)),fill=(74,84,56));d.arc(P((36,14),(116,94)),190,262,fill=(255,214,110),width=2*S);d.polygon(P((70,8),(80,14),(70,20)),fill=(255,214,110));return im
def mayin():
    im=zemin((116,98,66),(56,44,28));d=ImageDraw.Draw(im);d.polygon(P((14,14),(86,14),(90,34),(62,50),(38,50),(10,34)),fill=(86,98,64),outline=(30,36,22));d.line(P((38,50),(62,50)),fill=(170,180,130),width=2*S);d.line(P((10,34),(38,50)),fill=(140,152,104),width=S);d.line(P((90,34),(62,50)),fill=(140,152,104),width=S)
    for x in(24,76):d.ellipse(P((x-9,34),(x+9,52)),fill=(34,34,32),outline=(90,90,84),width=S)
    im=parla(im,lambda d:d.polygon(P((50,50),(26,72),(74,72)),fill=255),3,(255,130,40));d=ImageDraw.Draw(im);d.ellipse(P((36,66),(64,76)),fill=(50,54,44),outline=(20,22,18));d.ellipse(P((45,63),(55,69)),fill=(180,50,40));return im
UCAK=[(50,8),(54,24),(56,34),(84,54),(84,59),(56,53),(55,64),(64,71),(50,71),(36,71),(45,64),(44,53),(16,59),(16,54),(44,34),(46,24)]
def tedbir():
    im=zemin((60,90,130),(130,146,156));d=ImageDraw.Draw(im);d.polygon([((50+(x-50)*.6)*S,(y*.55)*S) for x,y in UCAK],fill=(58,64,72))
    for x,y in((16,58),(34,70),(66,70),(84,58)):
        im=parla(im,lambda d:d.line(P((50+(x-50)*.25,34),(x,y)),fill=190,width=3*S),1.5,(226,226,222));im=parla(im,lambda d:d.ellipse(P((x-6,y-6),(x+6,y+6)),fill=255),2.5,(255,150,50));im=parla(im,lambda d:d.ellipse(P((x-2.5,y-2.5),(x+2.5,y+2.5)),fill=255),.8,(255,250,226))
    return im
def okul():
    im=zemin((52,66,92),(22,26,40));d=ImageDraw.Draw(im);d.polygon(P((50,10),(92,28),(50,46),(8,28)),fill=(36,40,48),outline=(150,158,170));d.polygon(P((26,38),(50,48),(74,38),(74,54),(50,64),(26,54)),fill=(58,64,76),outline=(130,138,150));d.line(P((82,32),(82,56)),fill=(236,190,70),width=S);d.ellipse(P((78,54),(86,64)),fill=(236,190,70))
    q=[(50+(9 if i%2==0 else 4)*math.sin(i*math.pi/5),29-(9 if i%2==0 else 4)*math.cos(i*math.pi/5)) for i in range(10)];d.polygon(P(*q),fill=(236,190,70));return im
def tufek():
    im=zemin((96,104,82),(40,46,34));d=ImageDraw.Draw(im);k=(30,32,34)
    d.polygon(P((4,40),(22,34),(24,46),(6,54)),fill=(60,62,58));d.polygon(P((22,33),(66,33),(66,44),(22,45)),fill=k);d.rectangle(P((66,36),(84,41)),fill=(60,62,58));d.rectangle(P((84,37),(97,39)),fill=k);d.polygon(P((42,45),(52,45),(56,64),(46,66)),fill=(50,52,50));d.polygon(P((28,45),(35,45),(32,58),(25,57)),fill=k);d.rectangle(P((34,25),(52,31)),fill=(66,70,72));d.rectangle(P((38,31),(41,34)),fill=k);d.rectangle(P((48,31),(51,34)),fill=k);d.line(P((24,35),(64,35)),fill=(112,116,116),width=S);return im
kucuk=lambda im:im.resize((100,80),Image.LANCZOS)
a=Image.new('RGB',(256,256));b=Image.new('RGB',(512,512))
for k in(1,2,3):a.paste(kucuk(serit(hurda(),k)),((k-1)%2*102,(k-1)//2*82))
L=[(f,k) for f in(hedefleme,uretim,zirh,akilli,parcacik,mermi,mayin) for k in(1,2,3)]+[(tedbir,0),(okul,0),(tufek,0)]      # uret_ini.py'deki sim sirasi
for i,(f,k) in enumerate(L):b.paste(kucuk(serit(f(),k)),(i%5*102,i//5*82))
a.save(sys.argv[1]);b.save(sys.argv[2]);t=Image.new('RGB',(768,512));t.paste(b,(0,0));t.paste(a,(512,0));t.save(sys.argv[3])
