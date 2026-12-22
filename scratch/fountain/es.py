# es.py: compile gbuffer.frag and light.frag as GLSL ES 3.00 on Mesa's software EGL
import ctypes as C,re,sys,os
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-af31096ce51e87281/'
h=re.search(r'#define GLSL_HEADER "(#version 300 es.*)"',open(R+'src/gl.h').read()).group(1).replace('\\n','\n')
def inc(n): return re.sub(r'#include "(.*?)"',lambda m:inc(m.group(1)),open(R+'shaders/'+n).read())
enum=re.search(r'enum Mat[^{]*\{(.*?)\};',open(R+'src/world.h').read(),re.S).group(1); names=[re.sub(r'/\*.*?\*/|//.*','',x).strip() for x in enum.split(',')]
ids=''.join(f'const int {a} = {i};\n' for i,a in enumerate(re.findall(r'^ID\((\w+),',open(R+'src/shader_ids.inc').read(),re.M)))
os.environ['EGL_PLATFORM']='surfaceless'; os.environ['LIBGL_ALWAYS_SOFTWARE']='1'
E=C.CDLL('libEGL.so.1'); G=C.CDLL('libGLESv2.so.2'); E.eglGetDisplay.restype=E.eglCreateContext.restype=C.c_void_p; E.eglGetPlatformDisplay.restype=C.c_void_p; d=C.c_void_p(E.eglGetPlatformDisplay(0x31DD,None,None)); print('init',E.eglInitialize(d,None,None)); E.eglBindAPI(0x30A0)
cfg=C.c_void_p(); n=C.c_int(); E.eglChooseConfig(d,(C.c_int*5)(0x3040,0x40,0x3033,0,0x3038),C.byref(cfg),1,C.byref(n)); ctx=C.c_void_p(E.eglCreateContext(d,cfg,None,(C.c_int*3)(0x3098,3,0x3038))); print('current',E.eglMakeCurrent(d,None,None,ctx))
for f in sys.argv[1:]:
    s=(h+ids+inc('frame.glsl')+inc(f)).encode(); sh=G.glCreateShader(0x8B30); p=C.c_char_p(s); G.glShaderSource(sh,1,C.byref(p),None); G.glCompileShader(sh); ok=C.c_int(); G.glGetShaderiv(sh,0x8B81,C.byref(ok)); b=C.create_string_buffer(3000); G.glGetShaderInfoLog(sh,3000,None,b); print(f,'ok' if ok.value else 'FAILED',b.value.decode()[:1500])
