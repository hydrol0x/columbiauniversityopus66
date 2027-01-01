# a file of the trial out of one of side A's heads, or a mixture of two of them, or with a warp: own.py OUT.own A [B share] [--colour PICTURE] [--size N]
import sys,struct,io; P='/work/face/engine/people/'; sys.path.insert(0,P+'tools/person')
from gnm_check import read
import numpy as np
from PIL import Image
F=P+'assets/person/face/'
def make(out,A,B=None,s=0.,size=1024,fine=512,colour=None,warp=None,q=88):
    n,pa,la,Ra=read(F+A+'.bin'); M=read(F+'face.bin')[3]; p=Ra[0][0]['p'].astype(float); xo=Ra[0][0]['x'].astype(float); pv,look=pa.astype(float),la.astype(float)
    if B: _,pb,lb,Rb=read(F+B+'.bin'); p=p*(1-s)+Rb[0][0]['p']*s; xo=xo*(1-s)+Rb[0][0]['x']*s; pv=pv*(1-s)+pb*s; look=look*(1-s)+lb*s
    if warp: p=warp(p); pv=warp(pv)
    mv=np.round((p-M[0][0]['p'])/5e-5).clip(-32767,32767).astype('<i2')
    ic=[Image.open(F+A+x+'.jpg') for x in ('_c','_n','_h')]
    if B: jc=[Image.open(F+B+x+'.jpg') for x in ('_c','_n','_h')]; ic=[Image.blend(a,b,s) for a,b in zip(ic,jc)]
    if colour: ic[0]=colour(ic[0])
    def enc(im,n,q): b=io.BytesIO(); im.resize((n,n),Image.LANCZOS).save(b,'JPEG',quality=q); return b.getvalue()
    c,o,h=enc(ic[0],size,q),enc(ic[1],fine,90),enc(ic[2],size,80)
    b=b'OWNH'+struct.pack('<IIIII',2,len(mv),len(c),len(o),len(h))+pv.astype('<f4').tobytes()+look.astype('<f4').tobytes()+mv.tobytes()+np.round(xo[:,1:3]).astype(np.uint8).tobytes()+c+o+h
    open(out,'wb').write(b); print(out,len(b),'colour',len(c),'own',len(o),'through',len(h),'places raw',mv.nbytes)
if __name__=='__main__':
    O='/work/face/engine/data2/'; import os; os.makedirs(O,exist_ok=True)
    for w in ('tobin','samira','jiwon','kwame','rosa','arjun'): make(O+w+'.own',w)
    make(O+'mix.own','tobin','jiwon',.5)
    # the broad face of the owner's complaint: the model's jaw and cheeks 9 % wider, nose shorter
    make(O+'broad.own','jiwon','tobin',.3,warp=lambda p: p*[1,1,1]+np.stack([0*p[:,0],p[:,1]*.09*np.exp(-((p[:,2]-1.585)/.05)**2),0*p[:,0]],1))
