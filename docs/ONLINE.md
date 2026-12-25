# Morningside online

How the browser version, its accounts and its multiplayer fit together. This file is the contract between the parts: change it together with the code.

    web/        page: menu, avatar from a photograph, network client, name tags, player list, touch controls (plain ES modules, no bundler)
    src/online.cpp   the engine's side: other players, characters whose player has logged out, name tags, input from the page
    server/     one Cloudflare Worker with one SQLite Durable Object: accounts, faces, positions
    tools/web_build.sh   builds the site into build-web/site (static files; every path relative, so it can live under /columbia/)

## Who is who

A *person* as the server sends it (JSON):

    {"id": 17, "name": "Ada", "school": "seas", "look": {...}, "online": true, "x":0,"y":-98,"z":29.1,"h":1.57, "since": 1766620000.0}

`id`: positive integer, never used again. `school`: an id from `web/schools.json` ([{"id","name","short"}]). `x y z h`: last known place (metres, radians, 0 looks along +X, anticlockwise). `since`: unix seconds at which they came or went. Who has never been in the world is at the start, `0 -98 29.1`, facing Low Library.

A *look* (JSON, at most 2 KB, unknown keys are dropped by the server):

    {"v":1,"body":0..7,"hair":0|1,"hairC":"2a2422","skin":"c08a6a","height":1.0,"wide":1.0,"outfit":0|1|2,
     "wear":["hood","bag","coat","jacket","scarf","tote","sling","muffs"],"cap":0..2,"low":0..4,
     "top":"1a1b1e","legs":"45608a","shoes":"c9c6be","bagC":"1b1c1f","capC":"733042","skirt":"1c1d20","face":"<sha1 hex, 16 chars>"|null}

Colours are sRGB hex without #. `body`, `hair`, `outfit`, `low`, `cap` and the wear flags mean what PersonDraw in src/person.h says (`build`, `hair`, `outfit`, `low`, `capOn`, ...). `skin` is the wanted colour in the middle of the face. `height` is 0.8 to 1.2 (1 is 1.75 m), `wide` 0.8 to 1.3. The server moves numbers that are out of range into it, puts the usual value where something is missing or senseless, and fills in `face` itself: what a client writes there is ignored. A face belongs to one `body`; whoever changes to another body without a new face loses it. The three ready-made characters are in `web/characters.json`: [{"id":"man","name":"Man","look":{...}},{"id":"woman",...},{"id":"nonbinary","name":"Non-binary",...}], portraits in `web/portraits/<id>.jpg`.

A *face* is made from the photograph on the player's own device; the photograph itself never leaves it. File: `"FACE"`, u8 version 1, u8 body it was made for, u16 0, u32 length of the picture (little endian), a JPEG of 512 x 512 in the UV space of that body's head picture, then 48 x 48 x 3 signed bytes: how far each place of the head is moved (x ahead, y left, z up; 127 = 3 cm), in the same UV space, 0 where nothing changes. At most 160 KB. In JSON it is sent as plain base64 of the whole file.

## HTTP (JSON unless said otherwise; errors are {"error": "words for the player"})

    POST   /api/join            {name, school, look, face?: base64}  -> 201 {token, person}
    GET    /api/me              Bearer token -> {person}      401 when there is no such account
    PUT    /api/me              any of {name, school, look, face|null} -> {person}
    DELETE /api/me              {gone: id}; removes the character and everything stored about it
    POST   /api/pair            Bearer -> {code}    8 letters, once, ten minutes: the same account on another device
    POST   /api/pair/claim      {code} -> {token, person}
    GET    /api/face/<id>/<face>   bytes, immutable
    GET    /api/world           {online: how many, people: [person...]}    up to 5 s old; the same people as in "hi"
    DELETE /api/person/<id>     Bearer ADMIN_KEY
    GET    /api/ws              WebSocket

Status: 400 something in it is wrong, 401 no such account, 403 a page or key that may not, 404, 413 too large, 429 too often (Retry-After: seconds), 503 full or not reachable. Anything may stand before `/api/`, so the server can also live at anish.bio/columbia/api/.

## WebSocket

Client: first message `{"t":"hello","token":...}`. Server: `{"t":"hi","you":person,"now":unix,"people":[person...]}` or `{"t":"no","why":"account"|"full","error":"words for the player"}` and closes ("account": the token is not valid any more, show the menu). `people`: everybody else who is online and the 1500 others who left last.
Then server: `{"t":"in","p":person}` somebody came online (or is new), `{"t":"out","p":person}` logged out, `{"t":"look","p":person}` changed, `{"t":"gone","id":n}` deleted, `{"t":"pong","c":number sent,"now":unix}`, `{"t":"bye","why":"elsewhere"}` the same account came in from another window; `why` is "deleted" when the account was removed and "silent", "flood" or "nonsense" when the server gave up on the client. Only after "elsewhere", "deleted" and "account" should the page not connect again by itself.
Client: `{"t":"ping","c":number}` every 20 s; who sends nothing for 75 s is logged out (a browser lets a hidden tab send only once a minute).
Movement is binary, little endian. Client, at most 10 a second and only while something changes: u8 1, u8 state, i8 pitch (127 = 90 degrees), u8 speed (1/20 m/s), u16 heading, u16 view (65536 = full turn), f32 x, y, z (20 bytes). Places outside |x| < 700, |y| < 900, -20 < z < 300 are ignored. How often depends on how many are online, oneself included: one every max(100, 5/3 x online) ms, so that all together send at most 600 a second (one object at Cloudflare is good for about 1000); and with nobody else online one every 5 s, which is enough to know where somebody was and saves most of the free allowance.
Server, at most 10 a second (5 with 200 online), only who moved and never oneself: u8 2, u8 0, u16 n, f64 unix time, then n times: u32 id, u8 state, i8 pitch, u16 heading, u16 view, u8 speed, u8 age, f32 x, y, z (24 bytes each). `age`: how many ms before the time of the message this place reached the server; time - age / 1000 is the steadier clock to interpolate with.
state: bits 0-1 ground, rising, falling; bit 2 crouched; bit 3 first person.

