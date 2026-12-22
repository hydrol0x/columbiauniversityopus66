import struct,sys
def load(p='/home/user/columbiauniversityopus66/assets/world/buildings.bin'):
    d=open(p,'rb').read();o=0
    n,=struct.unpack_from('<i',d,o);o=4;B=[]
    def st():
        nonlocal o
        k=d[o];o+=1;s=d[o:o+k].decode('utf8','replace');o+=k;return s
    for _ in range(n):
        b=struct.unpack_from('<iiiffff',d,o);o+=28;nm,mat,sty,typ=st(),st(),st(),st();m,=struct.unpack_from('<i',d,o);o+=4;S=[]
        for _ in range(m):
            t=chr(d[o]);k=d[o+1];o+=2;p=struct.unpack_from('<%dh'%(3*k),d,o);o+=6*k;S.append((t,[(p[i]/100+b[5],p[i+1]/100+b[6],p[i+2]/100+b[3]) for i in range(0,3*k,3)]))
        B.append(dict(bin=b[0],year=b[1],lev=b[2],z0=b[3],z1=b[4],c=b[5:7],name=nm,mat=mat,sty=sty,typ=typ,S=S))
    return B
if __name__=='__main__':
    B={b['bin']:b for b in load()}
    b=B[int(sys.argv[1])];print(b['name'],b['z0'],b['z1'],b['mat'],b['year'],len(b['S']))
    for t,p in b['S']:
        if t=='R': print('R',' '.join('%.1f,%.1f,%.1f'%q for q in p))
