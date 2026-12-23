import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P
G='gbuffer.frag'; Z='silt.glsl'; L='light.frag'
P.run(['drone1:70','drone1:162','drone2:550'],
 [('base',[]),('nospec',[(L,'vec3 R = reflect(-V, N);','spec *= 0.; vec3 R = reflect(-V, N);')]),
  ('nofill',[(G,'alb = mix(alb, vec3(.30, .225, .19), open','alb = mix(alb, vec3(.30, .225, .19), 0. * open'),(G,'alb *= mix(vec3(1.), vec3(2.5, 1.5, 1.7), open)','alb *= 1.')]),
  ('nosilt',[(Z,'if (uSiltR.z <= 0. ||','if (true || uSiltR.z <= 0. ||')]),
  ('noafter',[(G,'hueDrift(mat, bond','if (!brk) hueDrift(mat, bond'),(G,'if (brk && level && mat != TANPAVER) trodden','if (false) trodden'),(G,'if (edgy) edgeWear','if (false) edgeWear')])],
 ['HERRINGBONE','HEX','LAWN'],P.S+'probeo/b')
