# world points under pixels of the 500 view (video_match engine)
import sys,cv2,json,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import film as F; v=F.v
F.size(3840,2160); c=F.cam('tour','500'); e=v.Engine('/tmp/filmk4np_c',tex=1024,frames=6); r=e.shot('s',c,F.preset('tour','500')); f=F.film('tour','500'); g=r.rgb
P=[]; G=lambda a:cv2.normalize(cv2.Laplacian(cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),2.5),cv2.CV_32F),None,0,1,cv2.NORM_MINMAX); a,b=G(g),G(f)
for (u,w) in [(2235,1260),(2820,1250),(2310,1090),(2820,690),(2010,740),(2540,700),(2090,1100),(1700,900),(1810,1290),(1950,1290),(2640,1000),(2210,740)]:
    h=36; t=a[w-h:w+h,u-h:u+h]; R=60; q=cv2.matchTemplate(b[w-h-R:w+h+R,u-h-R:u+h+R],t,cv2.TM_CCOEFF_NORMED); _,m,_,l=cv2.minMaxLoc(q); X=v.unproject(np.array([[u+.5,w+.5]],float),np.array([float(r.z[w,u])]),c)[0]; P.append([*map(float,X),u+l[0]-R,w+l[1]-R,round(float(m),2)]); print((u,w),'film',(u+l[0]-R,w+l[1]-R),'score',round(m,2),'at',np.round(X,2).tolist())
json.dump({'cam':list(map(float,c)),'P':P},open(S+'northplaza/a500.json','w')); print('cam',np.round(c,3).tolist()); e.close()
