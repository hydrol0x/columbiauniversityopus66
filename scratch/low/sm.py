import sys,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/low'); from ud import u; import numpy as np
B={254:dict(attic=(330,100,900,140),atticcap=(300,80,880,88),frieze=(380,180,430,190),arch=(300,205,900,212),col=(330,300,345,440),col9=(800,300,812,440),pier_r=(975,280,990,430),wing_l=(145,330,170,400),wing_r=(1035,330,1050,400),cheekR=(1190,445,1230,540),cheekL=(20,430,80,500),steps=(300,500,440,550),lowstep=(0,620,300,700),bay=(275,300,300,440),granA=(440,640,480,700),bronze=(560,380,660,480),sky=(400,10,900,50)),
264:dict(attic=(420,170,900,190),col=(700,300,715,490),pierR=(1080,240,1110,400),wingR=(1100,290,1160,320),cheek=(1130,470,1250,560),steps=(700,550,1000,590),step1=(400,655,800,662),back=(720,400,755,500),backR=(810,350,830,395),sky=(300,20,600,60)),
216:dict(attic=(560,170,860,210),col=(686,300,692,430),wing=(230,220,270,260),cheek=(520,420,560,470),steps=(700,560,1000,700),sky=(500,30,900,100)),
276:dict(cheek=(20,240,200,470),pier=(250,100,280,330),wing=(430,190,500,420),plinth=(470,410,510,425),sky=(560,100,650,160),pav=(400,600,700,680)),
880:dict(pil=(655,200,672,320),attic=(300,85,340,100),base=(480,365,500,385),sky=(690,20,740,100)),
288:dict(wing=(110,60,200,150),plinth=(110,330,180,380),low=(100,350,200,420))}
def st(i,b): x0,y0,x1,y1=b; p=i[int(y0/2):int(y1/2)+1,int(x0/2):int(x1/2)+1,::-1].astype(float).reshape(-1,3); return ((p/255)**2.2).mean(0)
if __name__=='__main__':
    for s in map(int,sys.argv[2:]):
        i=u(s); r=cv2.imread(f'{sys.argv[1]}/v{s}.jpg'); r=None if r is None else cv2.resize(r,(640,360),interpolation=cv2.INTER_AREA)
        for n,b in B[s].items():
            l=st(i,b); t=f'{s} {n:9s} video {np.round(l,3)} g/r {l[1]/l[0]:.2f} b/r {l[2]/l[0]:.2f}'
            if r is not None: e=st(r,b); t+=f'   render {np.round(e,3)} g/r {e[1]/e[0]:.2f} b/r {e[2]/e[0]:.2f}  ratio v/r {np.round(l/e,2)}'
            print(t)
