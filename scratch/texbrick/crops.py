# crops.py OUT.jpg DIRA [DIRB] : film | a | b at the fixed cut-outs
import sys,cv2,numpy as np; S='/tmp/claude-0/s/948675706019/scratchpad/texbrick/'
C=[('tour_0900',3000,1450,640,420),('tour_0900',3560,520,480,315),('tour_1058',1500,1330,640,420),('tour_1058',2500,900,480,315),('kid_1060',500,700,640,420),('drone2_0332',420,600,640,420),('tour_0216',3500,1250,480,315),('tour_0334',3400,1150,480,315)]
D=sys.argv[2:]; r=[]
for n,u,v,w,h in C:
    row=[]
    for d,s in [(D[0],'_film')]+[(d,'') for d in D]:
        i=cv2.imread(f'{S}{d}/{n}{s}.jpg') if s=='' else cv2.imread(f'{S}g0/{n}_film.jpg'); x=min(max(0,u-w//2),3840-w); y=min(max(0,v-h//2),2160-h); row.append(cv2.resize(i[y:y+h,x:x+w],(640,420),interpolation=cv2.INTER_CUBIC))
    row=np.hstack(row); cv2.putText(row,n,(8,24),0,.7,(0,0,0),4); cv2.putText(row,n,(8,24),0,.7,(0,255,255),2); r.append(row)
k=int(__import__('os').environ.get('ROWS',4))
for j in range(0,len(r),k): cv2.imwrite(sys.argv[1].replace('.jpg',f'_{j//k}.jpg'),np.vstack(r[j:j+k]),[1,92])
