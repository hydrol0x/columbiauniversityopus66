import sys,zlib,io; P='/work/face/engine/people/'; sys.path.insert(0,P+'tools/person')
from gnm_check import read
import numpy as np
from PIL import Image
F=P+'assets/person/face/'; W=open(F+'people.txt').read().split(); M=read(F+'face.bin')[3]; v=M[0][0]; K=v['x'][:,0]
key=np.round(v['p']*1e6).astype(int); _,first=np.unique(np.c_[key,K],axis=0,return_index=True); own=np.sort(first[np.isin(K[first],(0,5))]); print('corners of skin and mouth',len(own))
def z(a): return len(zlib.compress(a.tobytes(),9))
for w in W:
    h=read(F+w+'.bin')[3][0][0]; d=np.round((h['x'].astype(int)-v['x'])[own][:,1:3]/4.).astype(int); e=np.diff(d,axis=0,prepend=0).astype(np.int8)
    p=np.round((h['p']-v['p'])[own]/5e-5).astype(int); q=np.diff(p,axis=0,prepend=0).astype('<i2').view(np.uint8).reshape(-1,6).T
    im=Image.open(F+w+'_c.jpg').convert('RGB'); n=Image.open(F+w+'_n.jpg').convert('RGB'); o=[]
    def s(im,k,f,q): b=io.BytesIO(); im.resize((k,k),Image.LANCZOS).save(b,f,quality=q); return round(b.tell()/1024)
    print(w,im.size,n.size,'places KB %.1f'%(z(q)/1024),'openness+thickness of 6 bits KB %.1f'%(z(e.T)/1024),'colour 1024 jpg 80/88/92',[s(im,1024,'JPEG',k) for k in (80,88,92)],'webp 80/88',[s(im,1024,'WEBP',k) for k in (80,88)],'512',[s(im,512,'JPEG',88)],'folds 512 jpg 80/90',[s(n,512,'JPEG',k) for k in (80,90)],'1024',s(n,1024,'JPEG',85))
