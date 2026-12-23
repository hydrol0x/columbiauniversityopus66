import sys,re; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texglass'); from shade import *
hd=open(R+'/src/gl.h').read()
H='#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow; precision highp sampler2DArrayShadow;\n#define WEB 1\n'+HEAD.split('\n',2)[2]
for d in ('','#define INST\n','#define DEPTHONLY\n'):
    for v,f in (('gbuffer.vert','gbuffer.frag'),):
        try: ctx.program(vertex_shader=H+d+src('frame.glsl')+src(v),fragment_shader=H+d+src('frame.glsl')+src(f)); print(repr(d),f,'ok')
        except Exception as e: print(repr(d),'\n'.join(l for l in str(e).split('\n') if 'error' in l)[:1500])

FV=src('fs.vert')
for f in ('mirror.frag','light.frag','ssr.frag','glass.frag'):
    try: ctx.program(vertex_shader=H+src('frame.glsl')+FV,fragment_shader=H+src('frame.glsl')+src(f)); print(f,'ok')
    except Exception as x: print(f,'\n'.join(l for l in str(x).split('\n') if 'error' in l)[:900])
