# The world in fewer bytes, bit for bit the same: a patch on 793af10a (claude/fast-load)

`git apply docs/tight/tight.patch` on 793af10a, then `pip install brotli`, `SKIPCOOK=1 WAS=world-....json tools/web_build.sh`. The engine, the cook and its formats are untouched: it fits any world that lies there already.

1. **What it does.** The bundler undoes meshoptimizer's packing of bits and packs with brotli; a helper of the page does the bits again, so the engine reads the very file that was cooked. src/tight.*, tools/tight.cpp, press_module.cpp, kinds 10 and 11 in web_bundle.py and loader-worker.js. third_party/brotli: the unpacker of Brotli 1.1.0 (MIT), nothing changed.
2. **Whoever has been here fetches nothing anew** if the bundle is made with `WAS=` the online version's world-....json. Without WAS everybody loads the whole world again. While it is told, world.json is 90 kB longer. A store with a still older world loads the new one once, whole: every name is the sum of what lies under it, so no file can be half old and half new (`was.mjs`).
3. **The sheets of fine grain** stay ready in the store of computers (20 MB); not on telephones. And helpers with nothing to do unpack grass, horizon and copies before the engine asks for them.
4. **Measured** at Standard against 6d4fb5d0's own page (Chromium without a graphics card, 70 ms, by turns): before the door 114.4 -> 100.3 MB; first visit 119.8 -> 103.9 s at 10 Mbit/s (once each), 28.0 / 28.7 / 27.3 -> 27.1 / 27.1 / 26.0 at 50; second visit 19.9 / 18.6 / 20.4 -> 17.4 / 17.5 / 17.5. An old store with the new list: nothing over the line.
5. **Size**: Standard 4,328 files, 884 MB with all that is shared (before 4,536 and 1,042); telephones 4,159 files, 592 MB of their own (before 4,313 and 731).
6. **Cost**: the helpers' module 105 kB instead of 27; the first bundle some 40 minutes a tier with two cores (`QUICK=1` for trials). Unpacking for the first picture in one helper: 1.3 -> 2.1 s; on a quarter of a core about the same to one second more.
7. **Tests**: `web/test/tight.mjs FOLDER/cooked1` (bit for bit in the browser, damaged and cut files), `was.mjs OLD NEW` (lists), `helper.mjs SITE TIER` (seconds in a helper), `wait.mjs ... --then NEW/world.json` (old store, new list).
8. **Not tried**: Safari, Firefox (not to be had here), a real telephone, Cloudflare. The world was cooked by 3733f831e, the engine is this commit's own.
9. **To leave it out**: `TIGHT=0` bundles as before; such a page reads both.
10. **Not in it**: finished layers of pictures in the store (340 MB for some three seconds at later visits): a change of its own, if it passes the conditions set for it.
