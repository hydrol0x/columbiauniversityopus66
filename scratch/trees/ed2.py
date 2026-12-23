import sys; exec(open('/tmp/claude-0/s/948675706019/scratchpad/trees/ed1.py').read().split("ed('src/render.cpp'")[0])
ed('src/trees.cpp',[
('grow(a, b, false); grow(b, f, true);','grow(a, b, false); grow(b, f, false); grow(f, b, true); grow(b, f, true);'),
('fill(L.lod[0], K.size, K.cover, K.layer, K.tile, K.tiles, .42f); fill(L.lod[1], s1, K.far ? .44f : .54f, 10, K.far, 2, .60f); fill(L.lod[2], s2, K.far ? .44f : .54f, 10, K.far, 2, .75f);',
 'fill(L.lod[0], K.size, K.cover * .52f, K.layer, K.tile, K.tiles, .42f); fill(L.lod[1], s1, K.far ? .20f : .25f, 10, K.far, 2, .60f); fill(L.lod[2], s2, K.far ? .20f : .25f, 10, K.far, 2, .75f);'),
('s1 = clampf(h.R * .14f, .75f, 1.30f), s2 = s1 * 1.85f;','s1 = clampf(h.R * .13f, .70f, 1.15f), s2 = s1 * 1.6f;'),
])
ed('shaders/gbuffer.frag',[('< .04 + .34 * ign(gl_FragCoord.yx + 5.588 * mod(FRAME, 64.) + 17.)) discard;','< (crown ? .12 : .04) + .34 * ign(gl_FragCoord.yx + 5.588 * mod(FRAME, 64.) + 17.)) discard;')])