Closing the socket is logging out: the character then walks on by itself.

## Logged out

Where such a character is follows from its id, the place and time it was left at and the clock alone, so that every browser shows the same without the server sending anything: time is cut into slots of ten minutes; for each slot hash(id, slot) names an anchor on the campus paths (nav.bin); it walks from anchor to anchor and spends the rest of the slot standing, sitting or looking at its telephone.

## The page and the engine

C functions exported to the page (src/online.cpp); strings are UTF-8:

    on_clock(double unixNow)
    on_me(const char* look)                                 my own look
    on_spawn(float x, float y, float yawDeg)
    on_person(int id, const char* look)                     add or change
    on_move(int id, double t, int state, float pitch, float speed, float heading, float view, float x, float y, float z)
    on_away(int id, double since, float x, float y, float z, float heading)      logged out: walks on by itself
    on_gone(int id)
    on_face(int id /* 0: mine */, const uint8_t* rgba /* 512*512*4 */, const int8_t* shape /* 48*48*3 */)
    on_input(float ahead, float aside, float turn, float tilt, int buttons)      touch: -1..1, radians since the last call, bits: 1 jog 2 sprint 4 jump 8 crouch (held)
    on_zoom(float clicks); on_keys(int on)                  0: the page has the keyboard (menu, player list, typing)
    const float* on_state()                                 state, pitch, speed, heading, view, x, y, z, camera distance (0: first person)
    const float* on_tags()                                  n, then n times: id, x, y (0..1 of the canvas, above the head), pixels a metre has there, opacity (0 behind walls), distance, 1 if logged out

on_keys(0) also lets go of the mouse pointer (without opening the engine's own menu, although the browser reports the pointer as free) and forgets keys that are down; on_keys(1) takes it again if it was held before.

`web/avatar.js` makes the faces: `await makeAvatar(file, {body, onProgress(text, fraction)}) -> {look, face, preview}`, throws an Error with words for the player; `await portrait(canvas, look, face | null) -> {stop()}`; `await decodeFace(bytes) -> {rgba, shape}`.

`web/config.js` says where the server is. `node web/dev/serve.mjs --mock` shows the page without the engine, with a server in memory; `web/test/ui.mjs` tries all of it.

## Starting the engine in the page

    import {boot, suggestTier} from './loader.js'
    const Module = await boot({canvas, tier, onProgress(text, fraction), onLost(text)})

`tier`: 0 telephones, 1 ordinary computers, 2 strong ones. `boot` brings the engine and the cooked world (world.json names the files, all of them by their content), starts it step by step and resolves when the first picture can be seen; until then `onProgress` is called with a line for the player and 0..1. What it throws has a `message` for the player: no WebGL 2, no float pictures, not enough graphics memory, an interrupted download. `onLost`: the graphics card has dropped the world later on. The sounds come after the start (`Module.sound` is their promise), the light of other hours when it is first asked for. `Module.HEAPU8`, `Module.HEAPF32`, `Module.ccall`, `Module.UTF8ToString`, `Module._malloc` and `Module._free` are there; take HEAPU8 and HEAPF32 anew after every call into the engine, the memory can have moved.

Exported besides those above: `web_start(int w, int h, int tier)` and `int web_step()` (only for loader.js), `web_pose(float x, float y, float yawDeg)` puts the walker somewhere, `web_light(int)`, `web_sound()`.

What a tier means is in src/quality.h. The engine sizes the canvas by itself (its place on the page times devicePixelRatio, at most what the tier allows), holds 60 pictures a second with fewer pixels, then with less detail, at last with an even 30 (src/hold.cpp), and stops drawing in a hidden page. Two more functions, for a menu:

    void web_tier(int k)            another tier while one walks: programs and shadow maps are made anew, which takes some seconds; the world stays the one that was brought
    const char* web_status()        one line for a corner of the screen: tier, pixels, pictures a second, what has been left out to keep up

`guessTier()` in web/tier.js tells the tier from the name of the graphics card. `without: ["EXT_color_buffer_float"]` in the object that createEngine is given makes the engine do without that extension, as a lesser telephone would.

The world is not made in the page: `morningside --cook DIR TIER` writes it down (src/cook.cpp), tools/web_build.sh does that for all tiers and tools/web_bundle.py packs it. Whoever adds something to the engine that is worked out from the finished world at the start has to name it to the Ark there, or it is missing in the browser; `morningside --cooked DIR` starts from the same blocks in a window, to see just that.
