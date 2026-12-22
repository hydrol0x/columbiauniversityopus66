import post as p,numpy as np,sys
# two.py "SEC ug vg uf vf" .. distance from globe centre and foot together, lamp 4.88 (or H=)
H=float(__import__('os').environ.get('H','4.88'))
for a in sys.argv[1:]:
    t=a.split(); s=int(t[0]); ug,vg,uf,vf=map(float,t[1:5]); q,d=p.ray(s,ug,vg); q,e=p.ray(s,uf,vf); tu=d[2]/np.hypot(*d[:2]); td=e[2]/np.hypot(*e[:2]); D=H/(tu-td); dr=d[:2]/np.hypot(*d[:2])+e[:2]/np.hypot(*e[:2]); dr/=np.hypot(*dr); X=q[:2]+dr*D; print(s,np.round(X,1),'D %.1f eye %.2f  bearing %.1f'%(D,-td*D,np.degrees(np.arctan2(dr[1],dr[0]))))
