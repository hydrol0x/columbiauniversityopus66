from fit import *
def px(q,u,z,d=0): return tuple(v.project(np.array([[65.65+d,8.80-u,z]]),cam(q))[0][0])
def R(q,u,z,d): p=on(q,px(q,u,z),0,65.65+d); return round(float(8.80-p[1]),3),round(float(p[2]),3)
if __name__=='__main__':
    q='oct23:1344'; g=lambda x,y:(14.6+x/220,55.2-y/220)
    print(cam('tour:896')[:3],cam(q)[:3])
    for n,(x,y,d) in dict(scroll_ft_l=(378,1792,-1.99),scroll_ft_r=(622,1795,-1.99),scroll_top_l=(330,1695,-1.2),scroll_top_r=(575,1695,-1.2),slab_l=(330,1808,-2.19),slab_r=(672,1808,-2.19),tor_l=(328,1920,-2.25),tor_r=(718,1920,-2.25),die_back_l=(296,1695,0),base_l=(546,1690,-1.2),plate_l=(325,1690,-1.2),slabback=(270,1830,0),torback=(265,1890,0),niche_r=(632,1670,0),blkb=(335,1936,-2.2),blkr=(690,1936,-2.2)).items(): print(n,R(q,*g(x,y),d))
    q='tour:896'; g=lambda x,y:(14.6+(x-835)/220,55.2-y/220)
    e=g(1340,1300); f=g(1290,1300); print('reveal front/back edges on plane0',e,f)
    c=cam(q)
    for d in (.2,.3,.4): print(d,R(q,*f,d))
