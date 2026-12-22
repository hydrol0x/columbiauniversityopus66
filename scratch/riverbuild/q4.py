import sys; src=open('/tmp/claude-0/s/948675706019/scratchpad/riverbuild/lay.py').read(); i=src.index('# trodden line'); sys.argv=['x','assets/world']; sys.path.insert(0,'tools'); exec(src[:i])
b=box(-338,204,-315,226)
for n,g in dict(road=road,oldroad=oldroad,allroad=allroad,kerb=road.buffer(.18,join_style=2).difference(allroad)).items(): print(n,[(round(p.area,1),[round(v,1) for v in p.bounds]) for p in polys(g.intersection(b))])
