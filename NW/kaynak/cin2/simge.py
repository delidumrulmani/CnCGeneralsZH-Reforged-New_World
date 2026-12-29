# cin2 katmanının on bir yükseltme simgesi (100x80, kendi çizimimiz): python simge.py <doku klasörü> -> NWCin2Simge1.tga, NWCin2Simge2.tga. Lisans: GPL-3.0-or-later.
import math,sys
from PIL import Image,ImageDraw,ImageFilter
S=4;W,H=100*S,80*S;P=lambda *q:[(x*S,y*S) for x,y in q]
def zemin(a,b):
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):k=y/H;d.line([(0,y),(W,y)],fill=tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3)))
    return im
def parla(im,f,r,renk):
    m=Image.new('L',(W,H));f(ImageDraw.Draw(m));return Image.composite(Image.new('RGB',(W,H),renk),im,m.filter(ImageFilter.GaussianBlur(r*S)))
def simsek(d,x,y,k,renk,kn=None):d.polygon(P(*[(x+a*k,y+b*k) for a,b in((2,-12),(-7,2),(-1,2),(-3,12),(7,-3),(1,-3),(5,-12))]),fill=renk,outline=kn)
def tank(d,x,y,k,g=(92,102,74),koyu=(40,44,34)):
    q=lambda *n:P(*[(x+a*k,y+b*k) for a,b in n])
    d.polygon(q((-26,2),(26,2),(30,7),(22,14),(-22,14),(-30,7)),fill=koyu);d.polygon(q((-28,2),(-24,-4),(24,-4),(29,2)),fill=g);d.polygon(q((-13,-4),(-9,-13),(8,-13),(14,-4)),fill=tuple(int(c*1.15) for c in g));d.line(q((10,-9),(40,-11)),fill=g,width=int(3.2*k*S))
    for i in range(5):cx,cy=x+(-20+i*10)*k,y+8*k;d.ellipse(P((cx-3.6*k,cy-3.6*k),(cx+3.6*k,cy+3.6*k)),fill=(84,88,78))
def hibrit():
    im=zemin((40,74,60),(14,28,26));im=parla(im,lambda d:d.ellipse(P((18,14),(82,74)),fill=120),7,(90,220,130));d=ImageDraw.Draw(im);tank(d,46,52,1.05)
    d.pieslice(P((60,6),(92,38)),90,270,fill=(150,156,158));d.pieslice(P((60,6),(92,38)),270,450,fill=(70,190,100));d.ellipse(P((66,12),(86,32)),fill=(24,36,34));simsek(d,76,22,.8,(250,236,120));return im
def tungsten():
    im=zemin((70,66,60),(26,24,24));d=ImageDraw.Draw(im)
    for i,(x,y) in enumerate(((10,20),(22,44))):
        d.polygon(P((x,y),(x+34,y),(x+34,y+18),(x,y+18)),fill=(176,134,58));d.polygon(P((x,y),(x+34,y),(x+34,y+5),(x,y+5)),fill=(222,184,98));d.rectangle(P((x+31,y),(x+36,y+18)),fill=(120,84,34))
        d.polygon(P((x+36,y+1),(x+54,y+4),(x+70,y+9),(x+54,y+14),(x+36,y+17)),fill=(116,122,130));d.polygon(P((x+36,y+1),(x+54,y+4),(x+70,y+9),(x+36,y+8)),fill=(206,212,220))
    im=parla(im,lambda d:d.ellipse(P((86,48),(96,58)),fill=255),2,(255,250,230));return im
