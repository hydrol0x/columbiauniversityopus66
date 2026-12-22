import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); a=sys.argv[1:]; sys.argv=['film.py']
import film as F, cv2
o=a.pop(0); os.makedirs(o,exist_ok=True)
for q in a:
    n,r=q.split('='); r=r.split(','); f,s=r[0].split(':'); i=cv2.imread(f'{F.REF}{f}/f_{int(s)//2+1:04d}.jpg'); U,V,w=map(int,r[1:4]); h=int(r[4]) if len(r)>4 else w*3//4; z=float(r[5]) if len(r)>5 else 1
    H,W=i.shape[:2]; x=min(max(0,U-w//2),W-w); y=min(max(0,V-h//2),max(0,H-h)); cv2.imwrite(f'{o}/{n}.jpg',cv2.resize(i[y:y+h,x:x+w],None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),[1,93])
