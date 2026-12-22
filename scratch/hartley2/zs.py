# vertical line through ground point: for pixel (sec,X,Y) and known x,y give z
import ray as R,numpy as np,sys
def zat(sec,u,v,x=None,y=None):
    o,d=R.ray(sec,u,v); t=(x-o[0])/d[0] if x is not None else (y-o[1])/d[1]; return np.round(o+t*d,2)
