# hw.py : outer/inner faces and height of each hedge run. list of (name, axis across, band lo, hi, a, b)
import sys; from prof import *
q,h=load(); k=(h>.45)&(h<1.75); q,h=q[k],h[k]
def run(n,ax,lo,hi,a,b):
    m=(q[:,1-ax]>lo)&(q[:,1-ax]<hi)&(q[:,ax]>a)&(q[:,ax]<b); p=q[m,ax]
    if len(p)<8: print(n,'few',len(p)); return
    # densest window
    hs,e=np.histogram(p,np.arange(a,b+.1,.1)); c=np.convolve(hs,np.ones(3)/3,'same'); t=c.max()*.35; i=np.where(c>t)[0]; j=np.argmax(c); l=r=j
    while l-1 in i or l-2 in i: l-=1
    while r+1 in i or r+2 in i: r+=1
    print('%-14s %s %7.2f .. %7.2f  w %.2f  h %.2f n %d'%(n,'xy'[ax],e[l],e[r+1],e[r+1]-e[l],np.percentile(h[m],85),len(p)))
if __name__=='__main__':
    for l in open(sys.argv[1]):
        t=l.split()
        if t: run(t[0],0 if t[1]=='x' else 1,*map(float,t[2:6]))
