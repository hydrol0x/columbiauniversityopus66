import ctypes as C, re, sys, os
R=sys.argv[1]; E=C.CDLL('libEGL.so.1'); P=C.c_void_p
E.eglGetProcAddress.restype=P; E.eglGetDisplay.restype=P; E.eglCreateContext.restype=P
gp=lambda n,r,*a: C.CFUNCTYPE(r,*a)(E.eglGetProcAddress(n.encode()))
d=gp('eglGetPlatformDisplayEXT',P,C.c_uint,P,P)(0x31DD,None,None); a=C.c_int(); b=C.c_int(); assert E.eglInitialize(P(d),C.byref(a),C.byref(b))
def ctx(es):
    E.eglBindAPI(0x30A0 if es else 0x30A2); cfg=P(); n=C.c_int(); at=(C.c_int*5)(0x3040,0x40 if es else 8,0x3033,0,0x3038); E.eglChooseConfig(P(d),at,C.byref(cfg),1,C.byref(n))
    ca=(C.c_int*7)(0x3098,3 if es else 4,0x30FB,0 if es else 1,*( (0x3038,0x3038,0x3038) if es else (0x30FD,1,0x3038))); c=E.eglCreateContext(P(d),cfg,None,ca); assert c; assert E.eglMakeCurrent(P(d),None,None,P(c))
def src(f): return re.sub(r'#include "([^"]+)"\n?',lambda m: src(m[1]),open(f'{R}/shaders/{f}').read())
cs=lambda: gp('glCreateShader',C.c_uint,C.c_uint)
def comp(f,defs,es):
    s=gp('glCreateShader',C.c_uint,C.c_uint)(0x8B31 if f.endswith('vert') else 0x8B30); t=re.sub(r'#version[^\n]*\n','',src(f)); h='#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler3D; precision highp sampler2DShadow; precision highp sampler2DArrayShadow;\n#define WEB\n' if es else '#version 410 core\n'
    ids='const int '+','.join('%s=%d'%(n,200+i) for i,n in enumerate(re.findall(r'(\w+)=%d',re.search(r'const int (GLASS=[^;]*);',open(R+'/src/render.cpp').read())[1])))+';\n'; q=(h+defs+ids+src('frame.glsl')+t).encode(); p=C.c_char_p(q); gp('glShaderSource',None,C.c_uint,C.c_int,P,P)(s,1,C.byref(p),None); gp('glCompileShader',None,C.c_uint)(s); ok=C.c_int(); gp('glGetShaderiv',None,C.c_uint,C.c_uint,P)(s,0x8B81,C.byref(ok)); buf=C.create_string_buffer(6000); gp('glGetShaderInfoLog',None,C.c_uint,C.c_int,P,P)(s,6000,None,buf); return s,ok.value,buf.value.decode()
for es in (0,1):
    ctx(es)
    for df in ('','#define INST\n','#define MATID\n'):
        for f in ('gbuffer.vert','gbuffer.frag'):
            _,ok,l=comp(f,df,es); print('ES' if es else 'GL',f,df.strip(),'ok' if ok else 'FAIL\n'+'\n'.join(x for x in l.split('\n') if 'vec4 texture' not in x)[:1500])
