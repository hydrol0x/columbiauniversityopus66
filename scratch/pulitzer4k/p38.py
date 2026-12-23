from pnp import *
N=-119.87; h=.69; P=[]
for x,l,r,hd in ((-109.3,2205,2400,(735,729)),(-105.0,1658,1830,(765,757)),(-100.68,1172,1325,(783,775)),(-113.6,None,3040,(None,703))):
    P+=[((x+h,N,45.37),l,hd[0]),((x-h,N,45.37),r,hd[1])]
P+=[((-118.65,-119.52,45.84),3663,None),((-109.3+h,N,42.58),2203,1085)]
c=solve('tour:38',P,x0=[-109.4,-104.0,41.489,-79.1,5.5,55.5,-.1],loss='soft_l1')
def pr(n,X):
    film.view('tour:38'); film.size(3840,2160); uv,d=film.v.project(np.array(X,float),c); print(n,np.asarray(uv).round(0).tolist())
pr('balcony -105 lid ends, colonnade W end, -113.6 E end',[(-106.83,-119.97,47.58),(-99.4,-119.97,47.58),(-111.78,-119.97,47.58)]); pr('map cases top',[(-117.6+.0,-119.9,42.5)]); pr('ground at wall',[(-109.3,-119.87,40.0),(-105,-119.87,40.06)]); pr('arch windows sill/ledge',[(-109.3+.6,-120.6,47.6)]); pr('brick pier edges',[(-109.3-1.77,-121.02,48),(-109.3+1.77,-121.02,48)])
import json,sys; p=os.environ['POSES'] if 'os' in globals() else __import__('os').environ['POSES']; d=json.load(open(p)); print(list(d)[:4], d['38']); d['38']=c; json.dump(d,open(p,'w'))
