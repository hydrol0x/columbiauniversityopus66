# Handover, 30 December 2026: worlds, lists and counts

**Finished**
- The fifth world, cooked from 578e3c044 (`claude/next2`), twice from scratch with the same sums and once more on the lead's machine. sha1: cooked3 world fb1d8c390752, walk 2e90baefd321, seen 13335007b0f4, far 86de6dd8bd21, shade0 6e4aa222c90b, shade1 4180071ce8fa; tier 0 world 131bb89466ab, tier 1 9bd0647f3aeb, tier 2 e8f922b3163b. Lists: `gate_578e3c044/`. Looked at natively, at Standard: 314 pairs against the fourth, 8 places, 95 doors, walks, coffee, holes, scenes: nothing broken found. It was NOT to go online: far crowns lack their western half.
- `claude/next2` fbe4b4b26: worlds are version 13 (engines from there on do not read the blocks of 578e3c044); `--cook` refuses a world whose far crowns are narrower than the near ones; a world without the list of twigs is refused; `tools/check_rooms.sh` (before a cook), `tools/check_cooked.sh` (after the first tier).
- What the first picture needs: `first_picture.md`, `first_picture_pixels.csv` (the fourth world).

**Not finished**
- The fifth has to be cooked once more, from a head that has fbe4b4b26 AND f69851102 (whole far crowns, src/trees.cpp; it was not on any branch when this was written) and, as wished, the newest trees and the windows of Law and Fairchild. The new check was seen to fail (415 of 426 kinds), never yet to pass.
- The camera in the walker's head in browsers (Law, Avery, Pulitzer) is not in the blocks: wrong code for `(&o.x)[c]` in shut::before; with the voice session.
- The page of the fifth was not packed here; no `blocks_578e3c044.txt`. Not looked at: telephones, High, a browser.
- Which unseen squares throw a shadow into the first picture: `shadows/`, places of 1280 x 720 that change their light without each square, on the blocks of 578e3c044; date, hour and direction are the name. Only these views are done, 24 were planned. Code: `first_picture_count.patch` (for 578e3c044; `scale 1` in the list before `lights LIST OUT`, or a part of the picture is not read).
- Packs that only a list made at 720 lines names (39 to 57, loading session) are not counted.
- Engineering Terrace: the plan's door stands 2.6 m before the front.

**How to cook:** build with `-DARCH=morningside-1`, then `tools/cook/world.sh` in the folder of that build (15 GB of memory, nothing heavy beside it; about 45 minutes, half an hour more the first time for the far squares). Then copy `build-web/cookedN/gate.txt.things` to `assets/world/gateN.txt`, commit, and cook a second time: only then do the packs of the first picture hold what it needs. After that `tools/web_bundle.py` and `tools/publish.sh`, as tools/web_build.sh has them. em++ has to be in the path.
