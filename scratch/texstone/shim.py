import bench as b,numpy as np
# darkness integral (mm of black) of each horizontal joint, camera slid by 1/8 pixel: mean and spread over the 8 positions
for D in (5,15,30):
    for rev in (b.OLD,None):
        px=2*D*np.tan(np.radians(27.75))/640; R=[]
        for k in range(8):
            Q=b.wall(ch=87,h=12,w=60); c=b.shade(rev,Q,(0,-D,4.+k*px/8),90,0,w=640,h=360,ss=1); L=np.log(c[:,:,1]+1e-3); row=[]
            for j in range(3,8):
                z=j*.87; v=180-((z-4.-k*px/8)/px); y0=int(round(v-.5))
                if not 9<y0<350: row.append(np.nan); continue
                P=L[y0-7:y0+8,200:440]; bg=np.r_[P[:3],P[-3:]].mean(0); e=1-np.exp(P[3:12]-bg); row.append(e.sum(0).mean()*px*1000)
            R.append(row)
        R=np.array(R); print(D,'m','old' if rev else 'new','px %.1f mm'%(px*1000),'mean',np.nanmean(R).round(2),'mm; spread over shifts',(np.nanstd(R,0).mean()/abs(np.nanmean(R))).round(3))
