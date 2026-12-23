import struct,sys
b=open('assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; r=struct.unpack_from('<'+f,b,p); p+=struct.calcsize('<'+f); return r
def s():
    global p; n=b[p]; p+=1; r=b[p:p+n].decode(); p+=n; return r
n=g('i')[0]; B=[]
for _ in range(n):
    bin,yr,lv,z0,z1,cx,cy=g('iiiffff'); nm,m,st,ty=s(),s(),s(),s(); k=g('i')[0]; S=[]
    for _ in range(k):
        t,c=g('cB'); q=[g('hhh') for _ in range(c)]; S.append((t.decode(),[(round(a*.01+cx,2),round(d*.01+cy,2),round(e*.01+z0,2)) for a,d,e in q]))
    B.append(dict(bin=bin,yr=yr,z0=z0,z1=z1,cx=cx,cy=cy,nm=nm,S=S))
if __name__=='__main__':
    for q in B:
        if -125<q['cx']<125 and 40<q['cy']<215:
            X=[v[0] for _,P in q['S'] for v in P]; Y=[v[1] for _,P in q['S'] for v in P]
            print(q['bin'],q['nm'],q['yr'],round(q['z0'],1),round(q['z1'],1),'x',min(X),max(X),'y',min(Y),max(Y),'surf',len(q['S']))
    for bn in map(int,sys.argv[1:]):
        for q in B:
            if q['bin']==bn:
                print('==',bn,q['nm']); 
                for t,P in q['S']:
                    if t!='W': print(t,P)
