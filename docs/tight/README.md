# The world in fewer bytes, bit for bit the same: a patch on 8b118ada (claude/fast-load)

`git apply docs/tight/tight.patch` on 8b118ada, then `pip install brotli`, `KEEP3=1 tools/web_build.sh`. The engine, the cook and its formats are untouched: it fits any world that lies there already.

1. **What it does.** The bundler undoes meshoptimizer's packing of bits and packs with brotli; a helper of the page does the bits again, so the engine reads the very file that was cooked. src/tight.*, tools/tight.cpp, press_module.cpp, kinds 10 and 11 in web_bundle.py and loader-worker.js. third_party/brotli: the unpacker of Brotli 1.1.0 (MIT), nothing changed.
2. **Whoever has been here fetches nothing anew** if the bundle is made with `WAS=` the online version's world-....json. Without WAS everybody loads the whole world again. While it is told, world.json is 90 kB longer.
3. **The sheets of fine grain** stay ready in the store of computers (20 MB); not on telephones.
4. **Measured** (Standard, 3733f831e's world, Chromium without a graphics card): before the door 114.4 -> 100.3 MB; first visit 120.8 -> 104.8 s at 10 Mbit/s, 28.5 -> 26.2 at 50; second visit 19.4 -> 17.8 s with the grain, half a second lost without it. An old store with the new list: 0.2 MB over the line.
5. **Size**: Standard 4,328 files, 884 MB with all that is shared (before 4,536 and 1,042); telephones 4,159 files, 592 MB of their own (before 4,313 and 731).
6. **Cost**: the helpers' module 105 kB instead of 27; the first bundle some 40 minutes a tier with two cores (`QUICK=1` for trials). Unpacking for the first picture in one helper: 1.3 -> 2.1 s; on a quarter of a core about the same to one second more.
7. **Tests**: `web/test/tight.mjs FOLDER/cooked1` (bit for bit in the browser, damaged and cut files), `was.mjs OLD NEW` (lists), `helper.mjs SITE TIER` (seconds in a helper), `wait.mjs ... --then NEW/world.json` (old store, new list).
8. **Not tried**: the engine and world of 8b118ada itself (the page's tests run on it; the real engine ran on 3733f831e), Safari, Firefox, a real telephone, Cloudflare.
9. **To leave it out**: `TIGHT=0` bundles as before; such a page reads both.
10. **Not in it**: finished layers of pictures in the store (340 MB for some three seconds at later visits): a change of its own, if it passes the conditions set for it.
