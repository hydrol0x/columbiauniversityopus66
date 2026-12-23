import numpy as np,os
P=np.load('/tmp/claude-0/s/948675706019/scratchpad/plaza/pts.npy'); x,y,z=P[:,0],P[:,1],P[:,2]
def prof(n,s,ax,a,b,z0,z1,st=.1,zs=.1):
    q=P[s&(z>z0)&(z<z1)&(P[:,ax]>a)&(P[:,ax]<b)]; print('##',n,len(q)); nz=int(round((z1-z0)/zs)); na=int(round((b-a)/st))
    H=np.zeros((nz,na),int); np.add.at(H,(np.minimum(nz-1,((q[:,2]-z0)/zs).astype(int)),np.minimum(na-1,((q[:,ax]-a)/st).astype(int))),1)
    print('      '+' '.join('%4d'%(round(abs(a+st*(k+.0))*100)%1000) for k in range(na)))
    for i in range(nz-1,-1,-1):
        if H[i].sum()>0: print('%.1f '%(z0+i*zs),' '.join('%4d'%k if k else '   .' for k in H[i]))
