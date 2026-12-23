import numpy as np, scipy.io.wavfile as W, scipy.signal as sg
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/948675706019/scratchpad/r4_sound/raw/'; FS=44100
def load(i):
    p=i if '/' in str(i) else R+f'{i}.wav'; f,x=W.read(p); x=x.astype(np.float32)/(32768. if x.dtype==np.int16 else 2147483648. if x.dtype==np.int32 else 1.)
    if x.ndim>1: x=x.mean(1)
    if f!=FS: x=sg.resample_poly(x,FS,f).astype(np.float32)
    return x
def db(x): return 20*np.log10(np.maximum(x,1e-9))
def env(x,ms=10,hop=5):
    n=int(FS*ms/1000); h=int(FS*hop/1000); c=np.cumsum(np.concatenate([[0],x.astype(np.float64)**2])); a=np.arange(0,max(1,len(x)-n),h); return np.sqrt((c[a+n]-c[a])/n) if len(x)>n else np.array([np.sqrt((x**2).mean())])
def spec(x,w=380,h=110,fs=FS,lo=40,hi=18000,rng=80):
    n=2048; hop=max(1,(len(x)-n)//w) if len(x)>n else 1
    if len(x)<n+w: x=np.pad(x,(0,n+w-len(x))); hop=1
    idx=np.arange(w)*hop; S=np.abs(np.fft.rfft(np.stack([x[a:a+n] for a in idx if a+n<=len(x)])*np.hanning(n),axis=1))/n*4
    f=np.geomspace(lo,min(hi,fs/2*.98),h+1); b=np.clip((f*n/fs),1,n/2); P=np.stack([ (S[:,int(b[k]):max(int(b[k])+1,int(b[k+1])+0)]**2).mean(1) for k in range(h)])
    d=10*np.log10(np.maximum(P,1e-14))+ 10*np.log10(np.arange(1,h+1)[:,None]/h+.05)
    im=np.clip((d+100)/rng,0,1)[::-1]; c=np.stack([np.clip(im*3-1,0,1),np.clip(im*2-.6,0,1)*.9,np.clip(.15+im*1.6-np.clip(im*3-2,0,1)*1.2,0,1)],2); return (c*255).astype(np.uint8)
def sheet(items,out,cols=4,w=380,h=110,sec=None):
    """items: (label, array)"""
    H=h+44; rows=(len(items)+cols-1)//cols; I=Image.new('RGB',(cols*(w+8),rows*(H+6)),(20,20,20)); D=ImageDraw.Draw(I)
    for k,(l,x) in enumerate(items):
        X=(k%cols)*(w+8); Y=(k//cols)*(H+6); y=x[:int(sec*FS)] if sec else x; s=spec(y,w,h); I.paste(Image.fromarray(s),(X,Y+12)); e=env(y); 
        m=np.interp(np.linspace(0,len(e)-1,w),np.arange(len(e)),e); 
        for q in range(w): v=int(np.clip((db(m[q])+80)/80,0,1)*30); D.line([(X+q,Y+12+h+31),(X+q,Y+12+h+31-v)],fill=(120,200,120))
        ed=db(e); D.text((X,Y),f'{l} {len(x)/FS:.1f}s pk{db(np.abs(x).max()):.0f} L10 {np.percentile(ed,10):.0f} L50 {np.percentile(ed,50):.0f} L90 {np.percentile(ed,90):.0f}'[:64],fill=(255,255,255))
    I.save(out,quality=88)
if __name__=='__main__':
    import sys
    from find import D
    want=sys.argv[2:]; it=[]
    for f in('cands.txt','birds.txt'):
        for l in open(f):
            c,*ids=l.split()
            if c in want:
                for i in ids:
                    try: it.append((c[:6]+' '+i+' '+D[i]['title'][:10],load(i)))
                    except Exception as e: print(i,e)
    sheet(it,sys.argv[1]); print(len(it))
