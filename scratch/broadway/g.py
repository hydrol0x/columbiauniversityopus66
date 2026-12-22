import sys; from tri import *
def hgt(s,base,top,z):
    """foot on level z at pixel base, top pixel: point on the vertical through the foot nearest the top ray"""
    g=ground((s,*base),z); p,d=ray(s,*top); # vertical line x=g[0],y=g[1]
    h=d[:2]; t=((g[:2]-p[:2])@h)/(h@h); return g, round(float(p[2]+t*d[2]-z),2), 'dist %.1f'%np.hypot(*(g[:2]-p[:2]))
