from late import *
for s in [10,16,96,128,150,160,168,216,228,382,436,800,980]:
    d=load(s,'after'); a,b=qs(d['film']),qs(d['our']); el=None
    print(s,'ev %.2f err %.1f'%(d['ev'],d['err']),'film',a[[0,2,4,6,7]].round().astype(int).tolist(),'\n      ours',b[[0,2,4,6,7]].round().astype(int).tolist())
