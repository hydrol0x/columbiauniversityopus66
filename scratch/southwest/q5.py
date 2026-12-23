from m import *
X=lambda u,y=-120.15,v=232,s=96: (u,float(top(s,u,v,y=y)[0]))
print('wall', [X(u) for u in (349,344,285,247,212,138,110,70,60,47)])
print('bins', [X(u,-119.55) for u in (296,311,311,325,329,342)]); print('bench', [X(u,-119.6) for u in (230,280,77,112)])
print('sizes: person 60px at', ground((96,405,275),41.42))
tri.P['100']=tri.P['96']
