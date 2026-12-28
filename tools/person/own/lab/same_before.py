from same import *
import re
T=sorted(glob.glob(L+'../test/t*.jpg')); names=[os.path.basename(t)[:3] for t in T]; P=np.array([feat(cv2.imread(t)) for t in T])
for d in ('eng_before','nat_before','eng_a7','nat_a7'):
    out=[]
    for f in sorted(glob.glob(L+'../quick/%s/*.png'%d)+glob.glob(L+'../quick/%s/*.jpg'%d)):
        m=re.match(r'(t\d\d)',os.path.basename(f))
        if not m or m.group(1) not in names or (f.endswith('.jpg') and os.path.exists(f[:-3]+'png')): continue
        v=feat(cv2.imread(f)); i=names.index(m.group(1))
        out.append(os.path.basename(f)[:-4]+(' none' if v is None else ' %.2f(%d)'%((P@v)[i],(P@v>(P@v)[i]).sum()+1)))
    print(d,out)
