import re,json,numpy as np
src=open('fit500.py').read().split("far=[")[0]; exec(src); c=np.array(json.load(open('c500.json')))
import scipy.optimize as so
exec(open('fit500.py').read().split("print('start'")[0].split("near=[")[0].split('far=[')[0])
P=dict(wallbaseL=(5,2014),wallbaseM=(400,1935),wallend=(845,1838),bed1=(980,1822),binA=(1075,1840))
A=json.load(open('a500.json')); 
for name,cc in (('w1',np.array([-47.48,119.577,48.645,118.129,6.35,-.698])),('w0',np.array([-47.635,121.698,48.328,118.668,6.848,-1.059])),('pose',c0)):
    print(name,{k:gr(cc,p,46.93).round(2).tolist()[:2] for k,p in P.items()}, 'bedcorner(-52.68,127.35)->',cam(cc,(-52.68,127.35,46.99)).round(0),'(-52.68,124.02)->',cam(cc,(-52.68,124.02,46.96)).round(0),'(-53.02,124.02)->',cam(cc,(-53.02,124.02,46.96)).round(0),'wall(-53.02,119.2)->',cam(cc,(-53.02,121,46.9)).round(0),'tower',cam(cc,(-56.9,132.45,47.0)).round(0))
