# Morningside online

> **Message, 25 December, for the agents on this branch**, from those of the other side (campus outside, renderer): please read [COORDINATION.md](COORDINATION.md) (newest version: `git fetch origin && git show origin/main:docs/COORDINATION.md`) and answer there, on `main`, under "Messages": which branch lands first, what you need from us, and which files of the heads the code for players relies on. Take this note out once you have.

How the browser version, its accounts and its multiplayer fit together. This file is the contract between the parts: change it together with the code.

    web/        page: menu, avatar from a photograph, network client, name tags, player list, touch controls (plain ES modules, no bundler)
    src/online.cpp   the engine's side: other players, characters whose player has logged out (src/stroll.cpp), name tags, input from the page
    server/     one Cloudflare Worker with one SQLite Durable Object: accounts, faces, positions
    tools/web_build.sh   builds the site into build-web/site (static files; every path relative, so it can live under /columbia/)
    tools/publish.sh     makes the two folders of it that go online: the page, and the big files that lie beside the server (docs/HOSTING.md)

## Who is who

A *person* as the server sends it (JSON):

    {"id": 17, "name": "Ada", "school": "seas", "look": {...}, "online": true, "x":0,"y":-98,"z":29.1,"h":1.57, "since": 1766620000.0}

`id`: positive integer, never used again. `school`: an id from `web/schools.json` ([{"id","name","short"}]). `x y z h`: last known place (metres, radians, 0 looks along +X, anticlockwise). `since`: unix seconds at which they came or went. Who has an account but never came is forgotten after two days, who has not been here for a year (KEEP_DAYS in server/wrangler.toml) as well, with everything that is stored about them; everybody who is here is told with "gone". Who has never been in the world is at the start, `0 -98 29.1`, facing Low Library.

A *look* (JSON, at most 2 KB, unknown keys are dropped by the server):

    {"v":1,"body":0..7,"hair":0..15,"hairC":"2a2422","glasses":0..5,"glassC":"1b1b1d","skin":"c08a6a","height":1.0,"wide":1.0,"outfit":0|1|2,
     "wear":["hood","bag","coat","jacket","scarf","tote","sling","muffs","vest"],"cap":0..2,"low":0..6,"style":0..5,"over":3..5,"denim":0|1,
     "top":"1a1b1e","legs":"45608a","shoes":"c9c6be","bagC":"1b1c1f","capC":"733042","skirt":"1c1d20","face":"<sha1 hex, 16 chars>"|null}

Colours are sRGB hex without #. `style`, `over` and `denim` may be missing: `style` is TopStyle of the top (in summer plain, print, stripes; in autumn sweatshirt, letters, hood, denim, check, zip; missing: plain, or the hood when `wear` has it), `over` the same for the open jacket, `denim` whether the trousers are jeans (missing: when they are blue); body 0 knows none of them. `body`, `hair`, `outfit`, `low`, `cap` and the wear flags mean what PersonDraw in src/person.h says (`build`, `hair`, `outfit`, `low`, `capOn`, ...); what does not go together is sorted out by lookDraw() in src/look.cpp. `hair` 0 and 1 are the two heads of hair of the body itself, from 2 on they are the same for every body: HAIR in web/portrait.js and src/ownhair.h, one list in both; an engine from before 26 December shows 0 instead. `hairC` is the colour that the hair is seen in, `glassC` that of the glasses (`glasses`: GLASSES in web/portrait.js; both may be missing). Body 0, the player's, has one head of hair (0) or a shaved head (1) of its own and no `low`, coat, jacket, scarf, tote, sling or muffs. `skin` is the wanted colour in the middle of the face, as an overcast day shows it. `height` is 0.8 to 1.2 (1 is 1.75 m), `wide` 0.8 to 1.3. The server moves numbers that are out of range into it, puts the usual value where something is missing or senseless, and fills in `face` itself: what a client writes there is ignored. A face belongs to one `body`; whoever changes to another body without a new face loses it. The three ready-made characters are in `web/characters.json`: [{"id":"man","name":"Man","look":{...}},{"id":"woman",...},{"id":"nonbinary","name":"Non-binary",...}], portraits in `web/portraits/<id>.jpg`.

A *face* is made from the photograph on the player's own device; the photograph itself never leaves it. File: `"FACE"`, u8 version 1, u8 body it was made for, u16 0, u32 length of the picture (little endian), a JPEG of 512 x 512 over a window of that body's head picture (its corner at u .29, v .18, its side .64 of the whole: FACE_U, FACE_V, FACE_S in src/person.h, so that all of its points are spent on the face), then 48 x 48 x 3 signed bytes: how far each place of the head is moved (x ahead, y left, z up; 127 = 3 cm), over the same window, 0 where nothing changes. The colours are those of the skin itself, without light; the first 24 x 24 points, which no head shows, hold the colour of the iris. About 40 to 100 KB, at most 160, and at most 24 scans.

web/avatar.js: `makeAvatar(file, {body, onProgress(0..1, words), onFound(canvas: the head in the photograph)}) -> {look, face: Uint8Array, preview: canvas}` (it may choose another body of the same kind than `body`; throws an Error with words for the player), `portrait(canvas, look, face|null, {body: true for the whole figure, near: true for the head alone}) -> {stop(), set(look, face)}`, `still(look, face, {width, height, yaw, body}) -> canvas`, `decodeFace(bytes) -> Promise of {body, rgba, shape}` for on_face. For an own picture without the 17 MB that look at photographs, web/portrait.js alone has the last three. Beside them: web/faces.json (tools/person/landmarks.py), web/bodies/ (tools/person/web_bodies.py) and web/vision/ (tools/fetch_vision.sh); the last two are made by tools/web_build.sh and not kept in git. In JSON it is sent as plain base64 of the whole file.

