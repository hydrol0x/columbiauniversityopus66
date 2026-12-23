import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/colour'); from frame_e import *
i=cv2.imread(S+'colour/c4/p706.jpg'); print(i.shape)
def bx(n,a,b):   # in the sheet's scale (1000 wide), film rows 0..250, ours 0..250
    f=i[:600][int(a[1]*2.4):int(a[3]*2.4),int(a[0]*2.4):int(a[2]*2.4)].reshape(-1,3).astype(float); o=i[600:][int(b[1]*2.4):int(b[3]*2.4),int(b[0]*2.4):int(b[2]*2.4)].reshape(-1,3).astype(float)
    r=[]
    for q in (f,o):
        X=dict(film=np.full(len(q),'tour'),s=np.full(len(q),706)); l=invert(q,p).mean(0); u=unphone(invert(q,p),X).mean(0); r+=[l,u]
    print('%-10s film %s ours %s | raw f/o %.2f %.2f %.2f  unphoned f/o %.2f %.2f %.2f | g film %.2f ours %.2f'%(n,f.mean(0)[::-1].astype(int),o.mean(0)[::-1].astype(int),*(r[0]/r[2]),*(r[1]/r[3]),r[1][1]/r[1][0],r[3][1]/r[3][0]))
bx('panel',(470,150,700,200),(440,180,700,230)); bx('paving',(340,150,440,210),(700,170,820,240)); bx('paving far',(400,105,480,130),(400,90,470,140)); bx('planter',(350,55,550,80),(340,55,560,78)); bx('bench',(0,0,1,1),(0,0,1,1))
