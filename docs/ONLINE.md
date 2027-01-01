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

Colours are sRGB hex without #. `style`, `over` and `denim` may be missing: `style` is TopStyle of the top (in summer plain, print, stripes; in autumn sweatshirt, letters, hood, denim, check, zip; missing: plain, or the hood when `wear` has it), `over` the same for the open jacket, `denim` whether the trousers are jeans (missing: when they are blue); body 0 knows none of them. `body`, `hair`, `outfit`, `low`, `cap` and the wear flags mean what PersonDraw in src/person.h says (`build`, `hair`, `outfit`, `low`, `capOn`, ...); what does not go together is sorted out by lookDraw() in src/look.cpp. `hair` 0 and 1 are the two heads of hair of the body itself, from 2 on they are the same for every body: HAIR in web/portrait.js and src/ownhair.h, one list in both; an engine from before 26 December shows 0 instead. `hairC` is the colour that the hair is seen in, `glassC` that of the glasses (`glasses`: GLASSES in web/portrait.js; both may be missing). Body 0, the player's, has one head of hair (0) or a shaved head (1) of its own and no `low`, coat, jacket, scarf, tote, sling or muffs. `skin` is the wanted colour in the middle of the face, as an overcast day shows it. `height` is 0.8 to 1.2 (1 is 1.75 m), `wide` 0.8 to 1.3. The server moves numbers that are out of range into it, puts the usual value where something is missing or senseless, and fills in `face` itself: what a client writes there is ignored. A face ("FACE") belongs to one `body`; whoever changes to another body without a new face loses it. A whole head ("HEAD") sits on every body and is kept. The three ready-made characters are in `web/characters.json`: [{"id":"man","name":"Man","look":{...}},{"id":"woman",...},{"id":"nonbinary","name":"Non-binary",...}], portraits in `web/portraits/<id>.jpg`.

**The ready-made characters** have twelve outfits each (`web/characters.json`: `look`, and in `others` what is different; `web/looks.js`). At the door each of the three is dealt one, by chance but the same again in this browser, and the tile shows exactly that; what one gets is an ordinary look from then on. Characters of before still have the first outfit: while their player is away everybody sees them in one that follows from their number, the same on every page; with their player there they are as they were chosen. Whoever has a photo or any colour of their own is never touched. New outfit: a line in `others`, then `tools/portraits_list.py > LIST`, `--shots LIST DIR --size 640 800` and `tools/portraits.py DIR 70`, which writes `web/portraits/man7.jpg` and so on (of 36 pictures a visitor loads three). `web/test/looks.mjs` looks after it.

**The ready-made characters** have twelve outfits each (`web/characters.json`: `look`, and in `others` what is different; `web/looks.js`). At the door each of the three is dealt one, by chance but the same again in this browser, and the tile shows exactly that; what one gets is an ordinary look from then on. Characters of before still have the first outfit: while their player is away everybody sees them in one that follows from their number, the same on every page; with their player there they are as they were chosen. Whoever has a photo or any colour of their own is never touched. New outfit: a line in `others`, then `tools/portraits_list.py > LIST`, `--shots LIST DIR --size 640 800` and `tools/portraits.py DIR 70`, which writes `web/portraits/man7.jpg` and so on (of 36 pictures a visitor loads three). `web/test/looks.mjs` looks after it.

A *face* is made from the photograph on the player's own device; the photograph itself never leaves it. File: `"FACE"`, u8 version 1, u8 body it was made for, u16 0, u32 length of the picture (little endian), a JPEG of 512 x 512 over a window of that body's head picture (its corner at u .29, v .18, its side .64 of the whole: FACE_U, FACE_V, FACE_S in src/person.h, so that all of its points are spent on the face), then 48 x 48 x 3 signed bytes: how far each place of the head is moved (x ahead, y left, z up; 127 = 3 cm), over the same window, 0 where nothing changes. The colours are those of the skin itself, without light; the first 24 x 24 points, which no head shows, hold the colour of the iris. About 40 to 100 KB, at most 160, and at most 24 scans.

In its place somebody can have a whole *head* of their own: `"HEAD"`, u8 version 2, u8 body, and parts for the shape, the skin, hair, beard and glasses, at most 512 KB (usually about 390, with full beard and glasses 470). The file is described to the byte in [OWNHEADS.md](OWNHEADS.md), `web/ownhead/file.js` reads and writes it. It is sent, kept, fetched and deleted like a face and stands in the same place (`face`, `/api/face/...`); one character can change from the one to the other, and which of the two it is only the first five bytes say. The server unpacks every part that it knows and refuses the file when one of them is not right; parts that it does not know, and whatever lies between or behind the parts, it leaves out, and writes the file anew without them. So `look.face` names the file as the server keeps it, not always the one that was sent, and a part that only a new page knows needs a new server before others see it. A page or program from before that only knows `"FACE"` refuses the file (`decodeFace` throws) and shows the person as `look` describes them, so `look` has to be whole with a head as well.

With a whole head comes a *light copy* of it (`lite`, at most 50 KB, mostly 40; [OWNHEADS.md](OWNHEADS.md), "The light head"): what is seen of somebody some metres off. The page makes it on the player's own device when they enter or save, waits three seconds for it at most and goes without it otherwise. The server looks through it like the head (`checkLite` in server/src/head.js), keeps it in the same row as the head (table `faces`, columns `lite` and `liteHash`), so that neither can go without the other, and says in the look which one there is (`lite`: its hash; only the server says so). A wrong one is left out, and its owner comes in without. It comes, changes and goes together with the head in one step: with a new head, an old face, `face: null`, the deletion of the character by themselves, by the owner or by the yearly clearing. It goes out of the caches in the same step too, but for the yearly clearing, where copies in them run out within some six minutes, and but for a change made by the server from before, should it ever run again: that one clears only the address of the head, and Cloudflare's cache (which does nothing on workers.dev) keeps the light one for five minutes at most. Others fetch it first, and the whole head only when the engine asks for it (`heads_near`, nearer than six metres). Who has none, everybody of before, is shown by the whole head as ever; pages and servers of before know nothing of it and go on.

web/avatar.js: `makeAvatar(file, {body, onProgress(0..1, words), onFound(canvas: the head in the photograph)}) -> {look, face: Uint8Array, preview: canvas}` (it may choose another body of the same kind than `body`; throws an Error with words for the player), `portrait(canvas, look, face|null, {body: true for the whole figure, near: true for the head alone}) -> {stop(), set(look, face)}`, `still(look, face, {width, height, yaw, body}) -> canvas`, `decodeFace(bytes) -> Promise of {body, rgba, shape}` for on_face. For an own picture without the 17 MB that look at photographs, web/portrait.js alone has the last three. Beside them: web/faces.json (tools/person/landmarks.py), web/bodies/ (tools/person/web_bodies.py) and web/vision/ (tools/fetch_vision.sh); the last two are made by tools/web_build.sh and not kept in git. In JSON it is sent as plain base64 of the whole file.

