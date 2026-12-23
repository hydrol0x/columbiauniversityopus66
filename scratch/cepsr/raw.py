# raw.py OUT FILM:S U V W H  -> undistorted cut at 1:1 (or scaled to max 1900)
import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S)
import film,cv2
for k in range(1,len(sys.argv),2):
    o,q=sys.argv[k],sys.argv[k+1].split(','); f,s=film.view(q[0]); i=film.film(f,s)
    if len(q)>1: x,y,w,h=map(int,q[1:5]); i=i[y:y+h,x:x+w]
    m=max(i.shape[1]/1900,i.shape[0]/1900)
    if m>1: i=cv2.resize(i,None,fx=1/m,fy=1/m,interpolation=cv2.INTER_AREA)
    cv2.imwrite(S+'cepsr/r/'+o,i,[1,93])
