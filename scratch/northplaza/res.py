import re
def split(p,choose):
    s=open(p).read(); n=[0]
    def f(m): n[0]+=1; return choose(n[0],m.group(1),m.group(2))
    s=re.sub(r'<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/main\n',f,s,flags=re.S); assert '<<<<<<<' not in s,p; open(p,'w').write(s); print(p,n[0])
def up(k,a,b):
    if k==1: return a
    if k==2:
        i=b.index('    // green bronze bird-like abstract'); return b[:i]
    if k==3:
        x='plum(-46.6f, 142.2f, .92f, 0, {138, 78, 96}); plum(-64.5f, 128.6f, 1.05f, 1, {150, 120, 118}); plum(-61.0f, 129.6f, .8f, 2, {150, 120, 118}); plum(-41.8f, 97.2f, .62f, 2, {128, 88, 84}); plum(-50.5f, 120.6f, .5f, 1, {150, 120, 118}); '
        assert x in b; return b.replace(x,'')
split('src/area_uppercampus.cpp',up)
split('src/world.cpp',lambda k,a,b:b); 
split('tools/cook_world.py',lambda k,a,b:b.replace('"flagstone", "leafbed"','"flagstone", "deckbrick", "leafbed"'))
def lay(k,a,b):
    if k==1: return a.replace('((-50.2, 138.5, -42.28, 146.05), .55, 0, "ivy")','((-50.2, 138.5, -42.28, 146.05), .55, 0, "mulch")')
    c=a.replace('for x, y, h in ((-22, 142.8, .6), (-20.2, 145.6, .55), (-15.8, 148.6, .5), (20.6, 147, .6), (28.5, 144, .6)): hedge([[x - .55, y], [x + .55, y]], 1.0, h)\n','').replace('hedge([[-13.0, 45.2], [-13.0, 59.6]], 1.1, .75); hedge([[12.5, 44.4], [12.5, 59.6]], 1.1, .75); hedge([[18.6, 46.5], [19.9, 46.5]], 1.3, 1.05); hedge([[-20.5, 46.5], [-19.2, 46.5]], 1.3, 1.05)\n',b.strip().split('\n')[-1]+'\n').replace('# clipped evergreens and loose shrubs in the raised beds\n\n','# the shrubs of the raised beds are planted in src/area_northplaza.cpp and src/area_uppercampus.cpp\n')
    return c
split('tools/campus_layout.py',lay)
