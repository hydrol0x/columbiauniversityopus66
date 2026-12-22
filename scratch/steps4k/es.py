import moderngl, re, sys, os
R=sys.argv[1]+'/'; hdr=re.search(r'#define GLSL_HEADER "(#version 300 es.*)"\n',open(R+'src/gl.h').read()).group(1).replace('\\n','\n')
en=open(R+'src/world.h').read()
def src(n): return re.sub(r'#include "([^"]+)"',lambda m:src(m.group(1)),open(R+'shaders/'+n).read())
ms=re.search(r'enum Mat[^{]*\{(.*?)M_COUNT',en,re.S).group(1); ms=re.sub(r'//.*','',ms); names=[x.strip().split('=')[0].strip() for x in ms.replace('\n',' ').split(',') if x.strip()]; idx={n:i for i,n in enumerate(names)}
ids=''.join(f'const int {a} = {idx[b]};\n' for a,b in re.findall(r'^\s*ID\((\w+),\s*(\w+)\)',open(R+'src/shader_ids.inc').read(),re.M) if b in idx)
c=moderngl.create_standalone_context(backend='egl')
for d in ('','#define INST\n','#define MATID\n'):
    try: p=c.program(vertex_shader=hdr+d+ids+src('frame.glsl')+src('gbuffer.vert'),fragment_shader=hdr+d+ids+src('frame.glsl')+src('gbuffer.frag')); print('ES ok',repr(d))
    except Exception as e: print('FAIL',repr(d),str(e)[:1500])
