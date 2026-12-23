# trc.py NAME [u v label]...: light arriving at each pixel, ours against the traced truth
import sys,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/edge/tr/'; n=sys.argv[1]
b=open(S+n+'.truth','rb').read(); W,H=np.frombuffer(b[:8],np.int32); T=np.frombuffer(b[8:],np.float32).reshape(H,W,7)
L=np.fromfile(S+n+'.lin',np.float32)[1:].reshape(H,W,12)[::-1]
Et=T[...,:3]; al=np.maximum(L[...,3:6],.004); Eo=np.maximum(L[...,:3]-L[...,7:10]*(L[...,7:10].sum(-1,keepdims=True)<50),0)/al
hit=T[...,6]>0; lum=lambda e:e@np.array([.2126,.7152,.0722]); ok=hit&(L[...,3:6].max(-1)>.03)
ref=np.percentile(lum(Et)[ok],97)
def pic(e): return (np.clip(e/ref,0,1.2)/1.2)**(1/2.2)*255
r=lum(cv2.GaussianBlur(Eo.astype(np.float32),(0,0),1.5))/np.maximum(lum(cv2.GaussianBlur(Et.astype(np.float32).copy(),(0,0),1.5)),1e-6); rm=np.clip(np.log2(np.maximum(r,1e-3))/2*.5+.5,0,1); rm=cv2.applyColorMap((rm*255).astype(np.uint8),cv2.COLORMAP_TWILIGHT_SHIFTED); rm[~ok]=0
comp=al*Et; ours=al*Eo; k=np.percentile(lum(ours)[ok],90)/.55
shot=lambda c:(np.clip(c/k,0,1)**(1/2.2)*255)[...,::-1]
top=np.hstack([pic(Et)[...,::-1],pic(Eo)[...,::-1]]); bot=np.hstack([shot(comp),shot(ours)]); out=np.vstack([top,bot]).astype(np.uint8)
for i,t in enumerate(('light, traced truth','light, ours','lit by the truth','ours')): cv2.putText(out,t,(8+W*(i%2),20+H*(i//2)),0,.55,(0,255,255),1,cv2.LINE_AA)
cv2.imwrite(S+n+'_cmp.jpg',out,[1,90]); cv2.imwrite(S+n+'_ratio.png',rm)
print('ratio ours/truth, luminance: median %.2f, 10%% %.2f, 90%% %.2f'%tuple(np.percentile(r[ok],(50,10,90))))
c=lambda e:e/np.maximum(e.sum(-1,keepdims=True),1e-6); print('colour of the light r,g,b shares: truth',np.round(c(Et)[ok].mean(0),3),'ours',np.round(c(Eo)[ok].mean(0),3))
for i in range(2,len(sys.argv)-2,3):
    u,v=int(sys.argv[i]),int(sys.argv[i+1]); s=np.s_[v-4:v+5,u-4:u+5]; print('%-14s truth %s  ours %s  ratio %.2f'%(sys.argv[i+2],np.round(Et[s].mean((0,1)),3),np.round(Eo[s].mean((0,1)),3),lum(Eo[s].mean((0,1)))/lum(Et[s].mean((0,1)))))
