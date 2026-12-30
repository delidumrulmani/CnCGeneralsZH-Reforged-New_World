# Yükseltme ve yetenek simgeleri (100x80, kendi çizimimiz): python simge.py <çıktı NWSimgeler.tga>. Lisans: GPL-3.0-or-later.
import sys,math
from PIL import Image,ImageDraw,ImageFilter
S=4;W,H=100*S,80*S;t=Image.new('RGB',(256,256))
def zemin(a,b):
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):k=y/H;d.line([(0,y),(W,y)],fill=tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3)))
    return im
P=lambda *q:[(x*S,y*S) for x,y in q]
def parla(im,cizer,r,renk):
    m=Image.new('L',(W,H));cizer(ImageDraw.Draw(m));return Image.composite(Image.new('RGB',(W,H),renk),im,m.filter(ImageFilter.GaussianBlur(r*S)))
UCAK=[(50,8),(54,24),(56,34),(84,54),(84,59),(56,53),(55,64),(64,71),(64,74),(50,71),(36,74),(36,71),(45,64),(44,53),(16,59),(16,54),(44,34),(46,24)]
def yakit():
    im=zemin((46,62,82),(20,28,40));d=ImageDraw.Draw(im)
    for y in(26,54):
        d.polygon(P((8,y),(26,y-11),(74,y-11),(92,y),(74,y+11),(26,y+11)),fill=(150,158,160));d.polygon(P((8,y),(26,y-11),(74,y-11),(92,y)),fill=(192,198,198))
        for x in(30,50,70):d.line(P((x,y-11),(x,y+11)),fill=(92,98,100),width=S)
        d.rectangle(P((44,y-11),(48,y+11)),fill=(214,160,40))
    return im
def motor():
    im=zemin((40,30,36),(14,12,18));A=lambda k:(lambda d:d.polygon(P((44,40-15*k),(98,40-4*k),(98,40+4*k),(44,40+15*k)),fill=255))
    im=parla(im,A(1.1),5,(210,70,20));im=parla(im,A(.8),2,(255,170,60));im=parla(im,A(.4),1,(255,244,210));d=ImageDraw.Draw(im)
    d.polygon(P((2,18),(30,18),(48,24),(48,56),(30,62),(2,62)),fill=(98,102,108));d.polygon(P((2,18),(30,18),(48,24),(48,30),(2,28)),fill=(146,150,154))
    for i in range(6):d.line(P((30,22+i*7.2),(48,26+i*5.6)),fill=(52,54,58),width=S)
    return im
def mazgal():
    im=zemin((120,108,78),(70,62,44));d=ImageDraw.Draw(im);d.rectangle(P((6,14),(94,66)),fill=(142,128,94),outline=(74,66,48),width=2*S)
    for x in(28,72):
        d.ellipse(P((x-13,27),(x+13,53)),fill=(74,66,48));d.ellipse(P((x-9,31),(x+9,49)),fill=(16,16,14));d.rectangle(P((x-2,37),(x+20,42)),fill=(40,42,44))
        for a in range(6):r=math.radians(a*60);d.ellipse(P((x+18*math.cos(r)-1.4,40+18*math.sin(r)-1.4),(x+18*math.cos(r)+1.4,40+18*math.sin(r)+1.4)),fill=(66,58,42))
    return parla(parla(im,lambda d:d.ellipse(P((88,34),(99,46)),fill=255),3,(255,150,40)),lambda d:d.ellipse(P((91,37),(97,43)),fill=255),1,(255,240,190))
def lazer():
    im=zemin((60,70,84),(26,28,34));d=ImageDraw.Draw(im);d.polygon(P((50,72),(50,34),(66,24),(94,30),(94,72)),fill=(104,98,88));d.polygon(P((50,34),(66,24),(94,30),(78,40)),fill=(140,132,116));d.polygon(P((50,34),(78,40),(78,72),(50,72)),fill=(84,78,70))
    for x in(56,68):d.rectangle(P((x,48),(x+6,56)),fill=(30,34,40))
    im=parla(im,lambda d:d.line(P((2,74),(63,46)),fill=255,width=3*S),2,(255,30,20));d=ImageDraw.Draw(im);d.line(P((2,74),(63,46)),fill=(255,200,190),width=S)
    for r in(9,5):d.ellipse(P((63-r,46-r),(63+r,46+r)),outline=(255,60,40),width=S)
    d.polygon(P((10,8),(34,17),(38,22),(32,22),(8,13)),fill=(206,208,204));d.polygon(P((10,8),(4,5),(6,12)),fill=(120,122,120));d.polygon(P((34,17),(42,24),(38,22)),fill=(60,62,64));return im
def kaplama():
    im=zemin((10,40,34),(4,16,14));d=ImageDraw.Draw(im)
    for r in(14,28,42):d.ellipse(P((50-r*1.15,40-r),(50+r*1.15,40+r)),outline=(30,120,80),width=S)
    d.line(P((50,0),(50,80)),fill=(24,90,62),width=S);d.line(P((0,40),(100,40)),fill=(24,90,62),width=S)
    im=parla(im,lambda d:d.pieslice(P((2,-8),(98,88)),300,336,fill=130),1,(40,200,120));d=ImageDraw.Draw(im)
    d.polygon(P(*UCAK),fill=(24,28,34),outline=(120,140,150));return im
def fisek():
    im=zemin((52,74,104),(120,132,140));d=ImageDraw.Draw(im);d.polygon([((50+(x-50)*.62)*S,(2+y*.5)*S) for x,y in UCAK],fill=(66,72,80))
    for x,y in((14,60),(30,70),(50,74),(70,70),(86,60)):
        im=parla(im,lambda d:d.line(P((50+(x-50)*.25,36),(x,y)),fill=200,width=3*S),1.5,(224,224,220));im=parla(im,lambda d:d.ellipse(P((x-6,y-6),(x+6,y+6)),fill=255),2.5,(255,140,40));im=parla(im,lambda d:d.ellipse(P((x-2.5,y-2.5),(x+2.5,y+2.5)),fill=255),.8,(255,250,220))
    return im
for i,f in enumerate((yakit,motor,mazgal,lazer,kaplama,fisek)):
    im=f().resize((100,80),Image.LANCZOS);t.paste(im,(i%2*102,i//2*82))
t.save(sys.argv[1])