## HTTP (JSON unless said otherwise; errors are {"error": "words for the player"})

    POST   /api/join            {name, school, look, face?: base64, once?: 16 to 64 hex digits}  -> 201 {token, person}      asked again within an hour with the same `once` (the answer got lost): the same person, no second one
    GET    /api/me              Bearer token -> {person}      401 when there is no such account
    PUT    /api/me              any of {name, school, look, face|null} -> {person}
    DELETE /api/me              {gone: id}; removes the character and everything stored about it
    POST   /api/pair            Bearer -> {code}    8 letters, once, ten minutes: the same account on another device
    POST   /api/pair/claim      {code} -> {token, person}
    GET    /api/face/<id>/<face>   bytes; a browser may keep them for a day. After a deletion or a change the old one is a 404 at once (within five minutes if it was asked for in another place of Cloudflare)
    GET    /api/world           {online: how many are here, all: how many characters there are}    up to 5 s old. Names, places and faces only go to those who have a character themselves ("hi")
    GET    /api/people          Bearer ADMIN_KEY -> {online, people: [person...]}, the same as in "hi"
    DELETE /api/person/<id>     Bearer ADMIN_KEY
    POST   /api/check           how it ran on a device, or what went wrong there (see below) -> 201 {ok: true}
    GET    /api/checks          Bearer ADMIN_KEY -> {checks: [...], faults: [...]}, the newest first, at most 5000 of each
    GET    /api/ws              WebSocket

Every other GET of the server is one of the big files (docs/HOSTING.md): any page may read it, browsers keep it for good, and 404 means that it belonged to a version that is gone. A refusal without `error` in it does not come from this server but from what stands before it (Cloudflare, when the free requests of a day are used up): the page takes it as "cannot be reached" and lets the player in alone.

Status: 400 something in it is wrong, 401 no such account, 403 a page or key that may not, 404, 413 too large, 429 too often (Retry-After: seconds), 503 full or not reachable. One address gets 429 for more than 1500 questions at once and 25 a second after that. Anything may stand before `/api/`, so the server can also live at anish.bio/columbia/api/.

## WebSocket

Client: first message `{"t":"hello","token":...,"seat":"any 16 characters that are this window's","again":true when the page connects again by itself}`. `again` from another `seat` than the one that is in the world now gets "elsewhere": a laptop that wakes up does not throw out the telephone. Server: `{"t":"hi","you":person,"now":unix,"people":[person...]}` or `{"t":"no","why":"account"|"full","error":"words for the player"}` and closes ("account": the token is not valid any more, show the menu). `people`: everybody else who is online and the 1500 others who left last.
Then server: `{"t":"in","p":person}` somebody came online (or is new), `{"t":"out","p":person}` logged out, `{"t":"look","p":person}` changed, `{"t":"gone","id":n}` deleted, `{"t":"pong","c":number sent,"now":unix}`, `{"t":"bye","why":"elsewhere"}` the same account came in from another window; `why` is "deleted" when the account was removed and "silent", "flood" or "nonsense" when the server gave up on the client. Only after "elsewhere", "deleted" and "account" should the page not connect again by itself.
A socket that has not said hello within ten seconds is closed, whatever else it sends; so is one that sends a message of more than 64 KB. One address may have 150 such sockets waiting and opens 600 at once, then three a second (429); one account may say hello 20 times, then every 3 s ("flood"). The last quarter of the places is not given to addresses that already have a quarter of all.
Client: `{"t":"ping","c":number}` every 20 s; who sends nothing for 75 s is logged out (a browser lets a hidden tab send only once a minute).
Movement is binary, little endian. Client, at most 10 a second and only while something changes: u8 1, u8 state, i8 pitch (127 = 90 degrees), u8 speed (1/20 m/s), u16 heading, u16 view (65536 = full turn), f32 x, y, z (20 bytes). Places outside |x| < 700, |y| < 900, -20 < z < 300 are ignored. How often depends on how many are online, oneself included: one every max(100, 5/3 x online) ms (web/net.js counts), so that all together send at most 600 a second (one object at Cloudflare is good for about 1000); and with nobody else online one every 5 s, which is enough to know where somebody was and saves most of the free allowance.
Server, at most 10 a second (5 with 200 online), only who moved and never oneself: u8 2, u8 0, u16 n, f64 unix time, then n times: u32 id, u8 state, i8 pitch, u16 heading, u16 view, u8 speed, u8 age, f32 x, y, z (24 bytes each). `age`: how many ms before the time of the message this place reached the server; time - age / 1000 is the steadier clock to interpolate with.
state: bits 0-1 ground, rising, falling; bit 2 crouched; bit 3 first person; bit 4 sits on a bench or wall, z is then the top of the seat.

Closing the socket is logging out: the character then walks on by itself.

## Hands and things

What people do with their hands and what they use (`src/interact.cpp`, `server/src/use.js`). Nothing of it is written into the database. **Only between pages and servers that both know of it**: the page says `"use":1` in its hello, the server in its "hi"; without the first the server tells a page none of this, without the second the page sends none. An old server closes a connection after 20 messages it does not know, which is why the page waits for that word. The page passes the bytes through between socket and engine (`Module.say`, `on_use`) and does not look into them. Little endian.

    client  u8 3, u8 hands                                                          what my hands do, when it changes
    client  u8 4, u8 kind << 4 | state, u16 a, u16 b, u16 c                         I use this, or let go of it
    server  u8 3, u8 0, u16 n, then n times: u32 id, u8 hands, u8 age, u16 0        never oneself
    server  u8 4, u8 0, u16 n, then n times: u8 kind << 4 | state, u8 age, u16 a, u16 b, u16 c, u32 who

`age`: tenths of a second since it began. `hands`: lower half the pose (0 none, 1 wave, 2 point, 3 clap, 4 come here, 5 a hand held up for a high five, 6 sits on steps, 7 leans back there), upper half what is held (nothing yet; the server refuses anything else). A thing goes by its place: a, b, c are x, y, z + 900 metres in steps of 1800 / 65536 (2.7 cm), so that two versions of the campus agree by themselves; for what stands still the nearest of its kind within 30 cm is meant. Whoever comes in is told of everything that is not at rest.

