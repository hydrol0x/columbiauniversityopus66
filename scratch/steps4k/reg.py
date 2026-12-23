import cv2,numpy as np,sys
D='/tmp/claude-0/s/948675706019/scratchpad/steps4k/'
# reg.py PIC name fx0 fy0 fx1 fy1 ox0 oy0 ox1 oy1  (in pixels of an 1800 wide sheet row, ours x counted from the middle)
def go(n,rows):
    i=(cv2.imread(D+n+'.jpg')[:,:,::-1]/255.)**2.2; W=i.shape[1]//2; k=W/900.
    for nm,*b in rows:
        f,o=(i[int(b[a+1]*k):int(b[a+3]*k),int(b[a]*k)+s:int(b[a+2]*k)+s].reshape(-1,3).mean(0) for a,s in ((0,0),(4,W)))
        print('%-10s %-14s film %s r/g %.2f g/b %.2f ours %s r/g %.2f g/b %.2f ratio %s'%(n,nm,f.round(3),f[0]/f[1],f[1]/f[2],o.round(3),o[0]/o[1],o[1]/o[2],(f/o).round(2)))
if __name__=='__main__':
    P=sys.argv[1]
    go(P+'low216',[('cheek front',240,175,320,275,190,200,315,300),('cheek side',130,215,220,280,110,220,170,290),('cheek cope',150,155,225,140+25,200,163,310,172),('column',360,30,385,180,345,30,370,180),('wall',400,100,440,200,300,120,335,200)])
    go(P+'low226',[('pedestal',410,75,470,115,345,60,400,100),('ped side',330,70,390,110,220,60,320,90),('ped base',425,130,510,155,300,112,440,140),('cheek slope',190,70,300,110,80,60,170,85)])
