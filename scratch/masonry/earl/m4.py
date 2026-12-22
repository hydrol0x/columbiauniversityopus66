from wall import *
P=load('drone2')
# q picture: 4 tiles 1106x829.5 displayed, each tile = crop W x .75W centred
def tile(i,x,y):
    U,V,W=[(1750,780,1000),(2100,680,900),(1700,500,1000),(2000,1300,1000)][i]; h=W*3//4; x0=min(max(0,U-W//2),3840-W); y0=min(max(0,V-h//2),2160-h); k=W/1106; return (x0+(x-(i%2)*1106)*k, y0+(y-(i//2)*829.5)*k)
K=['298','300','288','288']
prof=np.array([(8.39,68.95),(8.2,69.01),(7.95,69.4),(7.8,69.66),(7.3,70.04),(7.16,70.22),(6.96,70.43),(6.58,70.9),(6.135,71.36),(5.68,71.8),(5.185,72.2),(4.68,72.54),(4.14,72.84),(3.7,73.05),(3.23,73.23),(2.46,73.49),(1.6,73.72),(1.2,73.8)])
def dome(i,x,y):
    k=K[i]; c=P[k]; C=np.array(c[:3],float); a=v.unproject(np.array([tile(i,x,y)],float),np.ones(1),c)[0]; D=(a-C)/np.linalg.norm(a-C)
    for t in np.arange(20,110,.02):
        q=C+D*t-[XC,YC,0]; r=np.hypot(q[0],q[1])
        if 68.95<q[2]<73.8 and r<np.interp(q[2],prof[:,1],prof[:,0]): return 'az %.1f r %.2f z %.2f'%(np.degrees(np.arctan2(q[1],q[0]))%360,r,q[2])
    return None
def pl(i,x,y,o,n): return hit(P,K[i],tile(i,x,y),o,n)
if __name__=='__main__':
    for n,p in [('300 wide1 L bot',(1,1450,305)),('300 wide1 R bot',(1,1770,320)),('narrow L bot',(1,1843,316)),('narrow R bot',(1,1950,316)),('wide2 L bot',(1,2012,310)),('wide1 top L',(1,1655,155)),('wide1 top R',(1,1750,153)),('narrow top L',(1,1800,126)),('wide2 top L',(1,1905,125)),('ring bottom step',(1,1800,345)),('band dark top',(1,1800,365)),('band dark bot',(1,1800,400)),('rim2',(1,1800,410)),('288 w L bot',(2,388,1505)),('288 w R bot',(2,512,1540)),('288 narrow L',(2,540,1548)),('288 narrow R',(2,618,1550)),('288 wide L',(2,690,1548)),('288 wide R',(2,1012,1495)),('288 wide top L',(2,725,1395)),('288 wide top R',(2,850,1355)),('288 narrow top L',(2,632,1365)),('288 narrow top R',(2,672,1365)),('288 w top L',(2,515,1365)),('288 w top R',(2,590,1370))]: print(n,dome(*p))
    RZ=60.64+.05+2.16; s=.34
    nS=(0,-s,1)   # south slope through ridge at y=0,z=RZ
    for n,p in [('ridge front end',(0,200,415)),('ridge attic',(0,775,205)),('coping inner low end',(0,600,725)),('seam1 low end',(0,575,690)),('eave far',(0,1106,475)),('eave mid',(0,810,625)),('box foot front L',(0,470,310)),('box foot front bottom',(0,540,345)),('hatch',(0,740,630)),('step in',(0,690,690)),('step out',(0,715,680)),('seam a low',(0,870,598)),('seam b low',(0,895,583)),('seam c low',(0,920,570))]: print(n,pl(*p,(0,0,RZ),(0,-s,1)) if True else 0, 'y0',pl(*p,(0,0,RZ),(0,1,0)))
