import cv2,numpy as np,sys
D=sys.argv[1]; P=sys.argv[2]; g=lambda n:cv2.imread(f'{D}/{n}.jpg')
for o,L in (('1',('hex','hexg','panel','panelg','walk','walkg')),('2',('asph','asphg','plaza','plazag','sett','settg')),('3',('xwalk','ramp','walkd','hexsun','flag'))):
    r=[cv2.resize(g(n),(1280,720),interpolation=cv2.INTER_AREA) for n in L]
    if len(r)%2: r.append(r[0]*0)
    cv2.imwrite(P+o+'.jpg',np.vstack([np.hstack(r[k:k+2]) for k in range(0,len(r),2)]))