def makineli():
    im=zemin((112,104,84),(48,44,38));d=ImageDraw.Draw(im);d.polygon(P((4,78),(14,58),(74,58),(86,78)),fill=(88,98,70));d.ellipse(P((26,46),(60,64)),fill=(52,56,46))
    d.polygon(P((26,40),(54,34),(58,46),(30,52)),fill=(34,36,38));d.polygon(P((26,40),(54,34),(55,38),(27,44)),fill=(82,86,90));d.line(P((55,39),(84,30)),fill=(28,30,32),width=4*S);d.rectangle(P((20,42),(34,56)),fill=(70,78,56),outline=(38,42,32),width=S)
    for i in range(5):d.line(P((60+i*4,36-i*1.2),(61+i*4,40-i*1.2)),fill=(110,114,118),width=S)
    for r,b,k in((11,3,(230,110,30)),(6,1.6,(255,190,70)),(3,.8,(255,248,214))):im=parla(im,lambda d:d.polygon(P((84,30-r*.5),(84+r*1.4,28-r*.3),(84+r*1.2,30+r*.2),(84,30+r*.6)),fill=255),b,k)
    return im
def heli(d,x,y,k,g,cam=(120,170,190)):
    q=lambda *n:P(*[(x+a*k,y+b*k) for a,b in n])
    d.polygon(q((-14,-8),(18,-8),(28,0),(30,6),(24,10),(-12,10),(-20,2),(-46,0),(-46,-4),(-20,-6)),fill=g);d.polygon(q((-50,-14),(-42,-14),(-42,6),(-48,6)),fill=tuple(int(c*.8) for c in g));d.polygon(q((18,-7),(27,0),(27,3),(18,3)),fill=cam);d.polygon(q((-8,-14),(10,-14),(14,-8),(-12,-8)),fill=tuple(int(c*.85) for c in g))
    d.line(q((1,-14),(1,-26)),fill=(40,42,42),width=int(2*k*S))
    for h in(-19,-26):d.line(q((-40,h+1),(42,h-1)),fill=(34,36,36),width=int(1.5*k*S))
    for a in(-12,18):d.line(q((a,10),(a,14)),fill=(30,30,30),width=S);d.ellipse(q((a-3,12),(a+3,18)),fill=(26,26,26))
def zirhplaka(im,x,y,k,renk=(166,176,184)):
    d=ImageDraw.Draw(im);q=lambda *n:P(*[(x+a*k,y+b*k) for a,b in n]);d.polygon(q((-12,-14),(0,-18),(12,-14),(11,4),(0,16),(-11,4)),fill=renk,outline=(50,56,62));d.polygon(q((-12,-14),(0,-18),(0,16),(-11,4)),fill=tuple(int(c*1.16) for c in renk));return im
def helixz():
    im=zemin((118,146,170),(70,82,88));heli(ImageDraw.Draw(im),48,38,.95,(88,100,70));return zirhplaka(im,80,58,.95)
def batarya():
    im=zemin((60,34,30),(22,14,16));im=parla(im,lambda d:d.rectangle(P((12,18),(84,68)),fill=150),6,(255,110,40));d=ImageDraw.Draw(im)
    for i,x in enumerate((14,38,62)):
        d.rectangle(P((x+5,16),(x+13,21)),fill=(170,174,176));d.rectangle(P((x,20),(x+19,68)),fill=(196,202,200),outline=(60,64,66),width=S);n=5
        for j in range(n):d.rectangle(P((x+3,60-j*8.4),(x+16,66-j*8.4)),fill=((90,200,90),(150,210,80),(236,206,70),(240,150,50),(230,70,40))[j])
    im=parla(im,lambda d:simsek(d,50,42,2.3,255),3,(255,170,60));simsek(ImageDraw.Draw(im),50,42,2.1,(255,246,190),(170,70,20));return im
def katmanli(n):
    def f():
        im=zemin((66,78,92),(24,28,34));d=ImageDraw.Draw(im)
        for i in range(n,0,-1):
            o=(i-1)*11;c=(116+i*16,124+i*16,128+i*16);d.polygon(P((10+o,24+o*.55),(48+o,12+o*.55),(56+o,58+o*.35),(18+o,72+o*.35)),fill=c,outline=(40,44,48));d.line(P((13+o,26+o*.55),(47+o,15+o*.55)),fill=(226,232,236),width=S)
            for a,b in((15,29),(45,19),(51,54),(21,65)):d.ellipse(P((a+o-1.6,b+o*.45-1.6),(a+o+1.6,b+o*.45+1.6)),fill=(60,64,68))
        for i in range(n):d.polygon(P((92,72-i*13),(84,66-i*13),(84,61-i*13),(92,67-i*13),(100,61-i*13),(100,66-i*13)),fill=(244,196,60))
        return im
    return f
