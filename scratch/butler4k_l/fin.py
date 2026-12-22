from up import *
import cv2
def rd(p):
    o=cv2.imread(p); return cv2.resize(o,(3840,2160),interpolation=cv2.INTER_CUBIC) if o.shape[1]!=3840 else o
def fin(n,f,s,x,y,w,h,out=900):
    F.lens(f); F.size(3840,2160)
    A=[F.film(f,s),rd(f'before/{f}_{s}.jpg'),rd(f'../butler4k/o/{f}_{s}.jpg')]; k=out/w; r=[]
    for t,I in zip(('film','before','after'),A):
        c=cv2.resize(I[y:y+h,x:x+w],None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC).copy(); cv2.putText(c,t,(12,30),0,.9,(0,0,0),4); cv2.putText(c,t,(12,30),0,.9,(255,255,255),2); r.append(c); r.append(np.full((c.shape[0],6,3),255,np.uint8))
    cv2.imwrite(f'../butler4k/final_{n}.jpg',np.hstack(r[:-1]),[1,90])
fin('front_152','tour',152,1000,600,1900,900); fin('names_1744','tour',1744,900,0,2900,2160); fin('colonnade_1748','tour',1748,0,0,3840,2160); fin('door_1764','tour',1764,700,0,3140,2160); fin('terrace_1734','tour',1734,0,400,3840,1500); fin('east_1588','tour',1588,0,0,2700,1500); fin('west_1800','tour',1800,0,0,3840,2160)
fin('air_d14','drone1',14,0,0,3840,2160); fin('back_d22','drone1',22,700,1000,2100,1160); fin('roof_d26','drone1',26,700,1650,2500,510); fin('front_d20','drone2',20,0,0,3840,2160)
