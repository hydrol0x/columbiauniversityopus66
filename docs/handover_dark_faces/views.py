import sys; s=sys.argv[1]; o=[]
V=[('n','at:0715-1300:clear',270,'-20 -101.3 1.62 90 0 24'),('b','at:0715-1300:clear',90,'-20 -98.7 1.62 270 0 24'),('a','at:0715-1630:clear',200,'-21.22 -100.44 1.62 20 0 24'),('c','at:0715-1300:overcast',270,'-20 -101.3 1.62 90 0 24')]
for v,at,yaw,cam in V:
    first=True
    for h in('dark','brown','vdark','light'):
        o+=['person off',f'person -20 -100 {yaw} wait 0.47 summer',f'own ../gv/heads/{h}.head']
        if first: o+=[f'w{s}{v} {at} {cam}'];first=False
        o+=[f'S{s}{v}_{h} {at} {cam}']
print('\n'.join(o))
