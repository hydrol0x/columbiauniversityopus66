import re,os,moderngl
R=os.getcwd(); rd=lambda p:open(f'{R}/{p}').read()
wh=re.sub(r'//.*','',rd('src/world.h')); en=[x.strip() for x in re.search(r'enum Mat[^{]*\{(.*?)\}',wh,re.S).group(1).split(',') if x.strip()]
ID={}; v=-1
for t in en:
    if '=' in t: n,e=[q.strip() for q in t.split('=')]; v=ID[e] if e in ID else int(e); 
    else: n=t; v+=1
    ID[n]=v
rc=rd('src/render.cpp'); m=re.search(r'snprintf\(ids, sizeof ids, "(.*?)\\n", (.*?)\);',rc); IDS=m.group(1)%tuple(ID[x.strip()] for x in m.group(2).split(','))+'\n'; print(len(IDS),'of 1600 bytes')
fr=rd('shaders/frame.glsl')
def src(f): return re.sub(r'#include "(.*?)"',lambda m:src(m.group(1)),rd('shaders/'+f))
H='#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow; precision highp sampler3D; precision highp samplerCube; precision highp sampler2DArrayShadow; precision highp usampler2D; precision highp isampler2D;\n#define WEB 1\n'
c=moderngl.create_standalone_context(backend='egl'); print(c.info['GL_RENDERER'])
for d in ('','#define INST\n'):
    try: c.program(vertex_shader=H+d+IDS+fr+src('gbuffer.vert'),fragment_shader=H+d+IDS+fr+src('gbuffer.frag')); print('ok',repr(d))
    except Exception as e: print(repr(d),str(e)[:1500])
