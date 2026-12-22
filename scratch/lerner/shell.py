import struct,sys,numpy as np,cv2
d=open('/home/user/columbiauniversityopus66/assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; v=struct.unpack_from('<'+f,d,p); p+=struct.calcsize('<'+f); return v if len(v)>1 else v[0]
def st():
    global p; n=d[p]; p+=1; s=d[p:p+n].decode(); p+=n; return s
B={}
for _ in range(g('i')):
    b=dict(zip(('bin','year','lv','z0','z1','cx','cy'),g('iiiffff'))); b['n']=[st() for _ in range(4)]; b['s']=[]
    for _ in range(g('i')):
        t=chr(d[p]); k=d[p+1]; p+=2; q=np.frombuffer(d,'<i2',3*k,p).reshape(-1,3)*.01+[b['cx'],b['cy'],b['z0']]; p+=6*k; b['s'].append((t,q))
    B[b['bin']]=b
if __name__=='__main__':
    for bin in map(int,sys.argv[1:]):
        b=B[bin]; print(bin,b['year'],b['lv'],round(b['z0'],2),round(b['z1'],2),b['n'])
        for t,q in b['s']:
            print(t,' '.join('(%.2f,%.2f,%.2f)'%tuple(v) for v in q))
