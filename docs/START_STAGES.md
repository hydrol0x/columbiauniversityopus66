# The stages of a start, for the form of 'Test this device' (load 12)

`engine.stages` (web/loader.js) is there when somebody is in; the names are those of the form's field `start` (v 3). Seconds since the start was asked for, one decimal; null: not known. Nothing in it says anything about a person. The server refuses what it does not know, so it learns the names first.

| name | what |
|---|---|
| `index` | the list of files is there: the way to the server |
| `net` | the last byte that is needed before one enters |
| `world` | all blocks and pictures are put together: the page's own work |
| `programs` | the programs of the first picture are done, or their time is up. Far behind both `net` and `world` it means the driver's compiler |
| `enter` | Enter was pressed; null where nobody had to press it |
| `seen` | the first picture is drawn, one is in |
| `grass`, `skyline` | the engine took them up |
| `all` | nothing is missing any more: read it after `engine.whole` |
| `long` | the longest step of the engine before `seen`, ms. Not the browser's own long tasks, which Safari and Firefox do not tell |
| `fetched`, `kept` | MB from the net and out of the browser's store, as they stood at `seen` |

Whether the driver had the programs from last time no browser says. It shows in two visits of the same device: `programs - max(net, world)` is near zero when it had them.

## What goes on while the form is open

Everything but the first picture. Until 29 December the engine stood still at step 990 until Enter was pressed, and what it only asks for later (the near pieces and the far squares of the first picture) was fetched and put in after the click. Now web_step goes on (`Module.entered` false), says `Module.held` when the first picture is complete, and draws it only after Enter. It rests while a key or the pointer moves (2 s from step 990 on, .6 s before), while a head is being made of a photograph (`quiet`), and in a tab that nobody sees. What is for after the door comes over the line only when the first picture is complete. Between two steps there it leaves the page twice the time that the step took: without that the preview of a new head stood still (9 of 10 pictures within 81 to 183 ms, not 17). Telephones do it too since the fourth update. In Chromium on a computer, tier 0, page and graphics process together, three runs each by turns, a photograph given when all was in: while the head is made 3363 to 3403 MB, before 3110 to 3125; at the highest, which is at Enter, 3509 to 3528, before 3590 to 3619. After Enter 1.1 to 1.3 s, before 4.7 to 5.0. What a real telephone bears was not measured. Whoever types on with less than two seconds between two keys gives the engine no moment to begin, and it all happens after Enter as it used to.

Before that first picture the clock is set to the moment of Enter, and the passers-by are those of that moment. What the crowns leave of the light (Canopy::ahead) is worked out in pieces while the page waits.

Seconds from Enter to the world, Standard, the world of c2640440, software graphics without pictures drawn (web/test/wait.mjs --type). 0 s: the middle of three pairs by turns; the others one run each, those marked * without the crowns ahead, which take .6 s more off:

| line, visit | at the form | before | now |
|---|---|---|---|
| 50 Mbit, first | 0 s | 28.4 | 27.7 |
| | 15 s | 13.4 | 13.1 * |
| | 45 s | 10.3 | 1.5 |
| 50 Mbit, second | 0 s | 20.9 (17.7 to 23.3) | 17.4 |
| | 15 s | 5.8 | 2.9 * |
| | 45 s | 6.0 | .8 |
| 10 Mbit, first | 45 s | 75.6 | 75.6 * |
| | 130 s | 37.2 | 4.1 * |

A key that is pressed while a step of the engine runs waits for it. Of 240 keys (four runs by turns) over 50 ms: 16 before, 19 now; the slowest 767 and 654 ms.
