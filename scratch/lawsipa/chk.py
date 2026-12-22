import pickle,numpy as np,sys
secs,c,X,ci,ti,U,V,keep=pickle.load(open(sys.argv[1],'rb'))
for s in (1090,1092,1094,1096,1098,1100,1102,1104,1108,1110,1114,1134,1138):
    i=secs.index(s); k=keep&(ci==i); d=np.linalg.norm(X[ti[k]]-c[i,:3],axis=1); L=np.bincount(ti[keep])[ti[k]]
    o={}
    for j in np.nonzero(keep&np.isin(ti,ti[k]))[0]: o[secs[ci[j]]]=o.get(secs[ci[j]],0)+1
    print(s,np.round(c[i,:3],2),'near<8',(d<8).sum(),'<15',(d<15).sum(),'<40',(d<40).sum(),'all',k.sum(),'long>=3',(L>=3).sum(),{a:b for a,b in sorted(o.items()) if a!=s})
