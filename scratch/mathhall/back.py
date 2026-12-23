
import pickle,numpy as np
cam,sv,zv=pickle.load(open('/tmp/claude-0/s/948675706019/scratchpad/mathhall/resect.pkl','rb'))
G=dict(g1=(3000,2350),g2=(3000,1750),g3=(3000,900),g4=(1880,2350),g5=(1880,1750),g6=(1880,1150),g7=(850,2350))
def back(g,X,Y,off):
    """crop pixel -> (s from the N corner, z above the first-floor wall start) on the plane `off` metres in front of the pavilion face"""
    x=G[g][0]+X/1.6; y=G[g][1]+Y/1.6; X0,D,H,yaw,roll,f,cy,rec,CX,co=cam; a=x-CX; b=y-cy; cr,sr=np.cos(roll),np.sin(roll); u=(a*cr+b*sr)/f; w=(-a*sr+b*cr)/f   # u=-lat/depth, w=-(z-H)/depth
    c,sn=np.cos(yaw),np.sin(yaw); dn=D-off; t=-u  # lat/depth=t : (ds*c-dn*sn)=t*(dn*c+ds*sn)
    ds=dn*(t*c+sn)/(c-t*sn); depth=dn*c+ds*sn; return X0+ds, H-w*depth
