import struct
def big_list(path):
    f=open(path,'rb'); d=f.read(); assert d[:4] in (b'BIGF',b'BIG4')
    n=struct.unpack('>I',d[8:12])[0]; p=16; out={}
    for _ in range(n):
        off,sz=struct.unpack('>II',d[p:p+8]); p+=8
        e=d.index(b'\0',p); name=d[p:e].decode('latin1'); p=e+1
        out[name]=(off,sz)
    return d,out
def refpack_decompress(src):
    # EA RefPack
    p=0; flags=src[0]<<8|src[1]; p=2
    big=flags&0x8000; nb=4 if big else 3
    if flags&0x0100: p+=nb
    usize=int.from_bytes(src[p:p+nb],'big'); p+=nb
    out=bytearray()
    while p<len(src):
        b0=src[p]
        if b0<0x80:
            b1=src[p+1]; p+=2
            lit=b0&3; out+=src[p:p+lit]; p+=lit
            cnt=((b0&0x1c)>>2)+3; off=((b0&0x60)<<3)+b1+1
        elif b0<0xC0:
            b1,b2=src[p+1],src[p+2]; p+=3
            lit=b1>>6; out+=src[p:p+lit]; p+=lit
            cnt=(b0&0x3f)+4; off=((b1&0x3f)<<8)+b2+1
        elif b0<0xE0:
            b1,b2,b3=src[p+1],src[p+2],src[p+3]; p+=4
            lit=b0&3; out+=src[p:p+lit]; p+=lit
            cnt=((b0&0x0c)<<6)+b3+5; off=((b0&0x10)<<12)+(b1<<8)+b2+1
        elif b0<0xFC:
            p+=1; lit=((b0&0x1f)<<2)+4; out+=src[p:p+lit]; p+=lit; continue
        else:
            p+=1; lit=b0&3; out+=src[p:p+lit]; p+=lit; break
        for _ in range(cnt): out.append(out[-off])
    assert len(out)==usize,(len(out),usize)
    return bytes(out)
def load_map(data):
    if data[:4]==b'EAR\0':
        return refpack_decompress(data[8:])
    return data
