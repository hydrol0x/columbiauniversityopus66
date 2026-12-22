from gfit3 import *
q=np.load('gfit3.npy'); c={f:q[len(nm)+6*i:len(nm)+6*i+6] for i,f in enumerate(fr)}
def ray(s,u,w):
    a=c[s]; X=v.unproject(np.array([[u,w],[u,w]],float),np.array([1.,2.]),np.array([*a[:5],55.5,a[5]])); d=X[1]-X[0]; return X[0]-d,d
def pl(s,u,w,ax,val): o,d=ray(s,u,w); return np.round(o+d*((val-o[ax])/d[ax]),2)
if __name__=='__main__':
    for n,s,u,w,ax,val in [('booth SW',"0",173,289,2,40.2),('booth NW',"0",110,287,2,40.2),('booth SE',"0",205,274,2,40.25),('curb S W',"0",174,291,2,40.17),
      ('planter A','0',487,277,2,40.2),('planter B','0',503,284,2,40.18),('planter C','0',553,284,2,40.18),('planter4 L','4',273,274,2,40.2),('p4 R','4',400,269,2,40.2),
      ('Nfence start','0',47,262,0,-116.9),('Nfence kerb bottom','0',47,275,0,-116.9),('Sfence end4','4',382,170,0,-116.9),
      ('gate post base','4',484,250,2,40.25),('gate post top','4',484,163,1,-118.6),('fence meets Pul','4',506,240,1,-120.95),('fence meets Pul top','4',506,170,1,-120.95),('open gate leaf','4',465,254,2,40.25),('post1','4',440,248,2,40.25),
      ('Pul corner base','4',540,260,2,40.2),('apron S','4',240,274,2,40.2),('apron line','0',487,284,2,40.2),('apron line2','0',615,357,2,40.1),('apron N','0',205,277,2,40.2),('apron N2','0',160,300,2,40.15),('drain','0',281,280,2,40.2),('hedge top','0',480,188,0,-117.5),('hedge low','0',476,232,0,-117.5),('hedge top4','4',300,185,0,-117.5),
      ('leaf mid top','0',248,163,1,-102.3),('leaf hinge','0',236,277,2,40.2)]:
        print(n,s,pl(s,u,w,ax,val))
