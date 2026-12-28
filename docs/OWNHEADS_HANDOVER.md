# Own heads, page half: where it stands (branch claude/own-heads-page, 57ef6d73)

- **Piece A, hair painted on the forehead: done** (7e6ae4c2, 2f8c95fc; `roots` in tools/ownhead/src/hair.cpp). Hair that falls over the forehead from the side leaves a shade, a full fringe keeps its colour. Looked at on 13 people, none worse. It does not act on tight coils; hair in coloured light is not solved.
- **Piece B, skin: partly done** (9515d575, cb45a0c7, 42092b1a, 57ef6d73; colour.cpp, light_flat.cpp). The gleam on lower lips is gone. Streaks are weaker, not gone: the marks of t01 and t37 (forehead, under the eye) stay, for the rule keeps lines so that wrinkles live. Yellow skin in warm light: t22 good, t31 little better, t20 and t50 hardly changed.
- **Hollows of the cheeks: off** (`HOLLOWS` in colour.cpp). They looked like bruises on a full face. Try again only wider and weaker, and on full faces.
- **Copper-haired woman** (SFHQ sample_2x4, column 1, row 0): the stain at her hairline is gone; the dots under her eyes and streaks on her cheeks are fainter up to cb45a0c7, and gone or nearly so after 42092b1a by one helper's eye only.
- **Still wrong:** grey flags at the outer ends of brows beside hair (she, t14, t48), her dark eye make-up is missing, irises of t22 orange instead of grey-green, shape of the glasses of t15 and t14, blotches at the temple of t16.
- **Proven:** the long page test (web/test/ui.mjs) 437 good, 0 bad on 8eef3db6; tests/ownhead/say.sh and web/ownhead/test file, kind, change, lens on 2f8c95fc; lab and page build on 57ef6d73.
- **Not proven:** 42092b1a and 57ef6d73 were looked at by the helper who wrote them, not by a second pair of eyes; no test and no address checker ran on them, and the long page test on nothing after 8eef3db6. The 58 test people were not drawn again.
- **Sameness (SFace, 16 people, lab):** piece B .528 to .526 in the photograph's view, .511 to .505 from the front. The ground was about .56 before 7e6ae4c2 and 8eef3db6; probably because the lab does not draw the new strands, not checked.
- **Tried and not taken:** bending the shape freely, ready hair for poor webcam pictures (2 of 4 worse), learned equations for the outline.
- Who t01 to t58 are: tools/person/own/numbers.txt. Tools for measuring: tools/person/own/lab.
