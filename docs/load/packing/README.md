# Better packing of the world, without loss: what was measured (29 December 2026)

Only measured, nothing of it is built. New world of 321853b8's cook, tier 1, what comes before the door at the first visit.

**Why.** Every row of numbers in a block goes through meshoptimizer (`Ark::row`, `Ark::index` in src/cook.cpp): bytes side by side, differences, then packed bit by bit; and the whole file through deflate. The packing bit by bit hides from the second packer what it could find. The same rows sorted, but not packed bit by bit, and brotli after them, are much smaller.

| kind | now, MB | sorted + deflate | sorted + brotli 11 | sorted + zstd 19 |
|---|---|---|---|---|
| squarefar | 27.1 | 86 % | 71 % | 75 % |
| pack | 20.5 | 98 | 82 | 87 |
| people | 13.9 | 102 | 82 | 90 |
| world | 11.3 | 104 | 90 | 97 |
| light (`gi*.pak`, sorted already) | 12.8 | 100 | 87 | |
| maps (in a sample of 3 MB, not by file) | 5.4 | 100 | 79 | 87 |
| square | 3.7 | 76 | 63 | 66 |
| rainmap | 3.6 | 85 | 77 | 79 |
| crowns | 3.0 | 99 | 91 | 95 |
| turf | 3.0 | 101 | 79 | 86 |
| seen | 2.8 | 80 | 65 | 70 |
| plants | 2.7 | 93 | 78 | 83 |

Together some 23 of 143.5 MB with brotli, some 6 with deflate (each kind the smaller of both ways). Brotli on the files as they are: some 10.

**How it was taken.** `dump.patch` (on 321853b8 to 47fff565f) makes the native engine write every row that it reads, raw and packed (`DUMPROWS=FILE`; some 1.7 GB). `flt.py` tries for each four bytes of a row's values four ways to sort (as they are; differences by bytes, by 16 bits, by 32 bits, zigzag) and takes the smallest; `perfile.py` does it file by file and sets it against what the page brings today; `lit.py` tries neighbours in x, y and z for the light, which gives nothing. PLACE stands for a folder of one's own.

**What is estimated.** The few bytes of a file that are in no row count with 50 to 60 % of their size. The way chosen for each row costs a byte or two that are not counted. How long undoing it takes in a browser is not measured, nor how large an unpacker is. Indices are best left to meshoptimizer.

**The browser's own brotli** (`content-encoding: br`): the big files are static assets at Cloudflare with a `_headers` file (tools/publish.py), so a header costs no call. Whether the edge hands a file out untouched with that header is not tried. Against it: the page gets the unpacked bytes, so the browser's store, the memory while loading, the counting of bytes and `got !== size` in web/loader.js all see the large size.
