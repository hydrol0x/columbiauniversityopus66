import re,sys; src=open('mini.py').read().split("if __name__")[0]
exec(src)
H=re.search(r'#define GLSL_HEADER "(#version 300 es.*?)"\n',rd('src/gl.h')).group(1).replace('\\n','\n')
ES=moderngl.create_standalone_context(backend='egl',libgl='libGLESv2.so.2',require=300) if len(sys.argv)>1 else ctx
for d in ('','#define INST\n'):
    try: ES.program(vertex_shader=H+d+IDS+fr+src_('gbuffer.vert') if 0 else H+d+IDS+fr+globals()['src'](('gbuffer.vert')),fragment_shader=H+d+IDS+fr+globals()['src']('gbuffer.frag')); print('ES ok',repr(d))
    except Exception as e: print('ERR',str(e)[:1500])
