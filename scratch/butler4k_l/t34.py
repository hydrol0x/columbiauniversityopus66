from up import *
f,s='tour','1734'
F.lens(f); 
def px(x,y): return (x*1.05/.6, 400+y*1.05/.6)
for n,x,y,ax,v0 in (('base left',150,850,1,-210.0),('base left',400,740,1,-210.0),('base left',650,630,1,-210.0),('base right',1700,683,1,-202.07),('base right',2100,820,1,-202.07),('top right',1700,493,1,-202.07),('top right',2100,503,1,-202.07),('sill 2nd win',530,375,1,-210.0),('head 3rd win l',663,85,1,-210.0),('joint4 door bottom',1100,460,1,-202.07)):
    print(n,np.round(on(f,s,px(x,y),ax,v0),2))
