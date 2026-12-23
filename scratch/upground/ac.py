from w8 import *
def ray(t,c,x,y,f='tour'):      # c = (cu,cv,w) of the cell in the 1817-px sheet, x,y inside the cell
    cu,cv,w=c; k=1920/1817*w/960; o,d=dray(f,str(t),cu+(x*1920/1817-480)*w/960,cv+(y*1920/1817-270)*w/960); return np.array(o[:3],float),d/np.linalg.norm(d)
def onz(r,z): o,d=r; t=(z-o[2])/d[2]; return (o+d*t).round(2)[:2].tolist()
def onx(r,x): o,d=r; t=(x-o[0])/d[0]; return (o+d*t).round(2).tolist()
def ony(r,y): o,d=r; t=(y-o[1])/d[1]; return (o+d*t).round(2).tolist()
FULL=(1920,1080,3840)
if __name__=='__main__':
    for t in range(828,874,2): o,d=dray('tour',str(t),1920,1080); print(t,np.round(o[:3],2),np.round(d/np.linalg.norm(d),2))
    A=(2300,1500,2700); zg=46.1
    print('832'); 
    for n,x,y,z in [('low bed near corner top',672,465,46.6),('low wall far bottom',335,345,zg),('high wall N bottom',320,312,zg),('high wall far S bottom',240,256,zg),('SE planter NE corner bottom',191,222,zg),('band1 near edge L',45,355,zg),('band crossing far',45,340,zg),('bench? ',240,256,zg)]: print(' ',n,onz(ray(832,A,x,y),z))
    A=(2100,1400,2000); print('840')
    for n,x,y,z in [('SE planter NE corner bottom',355,380,zg),('SE NE corner top',357,210,47.4),('N face W end at stair',540,362,zg),('far end E face bottom',248,265,zg),('low bed far',212,232,zg),('stair foot E end',545,395,zg),('rail foot 1',530,410,zg),('rail foot 2',790,510,zg),('band N edge',0,415,zg),('stair top E',665,270,46.85)]: print(' ',n,onz(ray(840,A,x-0,y),z))
    print('836')
    for n,x,y,z in [('NE planter SE corner bottom',500,408,zg),('top corner',500,320,47.35),('SE planter NE bottom',407,342,zg),('SE planter NW top',515,300,47.4),('wall at frame bottom',660,511,zg),('lightwell corner',300,390,zg)]: print(' ',n,onz(ray(836,FULL,x,y),z))
