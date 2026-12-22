from rs2 import *
import json
raw={'1204':[(N(t,z,y),u,w) for t,z,y,u,w in [(20.05,47.5,-72.1,109,279),(18.92,47.5,-72.1,129.5,269),(15.35,47.5,-72.1,170.5,256),(13.3,47.5,-72.29,184,249),(7.69,47.5,-72.29,215.7,236),(20.05,54.5,-72.1,118,55),(18.92,54.5,-72.1,135.5,70),(15.35,54.5,-72.1,175.5,97),(13.3,54.5,-72.29,186.5,108),(7.69,54.5,-72.29,217.5,132),(18.92,54.97,-72.1,137.5,59),(15.35,54.97,-72.1,176,85.5),(15.35,58.2,-72.1,180.5,23),(13.3,58.2,-72.29,190,42),(13.3,54.97,-72.29,187,99),(7.69,54.97,-72.29,217.5,125),(7.69,58.2,-72.29,219,81)]]}  # raw (distorted) pixels
F=['1204','1208','1212']; K=PT; K['1216']=[((92.09,-68.60,47.47),107,196.5),((92.09,-68.60,47.29),107,208),((87.73,-68.60,47.47),152,196.5),((87.73,-68.60,47.29),152,206)]; COL['1216']=[(6.54,86,150),(2.18,105.5,150),(2.18,148.5,150),(-2.18,182,150),(-6.54,198,150)]
T=dict(rampOutR=[('1204',296,276),('1208',251,277.5),('1212',211,289)],rampOutL=[('1204',288,276),('1208',241,277.5),('1212',186,289)],rampInR=[('1204',258,276),('1208',195,278),('1212',94,289)],rampInL=[('1204',250,276),('1208',182,278),('1212',68,289)],
 post=[('1204',304,251),('1208',268,252),('1212',252,237)],line2=[('1204',345,255.5),('1208',300,256.5),('1212',300,242)],stripW=[('1204',300,277),('1208',300,279),('1212',250,295.5)],stripE=[('1204',300,283.5),('1208',300,286.5),('1212',250,324)],railE=[('1204',246,272),('1208',180,272),('1212',73,275)],railW=[('1204',196,272),('1208',116,272)],inTop=[('1208',228,240),('1212',186,222)],outTop=[('1204',298.5,229),('1208',262,234),('1212',246,216)],kerbS=[('1204',255,261),('1208',187,266),('1212',130,253)],kerbN=[('1204',207,262),('1208',120,268)])
nm=list(T)
def unp(q): return {f:q[6*k:6*k+6] for k,f in enumerate(F)},q[18],{n:q[19+3*k:22+3*k] for k,n in enumerate(nm)}
def res(q,full=0):
    C,yq,X=unp(q); D={}; R=[]
    for f in F:
        ks=1 if f=='1204' else 0; L=raw[f] if ks else K[f]; Y=np.array([(a[0],yq if a[1]==-71.83 else a[1],a[2]) for a,_,_ in L]); p,_=v.project(Y,cam(C[f]),v.K1 if ks else 0); D[f]=p-np.array([(b,c) for _,b,c in L]); R.append(D[f].ravel()); R.append([C[f][5]*.3])
    for f in F:
        for t,u,w in COL.get(f,[]):
            c=np.array([86.4+t,-69.45]); d=c-C[f][:2]; n_=np.linalg.norm(d); a=np.arcsin(.585/n_); e=[]
            for sg in (-1,1):
                th=np.arctan2(d[1],d[0])+sg*a; Q=C[f][:2]+np.array([np.cos(th),np.sin(th)])*n_*np.cos(a); p1,_=v.project(np.array([[Q[0],Q[1],49.]]),cam(C[f]),0); e.append(p1[0][0]-u)
            R.append([min(e,key=abs)]); D[(f,'col',t,u)]=min(e,key=abs)
    for n in nm:
        for s,u,w in T[n]:
            p,_=v.project(np.array([X[n]]),cam(C[s]),0); e=(p[0]-[u,w]); 
            if n[:4] in('stri','line'): e=np.array([0,e[1]])   # only the edge's height
            D[(n,s)]=e; R.append(e)
        if n[:4] in('stri','line'): R.append([(X[n][1]+66.5)*.5,(X[n][0]-{'stripW':100.5,'stripE':101.6,'line2':95.5}[n])*8])
    return D if full else np.concatenate(R)
q0=np.concatenate([[116.78,-65.85,49.9,178.9,3.5,0],[112,-66,47.9,173,6.5,1.5],[106.4,-65.4,47.5,173,4,.3],[-71.83]]+[[98,-68,46]]*len(nm))
r=least_squares(res,q0,loss='soft_l1'); C,yq,X=unp(r.x); D=res(r.x,1)
for f in F: print(f,np.round(C[f],2),'rms %.2f'%np.sqrt((D[f]**2).mean()),np.round(D[f],1).tolist())
print('yq',yq)
for n in nm: print(n,np.round(X[n],2),[np.round(D[(n,s)],1).tolist() for s,_,_ in T[n]])
json.dump({f:cam(list(map(float,C[f]))) for f in F},open('ba4.json','w'))

for k,e in D.items():
    if isinstance(k,tuple) and k[1]=='col': print(k,round(float(e),1))
