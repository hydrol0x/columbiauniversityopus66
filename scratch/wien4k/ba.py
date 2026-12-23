from cam import *
FV=float(sys.argv[1]) if len(sys.argv)>1 else 47.
v.W,v.H=1920,1080
# name: (x,y,z) with None = unknown (start value given separately)
A={'wt':((248.1,-28.72,None),44.9),'wg':((248.1,-28.72,43.72),0),'bt':((247.75,-23.65,None),44.6),'bg':((247.75,-23.65,43.70),0),
 'l1':((257.55,-28.25,None),47.5),'l2':((None,-28.25,None),(282.6,47.5)),'pt':((None,-23.42,None),(266.6,44.5)),'pg':((None,-23.42,43.57),266),
 'e1t':((None,-23.42,None),(269,45.)),'e1g':((None,-23.42,43.55),269),'e2t':((275.1,-23.42,None),45.)}
O={862:dict(wt=(1250,612),wg=(1250,712),bt=(675,682),bg=(675,740),l1=(1122,485),l2=(1031.5,498),e2t=(757,575)),
 866:dict(wt=(1520,634),wg=(1522,848),bt=(529,767),bg=(529,865),l1=(1200,438),l2=(1021,469.5),pt=(562,592),pg=(562,643),e2t=(706,550)),
 870:dict(pt=(478,572),pg=(478,635),e1t=(537,553),e1g=(537,607),e2t=(685,520),l1=(1369,363),l2=(1051,425.5)),
 874:dict(pt=(396,583),pg=(396,677),e1t=(487,555),e1g=(487,632),e2t=(683,512),l1=(1780,251),l2=(1097.5,409))}
fr=sorted(O); idx=[]; p0=[]
for n,(a,s) in A.items():
    s=list(s) if isinstance(s,tuple) else [s]; k=0
    for i in range(3):
        if a[i] is None: idx.append((n,i)); p0.append(s[k]); k+=1
c0=[]
for j,f in enumerate(fr): c0+=[234+j*4.5 if j<3 else 249,-25.5,45.6,0,3,0]
x0=np.array(c0+p0+[47.])
def pts(x): P={n:[q if q is not None else 0 for q in a] for n,(a,s) in A.items()}; 
def unpack(x):
    P={n:[q if q is not None else 0. for q in a] for n,(a,s) in A.items()}
    for (n,i),q in zip(idx,x[6*len(fr):-1]): P[n][i]=q
    C={f:[*x[6*j:6*j+5],x[-1],x[6*j+5]] for j,f in enumerate(fr)}; return P,C
def res(x):
    P,C=unpack(x); r=[]
    for f in fr:
        ns=list(O[f]); uv,z=v.project(np.array([P[n] for n in ns]),C[f]); e=uv-np.array([O[f][n] for n in ns],float); e[z<.5]=900; r+=e.ravel().tolist(); r+=[ (C[f][2]-45.55)*8, C[f][6]*3]
    r+=[(P['l1'][2]-P['l2'][2])*200,(P['e1t'][2]-P['pt'][2])*20,(x[-1]-FV)*20]; return np.array(r)
s=least_squares(res,x0,loss='soft_l1',f_scale=4,max_nfev=4000); P,C=unpack(s.x)
if __name__=='__main__':
    print('cost',s.cost,'fov',s.x[-1]); 
    for f in fr:
        uv,_=v.project(np.array([P[n] for n in O[f]]),C[f]); print(f,np.round(C[f],2).tolist(),{n:np.round(q-np.array(O[f][n]),1).tolist() for n,q in zip(O[f],uv)})
    for n in P: print(n,np.round(P[n],2))
    D=load(); D.update({f'o{f}':[float(t) for t in C[f]] for f in fr}); json.dump(D,open(PF,'w'))
