import re,sys
s=open('src/area_chapelcourt_grounds.cpp').read(); s=s[:s.index('void topiary')]; T={'':(255,255,255)}
for n,a,b,c in re.findall(r'\b([A-Z]+)\{(\d+), (\d+), (\d+)\}',s): T[n]=(a,b,c)
def tint(t):
    t=t.strip(' ,'); m=re.match(r'\{(\d+), (\d+), (\d+)\}',t); return m.groups() if m else T[t]
f=lambda a:float(a.strip().rstrip('f'))
for k,x0,y0,x1,y1,wd,h in re.findall(r'\b(B)\((\d[^,]*),([^,]*),([^,]*),([^,]*),([^,]*),([^,)]*)\);',s): print('row block',*map(f,(x0,y0,x1,y1,wd,h)),250,252,235,(47.2 if f(x0)>86.3 else 47.43)-.12)
for k,n,x,y,r,h,t in re.findall(r'\b([PF])\("(\w+)", ([^,]*),([^,]*),([^,]*),([^,)]*)((?:, (?:\w+|\{[^}]*\}))?)\);',s): print(n,*map(f,(x,y,r,h)),*tint(t),46.1 if k=='F' else (47.2 if f(x)>86.3 else 47.43)-.1)
