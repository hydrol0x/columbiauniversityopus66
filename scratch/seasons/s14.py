import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/seasons')
import pcam,numpy as np,cv2; vm=pcam.vm; img=pcam.photo(14)
cur={'a14':[-75,35,47.3,-106,3,44,0],'b14':[-73.5,33,47.3,-110,3,44,0]}
for it in range(3):
    pcam.batch(cur,{n:'summer@0416' for n in cur})
    for n in list(cur):
        r=vm.solve(pcam.Eng(n),img,cur[n],0.,0,rounds=1); print(it,n,r['n'],r['inl'],'%.2f'%r['res'],np.round(r['cam'],2).tolist(),flush=True); cur[n]=r['cam'].tolist()
        if it==2: cv2.imwrite(pcam.S+f'/seasons_private/ov_{n}.jpg',np.hstack([vm.overlay(img,r['view']),r['view'].rgb]))
