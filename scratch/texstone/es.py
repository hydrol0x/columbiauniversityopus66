# compiles + links gbuffer (static and instanced) in a real OpenGL ES 3.0 context with the header the web build uses
import ctypes as C,re,os
os.environ.setdefault('EGL_PLATFORM','surfaceless')
src_=open('bench.py').read(); pre=src_[:src_.index('ctx=moderngl')]; exec(pre)
g=open(W+'/src/gl.h').read(); H=re.search(r'#define GLSL_HEADER "(#version 300 es.*?)"\n',g)[1].encode().decode('unicode_escape')
egl=C.CDLL('libEGL.so.1'); gl=C.CDLL('libGLESv2.so.2'); egl.eglGetProcAddress.restype=C.c_void_p; f=C.CFUNCTYPE(C.c_void_p,C.c_uint,C.c_void_p,C.c_void_p)(egl.eglGetProcAddress(b'eglGetPlatformDisplayEXT')); d=f(0x31DD,None,None); egl.eglInitialize.argtypes=[C.c_void_p]*3; assert egl.eglInitialize(d,None,None)
egl.eglBindAPI(0x30A0); egl.eglCreateContext.restype=C.c_void_p; egl.eglCreateContext.argtypes=[C.c_void_p]*3+[C.c_void_p]; at=(C.c_int*5)(0x3098,3,0x30FB,0,0x3038)
cx=egl.eglCreateContext(d,None,None,at); assert cx,hex(egl.eglGetError()); egl.eglMakeCurrent.argtypes=[C.c_void_p]*4; assert egl.eglMakeCurrent(d,None,None,cx); gl.glGetString.restype=C.c_char_p; print(gl.glGetString(0x1F02))
E_,rows,dd,kb=world(None); fmt=ids(None,E_); print(len(rows),'materials',E_['M_LANDING'],E_['L_MULCH'])
raw=lambda n:src(n,None).replace(', 3.)',', 23.)')
def sh(t,s):
    i=gl.glCreateShader(t); b=C.c_char_p(s.encode()); gl.glShaderSource(i,1,C.byref(b),None); gl.glCompileShader(i); k=C.c_int(); gl.glGetShaderiv(i,0x8B81,C.byref(k)); l=C.create_string_buffer(4000); gl.glGetShaderInfoLog(i,4000,None,l); print('compile',hex(t),k.value,l.value.decode()[:1500]); return i
for df in ('','#define INST\n'):
    p=gl.glCreateProgram()
    for t,n in ((0x8B31,'gbuffer.vert'),(0x8B30,'gbuffer.frag')): gl.glAttachShader(p,sh(t,H+df+fmt+'\n'+src('frame.glsl',None)+src(n,None)))
    gl.glLinkProgram(p); k=C.c_int(); gl.glGetProgramiv(p,0x8B82,C.byref(k)); print('link',repr(df),k.value)