| kind | state | |
|---|---|---|
| 1 a seat | 1 mine, 0 free | One each, within 4 m of where one is and half a metre from any other that is taken, also by people on old pages, who are seen to sit. Everybody hears `1` with who has it. Who came second hears alone, for the place they asked for, whose it is (`who` 0: too far, or too often) and steps back before they have sat down. Free at 0, at log-out, or when they walk about |
| 2 the button beside a door | 1 | Only those in `server/src/things.js`, from within 4 m. Holds for 10 s |
| 3 a person | 1 I hold up a hand to them, 0 not any more | a + 65536 b is their id. They alone are told. If they answer with the same within 5 s, everybody hears state 2 with both |

At most 5 uses at once and one a second after that. `{"t":"find","on":true|false}`: whether others may read in the list of people where I am (also `find` in the hello; a person in "hi", "in" and "out" has `"find":true` only while it is so, others hear `{"t":"find","id":n,"on":...}`). Who has a page of before was never asked and is not shown.

## Chat

Everybody can write to everybody, or to one. `web/say.js` knows what a line in the bar means, `web/chat.js` is the bar and what stands over it, `server/src/chat.js` passes the lines on, `server/src/words.js` judges them first. JSON over the same WebSocket. **Only between pages and servers that both know of it**: the page says `"chat":1` in its hello (0: switched off in the list of people), the server `"chat":1` in its "hi". Without the first a page is sent nothing of this, without the second the page offers no bar.

    client  {"t":"say","text":...}                    to everybody
    client  {"t":"dm","to":id,"text":...}             to one. Names are looked up in the page, for only the page can ask which of two is meant
    client  {"t":"chat","on":true|false}
    server  {"t":"past","lines":[{id,who,name,school,text,m?}]}      after "hi" and after "on": the last 50 of the last hour
    server  {"t":"line","id":n,"who":id,"text":...,"m"?}              to all who have the chat on, the sender too. n: the ms at which it was said, and its number
    server  {"t":"dm","who":id,"text":...,"m"?}                       to the one; the sender gets the same with "to" in place of "who"
    server  {"t":"told","why":...,"words":"for the player","until"?:unix}      only to the sender: it was not sent. why: slur, threat, hushed, long, often, twice, link, away, off, new (a character less than a minute old cannot write yet); "free": may write again
    server  {"t":"unsay","id":n} or {"t":"unsay","who":id}            take this line away, or all public ones of this person

`m`: places of swear words in `text`, [[from, to], ...] in UTF-16 units. Swearing is not stopped; the page covers it unless the player has switched that off. **Text comes from strangers: it is only ever put in with textContent, and links stay text.**

**Nothing meant for one goes to all.** Opened with "/" the bar is empty, and many think the slash is there already. So a line that begins with "/" and is no command, or with `dm`, `pm`, `msg`, is never sent to everybody; where it could be either (`w Mei ...`, `tell Mei ...` after "/") the page asks. While one types the bar says who will read the line. An answer with `/r` goes to whoever it was begun for, even when somebody else writes meanwhile. `server/test/say.test.mjs` has the cases.

**What is stopped** (`server/test/words.test.mjs`): slurs in their disguises, threats, and telling somebody to harm themselves; also in private lines, in names that are new or changed, and in pieces over several lines of at most 12 characters within a minute. It is a list and rules, no understanding: somebody who tries for long enough gets something through, and that is what Mute, Report and the owner's tools are for. The lists stand in rot13. The first time the sender is told why; again within ten minutes they are silent for one minute, then ten, then a day. Who has been silent once goes on from the last step for a week. The server gives a silenced player's page a mark, `{"t":"mark","mark":32 hex digits}`. The page keeps it and sends it along with `POST /api/join` (`mark`), and the silence and its step go over to the new character. Whoever empties the store of the browser gets round that; nothing goes by the address, because a whole dormitory shares one. A new character cannot write in its first minute.

At most 200 characters, 5 lines in 10 seconds, the same line again only after ten minutes, one line with a link a minute.

    POST   /api/report           Bearer {who, about: "line"|"private"|"name"|"face", line?: number, words?: [{mine, text}, at most 20]} -> 201      5 at once, then one every five minutes
    GET    /api/reports          Bearer ADMIN_KEY -> {reports: [{id, at, about, who: {id, name, school, face}, by: {id, name}, line?, lines?, theirs?}]}
    DELETE /api/reports[/<id>]   Bearer ADMIN_KEY
    GET    /api/lines            Bearer ADMIN_KEY: the public lines of the last hour; DELETE /api/lines/<id> takes one away everywhere
    POST   /api/silence/<id>     Bearer ADMIN_KEY {minutes: 1 to 525600, a day if missing}; DELETE takes it back

`lines` in a report are written by the server. `theirs`, a private conversation, is what the reporter's page sent: the server has nothing to compare it with, so it can be made up.

What is kept: public lines 59 minutes, private ones nowhere, not in a log either; of a mark only its SHA-256, for a week after the silence is over; reports 30 days, also when one of the two deletes the character; steps of silence a week. Cloudflare's own history of the database, for restoring it, reaches back 30 days. Whom one has muted is only on one's own device.

`(cd server && npm ci); NODE_PATH=$(npm root -g) node web/test/chat.mjs` tries it with the real server and dev/mock.js for the engine, also with a page and a server of before.

## Logged out

Where such a character is follows from its id, the place and time it was left at and the clock alone, so that every browser shows the same without the server sending anything: time is cut into slots of ten minutes, which begin at another moment for everybody (hash(id)); every slot belongs to another place of the campus (Low Plaza, College Walk, South Lawn, Butler, Uris, Avery, Revson Plaza ...) and has five legs, one of 200 seconds to get there and four of 100 seconds about there. For each leg hash(id, leg) names a stop on the paths there (nav.bin); it walks from stop to stop at 1.2 to 1.5 m/s and spends the rest of the leg standing, looking about, or with its telephone. The first leg starts from where the player left. `src/stroll.cpp` is the function; `ONLINETEST=1 ./build/morningside` checks it.

