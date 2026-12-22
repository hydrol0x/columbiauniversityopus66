from unwrap import *
for s in (188,192,204,208,210,216,228,236,254,256,260,264,276): print(s,[round(q,2) for q in K[str(s)]])
o=[]
for s in (254,256): 
  for n in (8,9):
    a=unwrap(s,-20.8,-54.35,19.8,-48.23,45.24,46.52,n,-14,4); o.append(cv2.resize(a,None,fx=1.2,fy=1.6)); cv2.putText(o[-1],f'{s} n{n}',(5,15),0,.5,(0,255,255),1); o.append(np.full((8,o[-1].shape[1],3),200,np.uint8))
cv2.imwrite('u.jpg',np.clip(np.vstack(o)*1.2,0,255))
