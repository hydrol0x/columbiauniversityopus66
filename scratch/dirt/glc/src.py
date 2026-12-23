import re,sys
def inc(f,d=0):
    o=[]
    for l in open('shaders/'+f).read().split('\n'):
        if l.startswith('#include "') and d<4: o+=inc(l[10:l.rindex('"')],d+1)
        else: o.append(l)
    if o and o[-1]=='': o.pop()
    return o
t=re.sub(r'//.*','',open('src/world.h').read()); t=t[t.index('enum Mat'):]; t=t[t.index('{')+1:t.index('}')]; MAT={}; k=-1
for q in [q.strip() for q in t.split(',') if q.strip()]:
    if '=' in q: a,b=[x.strip() for x in q.split('=')]; k=MAT[b] if b in MAT else int(b)
    else: a=q; k+=1
    MAT[a]=k
ids='const int '+','.join(f'{a}={MAT[b]}' for a,b in re.findall(r'ID\((\w+), *(\w+)\)',open('src/shader_ids.inc').read()))+';'
g=open('src/gl.h').read(); h=eval(re.search(r'#define GLSL_ES (".*")',g).group(1)).rstrip('\n').split('\n')
print('\n'.join(h+sys.argv[1:]+[ids]+inc('frame.glsl')+inc('gbuffer.frag')))
