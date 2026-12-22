# The masonry kit: src/masonry.h (version 1, 22 Dec)
Merge: `git merge --no-edit $(cat $S/masonry/BRANCH)` then `cmake -S . -B build` and build. It brings the new brick sheets of the brick helper with it (hall brick: pair 29.5 cm, course 6.32 cm).
Look: `MASONRY_TEST=1` draws sample walls in the air south of Low (src/masonry_test.cpp is the best example code); pictures in $S/masonry/t0/.
Frame: draw into `w.st` after `b.frame({f.o.x, f.o.y, 0}, f.yaw)`; x right along the wall seen from outside, y INTO the building (forward is negative), z up (absolute).

## A brick wall
    #include "masonry.h"
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw);
    mas::Wall W(b, M_BRICK_HALL, tint, 0, f.len, z0, z1);          // plus y as 8th argument if its plane is not 0
    W.panel(1.2f, 6.0f, z0, zTop, .08f);                           // a part standing 8 cm back (W.pier: forward)
    int o = W.open(3.2f, .62f, 51.0f, 53.4f, .28f);                // centre x, half width, sill, head, depth of the reveal (7th: rise of an arched head, half width = half round). Reveals are drawn, bonded with the face
    W.revealStone(o, M_LIMESTONE, LS);                             // only if the reveal is stone
    W.jack(o, .27f);                                               // flat arch: splayed bricks, height; 3rd: spread, 4th: middle bricks left out for a keystone, 5th: camber
    W.rings(o, 3);                                                 // arched opening: rings of headers on edge (3rd argument .2: stretchers on end)
    W.oval(x, z, rx, rz);                                          // oval window in gauged brick
    float c = W.course(54.f);                                      // nearest bed joint; W.courses(3) = height of three courses
    W.soldiers(x0, x1, c);  W.rowlocks(x0, x1, c, .03f /*forward*/);  W.headers(x0, x1, c, 2 /*rows*/);  W.slant(x0, x1, c, W.courses(4), 60);  W.zigzag(...);  W.herringbone(x0, x1, z0, z1);
    W.quoins(0, .6f, z0, z1, 5, 1, .03f);                          // brick quoins: blocks of 5 courses, 1 course between, 3 cm forward
    W.diaper(x0, x1, z0, z1, 6);  W.tone(x0, x1, z0, z1, tint);     // lozenges of dark headers; a mended patch
    W.leave(x0, x1, z0, z1);                                       // nothing here: you build it yourself (stone block, frame ...); also W.leave({{x,z}, ...}) for any outline
    W.rainZ = 66.2f;                                               // streaks under the cornice at this height
    W.build();
Rules: later things lie over earlier ones, bands stop at openings by themselves, everything may overlap. Set heights of bands with W.course(). Do not draw your own quads in the plane of the wall: `leave` the area first.
Corners: every wall ends with the bond a corner needs, provided walls meet edge to edge. If the corner piers stand forward, make the wall plane THE PIER's plane and `panel` the rest back. `W.cornerL = false` where the wall dies into another, `W.parR = -1` if its end is hidden.
Bond: bricks are stretched by a few percent so that every jamb falls on a joint. Works with all brick materials (Flemish, running, common) and with stone (`Wall W(b, M_LIMESTONE, ...)`, `W.ashH = .45f; W.ashZ = z of a joint` for flat ashlar).
Cost: 10 m of wall with two arched windows, two bands and an oval: 1500 triangles. No levels of detail needed.

## Stone and mouldings (free functions, namespace mas)
    b.tint = LS;
    rustic(b, x0, x1, z0, z1, R, obstacles);     // Rustic R; R.ch course, R.len mean length, R.d relief, R.bev bevel (V joint), R.groove flat bottom of a channel. obstacles: outlines {{x,z},...} (openings, voussoirs)
    auto v = voussoirs(b, x, hw, zHead, .5f, 7, .25f, .03f, .03f, M_LIMESTONE, LS, .04f);   // stone flat arch, key forward; returns its outline for rustic() or W.leave(v)
    quoins(b, x, +1, z0, z1, .35f, .6f, .35f, .03f, .02f, M_LIMESTONE, LS);   jambBlocks(b, x, hw, z0, z1, .3f, .3f, .15f, .02f, .01f, M_LIMESTONE, LS);   block(b, x0, x1, z0, z1, y, d, bevel, mat);
    sill(b, x, hw, z, h, rev, proj, lug, M_LIMESTONE);                          // sloping, drip, lugs
    run(b, x0, x1, y, profile("cornice", .6f, .5f), z, M_LIMESTONE, retL, retR);  // names: string band torus sill table arch cap cornice. retL/retR > 0: it turns the corner
    run(b, path, closed, Mould().out(.03f).up(.05f).cyma(.10f, .12f).up(.03f).slope(-.13f, .02f), z, mat);   // your own profile: up out in slope ovolo cavetto cyma reversa torus drip; mitred, smooth
    dogtooth(b, x0, x1, z, M_BRICK_HALL, y);   corbel(b, x0, x1, z, {.03f, .06f, .09f}, M_BRICK_HALL, y);
Wishes: one line in $S/masonry/WISHES.md.

20:40 UTC: the branch now holds origin/main of 20:30 (the conflict of the new mulch layer with the chapel brick in world.h / world.cpp / render.cpp is settled: mulch is layer 27, brick_chapel 28).

22:50 UTC, more in the kit (branch of the masonry lead, comes with its next merge):
    stones(b, path, closed, {{out, z}, ...}, mat, len, soot, seed);   // a cornice as separate stones: joints, slightly different tones, soot under the drips (0..1)
    channels(...), sunk(...), surround(...);                          // channelled piers, sunk panels, frames round an opening
    W.rings(o, n, ring, step);                                        // step: each ring of an arch stands a little further back
    ell(b, x, z, rx, rz, {{t, y}, ...}, n, mat);                      // disc, boss, shield, shell by rings (t = share of the radius, y = height towards you)
    leaf(b, {x, z}, angle, length, width, height, bend, mat);         // acanthus or palmette leaf; roll(b, x, z, r, depth, n, mat): the eye of a scroll; cord(b, points, r0, r1, n, mat): garland, tendril
M_PALESTONE: fine pale trim stone (the 1896 halls); h96::pale(w, "console") gives any stone model in it, coloured by its tint. Copper roofs: ex[3] on M_COPPER slopes = pitch of the standing seams in cm; h96::copperHip builds a hipped roof with real seams. h96::shades(w): blinds h96_shade1..4 for win_dh.
Keep ornaments on a gutter or cornice inside its outermost line: tips that stand out further make `--gaps` lay toothed lids between them.
Tool: `$SLOT python3 $S/masonry/rect.py LIST` shows walls square-on to true scale with metre ticks, film above, ours below (LIST: `view drone2:204`, then `OUT.jpg x y ux uy length z0 height mm s0`: a point on the wall, direction along it, length, foot, height, mm per pixel, first tick). With the word film at the end: film only, no $SLOT. Best way to read off sizes.
