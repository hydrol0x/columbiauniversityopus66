import sys,re; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); from res import res
def lay(n,a,b):
    A=a.splitlines(1); B=b.splitlines(1)
    if n==1: assert A[-1].startswith('stair((-9.3'); return ''.join(A[:-1])+B[3]
    if n==2: return ''.join(B[:4])+''.join(A[2:])
    if n==3:
        assert '(47, -216), (47, -236)' in A[-1]; A[-1]=A[-1].replace('(47, -216), (47, -236)','(50.4, -213.4)'); return A[0]+'pt("lamp", 10.2, -200.9); pt("lamp", -11.0, -200.9)\n'+''.join(A[1:])
    if n==4: return a+B[2]
    raise 1
res('tools/campus_layout.py',lay); res('tests/walks.txt',lambda n,a,b:a+b); res('src/occlude.cpp',lambda n,a,b:b)
def idx(n,a,b): 
    s=a.splitlines(1); return a+''.join(l for l in b.splitlines(1) if l not in s)
res('assets/models/sculpture_index.txt',idx)
res('shaders/facade.glsl',lambda n,a,b:a+b.replace(b.splitlines(1)[0],''))
res('shaders/gbuffer.frag',lambda n,a,b:a)
p='shaders/gbuffer.frag'; s=open(p).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
rep('else if (vE.w > 0. && abs(gN.z) < .5) {             // ashlar','else if (vE.w > .02 && abs(gN.z) < .5) {            // ashlar')
rep('alb *= (.86 + .20 * runs) * (.95 + .10 * lay);\n#ifndef INST\n','bool clean = vE.w > 0. && vE.w < .02; if (clean) alb = mix(alb, vec3(.41, .337, .25) * m0.rgb * tint, .72); alb *= mix((.86 + .20 * runs) * (.95 + .10 * lay), 1., clean ? .7 : 0.);      // cleaned stone (Butler): mostly the mean of the scan\n#ifndef INST\n')
open(p,'w').write(s)
