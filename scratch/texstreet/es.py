import moderngl,re,ctypes,sys
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a4c1237d7519643c6'
import runpy
h=re.search(r'GLSL_HEADER "(#version 300.*?)"\n',open(R+'/src/gl.h').read()).group(1).replace('\\n','\n')
def src(f): return '\n'.join(src(re.match(r'#include "(.*)"',l).group(1)) if l.startswith('#include "') else l for l in open(R+'/shaders/'+f).read().split('\n'))
ks=re.findall(r'ID\((\w+),',open(R+'/src/shader_ids.inc').read()); ids='const int '+','.join(f'{k}={i+20}' for i,k in enumerate(ks))+';\n'
ctx=moderngl.create_standalone_context(backend='egl',require=430); print(ctx.info['GL_VERSION'],'GL_ARB_ES3_compatibility' in ctx.extensions, len(ids))
try: P=ctx.program(vertex_shader=h+ids+src('frame.glsl')+src('gbuffer.vert'),fragment_shader=h+ids+src('frame.glsl')+src('gbuffer.frag')); print('ES 300 ok')
except Exception as e: print(str(e)[:1500])
