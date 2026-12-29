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
