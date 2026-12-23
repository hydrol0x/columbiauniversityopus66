import moderngl
for b in ('egl',None):
    try:
        c=moderngl.create_context(standalone=True,backend=b) if b else moderngl.create_context(standalone=True); print(b,c.info['GL_RENDERER'],c.version_code); break
    except Exception as e: print(b,e)
