import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import probe as P
G='gbuffer.frag'; Z='silt.glsl'
P.run(['drone2:462','drone2:104','drone2:166','drone1:70','drone2:480','tour:712','tour:744','tour:476','tour:750','tour:1052'],
 [('base',[]),('nosilt',[(Z,'if (uSiltR.z <= 0. ||','if (true || uSiltR.z <= 0. ||')]),('nosalt',[(Z,'if (frost > 0. && mid > 0.)','if (false)')]),
  ('notrodden',[(G,'if (brk && level && mat != TANPAVER) trodden','if (false) trodden')]),('nohue',[(G,'hueDrift(mat, bond','if (!brk) hueDrift(mat, bond')]),('noedge',[(G,'if (edgy) edgeWear','if (false) edgeWear')])],
 ['HERRINGBONE','DECKBRICK','HEX','LAWN','STEP','SLAB','GRANITE'],P.S+'probeo/a')