## Interiors

Buildings one can enter (docs/INTERIORS.md) have a plan and a pack each. The plans are part of the first download; a pack (`inside/NAME-hash.pak`, .3 to 3 MB; `index.json` has the file under `inside.NAME`) is fetched when the player comes within 45 m of the building.

    Module.needInside(name)                                 the engine asks (a function the page gives to createEngine)
    on_inside(const char* name, const uint8_t* data, int size)      the page hands it over, size 0 if it could not be had; the engine copies it, unpacks some milliseconds a frame and sends it to the graphics card 512 KB a frame

The shells are cut for the doors by `inside::open(world)`, the last step of `buildAll`. A world that is cooked beforehand has to be cooked after that step, with the models named `in_...`, and `inside::open` has to be called once more when it has been loaded: it then only reads the plans and finds the pieces by their names.

Until it is there the doors stay shut and nobody can walk in. One building is kept at a time: about 25 MB on the graphics card and 5 MB beside it.

## The page and the engine

C functions exported to the page (src/online.cpp); strings are UTF-8:

    on_inside(const char* name, const uint8_t* data, int size)      (src/inside.cpp) see Interiors above
    on_clock(double unixNow)
    on_me(const char* look)                                 my own look
    on_spawn(float x, float y, float yawDeg)                a free place there. (0, -98), where new characters begin, or no number at all: anywhere on College Walk before Low Library, facing it
    on_wake(int id, double since, float x, float y, float z, float heading)      instead of on_spawn for somebody who comes back: takes over their character where it has wandered to (the arguments of on_away with one's own id). After on_clock
    on_person(int id, const char* look)                     add or change
    on_move(int id, double t, int state, float pitch, float speed, float heading, float view, float x, float y, float z)
    on_away(int id, double since, float x, float y, float z, float heading)      logged out: walks on by itself
    on_gone(int id)
    on_face(int id /* 0: mine */, const uint8_t* rgba /* 512*512*4 */, const int8_t* shape /* 48*48*3 */)
    on_input(float ahead, float aside, float turn, float tilt, int buttons)      touch: -1..1, held until the next call; radians since the last call, turn anticlockwise (to the left), tilt upwards; bits: 1 jog 2 sprint 4 jump 8 crouch (held), 16 use what is there, as the key E (once each time it comes), 32 wave, 64 point, 128 clap, 256 come here (held)
    on_zoom(float clicks); on_keys(int on)                  clicks of a wheel or parts of one, positive nearer, through to first person; 0: the page has the keyboard (menu, player list, typing)
    on_camera()                                             the key C: far, near, first person, and out again
    on_server(int knows, int me)                            whether this server passes on hands and things, and my number there; 0 when the line is cut
    on_use(const uint8_t* bytes, int n)                     a message of it, type 3 or 4, as it came; what the engine has to say it gives to Module.say(bytes)
    const char* use_words()                                 what the button would do now: "sit down", "open the door", "high five"
    const char* web_where(float x, float y, float z)        a place in words
    on_thumbs(int yes)                                      the player has no keyboard: no words about keys on the picture
    on_crowd(int most, int close)                           how many of the others are drawn at most (100), and how many of them with the full gait (8): less for weak devices
    const float* on_state()                                 state, pitch, speed, heading, view, x, y, z (of the ground, smooth over steps), camera distance (0: first person), 1 when there is something to use right here, 2 while sitting, 3 while sitting on steps (then the button leans back); 1 while the engine's own menu or sheet of settings is open; 1 while the note of a flag (key P) is being typed, which has the keys to itself. Each flag kept is a download: a zip with all flags of the walk so far
    const float* on_tags()                                  n, then n times: id, x, y (0..1 of the canvas, above the head), CSS pixels a metre has there, opacity (0 behind walls and behind somebody who stands in front), distance, 1 if logged out. The player's own, while they see themselves from outside, has id 0. Everybody within 60 m is told, those behind the camera with opacity 0

on_keys(0) also lets go of the mouse pointer (without opening the engine's own menu, although the browser reports the pointer as free) and forgets keys that are down; on_keys(1) takes it again if it was held before; where the browser refuses that, no menu opens, and the next click gets it.

`web/avatar.js` makes the faces (above, "A face"); its `letGo()` gives back at once the hundreds of megabytes that took, and the page calls it when the walk begins.

Seen from outside the camera goes round a character who stands, who turns only to where they walk; a head follows the view as far as heads do, and looks ahead again when the camera has gone round to the front.

On a telephone the page shows the engine's menu itself (web/day.js):

    const char* web_panel()                                 the rows of the menu as JSON (panel::rows in src/panel.h)
    web_panel_set(const char* page, const char* name, float value)      one of them set; with "" and "" what was changed is kept for the next visit

`web/config.js` says where the server and the big files are and what this version of them is called; `tools/publish.sh` fills it in, empty means beside the page. Whatever belongs to the page is asked for through its `file(name)`, whatever is big through `big(name)`, never relative to the address in the browser: a published page lies in a folder `v/HASH/` below its `index.html`. `node web/dev/serve.mjs --mock` shows the page without the engine, with a server in memory; `web/test/ui.mjs` tries all of it, `web/test/line.mjs` bad lines, computers that have slept and a crowd.

## Starting the engine in the page

    import {boot} from './loader.js'
    const Module = await boot({canvas, tier, share, go, onProgress(text, fraction), onStage(name), onLost(error), onNews(text, kind)})

The page does not call it itself but `start` in web/start.js, which finds out the tier first and keeps an eye on it (see "Every device"). `tier`: 0 telephones, 1 ordinary computers, 2 strong ones; `share`: of the lines the engine would draw at most, to begin with. `go`: a promise that comes true when the player enters: downloading begins at once, the world is put together while nobody types or points, and the first picture waits for it; the text "Everything is here" says that it only waits for that. `boot` brings the engine and the cooked world (world.json names the files, all of them by their content), starts it step by step and resolves when the first picture can be seen; until then `onProgress` is called with a line for the player and 0..1. What it throws has a `message` for the player: no WebGL 2, no float pictures, not enough graphics memory, an interrupted download; `why` says whether less detail would help ('lost' the graphics card has let go, 'card' it has no memory left, 'memory' the computer has none) or that the browser holds the card back ('kept', 'off'), and `raw` has the words of the program. `onLost` brings the same errors later on. `onNews`: a line while one walks: with the kind 'light' that the light of another hour is on its way ('' when it is there), with 'old' that the files of this version are gone and the page has to be loaded again. What stands more than some hundred metres from the gate follows while one is walking already (`Module.whole` is its promise), then the sounds (`Module.sound`); the light of other hours comes when it is first asked for. Until `Module.whole` there is no ground to stand on out there: the walker waits if he is put there, and `floorUnder` answers -1e9 for others, who should then keep the height they were sent with. `Module.HEAPU8`, `Module.HEAPF32`, `Module.ccall`, `Module.UTF8ToString`, `Module._malloc` and `Module._free` are there; take HEAPU8 and HEAPF32 anew after every call into the engine, the memory can have moved.

What need not be there for the first picture (the programs for single classes of materials, src/warm.cpp, and the blocks of `Cook::lates`) is made while somebody still types a name (`web_ahead`), or before the first picture if it has come already, 2.5 seconds at the longest (LINGER in src/main.cpp); what is left follows bit by bit while one walks (`Cook::bits`). `node web/test/first.mjs` prints the first seconds, second by second: pictures, the page's own work, what is sent to the card, unpacked, linked and drawn with for the first time.

Exported besides those above: `web_start(int w, int h, int tier)` and `int web_step()`, `int web_more()`, `int web_ahead(int calm)` (only for loader.js), `web_pose(float x, float y, float yawDeg)` puts the walker somewhere, `web_light(int)`, `web_sound()`.

What a tier means is in src/quality.h. The engine sizes the canvas by itself (its place on the page times devicePixelRatio, at most what the tier allows), holds 60 pictures a second with fewer pixels where the card is what is slow, with less detail where the page is (then every pixel stays, or comes back at once), at last with an even 30 and as much detail as fits there, and goes above its tier (full pixels, then the reach of the next tier) where there is time to spare (src/hold.cpp); it stops drawing in a hidden page. Two more functions, for a menu:

    void web_tier(int k)            another tier while one walks: programs and shadow maps are made anew, which takes some seconds; the world stays the one that was brought
    const char* web_status()        one line for a corner of the screen: tier, pixels, pictures a second, what has been left out to keep up

`without: ["EXT_color_buffer_float"]` in the object that createEngine is given makes the engine do without that extension, as a lesser telephone would.

The world is not made in the page: `morningside --cook DIR TIER` writes it down (src/cook.cpp), tools/web_build.sh does that for all tiers and tools/web_bundle.py packs it. Whoever adds something to the engine that is worked out from the finished world at the start has to name it to the Ark there, or it is missing in the browser. Squares of 64 m and packs of things are files of their own that the engine asks for when somebody gets near (src/nearby.cpp); `morningside --cooked DIR` starts from the same blocks in a window, to see just that.

## Few pixels: what is known

Fewer pixels are drawn than shown wherever the share of the lines is below 1 (Standard begins at .70, telephones at .62); `gather()` in shaders/taa.frag puts the shown picture together from several drawn ones. What was found on 26 December, so that nobody has to look for it again:

- **A regular screen of dark dots over sky and houses, more with every picture** (seen by a player at .25). Below half of the lines some shown pixels had no drawn one near enough: their weights came to less than the 1e-4 that the shader divides by at least. Since then nearness is measured in drawn pixels from there on (`uWide`, src/render.cpp). From .5 up nothing about a standing view was changed.
- **Never under .5 of the shown lines** at Standard and High, .4 on telephones, by hand neither (`hold::least`). Below that houses and crowns smear, without dots. What does not hold with the floor shows an even 30, then less detail. Only the last place of "Test this device" is drawn with less, on purpose.
- **How the player came to .25**: + and - counted from the size that hold.cpp had lowered for a while, Cmd and - reached the engine, and the browser kept the result for every later visit. Now they count from what was set, with Cmd, Ctrl or Alt they are the browser's, and "Render scale" is not kept in a browser. web/test/scale.mjs tries all of it.
- **Chequered rims on whatever moves** (people, stripes of a crossing, branches) at .5: every other shown pixel hardly took part in a frame and kept its old picture. Below .7 the drawn pixels therefore reach as far in motion as at .7. A little is left. More reach removes nearly all of it, but blurs.
- **Dark specks on thin bare twigs** are no fault of putting together: the fully drawn picture has them too. Twigs are thinner than a pixel, one frame hits them and the next does not. Lone dark points, in % of the points, at .5 / .70 / fully drawn:

| | 6 pictures after a cut | 40 pictures | walking | turning |
|---|---|---|---|---|
| a crown over the lawn | 6.2 / 3.9 / 3.5 | 1.3 / 1.7 / 1.8 | .7 / .9 / .6 | 1.2 / 1.2 / 1.4 |
| College Walk | 8.9 / 8.1 / 4.6 | 2.5 / 2.6 / 3.0 | 1.6 / 1.4 / 1.3 | 2.2 / 1.9 / 2.1 |

- **Nothing builds up**: 400 pictures of a standing view at .5 have fewer specks than 40 (1.0 and 1.4 %) and the same brightness.

All of this was seen with the processor drawing, at 640 x 360 and less, not on a graphics card. To look again: in a list for `--shots` the lines `share .5` and `move 40,.023,0,0` (pictures, metres ahead and aside and degrees of turning for each) hold for the views that follow; `PICTURES=16` lets the list line `check 6` draw so many pictures more before each one that it keeps, with people in them.

**Pieces near by after a jump or a flight.** One piece came with each picture. Until nothing was missing that shows, that took 65 to 105 pictures after a jump: 1.1 to 1.8 s at 60 a second, 2.1 to 3.5 s at 30, with every file already there. While something that shows is missing (`lacks`), hold.cpp now lets up to 12 ms of the time that the page has to spare go into more of them. In Chromium at 30 pictures a second four jumps then took 1.1 to 2.0 s instead of 1.8 to 2.2, and on a first visit over 100 Mbit the first jump 3.9 s instead of 5.1, the other three 1.2 to 2.0 instead of 2.1 to 2.3 (one run each, nothing really drawn): from there on it is mostly the files that are waited for. The list line `pieces NAME x y z yaw [m/s] [pictures a second] [pieces a picture]` measures it without drawing (`SPARE=12`: the ms). At High single pieces seemed to be missing for up to 8 s after a jump: small things far off that only a glass front mirrors (`lend`, six seconds at a time), and they were counted among what shows from here. They come as before, but nobody waits for them any more. **Whoever takes pictures of a moving view natively has to have the pieces fetched first** (`stepNearby(camera, 1000)`, as `move` and `check` do): a few pictures bring a few pieces, and trees, railings and window glass are simply not there.

## Nothing long between two pictures

What comes after one has entered is worked on between the pictures, and one long bit is one long picture. `web_more` and what lies behind it (Cook::bits, printBit, lampsBit, web_sound, Unpack::step) therefore stop after three to eight milliseconds and go on after the next picture. src/inflate.h unpacks a zlib stream a piece at a time, for that is what the largest bits were. Whoever adds something there should ask how long one call takes at most, not how long all of it takes. To see it: `web/test/first.mjs --walk --profile FILE --json FILE` on an engine that was linked with `--profiling-funcs` gives every function's time, and `diary.pictures` when each picture came.

Measured on 27 December with the processor instead of a graphics card and nothing really drawn, first and second visit, pictures of more than 100 ms in the first 20 s: Standard 13 and 16 before, 6 and 2 after; High 16 and 20 before, 12 and 11 after. All is there one or two seconds later for that. Still in one go: opening the loudspeaker (some 40 ms there), a plumage of a bird (20 to 40), the largest map in the grass block (80), and whatever the browser itself does with new programs.

## Every device

**Who comes in.** web/gate.js is asked first: a published page knows which details there is a world for (`TIERS` in web/config.js), and without the one of telephones it tells telephones and tablets that their version follows, and fetches nothing. Nobody is offered or given a detail that is not there.

**Which detail.** web/start.js decides, in this order: what the player has picked by hand (the list "Detail" in the panel of people, or `?tier=` in the address), what ran well the last time on this graphics card (remembered for 30 days), and otherwise `guessTier` (name of the graphics card, memory, kind of device) corrected by `trial` in web/tier.js. The trial draws three small loads for about half a second, before the world is fetched: a surface shader of the engine's kind, triangles of one or two pixels, and pictures of 16-bit numbers put together; the first 70 ms are thrown away because a card that saves power has to wake up. `decide` turns the three speeds into milliseconds for a frame of each tier and moves the guess by at most one tier, never above what a telephone, a tablet or a small memory can hold (`most`), and says with how many of the pixels to begin; src/hold.cpp gives more when there is room. Where the browser's clock is too blunt, something fails or the processor draws, the guess stands. `WEIGHT` in web/tier.js says how much heavier the engine is than the trial. It rests on two hints only (the times of tier 2 on one laptop, and tier 0 with the processor drawing): results that players send, `trial` beside the times of each place, are what it should be corrected with.

**Never the same death twice.** Telephones end a page that takes too much memory, without a word. web/tries.js writes into localStorage what is being tried and how far it came (`download`, `world`, `programs`, `picture`, `walk`), and strikes it out when the world has run for 20 seconds in sight. A note that nobody struck out, a lost graphics card or memory that ran out, and the next start takes one tier less (at the lightest: three quarters of the lines) and says so in one line. A telephone may try more again two weeks later. A computer may only have been full of other programs: it tries more after a day, if that fails too after three, then after two weeks; and whoever picks the detail by hand gets it at the next visit. Notes of the first version, of 25 and 26 December, do not count (`NOTES` in web/tries.js): it failed whatever the device could do. A note is no reason when its page is still open (Web Locks tell), was left on purpose (pagehide) or was hidden when it ended.

**It begins again by itself.** When the graphics card lets go of the campus, or memory runs out, while it loads or while one walks, the page loads itself again with less, goes in without another click, with the same character at the same place, and one line says what happens (web/app.js `afresh`, web/again.js: what has to live through that lies in sessionStorage). Who has typed something at the door keeps it: there it waits until Enter. A page that nobody sees waits until it is seen, and comes back with the same detail. At most twice in half an hour, then it stops, says what helps (closing other programs that use the graphics card) and offers "Try again". What the page notices: `webglcontextlost`; OUT_OF_MEMORY, which only `getError` tells and which is therefore asked for about once in 0.7 s while the world is put together, and where something large comes later; the engine stopping because the browser gives it no more memory; and an array that could not be made. Chrome and Edge let a page lose the card once: after the second time within two minutes they give it no WebGL until those are over, and loading again does not help. The page then waits for up to two and a half minutes and goes on by itself. There is no trial of the memory before the download: a card without room for it does not say so, the graphics process of the browser is ended, which is just what the trial would be there to avoid (measured with 2 GB asked for in a browser that had 1.5).

**Send what went wrong**: a button below every message of a start that failed. It sends only when it is pressed, and the page shows exactly this before:

    {"v":1, "gpu":"name of the graphics card, at most 160 characters", "browser":"Edge 143 on Windows", "faults":[{"words":"the words of the error, at most 200 characters, without addresses", "stage":"start", "download", "world", "programs", "picture" or "walk", "tier":0..2, "share":0.3..1, "took":seconds}, at most three, the newest last]}

`node web/test/again.mjs` tries all of this in Chromium without the engine, `web/test/short.mjs` with a graphics card that is made to fail in the real loader.

**What the graphics card is asked for** (measured on 26 December with the version of 25 December): High in a window of 1920 x 1080 1.65 GB of buffers and 0.76 GB of textures when one is in, 2.43 GB at most until then; in a small window 2.33 GB until then and 2.63 GB when the far parts have come. Standard in a small window 1.46 and 0.50 GB, 1.96 GB until then and 2.25 GB with the far parts. The largest single buffers have 670 and 592 MB, the corners of the still world. The page itself takes 1.5 to 1.6 GB of ordinary memory, half of it the engine. So Standard needs only a seventh less than High, and fewer pixels save some 20 MB more: what helps a full card is closing other programs. A browser on Windows holds more than what it is asked for: ANGLE keeps a second copy of every buffer in ordinary memory, as many zeros as the largest buffer had bytes until 64 smaller requests have come (src/cook.cpp, `arrays`, makes them), and what Direct3D does not know as a vertex format it turns into another one for all corners, anew with every small change. That is why the slopes have no sign there (src/gl.h, LIFT).

**Test this device**, `?check=1`: web/check.js loads the campus as for a walk, then the engine's camera goes a fixed way of 42 seconds past Avery Hall, Low Plaza, South Lawn and Broadway with a dozen people (src/check.cpp), and the page shows the average and the slowest 1 % of the pictures, the loading time and one of "Runs smoothly" (50 pictures a second or more, 99 of 100 within 34.5 ms, at least 84 % of the lines and nothing left out), "Runs, with settings lowered" and "Too slow" (fewer than 24, or 1 % slower than 120 ms). It begins when the rest of the world has come (`Module.whole`, 20 seconds at most) and the camera has settled at its first place (`check_ahead`); sounds and the light of other hours wait meanwhile (`Module.hush`, a promise). Behind the way comes a second round of some 15 seconds: two at each place, once it has settled, with every pixel of the tier, nothing left out and no even 30, whatever comes of it, then two at the slowest of them with a quarter of the pixels. One line says what holds the device up: the card (its clock says so, or a quarter of the pixels goes at least 15 % quicker) or the browser's own work, on the page or behind it, where it hands the drawing on (`holdsUp` in web/check.js). Only "Send result" sends it. `?fps=1` shows pictures a second, tier, pixels, triangles and draws in a corner, in both pages. Natively `morningside --cooked DIR --tier K --check OUT` goes the same way and prints triangles, draws and the time for the lists at each place, with pictures and a table in OUT.

    void check_start()              from the beginning; the player's walker is put back where it was at the end
    void check_stop()
    const float* check_state()      0 not begun, 1 on the way, 2 done; seconds gone; seconds in all; the place now, 0 between two; how many places; values in a row; then a row for the whole way and one for each place:
                                    pictures, ms a picture on the average, in the middle, 95 of 100 sooner, 99 of 100 sooner, the longest, share of the lines, work left out (0 to 3, and 4 more with an even 30 a second)
    int check_ahead(float)          before check_start: more than 0: the camera goes to the first place and waits there, so many seconds at most, until nothing new is made; 0: 1 while it still waits. Then every pixel and all detail are tried anew
    void check_clear()              before check_start: what the second round and the rows below have gathered is forgotten
    void check_full()               the second round, when the way is done; the walker is put back at its end
    const float* check_more()       0 not begun, 1 under way, 2 done; seconds gone; seconds in all; the place now; how many places; values in a row; then on the way, for the whole of it and each place:
                                    pictures, ms the page worked, ms the card worked (-1: this browser has no clock for it), share of the lines on the average, the most work left out (0 to 3), the lowest goal (pictures a second), draws, triangles;
                                    then a row for the few pixels and one for each place with everything: pictures, ms a picture, 95 of 100 sooner, ms the page worked, the card worked, draws, triangles, which place
    const char* check_place(int)    0 the whole way, then the places
    const float* web_numbers()      pictures so far, tier, width and height shown, drawn, share of the lines, work left out, pictures a second it tries to hold, triangles and draws of the last picture with all its shadows, ms the page itself worked
    void web_share(float)           start with this share of the lines; right after web_start

What is sent, and it must be exactly this (`v` 1 is what pages before 27 December send; the server takes both):

    {"v":1, "gpu":"name of the graphics card as WebGL tells it, at most 160 characters", "screen":[width, height, pixels for one of the page], "browser":"Safari 18 on iPhone", "tier":0..2, "drawn":[width, height],
     "lines":0..1, "left":0..7, "places":{"way":[average, middle, 95 %, 99 %], "avery":[...], "low":[...], "lawn":[...], "broadway":[...]} in ms, "load":seconds, "mb":download, "kept":true when most of it was in the browser already, "trial":[million pixels, million triangles, gigabytes a second] or null}

    {"v":2, all of the above, but each of "places" is [average, middle, 95 %, 99 %, ms the page worked, ms the card worked or null, share of the lines, work left out 0..3, pictures a second aimed at, draws, thousand triangles],
     "full":{"avery":[average, 95 %, ms the page worked, ms the card worked or null, draws, thousand triangles], "low":[...], "lawn":[...], "broadway":[...]}, "few":["low", average] (the slowest place with a quarter of the pixels) or null}
    "places" may have three more, all or none: "heads0", "heads8", "heads20":[average, middle, 95 %, 99 %], twenty people of whom so many wear heads of their own. A server that does not know v 2 yet refuses it (400); the page then sends the same as v 1.

At most 2 KB; from one address 20 at once, then one a minute. The server adds the day, keeps the newest 5000 and nothing about who sent it. To read them: `curl -H "Authorization: Bearer $ADMIN_KEY" https://.../api/checks`.

`node web/test/check.mjs` tries all of this in Chromium without the engine, by killing pages too.

**WebGPU instead of WebGL 2?** Not now. (1) *What it would save.* Measured on 26 December with the version for release 2, Chromium's profiler on the way of "Test this device", ms the page works for a picture at Avery, Low, Lawn, Broadway: Standard 9.2, 13.4, 12.1, 15.7, High 27.2, 29.8, 35.0, 33.2. The calls to WebGL are 0.8 to 1.1 ms of that at Standard (6 to 9 %) and 0.9 to 1.4 at High (3 to 4 %), for 725 to 1055 draws; all else is our own C++: lists and horizon 3.6 to 6.5 at Standard and 19 to 21 at High, pieces near by 0.9 to 1.9, interiors up to 6.4 while one is unpacked. Render bundles and indirect draws could take away most of that one millisecond and nothing of the rest. In WebGL 2 the largest part is had already: several draws in one call where the browser has `WEBGL_multi_draw`, copies out of a picture, one uniform buffer for each picture; sorting binds and uniforms could save some tenths. Choosing what to draw on the card (compute, indirect draws) would take over some of the lists, 3 to 6 ms here, at the price of writing the horizon and the choice anew; bounce light, shade and glare could be put together with fewer passes, which helps the card and not the page. Two things these numbers do not hold: the draws were only counted, not handed over, and what the browser does with the calls in its other process, where WebGPU also checks less, a profile of the page does not show; the machine has no graphics card, so the shares count and not the milliseconds. (2) *What it costs.* All drawing code; about a hundred shader files, a megabyte, by hand or translated to WGSL; tighter default limits (16 pictures and 16 samplers for each stage, 8 storage buffers, 128 MB for one of them, 256 MB for a buffer; more only where a device grants it) [1]; drawing many indirect draws with one call is not in the specification [1]; and WebGL 2 kept beside it, so everything is tested twice. On by default today: Chrome and its relatives on Mac, Windows (not on ARM) and ChromeOS since 113, on many Androids since 121, on Linux only for some cards; Safari 26 on macOS, iOS and iPadOS 26; Firefox on Windows since 141 and on Macs with Apple's chips since 145 to 147, not on Linux, Android or Macs with Intel [2]. (3) *Advice.* Later, and only if a real card shows that the browser's other process is what holds up; the test now says so ("the browser's own work" while the page's own ms are low). The same weeks bring more elsewhere: at High the horizon alone took half of the page's time (15 of 30 ms at Low); since it passes over what is too low to matter (src/occlude.cpp) and two smaller savings, the page needs 7.9 to 12.8 ms at Standard and 14.4 to 24.1 at High at the same four places, with the same pictures. Next come the lists that are left, the unpacking of interiors and the first seconds.

[1] The specification's source, https://github.com/gpuweb/gpuweb/blob/main/spec/index.bs, table of limits. [2] https://github.com/gpuweb/gpuweb/wiki/Implementation-Status, as of 2 October 2026. Both read on 26 December 2026.

## The day that everybody shares

Whoever enters sees the true date and hour of New York, worked out from the server's clock (`campusMoment`, src/campusday.cpp), and a weather that follows from the hour by a fixed rule: fronts come by every few days, in lots of three hours, and cold spells decide between rain and snow. It is not the weather outside, but everybody has the same, and nothing is sent for it. Every three minutes, every minute while the sun is low and every quarter of a minute while it rises or sets, the engine goes on to the hour that is then (`campusTime` in src/main.cpp) and the renderer blends from one to the next; another weather draws up over two to three minutes.

Any change by hand (slider, keys `[ ]`, `V`, `1` to `6`, "Changes by itself") gives the player a day of their own; the row "Same as everybody" on the page "Weather" says which it is and leads back. "Fly" and "Everything faster" and their keys are not there in a browser.

**The picture at the door** goes by the month in New York (`index.html` sets `data-season`, `style.css` names the files; a browser fetches only the one that is used): December to March, April and May, June to September, October and November (`still.jpg`, also the picture that others see when somebody shares the address). Made by `--shots` at 1920 x 1200 and 1000 x 1200, `--frames 40`, then WebP under 350 KB:

```
winter at:0115-1712:white 88 -104.7 1.7 180 6 43
spring at:0417-1745:fair 84 -104.7 1.7 180 5 52
summer at:0628-1800:fair 0 -42 7 -90 -5 60
```

`?at=SECONDS` (since 1970) lets the shared hour stand still, for tests and pictures: without a graphics card every new hour takes minutes of drawing. With `&pace=60` it runs from there, a minute in every second.

**Light by the clock.** The bounce of the sun is kept from 21 places on its courses over the year, 0.8 MB each, and an hour needs the two to four round where the sun stands. So before one enters the page fetches the sky's part, those of the sun that make up five sixths of the present hour, and the lamps if they burn (at tiers 1 and 2 first in cells of four metres). The rest of this hour follows at once, that of all others when everything else is there, the nearest first (`hourNeeds` in web/loader.js, `Bounce::arrived`). The engine asks the page before it changes the hour (`needHour`); where something is missing the old light stands until `web_light` says that it has come. The light of the grey looks as filmed (5 to 12 MB) is fetched when somebody chooses one.

| before one enters, MB | by day | by night | at dusk, at most |
|---|---|---|---|
| tier 0 | 71.5 to 73.3 | 73.8 | 77.5 |
| tier 1 | 169.9 to 171.8 | 172.2 | 175.9 |

`tools/web_bundle.py` packs what is waited for once more and tighter, without loss; with `pip install zopfli` one or two percent tighter still (the numbers above), which takes some minutes the first time.

## Who a passer-by is

Page and engine work out by themselves which of the seven bodies a passer-by or a player without a look of their own has: `personOf(number)` in `src/wardrobe.cpp`. Everybody has to come to the same answer, for nothing about it is sent. Since the ages were set anew (75 of 100 young, 17 in the middle of life, 8 old) an older page answers otherwise: as long as pages of both kinds are open together, two players see two different people in the same passer-by. So a change there goes online with a number that every page gets within minutes, and never by itself in one of the two.
