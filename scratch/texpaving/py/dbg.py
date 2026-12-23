import moderngl,numpy as np,cv2,re
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5752e68752e8706b'; g=moderngl.create_context(standalone=True,backend='egl'); print(g.info['GL_RENDERER'])
fr=open(R+'/shaders/frame.glsl').read(); h=[l for l in fr.split('\n')]; src=open(R+'/shaders/paving.glsl').read(); src=src[:src.index('// anisotropic filtering')]
hs=re.findall(r'(?:float|vec2|float) hash\w+\([^)]*\) *\{.*?\}',fr); print(len(hs))
f='#version 410 core\n'+'\n'.join(hs)+'\n'+src+'''
uniform int K; uniform sampler2D uT; in vec2 p; out vec4 o; void main(){ vec2 P=p; const float s = .70710678; Brick b=pave(P,K); o=vec4(texture(uT,b.at/PT).rgb,1); }'''
p=g.program(vertex_shader='#version 410 core\nout vec2 p; uniform vec2 c; void main(){ vec2 q=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.; p=c+q*.5; gl_Position=vec4(q,0,1);}',fragment_shader=f)
t=cv2.imread(R+'/assets/textures/07_herringbone_c.jpg')[...,::-1]; T=g.texture((t.shape[1],t.shape[0]),3,t.tobytes()); T.build_mipmaps(); T.use(0); p['uT']=0
m=np.zeros((4,4,4),np.uint16); O=[]; fb=g.simple_framebuffer((700,700),4); fb.use()
for z in (5,6,7,1,-1,-2):
    m[...]=(65535,max(z,0)<<13,65535,0); p['K']=max(-z,0); e=g.texture((4,4),4,m.tobytes(),dtype='u2'); e.filter=(moderngl.NEAREST,)*2; e.use(1); p['uEdge']=1; p['uEdgeR']=(-1e3,-1e3,.0005,0); p['c']=(.3,.4); g.vertex_array(p,[]).render(moderngl.TRIANGLES,3); O.append(np.frombuffer(fb.read(components=3),np.uint8).reshape(700,700,3)[::-1,:,::-1])
cv2.imwrite('/tmp/claude-0/s/948675706019/scratchpad/texpaving/f5/dbg.jpg',np.hstack(O))
