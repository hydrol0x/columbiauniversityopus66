import os; exec(open('/tmp/claude-0/s/948675706019/scratchpad/texmetal/es.py').read().split("for d in ('',")[0])
for f in ('light.frag','gbuffer.frag'):
    vs='fs.vert' if f=='light.frag' else 'gbuffer.vert'
    try: c.program(vertex_shader=H+IDS+fr+src(vs),fragment_shader=H+IDS+fr+src(f)); print('ok',f)
    except Exception as e: print(f,str(e)[:900])
