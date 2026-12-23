import re
import gl as G
hdr=re.search(r'#define GLSL_HEADER "(#version 300 es.*?)"\n',open(G.W+'src/gl.h').read()).group(1).replace('\\n','\n')
for d in ('','#define INST\n','#define MATID\n','#define INST\n#define MATID\n'):
    for h in (hdr,G.H):
        try: p=G.ctx.program(vertex_shader=h+d+G.ids+G.source('frame.glsl')+G.source('gbuffer.vert'),fragment_shader=h+d+G.ids+G.source('frame.glsl')+G.source('gbuffer.frag')); print('ok',repr(d),h[:16]); p.release()
        except Exception as e: print('FAIL',repr(d),h[:16],str(e)[:600])
