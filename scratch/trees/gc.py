import cv2,numpy as np,sys
T='/tmp/claude-0/s/948675706019/scratchpad/trees/lf/'
B={'k72':(0,0,1920,560),'k700':(400,0,1520,540),'k706':(0,0,1100,600),'k1406':(0,0,1920,560),'k2334':(0,0,1920,640),'k2276':(0,200,1200,480),'k1284':(0,0,1920,560),'k96':(0,0,1920,560)}
for n,b in B.items():
    for d in ['film']+sys.argv[1:]:
        i=cv2.imread(T+d+'/'+n+'.jpg')[b[1]:b[1]+b[3],b[0]:b[0]+b[2]]; i=cv2.resize(i,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(float)[...,::-1]; R,G,B_=i[...,0],i[...,1],i[...,2]
        m=(G>R*1.03)&(G>B_*1.12)&(G>14); L=G[m]; o=[]
        q=np.percentile(L,[10,30,50,70,90,97]); 
        for a,b2 in ((0,1),(2,3),(3,4),(4,5)):
            w=m&(G>=q[a])&(G<=q[b2]); o.append('%3d %3d %3d'%tuple(i[w].mean(0)))
        print('%-6s %-5s share %.2f  G p10..97 %s | %s'%(n,d,m.mean(),' '.join('%3d'%x for x in q),' | '.join(o)))
