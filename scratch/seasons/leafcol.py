# mean colour of crowns relative to pale stone in the same picture and light -> effective albedo (linear)
import json,cv2,numpy as np,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; L=json.load(open(S+'ownphotos/list.json')); STONE=np.array([.50,.44,.36])
B={'41':{'stone':(2,62,7,67),'elm shade':(12,45,26,62),'elm sun':(28,32,36,44),'small yellow':(38,62,47,69),'red maple':(58,30,85,62)},
'44':{'stone':(72,58,76,64),'elm':(63,40,71,62),'red maple':(40,42,55,60),'olive elms':(22,42,36,60),'grey elms':(3,45,14,60),'hornbeam':(87,20,98,80)},
'58':{'stone':(77,73,98,78),'red L':(17,55,32,78),'red R':(60,58,73,78),'purple':(51,73,57,79),'late elm':(38,55,48,72)},
'64':{'stone':(72,47,88,55),'crimson 1':(29,50,33,58),'crimson 2':(39,50,43,58),'russet oak':(93,28,99,44)},
'67':{'stone':(86,72,99,76),'jmaple shade':(30,10,55,40),'jmaple low':(35,55,50,68)},
'62':{'stone':(90,45,99,58),'walk L':(10,32,28,52),'walk R':(72,20,85,55)},
'54':{'stone':(24,20,27,60),'cherry':(36,42,45,55),'left':(3,40,12,55),'purple':(52,35,74,58)},
'14':{'stone':(40,62,55,66),'pink':(5,30,30,50),'pear':(57,40,62,55),'jmaple':(90,20,99,45),'lawn sun':(10,84,60,95)},
'0':{'stone':(1,1,2,2)},
'37':{'stone':(7,10,12,70),'cherry sun':(40,25,75,62),'purple shade':(92,40,99,70)}}
def lin(a): a=a/255.; return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def lab(rgb):
    M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]); x=rgb@M.T/np.array([.9505,1,1.089]); f=np.where(x>.008856,np.cbrt(np.maximum(x,1e-9)),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def show(m,box,ref,name):
    h,w=m.shape[:2]; x0,y0,x1,y1=box; c=lin(m[int(h*y0/100):int(h*y1/100),int(w*x0/100):int(w*x1/100)][...,::-1].reshape(-1,3).astype(float)); sky=(c[:,2]>c[:,0]*1.05)&(c.mean(1)>.25); c=c[~sky]; e=c/ref*STONE; k=e@[.21,.72,.07]; q=np.argsort(k); n=len(q); a=lab(np.clip(e,0,1)); f=lambda v:' '.join('%.3f'%t for t in v)
    print('  %-14s mean %s  dark %s  mid %s  light %s | L %.0f C %.0f hue %.0f sd(a,b) %.0f %.0f'%(name,f(e.mean(0)),f(e[q[:n//3]].mean(0)),f(e[q[n//3:2*n//3]].mean(0)),f(e[q[2*n//3:]].mean(0)),a[:,0].mean(),np.hypot(a[:,1].mean(),a[:,2].mean()),np.degrees(np.arctan2(a[:,2].mean(),a[:,1].mean())),a[:,1].std(),a[:,2].std()))
if __name__=='__main__':
    ours='ours' in sys.argv; W=[a for a in sys.argv[1:] if a!='ours']
    for i,b in B.items():
        if W and i not in W: continue
        if i=='0': continue
        m=cv2.imread(S+('seasons/cam/p%s.jpg'%i if ours else 'ownphotos/img/'+L[int(i)][1])); m=cv2.resize(m,(1600,int(m.shape[0]*1600/m.shape[1])),interpolation=cv2.INTER_AREA); h,w=m.shape[:2]
        x0,y0,x1,y1=b['stone']; s=lin(m[int(h*y0/100):int(h*y1/100),int(w*x0/100):int(w*x1/100)][...,::-1].reshape(-1,3).astype(float)); k=s.sum(1); ref=s[k>np.percentile(k,50)].mean(0); print(i,'stone',ref.round(3))
        for n,v in b.items():
            if n!='stone': show(m,v,ref,n)
