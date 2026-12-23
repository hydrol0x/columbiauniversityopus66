import zlib,struct,numpy as np
D='assets/bake/'
def vol(p):
    b=open(D+p+'.pak','rb').read(); n,st=struct.unpack('II',b[:8]); t=np.frombuffer(zlib.decompress(b[8:]),np.uint8); m=n//st; r=np.cumsum(t[:m*st].reshape(st,m),1,dtype=np.uint8).T.reshape(-1); h=np.frombuffer(r[:12].tobytes(),np.int32); N=h[0]*h[1]*h[2]
    return h,r[48:48+4*N].reshape(h[2],h[1],h[0],4),r[48+4*N:48+8*N].reshape(h[2],h[1],h[0],4),np.frombuffer(r[48+8*N:48+12*N].tobytes(),np.uint32).reshape(h[2],h[1],h[0])
def Z(a):   # planar, difference to the neighbour, deflate
    a=np.moveaxis(a.reshape(a.shape[0],a.shape[1],a.shape[2],-1),-1,0); d=np.diff(a.reshape(a.shape[0],-1).astype(np.uint8),axis=1,prepend=np.uint8(0)); return len(zlib.compress(d.tobytes(),9))/1e6
V={k:vol('gi0_'+k) for k in ('overcast','golden','summer')}
h=V['overcast'][0]; print(h)
for k,(h,S,Dd,B) in V.items(): print(k,'S %.1f D %.1f B %.1f MB'%(Z(S),Z(Dd),Z(np.frombuffer(B.tobytes(),np.uint8).reshape(*B.shape,4))), 'S same as overcast: %.3f'%(S==V['overcast'][1]).mean())
h,S,Dd,B=V['overcast']; print('quantised: S7 %.1f S6 %.1f D5 %.1f'%(Z(S&0xfe),Z((S>>2)),Z(Dd>>3)))
e=B>>27; print('exp',Z(e.astype(np.uint8)[...,None])); m=[(B>>(9*k))&511 for k in range(3)]; print('mant 7 bit each',[round(Z((q>>2).astype(np.uint8)[...,None]),2) for q in m],'6 bit',[round(Z((q>>3).astype(np.uint8)[...,None]),2) for q in m])
# colour instead of three mantissas
L=np.stack([q*2.**(e.astype(int)-24) for q in m],-1); Y=L@[.2126,.7152,.0722]; ly=np.clip((np.log2(Y+1e-6)+14)*8,0,255).astype(np.uint8); c1=np.clip(L[...,0]/(Y+1e-9)*64,0,255).astype(np.uint8); c2=np.clip(L[...,2]/(Y+1e-9)*32,0,255).astype(np.uint8)
print('log luma 1/8 stop + 2 chroma', Z(ly[...,None]),Z((c1>>2)[...,None]),Z((c2>>2)[...,None]))