## HTTP (JSON unless said otherwise; errors are {"error": "words for the player"})

    POST   /api/join            {name, school, look, face?: base64, lite?: base64, once?: 16 to 64 hex digits}  -> 201 {token, person}      asked again within an hour with the same `once` (the answer got lost): the same person, no second one
    GET    /api/me              Bearer token -> {person}      401 when there is no such account
    PUT    /api/me              any of {name, school, look, face|null, and with a face: lite} -> {person}
    DELETE /api/me              {gone: id}; removes the character and everything stored about it
    POST   /api/pair            Bearer -> {code}    8 letters, once, ten minutes: the same account on another device
    POST   /api/pair/claim      {code} -> {token, person}
    GET    /api/face/<id>/<face>   bytes; a browser may keep them for a day. After a deletion or a change the old one is a 404 at once (within five minutes if it was asked for in another place of Cloudflare)
    GET    /api/lite/<id>/<lite>   the light copy of a whole head, in the same way
    GET    /api/world           {online: how many are here, all: how many characters there are, lite: 1 where light copies of heads are taken, closed?: what the owner has closed for now, any of "join", "chat", "voice", "photos"}    up to 5 s old. Names, places and faces only go to those who have a character themselves ("hi")
    GET    /api/people          Bearer ADMIN_KEY -> {online, people: [person...]}, the same as in "hi"
    DELETE /api/person/<id>     Bearer ADMIN_KEY
    GET    /api/brake           Bearer ADMIN_KEY -> {join, chat, voice, photos: "open"|"closed"}; POST with any of them changes it (docs/HOSTING.md, "On the day")
    POST   /api/hook            Bearer ADMIN_KEY -> {sent, why?}: a trial message to REPORT_HOOK
    POST   /api/check           how it ran on a device, or what went wrong there (see below) -> 201 {ok: true}
    GET    /api/checks          Bearer ADMIN_KEY -> {checks: [...], faults: [...]}, the newest first, at most 5000 of each
    GET    /api/ws              WebSocket

Every other GET of the server is one of the big files (docs/HOSTING.md): any page may read it, browsers keep it for good, and 404 means that it belonged to a version that is gone. A refusal without `error` in it does not come from this server but from what stands before it (Cloudflare, when the free requests of a day are used up): the page takes it as "cannot be reached" and lets the player in alone.

Status: 400 something in it is wrong, 401 no such account, 403 a page or key that may not, 404, 413 too large, 429 too often (Retry-After: seconds), 503 full or not reachable. One address gets 429 for more than 1500 questions at once and 25 a second after that. Anything may stand before `/api/`, so the server can also live at anish.bio/columbia/api/.

## WebSocket

Client: first message `{"t":"hello","token":...,"seat":"any 16 characters that are this window's","again":true when the page connects again by itself}`. `again` from another `seat` than the one that is in the world now gets "elsewhere": a laptop that wakes up does not throw out the telephone. Server: `{"t":"hi","you":person,"now":unix,"people":[person...]}` or `{"t":"no","why":"account"|"full","error":"words for the player"}` and closes ("account": the token is not valid any more, show the menu). `people`: everybody else who is online and the 1500 others who left last.
Then server: `{"t":"in","p":person}` somebody came online (or is new), `{"t":"out","p":person}` logged out, `{"t":"look","p":person}` changed, `{"t":"gone","id":n}` deleted, `{"t":"pong","c":number sent,"now":unix}`, `{"t":"bye","why":"elsewhere"}` the same account came in from another window; `why` is "deleted" when the account was removed and "silent", "flood" or "nonsense" when the server gave up on the client. Only after "elsewhere", "deleted" and "account" should the page not connect again by itself.
A socket that has not said hello within 30 seconds is closed at the next look (every `BEAT`, half a minute), whatever else it sends: a slow machine that is still at its first pictures comes to it late; so is one that sends a message of more than 64 KB. One address may have 150 such sockets waiting and opens 600 at once, then three a second (429); one account may say hello 20 times, then every 3 s ("flood"). The last tenth of the places is not given to addresses that already have half of all.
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