def mantar(im,x,y,k):
    for r,b,c in((1.25,3,(200,70,20)),(1,1.6,(255,150,50)),(.7,1.2,(255,226,150))):im=parla(im,lambda d:(d.ellipse(P((x-15*k*r,y-24*k-9*k*r),(x+15*k*r,y-24*k+8*k*r)),fill=255),d.polygon(P((x-4*k*r,y-20*k),(x+4*k*r,y-20*k),(x+7*k*r,y),(x-7*k*r,y)),fill=255),d.ellipse(P((x-14*k*r,y-3*k),(x+14*k*r,y+4*k)),fill=255)),b,c)
    return im
def coklu():
    im=zemin((60,30,36),(110,58,30));d=ImageDraw.Draw(im);d.rectangle(P((0,68),(100,80)),fill=(40,30,24));im=mantar(im,18,68,.85);im=mantar(im,83,68,.85);return mantar(im,50,71,1.45)
def radyasyon(d,x,y,r,renk,zem):
    d.ellipse(P((x-r,y-r),(x+r,y+r)),fill=zem)
    for a in(30,150,270):d.pieslice(P((x-r*.88,y-r*.88),(x+r*.88,y+r*.88)),a-30,a+30,fill=renk)
    d.ellipse(P((x-r*.3,y-r*.3),(x+r*.3,y+r*.3)),fill=zem);d.ellipse(P((x-r*.18,y-r*.18),(x+r*.18,y+r*.18)),fill=renk)
def serpinti():
    im=zemin((110,126,112),(60,70,34));d=ImageDraw.Draw(im);d.polygon(P((94,13),(88,9),(66,10),(54,1),(48,1),(55,11),(24,13),(14,4),(8,4),(13,15),(24,18),(52,18),(40,28),(48,28),(68,18),(86,17)),fill=(52,58,60))
    im=parla(im,lambda d:d.ellipse(P((-10,52),(110,92)),fill=230),5,(150,220,60));d=ImageDraw.Draw(im)
    for x,y in((66,25),(50,33),(34,41)):d.ellipse(P((x-2.4,y-5),(x+2.4,y+5)),fill=(40,44,36));d.polygon(P((x-3,y-7),(x+3,y-7),(x,y-2)),fill=(210,180,40))
    radyasyon(d,78,56,17,(30,30,24),(244,208,40));return im
def kevlar():
    im=zemin((86,92,80),(34,38,32));d=ImageDraw.Draw(im);v=P((28,10),(40,8),(44,20),(56,20),(60,8),(72,10),(76,30),(70,38),(72,72),(28,72),(30,38),(24,30));d.polygon(v,fill=(62,70,50),outline=(28,32,24))
    d.polygon(P((28,10),(40,8),(44,20),(46,72),(28,72),(30,38),(24,30)),fill=(80,90,64))
    for y in(28,34,40):d.line(P((33,y),(67,y)),fill=(40,46,32),width=S)
    for x in(31,44.5,58):d.rectangle(P((x,46),(x+11,64)),fill=(96,106,76),outline=(36,42,30),width=S);d.rectangle(P((x,46),(x+11,51)),fill=(112,122,90))
    return zirhplaka(im,82,56,.8,(150,160,170))
L=(hibrit,tungsten,makineli,helixz,batarya,katmanli(1),katmanli(2),katmanli(3),coklu,serpinti,kevlar)
for k in(0,1):
    t=Image.new('RGB',(256,256))
    for i,f in enumerate(L[k*6:k*6+6]):t.paste(f().resize((100,80),Image.LANCZOS),(i%2*102,i//2*82))
    t.save(f'{sys.argv[1]}/NWCin2Simge{k+1}.tga')
