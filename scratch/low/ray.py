import sys,os,json; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/low'); from ud import vm; import numpy as np
J=json.load(open(os.environ['POSES']))
def ray(s,u,v):   # u,v in 1280x720 of the undistorted frame
    c=J[str(s)]; d=np.array([(u/2-320)/vm.focal(c[5]),(v/2-180)/vm.focal(c[5]),1.])@vm.basis(c[3],c[4],c[6]); return np.array(c[:3]),d
def at(s,u,v,ax,val): o,d=ray(s,u,v); t=(val-o[ax])/d[ax]; return np.round(o+d*t,2)
if __name__=='__main__':
    print('254 cheek R inner front top on x=12.7',at(254,1180,420,0,12.7),'L',at(254,0,400,0,-12.7))
    y=at(254,1180,420,0,12.7)[1]; print(' outer front top on that y',at(254,1247,422,1,y)); print(' base R inner front',at(254,1185,565,1,y),' plinth top', at(254,1190,545,1,y))
    for y in (-43.6,-43,-42): print(y,'264 cheek R inner front top',at(264,1175,400,1,y),'216 L cheek front top corners',at(216,570,403,1,y),at(216,500,403,1,y))
    print('candelabrum 254 R globe top/base',at(254,1160,318,1,-42.3),at(254,1160,418,1,-42.3),'L',at(254,35,275,1,-42.3),at(254,20,395,1,-42.3),' 264',at(264,1205,245,1,-42.3),at(264,1225,390,1,-42.3),'216',at(216,541,320,1,-42.3),at(216,538,398,1,-42.3))
    print('sconce globe 264',at(264,563,410,1,-28),'216',at(216,627,370,1,-28),at(216,757,388,1,-28))
    print('hood of the door 254 occluded; 264 hood ends',at(264,640,335,1,-28.3),at(264,725,326,1,-28.3),'216',at(216,655,325,1,-28.3),at(216,722,336,1,-28.3))
    print('rails 264 foot/top post', at(264,455,622,2,47.0),at(264,535,622,2,47.0))
