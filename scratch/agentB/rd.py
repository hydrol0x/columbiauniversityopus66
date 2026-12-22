import sys, struct, zlib, re, numpy as np, os
R="/home/user/columbiauniversityopus66/"
t=open(R+"src/world.h").read(); e=re.sub(r"//.*","",t[t.index("enum Mat"):]); e=e[e.index("{")+1:e.index("}")]; names=[]; val={}; n=0
for x in e.replace("\n"," ").split(","):
    x=x.strip()
    if not x: continue
    if "=" in x: a,b=[q.strip() for q in x.split("=")]; n=val[b]; val[a]=n
    else: val[x]=n
    if not x.startswith("M_LAYERS") and "COUNT" not in x: names.append((n,x.split("=")[0].strip()[2:]))
    n=n+1
nm=dict(names)
def load(p):
    b=open(p,"rb").read(); sz,st=struct.unpack("<II",b[:8]); r=np.frombuffer(zlib.decompress(b[8:]),np.uint8); m=len(r)//st if len(r)%st==0 else -(-len(r)//st); d=r.reshape(st,-1).T.copy(); d=np.cumsum(d,axis=0,dtype=np.uint8); r=d.tobytes()[:sz]; nl,rad,d0,d1,d2,c,s,_=struct.unpack("<iffffiii",r[:32]); o=32; L=[]
    for l in range(nl):
        nv,ni=struct.unpack("<ii",r[o:o+8]); o+=8; v=np.frombuffer(r,np.uint8,nv*32,o).reshape(-1,32); o+=nv*32; i=np.frombuffer(r,np.uint32,ni,o); o+=ni*4; L.append((v,i))
    return dict(rad=rad,dist=(d0,d1,d2),collide=c,shadow=s,lods=L)
if __name__=="__main__":
    for n in sys.argv[1:]:
        q=load(R+"assets/models/"+n+".mdl"); v,i=q["lods"][0]; P=v[:,:12].copy().view(np.float32); ok=all(np.isfinite(x[0][:,:12].copy().view(np.float32)).all() and (len(x[1])==0 or x[1].max()<len(x[0])) for x in q["lods"])
        print(n,[len(x[1])//3 for x in q["lods"]],"min",P.min(0).round(3),"max",P.max(0).round(3),"dist",[round(x) for x in q["dist"]],"col",q["collide"],"ok" if ok else "BAD")
