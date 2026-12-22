"""outline of a statue in the film (GrabCut seeded by the model's own mask) against the model: sil.py SEC:MATS:dmin:dmax ... -> overlap and mean distance of the outlines in pixels"""
import sys,cv2,numpy as np
from scipy.ndimage import distance_transform_edt as edt
def one(sec,mats,d0,d1,box=None):
    q=np.load('w_%s.npz'%sec); f=q['film']; m=np.isin(q['id'][...,0],mats)&(q['z']>d0)&(q['z']<d1); n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); m=l==1+np.argmax(st[1:,4]); g=np.full(m.shape,2,np.uint8); r=9
    inn=cv2.erode(m.astype(np.uint8),np.ones((r,r)))>0; out=cv2.dilate(m.astype(np.uint8),np.ones((2*r+1,2*r+1)))==0; g[m]=3; g[~m]=2; g[inn]=1; g[out]=0; cv2.grabCut(f,g,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); s=(g==1)|(g==3); s=cv2.morphologyEx(s.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0
    e=lambda a: a&(cv2.erode(a.astype(np.uint8),np.ones((3,3)))==0); a,b=e(s),e(m); da,db=edt(~a),edt(~b); o=f.copy(); o[a]=(60,255,60); o[b]=(60,60,255); return s,m,(s&m).sum()/(s|m).sum(),(da[b].mean()+db[a].mean())/2,o
if __name__=='__main__':
    T=[]
    for a in sys.argv[2:]:
        s,mt,d0,d1=a.split(':'); S,M,iou,d,o=one(s,[int(i) for i in mt.split(',')],float(d0),float(d1)); print(s,'overlap %.3f mean outline distance %.2f px, film %d model %d px'%(iou,d,S.sum(),M.sum())); T.append(o)
    cv2.imwrite(sys.argv[1],np.vstack(T))
