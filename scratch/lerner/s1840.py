from pnp import *
NE=(-54.38,-195.95)
c=solve([-47,-188,41.8,-145,5,0],[],[(*V(*NE),(524,300)),(*V(*NE),(518,590)),(*V(-118.09,-195.83),(1085,150)),(*V(-118.09,-195.83),(1088,430)),(*V(-98.78,-186.76),(1213,250)),(*V(-99.29,-195.87),(1065,240)),(*V(-99.29,-195.87),(1069,420)),((*NE,40.2),(-54.4,-215,40.2),(519,606))],zg=40.2,wz=10)
save(1840,c)
for n,uv in dict(pier_base=(519,606),pier_l_base=(461,590),beam_b=(522,212),beam_t=(530,135),stone_base=(515,512)).items(): p=on(uv,c,0,-54.4); print(n,np.round(p,2))
for n,uv in dict(pier_r=(584,590),beam_r=(860,290),door_l=(712,545),doorr=(850,490),win_r=(852,150),glassblock_l=(920,400),glassblock_r=(961,400),glass_l=(967,400),glasstop=(1064,220),glass_t2=(985,0),lettersL=(724,260),lettersR=(842,297), base_end=(961,480),brickedge=(1030,470)).items(): p=on(uv,c,1,-195.95); print(n,np.round(p,2))
