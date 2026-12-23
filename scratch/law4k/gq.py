import sys,numpy as np
sys.path.insert(0,'.'); import film as F; v=F.v
def ray(q,u,w):
    f,s=F.view(q); F.size(3840,2160); c=F.cam(f,s); o=np.array(c[:3]); P=v.unproject(np.array([[u,w]],float),np.array([50.]),c)[0]; return o,P-o
def ax(q,u,w,i,val): o,d=ray(q,u,w); t=(val-o[i])/d[i]; return (o+d*t).round(2)
if __name__=='__main__':
    f,s=F.view('tour:1052'); print(np.round(F.cam(f,s),2))
    k=1.2
    for x in (162.85,162.2):
        print('plane x',x)
        for n,a,b in [('pier L',462,60),('pier R',513,57),('grey panel R top',745,80),('grey panel bottom L',520,225),('panel R bottom / door top',735,222),('door L jamb top',638,225),('door bottom',650,400),('yellow bottom L',545,370),('trough end',545,290),('door R top',733,222)]: print('  ',n,ax('tour:1052',2700+a*k,950+b*k,0,x))
    # trees: base and top (950-wide pairs) -> 4K
    g=3840/950
    for n,bx,by,tx,ty in [('tree1',175,352,190,122),('tree0',18,340,20,150)]:
        B=ax('tour:1052',bx*g,by*g,2,48.9); o,d=ray('tour:1052',tx*g,ty*g); t=np.hypot(*(B[:2]-o[:2]))/np.hypot(*d[:2]); print(n,B,'top',(o+d*t).round(2))
    print('bush foot 260',ax('drone1:260',2301,1599,2,48.42),'bush centre z49.6',ax('drone1:260',2301,1545,2,49.6)); 
    for z in (49.6,50): print('1052 bush centre at z',z,ax('tour:1052',3192,1330,0,156.),ax('tour:1052',3192,1330,0,154.))
    print('N tub 1052',ax('tour:1052',1697,1479,2,48.42),'1068',ax('tour:1068',1010,1975,2,48.42))
    for z in (48.42,48.45,49.0): print('tub z',z,'1052 film',ax('tour:1052',1697,1479,2,z) if z<48.5 else '', '1068 film foot',ax('tour:1068',1010,1975,2,z))
    for y in (-58.6,-59,-59.4,-59.8,-60.2): print(y,'1052',ax('tour:1052',1690,1400,1,y),'1068',ax('tour:1068',1015,1700,1,y))
