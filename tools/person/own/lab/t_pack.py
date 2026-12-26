from fit import *; from make import *; from ship import corners
import zlib
try: import brotli; comp=lambda b:len(brotli.compress(b,quality=9))
except ImportError: comp=lambda b:len(zlib.compress(b,9))
print('compressor','brotli' if 'brotli' in sys.modules else 'zlib')
g=G(); m=lm(); c=corners(); use=np.unique(np.concatenate([c[0][c[0]>=0],m.t.ravel()])); neck=g.V0[use][:,1]<.12; print('corners needed',len(use),'of',len(g.V0)); r=np.random.default_rng(0)
B=np.array(g.B[m.id])[:,use]; E=np.array(g.E[m.ex])[:,use]; sk=(g.G['skin_exterior'][use]>.5)&(g.V0[use][:,1]>.17)
def pack(A_,dims,bits):
    A_=A_[dims]; s=np.abs(A_).max((1,2),keepdims=True)/(127 if bits==8 else 32767); q=np.round(A_/s).astype(np.int8 if bits==8 else '<i2'); d=np.diff(q.astype(np.int16),axis=1,prepend=0).astype(np.int8 if bits==8 else '<i2') if bits==16 else np.diff(q,axis=1,prepend=np.int8(0)); return q*s,comp(d.transpose(0,2,1).tobytes())
for ni,ne in ((170,350),(170,150),(120,100),(80,80),(50,60)):
    oi=np.argsort(-np.linalg.norm(B,axis=(1,2)))[:ni]; oe=np.argsort(-np.linalg.norm(E,axis=(1,2)))[:ne]; qi,si=pack(B,oi,8); qe,se=pack(E,oe,8); e1=[];e2=[]
    for _ in range(12):
        x=r.normal(size=170); t=np.tensordot(x,B,1); a=np.tensordot(x[oi],qi,1); e1.append(np.sqrt(((t-a)[sk]**2).sum(1).mean())*1000); y=r.normal(size=350)*.35; t=np.tensordot(y,E,1); a=np.tensordot(y[oe],qe,1); e2.append(np.sqrt(((t-a)[sk]**2).sum(1).mean())*1000)
    print('identity %3d + expression %3d, 8 bit: %.1f MB; lost: shape %.3f mm, expression %.3f mm'%(ni,ne,(si+se)/1e6,np.mean(e1),np.mean(e2)))
P=np.r_[m.Bi,m.Be]; print('the same at the 478 points alone: %.2f MB'%(comp(np.round(P/np.abs(P).max((1,2),keepdims=True)*127).astype(np.int8).tobytes())/1e6))
nz=np.load(L+'w/errors.npz')['E']; print('error model: mean + 60 directions, 8 bit: %.2f MB'%((61*1404+1404*2)/1e6)); z=np.load(L+'w/skinbase1024.npz') if os.path.exists(L+'w/skinbase1024.npz') else np.load(L+'w/base1024.npz')
b=cv2.imencode('.jpg',b8(np.clip((z['a']+1.6)/2.4,0,1)),[cv2.IMWRITE_JPEG_QUALITY,88])[1]; print('mean skin 1024: %.0f KB'%(len(b)/1024)); A_='/tmp/claude-0/s/108352178195/scratchpad/avatar/'
for f in ('face_landmarker.task','selfie_multiclass_256x256.tflite','hair_segmenter.tflite'): print(f,'%.1f MB'%(os.path.getsize(A_+f)/1e6))
