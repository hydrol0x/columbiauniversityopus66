import struct,sys
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a00b9457db546b606/assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; v=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return v
n,=g('i')
def st():
    global p
    b=p
    # try u16 length
    L,=g(SL); s=d[p:p+L]; p+=L; return s.decode('utf8','replace')
def load():
    global p
    out=[]
    for k in range(n):
        bin_,yr,lv,z0,z1,cx,cy=g('iiiffff'); nm,mat,sty,ty=st(),st(),st(),st(); m,=g('i'); S=[]
        for i in range(m):
            t,k2=g('BB'); q=struct.unpack_from('<%dh'%(3*k2),d,p); p+=6*k2; S.append((chr(t),[(q[3*j]*.01+cx,q[3*j+1]*.01+cy,q[3*j+2]*.01+z0) for j in range(k2)]))
        out.append((bin_,yr,lv,z0,z1,cx,cy,nm,mat,sty,ty,S))
    return out
for SL in 'HIB':
    try:
        p=4; B=load(); break
    except Exception as e: B=None
if __name__=='__main__':
    x0,y0,x1,y1=map(float,sys.argv[1:5])
    for b in B:
        xs=[q[0] for s in b[11] for q in s[1]]; ys=[q[1] for s in b[11] for q in s[1]]
        if max(xs)>x0 and min(xs)<x1 and max(ys)>y0 and min(ys)<y1: print(b[0],b[1],b[2],'z %.1f-%.1f'%b[3:5],'x %.1f..%.1f y %.1f..%.1f'%(min(xs),max(xs),min(ys),max(ys)),b[7:11])
