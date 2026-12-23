import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texmetal'); import mini,numpy as np,cv2,os,math
out=sys.argv[1]; pick=sys.argv[2].split(','); tex=int(os.environ.get('TEX',1024)); fr=int(os.environ.get('FR',4)); K=int(os.environ.get('SZ',560)); Q=mini.quad
floor=('q',Q('M_GRANITE',(0,0,-.01),(60,0,0),(0,60,0),(255,255,255)),None); q=lambda *a:('q',Q(*a),None)
def slope(m,x0,x1,y0,z0,L,deg,t=(255,255,255)): a=math.radians(deg); u=(math.cos(a)*L/2,math.sin(a)*L/2); return q(m,((x0+x1)/2,y0+u[0],z0+u[1]),((x1-x0)/2,0,0),(0,u[0],u[1]),t)
def seams(x0,x1,y0,z0,L,deg,m='M_COPPER',t=(255,255,255)):
    a=math.radians(deg); n=np.array([0,-math.sin(a),math.cos(a)]); d=np.array([0,math.cos(a),math.sin(a)]); R=[]; k=math.ceil(x0/.56)
    while k*.56<x1:
        c=np.array([k*.56,y0,z0])+d*L/2; R+=[q(m,c+n*.035,(.012,0,0),d*L/2,t),q(m,c+n*.0175-np.array([.012,0,0]),n*.0175,d*L/2,t),q(m,c+n*.0175+np.array([.012,0,0]),-n*.0175,d*L/2,t)]; k+=1
    return R
SC=dict(roofn=([slope('M_COPPER',-4,4,0,0,5,30)]+seams(-4,4,0,0,5,30),(0.4,-2.2,2.6,80,-18,50)),
 rooff=([slope('M_COPPER',-12,12,0,8,9,28),q('M_BRICK_RED',(0,0,4),(12,0,0),(0,0,4),(255,255,255)),q('M_COPPER',(0,-.4,7.9),(12.3,0,0),(0,0,.25),(200,216,206))]+seams(-12,12,0,8,9,28),(3,-24,9.5,97,2,42)),
 roofd=([slope('M_COPPERDARK',-4,4,0,0,5,55),q('M_COPPERDARK',(0,.0,-1),(4,0,0),(0,0,1),(255,255,255))],(0.4,-4.6,1.0,88,3,50)),
 slaten=([slope('M_SLATE',-4,4,0,0,5,45,(214,218,226))],(0.4,-2.4,1.8,82,-4,46)), slatef=([slope('M_SLATE',-9,9,0,4,6,55,(214,218,226)),q('M_BRICK_RED',(0,0,2),(9,0,0),(0,0,2),(255,255,255))],(2,-13,1.7,95,18,42)),
 slategr=([slope('M_SLATE',-9,9,0,0,6,30)],(-2,-1.2,1.0,55,-6,50)),
 sash=([q('M_SASH',(-.7,0,1.4),(.6,0,0),(0,0,1),(255,250,236)),q('M_SASH',(.7,0,1.4),(.6,0,0),(0,0,1),(58,76,66)),q('M_PAINT',(2.1,0,1.4),(.6,0,0),(0,0,1),(150,40,36)),q('M_ALU',(-2.1,0,1.4),(.6,0,0),(0,0,1),(255,255,255))],(0,-2.6,1.5,90,-2,60)),
 bar=([q('M_IRON',(-.35,0,1.4),(.3,0,0),(0,0,.4),(255,255,255)),q('M_BRONZE',(.35,0,1.4),(.3,0,0),(0,0,.4),(255,214,140)),q('M_RUBBER',(-1.05,0,1.4),(.3,0,0),(0,0,.4),(255,255,255)),q('M_CHROME',(1.05,0,1.4),(.3,0,0),(0,0,.4),(255,255,255))],(0,-1.3,1.45,90,-2,60)),
 tar=([q('M_ROOFTAR',(-6,0,.0),(6,0,0),(0,12,0),(255,255,255)),q('M_CITYROOF',(6,0,.0),(6,0,0),(0,12,0),(255,255,255))],(0,-10,6,90,-28,60)))
R=[]
for k in pick:
    p,c=SC[k]; im=mini.render(p+([] if k in('tar',) else [floor]),c,K,int(K*float(os.environ.get('AR','1.0'))),fr,tex,1.6).copy(); cv2.putText(im,k,(8,20),0,.6,(0,0,255),1); R.append(im)
n=3 if len(R)>4 else len(R)
while len(R)%n: R.append(np.zeros_like(R[0]))
cv2.imwrite(out,np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)]),[1,93])
