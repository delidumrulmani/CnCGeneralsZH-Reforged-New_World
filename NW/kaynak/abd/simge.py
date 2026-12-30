# İki simge (100x80, kendi çizimimiz): Daha İyi Dönüştürücüler, Halı Bombardımanı. python simge.py <çıktı NWTaarruzSimge.tga>. Lisans: GPL-3.0-or-later.
import sys
from PIL import Image,ImageDraw,ImageFilter
S=4;W,H=100*S,80*S;t=Image.new('RGB',(256,256));P=lambda *q:[(x*S,y*S) for x,y in q]
def zemin(a,b):
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    for y in range(H):k=y/H;d.line([(0,y),(W,y)],fill=tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3)))
    return im
def parla(im,f,r,renk):
    m=Image.new('L',(W,H));f(ImageDraw.Draw(m));return Image.composite(Image.new('RGB',(W,H),renk),im,m.filter(ImageFilter.GaussianBlur(r*S)))
def donusturucu():
    im=zemin((54,64,78),(20,24,32));d=ImageDraw.Draw(im)
    for x in(12,56):                                           # iki trafo gövdesi, izolatör
        d.rectangle(P((x,34),(x+32,70)),fill=(104,112,116),outline=(54,58,62),width=S)
        for i in range(5):d.line(P((x+4+i*6,38),(x+4+i*6,66)),fill=(66,72,76),width=2*S)
        for i in range(2):
            c=x+10+i*12;d.line(P((c,34),(c,16)),fill=(176,170,156),width=3*S)
            for y in(20,25,30):d.ellipse(P((c-5,y-1.6),(c+5,y+1.6)),fill=(150,92,60))
    y=[(20,14),(34,8),(46,17),(56,7),(66,15),(78,14)]
    for g,r,k in((5,2.4,(60,120,230)),(3,.9,(150,200,255)),(1,.3,(245,250,255))):im=parla(im,lambda d:d.line(P(*y),fill=255,width=int(g*S),joint='curve'),r,k)
    d=ImageDraw.Draw(im);d.polygon(P((86,76),(86,58),(80,58),(89,46),(98,58),(92,58),(92,76)),fill=(120,210,90),outline=(30,60,24));return im
def hali():
    im=zemin((120,140,158),(96,84,60));d=ImageDraw.Draw(im);d.rectangle(P((0,60),(100,80)),fill=(84,72,50))
    d.polygon(P((96,14),(88,9),(66,10),(58,2),(52,2),(56,11),(26,13),(16,5),(10,5),(14,15),(26,18),(54,18),(44,27),(52,27),(70,18),(88,17)),fill=(38,42,46))
    for x,y in((70,24),(56,31),(42,38)):d.ellipse(P((x-2,y-4.5),(x+2,y+4.5)),fill=(40,44,40));d.polygon(P((x-2.6,y-6.4),(x+2.6,y-6.4),(x,y-2)),fill=(40,44,40))
    for x,r in((30,7),(18,10),(5,12)):
        for q,b,k in((1.25,2,(190,70,20)),(.85,1.2,(255,160,50)),(.45,.6,(255,242,200))):im=parla(im,lambda d:d.ellipse(P((x-r*q,62-r*q*1.1),(x+r*q,62+r*q*.8)),fill=255),b,k)
    return im
for i,f in enumerate((donusturucu,hali)):t.paste(f().resize((100,80),Image.LANCZOS),(i*102,0))
t.save(sys.argv[1])