`age`: tenths of a second since it began. `hands`: lower half the pose (0 none, 1 wave, 2 point, 3 clap, 4 come here, 5 a hand held up for a high five, 6 sits on steps, 7 leans back there, 8 thumbs up, 9 shrug, 10 cheer, 11 bow, 12 holds a telephone before the eyes, 13 at arm's length and looking back, 14 has set a door going and holds it open (told once its leaf moves: the others see it open then and not before; it is no pose, and a gesture goes before it after the first half second), 15 drinks from what is in the hand; from 8 on only to a server that says `"out":1`), upper half what is held (numbers below). A thing goes by its place: a, b, c are x, y, z + 900 metres in steps of 1800 / 65536 (2.7 cm), so that two versions of the campus agree by themselves; for what stands still the nearest of its kind within 30 cm is meant. Whoever comes in is told of everything that is not at rest.

| kind | state | |
|---|---|---|
| 1 a seat | 1 mine, 0 free | One each, within 4 m of where one is and half a metre from any other that is taken, also by people on old pages, who are seen to sit. Everybody hears `1` with who has it. Who came second hears alone, for the place they asked for, whose it is (`who` 0: too far, or too often) and steps back before they have sat down. Free at 0, at log-out, when they are more than 2 m away from it, or when they were seen seated and are not any more |
| 2 the button beside a door | 1 | Only those in `server/src/things.js`, from within 4 m. Holds for 10 s |
| 3 a person | 1 I hold up a hand to them, 0 not any more | a + 65536 b is their id. They alone are told. If they answer with the same within 5 s, everybody hears state 2 with both |

At most 5 uses at once and one a second after that. `{"t":"find","on":true|false}`: whether others may read in the list of people where I am (also `find` in the hello; a person in "hi", "in" and "out" has `"find":true` only while it is so, others hear `{"t":"find","id":n,"on":...}`). Who has a page of before was never asked and is not shown.

### Numbers

Whoever builds a thing takes its number from here and writes new ones in. Messages, first byte: 1 and 2 who is where, 3 hands, 4 uses, 5 what is out, 6 washed squares (not built), 7 voice; 8 upwards is free.

| In the hand (upper half of `hands`) | | What is out (message 5) | |
|---|---|---|---|
| 1 the drone's control | 2 skateboard under the arm | 1 drone | 2 skateboard |
| 3 pogo stick | 4 lance of the washer | 3 pogo stick | 4 bicycle |
| 5 snowball | 6 a pad, 7 a laptop: on the table before who sits there | 5 to 15 free | |
| 8 cup | 9 camera | | |
| 10 book | 11 umbrella | | |
| 12 a tray with a meal | 13 one with a sandwich: carried, or on the table before who sits there | | |
| 14, 15 free | | | |

A page sends something in the hand only to a server that says `"out":1`; one of before throws out who does.

### What is out

What flies or rolls beside its owner (`src/out.h`, `server/src/out.js`). The page says `"out":1` in its hello, the server in its "hi"; without both nothing of it is sent. All little-endian:

    client  u8 5, u8 kind, u8 state, u8 speed, u16 yaw, i16 pitch, i16 roll, u16 0, f32 x, f32 y, f32 z       24 bytes; kind 0: put away
    server  u8 5, u8 0, u16 n, then n times: u32 id, u8 kind, u8 state, u8 speed, u8 0, u16 yaw, i16 pitch, i16 roll, u16 0, f32 x, f32 y, f32 z       28 each

`speed` in tenths of a metre a second. Angles in 65536ths of a turn: yaw as in message 1, pitch nose up, roll right side down. `state` belongs to the kind. One thing each. At most ten a second while it moves (fewer in a crowd), one every two seconds while it stands; what is not heard of for six seconds is gone. It has a measure of its own beside that of walking. The server passes it to pages within 250 m of it, takes none farther than 300 m from its owner, keeps nothing, and does not know the kinds: a new one needs nothing there. When the owner leaves, everybody hears kind 0.

### Washed squares (agreed, not built)

Fine stripes are only for oneself. A square of 2 x 2 m that somebody has washed for the most part is clean for everybody until 4 in the morning New York time (the true clock, not the hour of the campus). Word in hello and "hi": `"wash":1`.

    client  u8 6, u8 face, i16 i, i16 j, i16 k                                      this square is clean
    server  u8 6, u8 whole, u16 n, then n times: u8 face, u8 0, i16 i, i16 j, i16 k       whole 1: this is all there is, 0: these too

i, j, k are x, y, z divided by 2 m and rounded down, so every page has the same squares; `face` is the nearest axis in which the surface looks: 0 up, 1 +x, 2 -x, 3 +y, 4 -y. The server takes a square only from within 8 m, at most one in 20 seconds and 30 an hour from each player, and refuses silently. Table `clean (face, i, j, k)`, one row a square, nobody's name in it, at most 20,000, emptied at 4.

## Chat

Everybody can write to everybody, or to one. `web/say.js` knows what a line in the bar means, `web/chat.js` is the bar and what stands over it, `server/src/chat.js` passes the lines on, `server/src/words.js` judges them first. JSON over the same WebSocket. **Only between pages and servers that both know of it**: the page says `"chat":1` in its hello (0: switched off in the list of people), the server `"chat":1` in its "hi". Without the first a page is sent nothing of this, without the second the page offers no bar.

    client  {"t":"say","text":...}                    to everybody
    client  {"t":"dm","to":id,"text":...}             to one. Names are looked up in the page, for only the page can ask which of two is meant
    client  {"t":"chat","on":true|false}
    server  {"t":"past","lines":[{id,who,name,school,text,m?}]}      after "hi" and after "on": the last 50 of the last hour
    server  {"t":"line","id":n,"who":id,"text":...,"m"?}              to all who have the chat on, the sender too. n: the ms at which it was said, and its number
    server  {"t":"dm","who":id,"text":...,"m"?}                       to the one; the sender gets the same with "to" in place of "who"
    server  {"t":"told","why":...,"words":"for the player","until"?:unix}      only to the sender: it was not sent. why: slur, threat, hushed, long, often, twice, link, away, off, new (a character less than a minute old cannot write yet); "free": may write again; "closed", "open": the owner has closed chat for everybody, or opened it again
    server  {"t":"unsay","id":n} or {"t":"unsay","who":id}            take this line away, or all public ones of this person

**No line vanishes without a word.** The page gives each line a name, `"n":"8 to 16 of a-z0-9"`, and it counts as sent only when the server has answered it: `line`, `dm` with `to`, or `told`, each with the same `n`. Until then it stands there paler. Lines go one after the other, so what was written first comes first. Without an answer for 6 s the page asks whether anybody is there, and connects anew if not. Back within a minute, it sends the line once more with `"again":true`; otherwise it says "Not sent: the others cannot be reached." The server knows the last ten names of each person for two minutes and gives the same answer again. After it has slept or begun anew, it finds public lines by their `n` in the table; a private line is written down nowhere, so the page of whoever gets it recognises it by its `n`. An offence that was already counted is not counted twice.

`m`: places of swear words in `text`, [[from, to], ...] in UTF-16 units. Swearing is not stopped; the page covers it unless the player has switched that off. **Text comes from strangers: it is only ever put in with textContent, and links stay text.**

**Nothing meant for one goes to all.** Opened with "/" the bar is empty, and many think the slash is there already. So a line that begins with "/" and is no command, or with `dm`, `pm`, `msg`, is never sent to everybody; where it could be either (`w Mei ...`, `tell Mei ...` after "/") the page asks. While one types the bar says who will read the line. An answer with `/r` goes to whoever it was begun for, even when somebody else writes meanwhile. `server/test/say.test.mjs` has the cases.

**What is stopped** (`server/test/words.test.mjs`): slurs in their disguises, threats, and telling somebody to harm themselves; also in private lines, in names that are new or changed, and in pieces over several lines of at most 12 characters within a minute. It is a list and rules, no understanding: somebody who tries for long enough gets something through, and that is what Mute, Report and the owner's tools are for. The lists stand in rot13. The first time the sender is told why; again within ten minutes they are silent for one minute, then ten, then a day. Who has been silent once goes on from the last step for a week. The server gives a silenced player's page a mark, `{"t":"mark","mark":32 hex digits}`. The page keeps it and sends it along with `POST /api/join` (`mark`), and the silence and its step go over to the new character. Whoever empties the store of the browser gets round that; nothing goes by the address, because a whole dormitory shares one. A new character cannot write in its first minute.

At most 200 characters, 5 lines in 10 seconds, the same line again only after ten minutes, one line with a link a minute.

    POST   /api/report           Bearer {who, about: "line"|"private"|"name"|"face"|"voice", line?: number, words?: [{mine, text}, at most 20]} -> 201      5 at once, then one every five minutes
    GET    /api/reports          Bearer ADMIN_KEY -> {reports: [{id, at, about, who: {id, name, school, face}, by: {id, name}, line?, lines?, theirs?}]}
    DELETE /api/reports[/<id>]   Bearer ADMIN_KEY
    GET    /api/lines            Bearer ADMIN_KEY: the public lines of the last hour; DELETE /api/lines/<id> takes one away everywhere
    POST   /api/silence/<id>     Bearer ADMIN_KEY {minutes: 1 to 525600, a day if missing}; DELETE takes it back

`lines` in a report are written by the server. `theirs`, a private conversation, is what the reporter's page sent: the server has nothing to compare it with, so it can be made up.

What is kept: public lines 59 minutes, private ones nowhere, not in a log either; of a mark only its SHA-256, for a week after the silence is over; reports 30 days, also when one of the two deletes the character; steps of silence a week. Cloudflare's own history of the database, for restoring it, reaches back 30 days. Whom one has muted is only on one's own device.

`(cd server && npm ci); NODE_PATH=$(npm root -g) node web/test/chat.mjs` tries it with the real server and dev/mock.js for the engine, also with a page and a server of before.

## Voice

Whoever stands near is heard. Off until a player turns it on, at every visit, hearing as well as speaking. `web/mic.js` is the button at the top right, what it explains, and the key V; `web/voice.js`, `web/voice-codec.js` and `web/voice-worklet.js` are fetched only when somebody turns it on; `server/src/voice.js` decides who hears whom; `web/packet.js` is the form of a message, one file for page and server. Everything goes through the server, so that nobody learns another player's internet address. **Nothing is recorded**: there is no place in the server where a sound could be kept.

**Only between pages and servers that both know of it**: the server says `"voice":1` in its "hi" (not with `VOICE = "0"` in `wrangler.toml`, which takes the button from every page). The page says nothing of it until the player has turned it on, and until then it is sent nothing.

    client  {"t":"voice","on":true,"mute":[ids],"all"?:true}      voice is on, and of these nothing is to be passed on; `all`: of nobody. Said again whenever it changes. At most 250, those who are here now
    client  {"t":"voice","on":false}
    client  u8 7, u8 flags, u16 number, u8 n, then n times: u16 length, a packet of Opus
    server  the same with u32 who behind the number                to everybody who is to hear it, never to the speaker
    server  {"t":"voices","ids":[...]}                             after "on": who else has it on; then {"t":"voiced","id":n,"on":true|false}
    server  {"t":"voice","why":...,"words"?:"for the player","until"?:unix}      hushed, reported, new, busy, day, closed (by the owner, for everybody): you are not heard at the moment, stop sending; "free": you are again; "again": say once more whom you have muted

7 is the number of these messages ("Numbers": 5 is what is out, 6 washed squares). Flags: 1 the first of a stretch, 2 the last. Number: one more with each message, so that a gap can be seen. At most 60 ms and 600 bytes in one message, one channel, packets put together as RFC 6716 says (`opusTime`): anything else is dropped, counted, and after twenty of them the connection ends. What lies inside a packet only a decoder can tell; the page's gets along with anything, and leaves whoever sends it nonsense alone for a minute.

**The server passes a message on** to whoever has voice on, is within 25 m by the places that the server itself knows, has not muted the speaker, and has the speaker among the six nearest who are speaking. After a sleep it knows again who has voice on, but not whom they have muted (that is never written down); it then passes nothing on to a page until the page has said it again.

**The page sends nothing** while nobody speaks (from half a second of silence on) and while nobody with voice on is within 28 m. V held, or the microphone left open and V to close and open it, or only listening; on telephones a button to hold or to tap. A held key ends with the chat, the list, any menu, another window; an open microphone rests while the page is hidden, for its sign could not be seen. Whenever the microphone is open the button is yellow and says so; sign and microphone follow from the same line of code (`open` in web/mic.js). In the native program, and only there, V is the weather.

**How it sounds.** 48 kHz, 24 kbit/s, 60 ms in a packet. Between the arrival of a piece and the ear lie 80 to 200 ms, more where pieces come late, less again when they do not (`Ear`). The page hears the net between its pictures, so where it makes fewer than some 14 a second the pieces come in lots, and it may wait up to 350 ms there, until it is quicker again. Encoder and decoder run in a Worker with ways of their own to the worklets (`web/voice-codec.js`), for in the page their answers come only between two pictures, about one for each, and the decoder falls seconds behind. A page busy with its first pictures hears of the Worker late: after four seconds it begins by itself, and hands over when the answer comes. (Until 28 December it kept the work for the whole visit then: of 2620 pieces it made 106 into sound at 1.6 pictures a second, now 1344 of 1375.) Holes in nine seconds of speech at 60, 100 and 200 ms of work a picture: 0, 0 and 2, and 2, 12 and 20 without the Worker, which is how it goes on where a Worker has no Opus or dies. From the direction of the speaker's head (HRTF), clear up to 4 m, nothing at 25 (`level`). The engine says where that is and what stands between, some rays four times a second for each speaker:

**A page that stands still.** Microphone and coder run on, but what they make goes out through the page, in lots; of a lot the server takes 40 pieces at once, and the ear plays the newest half second. So it is the page of who *speaks* that has to keep going. Measured with the real server and real Opus, loudness that was told to the lips, a minute each:

| The page of who speaks stands still for | told to its own engine | told to who listens |
|---|---|---|
| never | 2319 | 2315 |
| .3 s at a time | 2329 | 2351 |
| 1 s | 2353 | 974 |
| 3 s | 2349 | 555 |
| 10 s | 2330 | 364, at the end 2 of a hundred |

Of that page three pictures a second lose nothing; below one a second the voice goes to pieces, and the lips with it. Nobody is cut off for it.

**How they stand and sit.** `src/stand.*` deals it, from the number, the shared clock and who is near, so nothing is sent. Who stands does it in eight ways and changes after 22 to 56 s; who sits in four, after 40 to 90 s: on benches and chairs hands in the lap, on the thighs, one beside them on the seat, one leg over the other; on steps on the thighs, one beside them, round the knees, and the telephone in both hands for who has neither moved nor looked about for 90 s. Nobody stands as somebody within three metres does, or sits as the neighbour does, and from one way to the next it goes through the plain one. Who holds something, waves or leans back keeps to the plain one. Steps differ, so a hand that would go into a thigh there is lifted onto it (`offThighs` in src/gesture.cpp).

**And the page of who listens.** While it draws the ear plays on, runs dry and says so: where a picture takes long that is always the last word before the next. By the last word alone the mouth of who spoke for 72 % of the time was open in 72, 72, 71, 40 and 2 % of the pictures, at 16, 100, 200, 480 and 1000 ms a picture; by the loudest since the last picture (`Told` in `src/online.h`) in 68, 74, 75, 78 and 79 %.

    const float* on_voice(int id, float loud)      metres to the right, up and ahead of the player's own head as the camera looks, distance, what stands between (0 nothing, .4 round a corner, .7 a wall or a shut door, 1 more than that, -1 nobody of that number is here); then the answer of the room: seconds until it is gone, strength, Hz, how much roof (0 to 1). id 0: the player's own voice

`loud`, 0 to 1, is how loud they speak at that moment. **For lips:** `gOthers.speaks(id, nowSeconds())` in `src/online.h` gives it back, 0 while they are silent and always 0 for who has logged out; id 0 is the player. What the faces use is told more often, some 45 times a second for each who speaks, straight from the worklet that plays it:

    void on_lips(int id, float loud, float low, float mid, float high)      as loud as `on_voice`; then how much of it lies below 500 Hz, up to 2 kHz and above (after a pre-emphasis, together as loud as the sound). id 0: the player's own voice, while the microphone sends

`src/life.cpp` makes an opening of the jaw and round lips of it, and also lets everybody blink and look about; the page only passes numbers on. The lips are told 20 to 60 ms before the sound leaves the loudspeaker, and take about that long to follow (`--only lips`). The campus itself goes down by up to 5 dB while somebody near speaks (`soundVoice`).

**Safety.** Mute is the same as in the chat, and works for both. Whoever is silenced there is here too, and a character less than a minute old cannot speak. A report with `"about":"voice"` holds `who` and `by` (names), when, `heard` (when the reporter was last sent that voice, null if never) and `near` (who stood within 25 m). Three different people within an hour, each of whom was really sent that voice in the last ten minutes or so and whose character was at least ten minutes old when they reported, take it away for an hour; that goes over to the next character of the same browser, as silence in the chat does. `DELETE /api/silence/<id>` gives it back. Characters that are known to come from one browser count as one; the server knows that only of a browser that carries a mark because somebody in it was silenced, and goes by no address, because a dormitory shares one. Three people who agree to it can do that to somebody who has done nothing: that is the price of acting without a recording, and why it lasts an hour only.

    GET    /api/usage            Bearer ADMIN_KEY -> {limit, days: [{day, requests, spoken, hours}]}      what the days have used, by the server's own count; spoken: messages with sound, hours: of speech

**Browsers.** Both directions need WebCodecs with Opus: Chrome and Edge from 94 on, Firefox from 130 on (not on Android), Safari from 26 on, by Mozilla's tables. Elsewhere the button says that it cannot be done, or offers listening only.

`node web/test/voice.mjs` tries it with the real server in Chromium and a made-up voice for a microphone (`--only talk|both|sound|lips|line|quiet|slow|time`), `server/test/voice.test.mjs` the server, `server/test/ears.test.mjs` the buffer, `server/test/voices-now.mjs` how many may speak, `tests/hear.txt` real walls and doors, `web/test/live-voice.mjs DIR` the built page with the real engine.

## Logged out

Where such a character is follows from its id, the place and time it was left at and the clock alone, so that every browser shows the same without the server sending anything: time is cut into slots of ten minutes, which begin at another moment for everybody (hash(id)); every slot belongs to another place of the campus (Low Plaza, College Walk, South Lawn, Butler, Uris, Avery, Revson Plaza ...) and has five legs, one of 200 seconds to get there and four of 100 seconds about there. For each leg hash(id, leg) names a stop on the paths there (nav.bin); it walks from stop to stop at 1.2 to 1.5 m/s and spends the rest of the leg standing, looking about, or with its telephone. The first leg starts from where the player left. `src/stroll.cpp` is the function; `ONLINETEST=1 ./build/morningside` checks it.

## Passers-by

The campus online has people of its own beside the players: `src/timetable.*` says who, `src/people_clock.cpp` puts them there, and from then on they are the passers-by of the native program (`src/people.cpp`, `src/person.*`). They carry no name; "NPC" stands only over characters of players who have logged out. The switch is "Passers-by" in the menu (Graphics), on at the start but for telephones; off means that nothing of it is read, worked out or drawn.

**Everybody meets the same ones, and nothing is sent.** Time is cut into rounds of twenty minutes that begin at another moment for each of 2640 places in a list (by eye 800 of them only for Broadway and 200 for Amsterdam Avenue, more of these in the evening, 170 for ways through College Walk, 120 for friends who meet and stand together where people do meet: `MEET` in src/timetable.cpp) and for every seat. Place and round are the dice: from which door, to which, whether they stand about or sit on the way, with how many friends, how fast, what they wear. Whether a place is taken in a round goes by the hour, day of the week, season and weather of the shared day (`People::crowd`). They walk by the true clock; only how many are out goes by the campus's day, which may be over in half an hour: the mean of five minutes round their setting out, never less than a dozen or two. Weekends, holidays and the summer thin the campus natively down to a fifth; online to no less than two fifths of a working day in term at the same hour, from 8 in the morning to 11 at night, or somebody who comes in on a Sunday at Christmas would take the place for broken (`least` of `People::crowd`). So an evening empties the campus by people who walk home. Who sits gets up one after the other when it gets dark or rains, umbrellas go up within half a minute, and nobody changes clothes on the way (`Folk::warm`). So who, where from, where to and when follow from the clock and the map alone. On the way each page walks them by itself, a little faster or slower so that they keep to their time. **What may differ from one player to another:** a step to the side, a wait at a kerb (the lights go by the shared clock, `trafficLights`, but the cars do not), who goes on to another door because somebody is looking at theirs, friends who lost each other. Who has chosen a day of their own has people of their own; and while one visitor has the long day and another the short one (`?day=`), each sees as many people as belong to the hour of theirs (`peopleSky` in src/main.cpp).

**How many.** `crowd`, `reach` and `folk` in src/quality.h: the part of the timetable that is shown, how far off, and how many are drawn at most. A weaker device shows some of the same people, never others: everybody has a number between 0 and 1, and those below the part are there. Where the timetable has more people round the player than the tier draws, half of what is drawn are people who walk by, those first whose way comes nearest to the player, and half people who stand and sit, the nearest first (`People::clockPart`); by the whole way and not by where somebody is just now, so that nobody has to appear half way. A device with time to spare for two minutes may go beyond its number, to 88 (`gFolkMore`, src/hold.cpp), and gives these up first when it gets tight. More cannot be: 126 people are drawn at most, players and passers-by together, and in a full view there are up to 1.4 times as many as on the average. The lowest tier takes an equal part of all. That goes by the place and the hour and not by the view, so that two players beside each other, with devices of one kind, have the same ones. The whole timetable is as full as the film of October 2023 ("As filmed" natively). src/hold.cpp takes some away through the same numbers, the farthest first, and gives them back at a quarter of that speed. Whoever comes or goes does so behind the camera, behind a wall or at the edge of the reach, never in plain sight; who talks to somebody within 30 m ends the talk first, and nobody within 9 m is taken away. The start does not wait for them: who is about is worked out while the page waits for something else (programs that are made, a name that is typed), and they may stand there in the first second after one comes in, jumps to another place, puts the switch on or comes back to a hidden page, and for two seconds more beyond 40 m; afterwards they come out of sight only. The map and the seats are read behind the loading screen, wanted or not. Into a door one goes unless somebody looks at it from less than 35 m, as natively.

**Seats.** No player gets a seat on which the timetable has somebody just now (`People::seatDue`), and no passer-by sits down where a player sits or has been promised the seat (`People::keeps`, for whoever keeps the seats). They stand up for nobody.

**Work.** Ways are looked for in slices (`WaySearch`), counted in units and limited by the clock, because a browser has one thread for this and the picture. They go round the player, the other players and those who have logged out (`People::others`), and a player who walks into one of them is led round (`People::push`). That holds within 80 m of the player whose page it is; farther off nobody makes room for anybody, natively neither, and now and then somebody passes through somebody there. The tests count within 75 m.

**Standing together.** The timetable says where friends stand and which way round, so that all see the group at the same spot. Who has to make room for a player, or for the character of one who has left, goes back when nobody is near the place any more (`People::clockBack`); who stands alone walks on when a group gathers there. After a halt of the page the walkers go on from where the clock has them by then (`People::clockCatch`).

**Red lights.** The lights go by the shared clock, so the timetable knows how long somebody will stand at a kerb (`kerbWait`, `walkWait`) and has them wait there; nobody steps off before it does, though there may just be time. With a flat eighteen seconds for every light whoever had walked there on one page was up to a minute behind, and on the page of somebody who had just come in they were on time. On a green light people go when a car that turns can still stop. Only the way to a seat has the flat eighteen seconds still, for there the hour of sitting down is given.

**Between two lectures.** For some two minutes 320 more places of the timetable (`STREAM`) lead from door to door over College Walk and the plaza, each timed to be on the Walk in those two minutes; and up to four fifths of those who are drawn are people who walk, else half. At other times these places are empty. Eight places are a bunch: they leave by the same door within half a minute, spread over the width of the open plaza (`lane`), often in twos and threes, seven in ten with a bag, and are shown or left out together. On the day of half an hour only the changes at 11:25 and 17:25 count, for with all seven there would be no end of it; on a long day all seven, for seven minutes each. The number drawn stays what the tier allows. In a stream all of them are on one side of the player: how full the fullest direction is, now and in forty seconds, is counted too, and fewer are there when it would be more than can be drawn at once (`room` in People::clockStep). `STREAM=1` with the test below counts who walks near by, for somebody who has just come and for somebody who has stood there; `EARNED=1` as on a device that has earned more people; `people shared UNIX` in a list of pictures shows such a moment; `folk.mjs --rush` says what it costs in the page.

**Voice.** They never speak, and voice by nearness knows nothing of them: it asks only for players (`Others::hear`).

**Tests.** `CLOCK=UNIX [AT=day,hour,weather] build/morningside --cooked DIR --tex 128 --crowd OUT.ppm` lets two programs that begin four minutes apart at two places run for seven minutes and says how far apart they have the same people, who came, went or jumped in plain sight (`FROM=x,y`: seen from there), and then what `--crowd` counts. With `FASTDAY=2` one program goes through the whole day of half an hour from that moment on instead: how many are there each minute, how many came or went away from doors in sight, whether there is a wave. `people clock UNIX` in a list for `--shots` shows them in pictures, `count` behind a view what they give the card. `node web/test/folk.mjs` measures them in Chromium, with `--two` it compares two visitors (`--who`: who is how far apart, and who stands how far from their place), also after three seconds in which the page stood still, with `--bump` people are run into, and characters whose players have left meet them; `--first`: who comes and goes in sight, and whether whoever is there is drawn; `--hold` and `--earn`: fewer on a slow machine, more on a fast one. `VIEWS=1` beside `CLOCK=` counts who walks within 30 m at seven crowded places. `ONLINETEST=1` checks that a way is the same however it is sliced.

    const char* web_people()        for tests: how many, how far off their time, what it costs
    const float* web_folk()         n, then n times: number less 16 million (a float holds it so), x, y, z, what they do (Folk::Act)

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
    on_head(int id /* 0: mine */, const uint8_t* file, int n)      a whole head of their own, "HEAD" 2 of docs/OWNHEADS.md; n 0: none any more. Takes the place of on_face for that person
    head_cooked(int place, const uint8_t* p, int n)      the answer of web/headworker.js, see web/headcook.js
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
    const float* on_voice(int id, float loud)               somebody speaks: see "Voice"
    on_lips(int id, float loud, float low, float mid, float high)   the lips of who speaks: see "Voice"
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

What need not be there for the first picture (the programs for single classes of materials, src/warm.cpp, and the blocks of `Cook::lates`) is made while somebody still types a name (`web_ahead`), or before the first picture if it has come already, .3 seconds at the longest (LINGER in src/main.cpp); grass comes first, then copies and skyline, and only then what one bumps into beyond 220 m, unless somebody stands there already (`Module.soon`); what is left follows bit by bit while one walks (`Cook::bits`). What needs no block of the world goes before all others: the shaders come with the engine (set `first`), and the programs are asked for as soon as they are there (`Cook::alone`). All files stand in one line (`Line` in web/loader.js): up to 16 at a time while fewer than 8 MB are under way, never fewer than 5, no halt between two sets; what computers of either detail need is begun while the trial still runs (`ahead`). Pictures become finished layers in the page's helpers, and the sheets of fine grain are made there (src/press_module.cpp, `web_press`; `press.wasm`, 27 kB); without that module the engine does it itself, as every other program does, with the same text and the same bytes: `web/test/layers.mjs` compares them, `web/test/texts.mjs` the text of all programs. `node web/test/first.mjs` prints the first seconds, second by second: pictures, the page's own work, what is sent to the card, unpacked, linked and drawn with for the first time.

Exported besides those above: `web_start(int w, int h, int tier)` and `int web_step()`, `int web_more()`, `int web_ahead(int calm)` (only for loader.js), `web_pose(float x, float y, float yawDeg)` puts the walker somewhere, `web_light(int)`, `web_sound()`.

What a tier means is in src/quality.h. The engine sizes the canvas by itself (its place on the page times devicePixelRatio, at most what the tier allows), holds 60 pictures a second with fewer pixels where the card is what is slow, with less detail where the page is (then every pixel stays, or comes back at once), at last with an even 30 and as much detail as fits there, and goes above its tier (full pixels, then the reach of the next tier) where there is time to spare (src/hold.cpp); it stops drawing in a hidden page. Two more functions, for a menu:

    void web_tier(int k)            another tier while one walks: programs and shadow maps are made anew, which takes some seconds; the world stays the one that was brought
    const char* web_status()        one line for a corner of the screen: tier, pixels, pictures a second, what has been left out to keep up

`without: ["EXT_color_buffer_float"]` in the object that createEngine is given makes the engine do without that extension, as a lesser telephone would.

The world is not made in the page: `morningside --cook DIR TIER` writes it down (src/cook.cpp), tools/web_build.sh does that for all tiers and tools/web_bundle.py packs it. Whoever adds something to the engine that is worked out from the finished world at the start has to name it to the Ark there, or it is missing in the browser. Squares of 64 m and packs of things are files of their own that the engine asks for when somebody gets near (src/nearby.cpp); `morningside --cooked DIR` starts from the same blocks in a window, to see just that.

## Few pixels: what is known

Fewer pixels are drawn than shown wherever the share of the lines is below 1 (Standard begins at .70, telephones at .62); `gather()` in shaders/taa.frag puts the shown picture together from several drawn ones. What was found on 26 December, so that nobody has to look for it again:

- **A regular screen of dark dots over sky and houses, more with every picture** (seen by a player at .25). Below half of the lines some shown pixels had no drawn one near enough: their weights came to less than the 1e-4 that the shader divides by at least. Since then nearness is measured in drawn pixels from there on (`uWide`, src/render.cpp). From .5 up nothing about a standing view was changed.
- **Never under .5 of the shown lines** at Standard and High, .4 on telephones, by hand neither (`hold::least`). Below that houses and crowns smear, without dots. What does not hold with the floor shows an even 30, then less detail. The pace is always a whole number of beats of the player's screen (`Auto::screen`, `hold::beat` finds it out of the turns the browser gives): 60 and 30 at 60 a second, 75 and 37.5 at 75, 100, 50 and 33 at 100, 120, 60, 40 and 30 at 120. More than some 100 a second only once every pixel and all detail are there, and nothing is ever left out for it; an even 40 or more comes before detail is left out. Only the last place of "Test this device" is drawn with less, on purpose.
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

Measured on 27 December with the processor instead of a graphics card and nothing really drawn, the first 20 s, first and second visit; before and after all of it, on the same machine:

| | over 50 ms | over 100 ms | over 150 ms |
|---|---|---|---|
| Standard | 36, 22 -> 22, 20 | 12, 10 -> 2, 3 | 5, 3 -> 1, 0 |
| High | 56, 58 -> 38, 36 | 14, 16 -> 3, 7 | 5, 6 -> 1, 1 |

All is there about a second later for that. A trace of the browser (Playwright's `startTracing`) names the longest that are left: without a graphics card the browser reads the whole canvas back for every picture (`GLES2::ReadPixels`) and waits until the card's process has worked off its queue, up to 295 ms. That is this kind of machine. Collecting garbage has no part in it.

**Pictures and their layers.** `loadLayers` expects a picture at least as large as the layer. The page brings the birds' pictures 512 wide (tools/web_bundle.py); layers of 1024 were made for them, and at Standard and High every bird had its feathers in the top quarter and black below, until 27 December. Whoever changes a size there changes it in the engine too (`WIDE`, src/birdbody.cpp).

## Every device

**Who comes in.** web/gate.js is asked first: a published page knows which details there is a world for (`TIERS` in web/config.js), and without the one of telephones it tells telephones and tablets that their version follows, and fetches nothing. Nobody is offered or given a detail that is not there.

**Telephones lie on their side, tablets as one likes.** On campus an upright telephone is covered by a request to turn it (web/sideways.js); what was open stays open, every finger is let go, sound and line go on, and turned it plays on at once. At the door, where one types, both ways are fine. While the campus loads the request stands over the progress. Android is asked for the full screen and to stay sideways within the tap on "Enter campus"; Safari has no such lock. The device is asked how it is held, not the window, or the keys on the screen would decide. Tried with `node web/test/sideways.mjs`.

**Which detail.** web/start.js decides, in this order: what the player has picked by hand (the list "Detail" in the panel of people, or `?tier=` in the address), what ran well the last time on this graphics card (remembered for 30 days), and otherwise `guessTier` (name of the graphics card, memory, kind of device) corrected by `trial` in web/tier.js. The trial draws three small loads for about half a second, before the world is fetched: a surface shader of the engine's kind, triangles of one or two pixels, and pictures of 16-bit numbers put together; the first 70 ms are thrown away because a card that saves power has to wake up. `decide` turns the three speeds into milliseconds for a frame of each tier and moves the guess by at most one tier, never above what a telephone, a tablet or a small memory can hold (`most`), and says with how many of the pixels to begin; src/hold.cpp gives more when there is room. Where the browser's clock is too blunt, something fails or the processor draws, the guess stands. `WEIGHT` in web/tier.js says how much heavier the engine is than the trial. It rests on two hints only (the times of tier 2 on one laptop, and tier 0 with the processor drawing): results that players send, `trial` beside the times of each place, are what it should be corrected with.

**Never the same death twice.** Telephones end a page that takes too much memory, without a word. web/tries.js writes into localStorage what is being tried and how far it came (`download`, `world`, `programs`, `picture`, `walk`), and strikes it out when the world has run for 20 seconds in sight. A note that nobody struck out, a lost graphics card or memory that ran out, and the next start takes one tier less (at the lightest: three quarters of the lines) and says so in one line. A telephone may try more again two weeks later. A computer may only have been full of other programs: it tries more after a day, if that fails too after three, then after two weeks; and whoever picks the detail by hand gets it at the next visit. Notes of the first version, of 25 and 26 December, do not count (`NOTES` in web/tries.js): it failed whatever the device could do. A note is no reason when its page is still open (Web Locks tell), was left on purpose (pagehide) or was hidden when it ended.

**It begins again by itself.** When the graphics card lets go of the campus, or memory runs out, while it loads or while one walks, the page loads itself again with less, goes in without another click, with the same character at the same place, and one line says what happens (web/app.js `afresh`, web/again.js: what has to live through that lies in sessionStorage). Who has typed something at the door keeps it: there it waits until Enter. A page that nobody sees waits until it is seen, and comes back with the same detail. At most twice in half an hour, then it stops, says what helps (closing other programs that use the graphics card) and offers "Try again". What the page notices: `webglcontextlost`; OUT_OF_MEMORY, which only `getError` tells and which is therefore asked for about once in 0.7 s while the world is put together, and where something large comes later; the engine stopping because the browser gives it no more memory; and an array that could not be made. Chrome and Edge let a page lose the card once: after the second time within two minutes they give it no WebGL until those are over, and loading again does not help. The page then waits for up to two and a half minutes and goes on by itself. There is no trial of the memory before the download: a card without room for it does not say so, the graphics process of the browser is ended, which is just what the trial would be there to avoid (measured with 2 GB asked for in a browser that had 1.5).

**Send error report**: a button below every message of a start that failed. It sends only when it is pressed, and the page shows exactly this before:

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
    void check_cost()               the third round, when the second is done: at each place the picture whole, then without one pass after the other; after each the page waits until the card has finished
    const float* check_costs()      0 not begun, 1 under way, 2 done; how far, in places; how many places; how many ways; whether the near depth is usually laid down first; then for each place the ms of each way in the middle, -1: not measured
    const char* check_way(int)      all, shadows, still, things, grass, shade, reflections, again (whole once more: how far the two are apart is how far the others can be trusted), light, panes, glass, smoothing, camera, depth (the near depth first, or not: the other way than usual), quarter (of the pixels)
    const char* check_place(int)    0 the whole way, then the places
    void check_head(file, bytes)    before check_start, a file of an own head (web/check.head, nobody's photograph: side A's invented head samira with hair grown by numbers, tools/person/own/testhair.py): behind the way the camera then stands before twenty people for 30 seconds, of whom none, eight and all wear it; three more places, which are shown and neither sent nor counted for the verdict
    const float* web_numbers()      pictures so far, tier, width and height shown, drawn, share of the lines, work left out, pictures a second it tries to hold, triangles and draws of the last picture with all its shadows, ms the page itself worked, 1 when it holds fewer pictures a second than it began with, beats a second of the screen
    void web_share(float)           start with this share of the lines; right after web_start

What is sent, and it must be exactly this (`v` 1 is what pages before 27 December send; the server takes both):

    {"v":1, "gpu":"name of the graphics card as WebGL tells it, at most 160 characters", "screen":[width, height, pixels for one of the page], "browser":"Safari 18 on iPhone", "tier":0..2, "drawn":[width, height],
     "lines":0..1, "left":0..7, "places":{"way":[average, middle, 95 %, 99 %], "avery":[...], "low":[...], "lawn":[...], "broadway":[...]} in ms, "load":seconds, "mb":download, "kept":true when most of it was in the browser already, "trial":[million pixels, million triangles, gigabytes a second] or null}

    {"v":2, all of the above, but each of "places" is [average, middle, 95 %, 99 %, ms the page worked, ms the card worked or null, share of the lines, work left out 0..3, pictures a second aimed at, draws, thousand triangles],
     "full":{"avery":[average, 95 %, ms the page worked, ms the card worked or null, draws, thousand triangles], "low":[...], "lawn":[...], "broadway":[...]}, "few":["low", average] (the slowest place with a quarter of the pixels) or null}
    "places" may have three more, all or none: "heads0", "heads8", "heads20":[average, middle, 95 %, 99 %], twenty people of whom so many wear heads of their own. A server that does not know v 2 yet refuses it (400); the page then sends the same as v 1.

    {"v":3, all of v 2, and what is not known is null:
     "start":{"index", "net" (the last byte needed before one enters), "programs" (done, or their time is up), "world" (all blocks and pictures put together), "enter" (pressed), "seen" (first picture), "grass", "skyline", "all" (everything there): seconds since the page asked for the campus; "long": ms of the longest step of the engine until "seen" (not the browser's
              long tasks, which Safari and Firefox do not tell); "fetched", "kept": MB from the net and out of the browser's store; "cores"} or null, from engine.stages of web/loader.js,
     "cost":{"avery":[ms of the whole picture, without shadows, still world, things, grass, shade, reflections, whole once more, without light, panes, glass, smoothing, camera, with the near depth the other way, with a quarter of the pixels], "low":[...], "lawn":[...], "broadway":[...]} or null: page and card one after the other, no pictures a second,
     "memory":{"heap", "used", "buffers", "textures", "most" in MB, "grows": how many times the engine's own memory grew}: the engine's own, then what was asked of the card (web/weigh.js counts it, only on this page; browser and driver take more), "can":{"half" (draws to 16-bit numbers only), "etc", "astc", "bc", "multi", "clock", "corner":0 no first corner, 1 there, 2 used, "size": largest texture, "layers": most layers of an array of them}, "beat": beats a second of the screen,
     "phone": 0 a computer, 1 a telephone or tablet, 2 a quick telephone, 3 a quick tablet, null where the page does not say, "even": share of the pictures of the whole way that came within 40 ms,
     "hour": which of the light programs draws at the end (0 the whole one, 1 without lamps, 2 without lamps and sun, 3 without a sun) and how many ms the longest picture took in which a shorter one came in, 0 while none has; on Windows the first is asked for only 120 seconds after the first picture, so a test says 0 there; null: an engine that does not tell,
     "loops": 1 where the shaders go round in loops (Direct3D), 0 where not, null: an engine that does not tell,
     "near", may be left out: of the things within 10 m of the way the share that stood there in the version made for that distance, in the mean, 0 to 1; null: nothing was looked at. The way begins once the far parts are there or 20 seconds are over, so a slow line shows here and a quick one says 1. A server that does not know it refuses, and the page then leaves it out}

A server that does not know v 3 is sent v 2, then v 1. At most 4 KB; from one address 20 at once, then one a minute. The server adds the day, keeps the newest 5000 and nothing about who sent it. To read them: `curl -H "Authorization: Bearer $ADMIN_KEY" https://.../api/checks`.

`node web/test/check.mjs` tries all of this in Chromium without the engine, by killing pages too.

**WebGPU instead of WebGL 2?** Not now. (1) *What it would save.* Measured on 26 December with the version for release 2, Chromium's profiler on the way of "Test this device", ms the page works for a picture at Avery, Low, Lawn, Broadway: Standard 9.2, 13.4, 12.1, 15.7, High 27.2, 29.8, 35.0, 33.2. The calls to WebGL are 0.8 to 1.1 ms of that at Standard (6 to 9 %) and 0.9 to 1.4 at High (3 to 4 %), for 725 to 1055 draws; all else is our own C++: lists and horizon 3.6 to 6.5 at Standard and 19 to 21 at High, pieces near by 0.9 to 1.9, interiors up to 6.4 while one is unpacked. Render bundles and indirect draws could take away most of that one millisecond and nothing of the rest. In WebGL 2 the largest part is had already: several draws in one call where the browser has `WEBGL_multi_draw`, copies out of a picture, one uniform buffer for each picture; sorting binds and uniforms could save some tenths. Choosing what to draw on the card (compute, indirect draws) would take over some of the lists, 3 to 6 ms here, at the price of writing the horizon and the choice anew; bounce light, shade and glare could be put together with fewer passes, which helps the card and not the page. Two things these numbers do not hold: the draws were only counted, not handed over, and what the browser does with the calls in its other process, where WebGPU also checks less, a profile of the page does not show; the machine has no graphics card, so the shares count and not the milliseconds. (2) *What it costs.* All drawing code; about a hundred shader files, a megabyte, by hand or translated to WGSL; tighter default limits (16 pictures and 16 samplers for each stage, 8 storage buffers, 128 MB for one of them, 256 MB for a buffer; more only where a device grants it) [1]; drawing many indirect draws with one call is not in the specification [1]; and WebGL 2 kept beside it, so everything is tested twice. On by default today: Chrome and its relatives on Mac, Windows (not on ARM) and ChromeOS since 113, on many Androids since 121, on Linux only for some cards; Safari 26 on macOS, iOS and iPadOS 26; Firefox on Windows since 141 and on Macs with Apple's chips since 145 to 147, not on Linux, Android or Macs with Intel [2]. (3) *Advice.* Later, and only if a real card shows that the browser's other process is what holds up; the test now says so ("the browser's own work" while the page's own ms are low). The same weeks bring more elsewhere: at High the horizon alone took half of the page's time (15 of 30 ms at Low); since it passes over what is too low to matter (src/occlude.cpp) and two smaller savings, the page needs 7.9 to 12.8 ms at Standard and 14.4 to 24.1 at High at the same four places, with the same pictures. Next come the lists that are left, the unpacking of interiors and the first seconds.

[1] The specification's source, https://github.com/gpuweb/gpuweb/blob/main/spec/index.bs, table of limits. [2] https://github.com/gpuweb/gpuweb/wiki/Implementation-Status, as of 2 October 2026. Both read on 26 December 2026.

## The day that everybody shares

In the short day a whole day goes round in half an hour, the same for everybody, from the server's clock alone; nothing is sent for it. Two functions in src/campusday.cpp, both from seconds since 1970, tell the two clocks apart:

**Which day a visitor sees** is one line in `web/config.js`, `SHORT_DAY`: since 27 December 2026 it is `true`: everybody has the short day. `false` gives back the day of before, New York's true hour with weather in lots of three hours (`slowMoment`), drawn by the shader lines of before; `?day=24` shows that one to one visitor alone, `?day=30` the short one. Two visitors with different days see each other as always, each in his own light.

| | what it is | what goes by it |
|---|---|---|
| `campusMoment(utc)` | the **campus's** day: the true date of New York, an hour that goes from 0 to 24 in 1800 seconds beginning with every true half hour, and the shared weather | sun, sky, lamps, windows, birds, how many people are out, bells |
| `trueMoment(utc)` | New York's **true** date and clock, summer time included | what is meant for people: "back at four in the morning" |

**The hours** are warped so that in every season 12 of the 30 minutes are dark (the sun more than six degrees down) and 18 light, and the way between six degrees below and six above takes three and a half minutes each morning and evening. An hour lasts between 37 seconds (noon in June) and about four minutes (sunrise in March). The speed never jumps, and what a clock on campus would show is always the hour of the sun in the sky. `web/loader.js` has the same rule once more (`campusHour`), for the page has to know which light to bring before the engine runs: change both together.

**The weather** is a chain in lots of 210 seconds, a quarter of a minute more or less, that goes only to neighbours: clear, veils, fair, broken, overcast, drizzle or rain, wet, clearing. Something falls in about a sixth of the time; snow only where the date is cold, thunder only on warm afternoons out of a closed sky. The next sky draws up in 52 seconds, rain waits until the clouds are there, puddles dry within three minutes, and in the cold snow lies on under the next clouds. The chain is drawn by lot, begins anew from fair weather every three and a half hours, and is the same for all (`chain`). `ONLINETEST=1 ./build/morningside` checks both rules over a year.

**What the clouds do.** In this day they do not only sail, they change: ten minutes go by in twelve seconds, so shapes grow and dissolve slowly and what frays their edges moves three times as fast (`TURN`, `FRAY` in shaders/clouds.frag). Three times faster still, small clouds faded in and out like slides. With the clock standing they are as they were. A sky of veil or broken cloud is a field of its own kind (`MIXED` in src/daylight.cpp: lumps, rows, closed parts with relief) and takes 5 to 7 % more work to draw than before; clear, fair and overcast take none.

**How it looks smooth.** The renderer asks for moments ahead (`Daylight::future`). Each sky is drawn for a moment some seconds ahead, everything the light of an hour consists of is worked out with it, and what is shown lies on the straight line between two of them (`Daylight::course`); the sun itself, and with it every shadow, stands in each picture where it has to. Of the four nearest shadow maps (on the strong tier the two nearest) there are two each, for places of the sun a quarter to half a degree apart, and each pixel reads one of the two by a chance that goes over from the first to the second (`uSunWay`; src/sunmaps.cpp, light.frag, behind `SUNWAY`, which native programs only set once "Time passes" is switched on). They are drawn piece by piece out of sight. While the clock stands there is only one of each, and the picture is what it was.

**Bells**: only at noon and at six, the great bell of Riverside Church and after it the peal of the chapel. An hour of a minute has no room for more. The chapel's doors stay open day and night in the shared day, or they would shut somebody in for twenty minutes.

Any change by hand (slider, keys `[ ]`, `1` to `6`, "Weather changes over time") gives the player a day of their own; the row "Sync with everyone" on the page "Weather" says which it is and leads back. "Fly" and "Everything faster" and their keys are not there in a browser.

**The picture at the door** goes by the month in New York (`index.html` sets `data-season`, `style.css` names the files; a browser fetches only the one that is used): December to March, April and May, June to September, October and November (`still.jpg`, also the picture that others see when somebody shares the address). Made by `--shots` at 1920 x 1200 and 1000 x 1200, `--frames 40`, then WebP under 350 KB:

```
winter at:0115-1712:white 88 -104.7 1.7 180 6 43
spring at:0417-1745:fair 84 -104.7 1.7 180 5 52
summer at:0628-1800:fair 0 -42 7 -90 -5 60
```

`?at=SECONDS` (since 1970) lets the shared hour stand still, for tests and pictures: without a graphics card every new hour takes minutes of drawing. With `&pace=1` it goes on from there as always, with `&pace=10` ten times as fast.

**Light by the clock.** The bounce of the sun is kept from 21 places on its courses over the year, 0.8 MB each, and an hour needs the two to four round where the sun stands. So before one enters the page fetches the sky's part, those of the sun that make up five sixths of the present hour, and the lamps if they burn (at tiers 1 and 2 first in cells of four metres). Then the engine names the hours of the next two and a half minutes every five seconds (`needAhead`), and the page brings what is missing, one file after the other; nobody waits, and where something is late the others stand in for it. A day needs 7 of the 21 places near midwinter and midsummer (5.6 MB) and 14 in between (11 MB); when everything else is there they are put into the browser's store, and what the sun has left behind is let go of in the page. When a player turns to a day of his own the engine asks first (`needHour`), and the old light stands until `web_light` says that the new one has come. The light of the grey looks as filmed (5 to 12 MB) is fetched when somebody chooses one.

| before one enters, MB | by day | by night | at dusk, at most |
|---|---|---|---|
| tier 0 | 71.5 to 73.3 | 73.8 | 77.5 |
| tier 1 | 169.9 to 171.8 | 172.2 | 175.9 |

`tools/web_bundle.py` packs what is waited for once more and tighter, without loss; with `pip install zopfli` one or two percent tighter still (the numbers above), which takes some minutes the first time.

**Fewer bytes on the way, bit for bit the same.** The blocks of the world hold rows packed by meshoptimizer (`Ark::row`): bytes side by side, differences, and then bit by bit. The last step hides from a second packer what it could still find. So the bundler undoes that step alone (src/tight.cpp, tools/tight.cpp), packs what comes out with brotli, and a helper of the page unpacks it and packs the bits again (`loose` in web/loader-worker.js, in press.wasm): the engine gets the very file that was cooked, knows nothing of this, and a world that lies there already can be sent this way without a new cook. The tool proves each file before it is used; one that does not come out the same, or not smaller, travels as before. It needs `pip install brotli` and, the first time, some half an hour a tier (`QUICK=1`: a tenth of that and some percent more bytes); `TIGHT=0` leaves it out. The unpacker holds one row and looks back one megabyte on telephones, four elsewhere. `node web/test/tight.mjs build-web/cooked0` tries the helper. The browser's own brotli (`content-encoding`) would not do: the page, its memory and its store would get what comes out before the bits are packed again, three to four times as much; and not every browser has brotli in `DecompressionStream`.

Who has the world already does not fetch it again because it is packed in another way: `WAS=world-....json` (the list of the version that is online; several with commas) makes the bundler pack the same blocks the old way as well, and world.json tells where each lay (`was`); `known()` in web/loader.js looks what the store holds of that, once, and leaves a note there. `node web/test/was.mjs OLD/world.json NEW/world.json` checks it with the real lists. Measured at Standard on 29 December, Chromium without a graphics card: before the door 100 MB instead of 114, in after 105 s instead of 121 at 10 Mbit/s, 26 instead of 28.5 at 50.

**The sheets of fine grain** are computed by the helpers, up to 3.7 s each, and come out the same every time. On computers they are laid into the store once the helpers have nothing more to do (20 MB, under a name of the module that made them) and taken from there at the next visit: 1.6 s less. Not on telephones. What is missing there is made as ever. The blocks of the world unpacked in the store made the second visit slower (440 more things to ask for), so they are not kept.

## Who a passer-by is

Page and engine work out by themselves which of the seven bodies a passer-by or a player without a look of their own has: `personOf(number)` in `src/wardrobe.cpp`. Everybody has to come to the same answer, for nothing about it is sent. Since the ages were set anew (75 of 100 young, 17 in the middle of life, 8 old) an older page answers otherwise: as long as pages of both kinds are open together, two players see two different people in the same passer-by. So a change there goes online with a number that every page gets within minutes, and never by itself in one of the two.
