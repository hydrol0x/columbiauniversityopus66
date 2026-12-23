import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees')
import heroes; from geo import *
K=json.load(open(B+'/hposes.json')); c=K['276h']; PS[276.]=(np.array(c[:3]),v.basis(c[3],c[4],c[6]),'h'); c=K['288h']; PS[288.]=(np.array(c[:3]),v.basis(c[3],c[4],c[6]),'h')
h=[q for q in heroes.SH if q.a[0]=='plSE'][0]; im=frame(276); x0,y0,x1,y1=230,0,590,230; k=5; g=cv2.resize(im[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
for x in range(x0,x1,20): cv2.line(g,((x-x0)*k,0),((x-x0)*k,9999),(200,200,0),1); cv2.putText(g,str(x),((x-x0)*k,12),0,.45,(0,0,255),1)
for y in range(y0,y1,20): cv2.line(g,(0,(y-y0)*k),(9999,(y-y0)*k),(200,200,0),1); cv2.putText(g,str(y),(0,(y-y0)*k+12),0,.45,(0,0,255),1)
for r,P in h.L:
    p,z=proj(276,np.array(P)+[h.x,h.y,h.z]); q=((p-[x0,y0])*k).astype(int); cv2.polylines(g,[q.reshape(-1,1,2)],False,(0,0,255),2)
cv2.imwrite('g1.jpg',g); print(h.z)
O=[]
for s in (280,288):
    g=cv2.resize(frame(s),None,fx=2,fy=2)
    for r,P in h.L:
        P=np.array(P)+[h.x,h.y,h.z]; p,z=proj(s,P); ok=(z>.5)&(p[:,0]>-900); q=(p[ok]*2).astype(int)
        if len(q)>1: cv2.polylines(g,[q.reshape(-1,1,2)],False,(0,0,255),1)
    O.append(g)
cv2.imwrite('g2.jpg',np.hstack(O))
