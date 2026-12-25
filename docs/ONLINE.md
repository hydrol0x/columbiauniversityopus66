# Morningside online

How the browser version, its accounts and its multiplayer fit together. This file is the contract between the parts: change it together with the code.

    web/        page: menu, avatar from a photograph, network client, name tags, player list, touch controls (plain ES modules, no bundler)
    src/online.cpp   the engine's side: other players, characters whose player has logged out (src/stroll.cpp), name tags, input from the page
    server/     one Cloudflare Worker with one SQLite Durable Object: accounts, faces, positions
    tools/web_build.sh   builds the site into build-web/site (static files; every path relative, so it can live under /columbia/)

## Who is who

A *person* as the server sends it (JSON):

    {"id": 17, "name": "Ada", "school": "seas", "look": {...}, "online": true, "x":0,"y":-98,"z":29.1,"h":1.57, "since": 1766620000.0}

`id`: positive integer, never used again. `school`: an id from `web/schools.json` ([{"id","name","short"}]). `x y z h`: last known place (metres, radians, 0 looks along +X, anticlockwise). `since`: unix seconds at which they came or went.

A *look* (JSON, at most 2 KB, unknown keys are dropped by the server):

    {"v":1,"body":0..7,"hair":0|1,"hairC":"2a2422","skin":"c08a6a","height":1.0,"wide":1.0,"outfit":0|1|2,
     "wear":["hood","bag","coat","jacket","scarf","tote","sling","muffs"],"cap":0..2,"low":0..4,
     "top":"1a1b1e","legs":"45608a","shoes":"c9c6be","bagC":"1b1c1f","capC":"733042","skirt":"1c1d20","face":"<sha1 hex, 16 chars>"|null}

Colours are sRGB hex without #. `body`, `hair`, `outfit`, `low`, `cap` and the wear flags mean what PersonDraw in src/person.h says (`build`, `hair`, `outfit`, `low`, `capOn`, ...); what does not go together is sorted out by lookDraw() in src/look.cpp. Body 0, the player's, has one head of hair (0) or a shaved head (1) and no `low`, coat, jacket, scarf, tote, sling or muffs. `skin` is the wanted colour in the middle of the face. The three ready-made characters are in `web/characters.json`: [{"id":"man","name":"Man","look":{...}},{"id":"woman",...},{"id":"nonbinary","name":"Non-binary",...}], portraits in `web/portraits/<id>.jpg`.

A *face* is made from the photograph on the player's own device; the photograph itself never leaves it. File: `"FACE"`, u8 version 1, u8 body it was made for, u16 0, u32 length of the picture (little endian), a JPEG of 512 x 512 over a window of that body's head picture (its corner at u .29, v .18, its side .64 of the whole: FACE_U, FACE_V, FACE_S in src/person.h, so that all of its points are spent on the face), then 48 x 48 x 3 signed bytes: how far each place of the head is moved (x ahead, y left, z up; 127 = 3 cm), over the same window, 0 where nothing changes. The colours are those of the skin itself, without light; the first 24 x 24 points, which no head shows, hold the colour of the iris. About 40 to 100 KB, at most 160.

web/avatar.js: `makeAvatar(file, {body, onProgress(0..1, words)}) -> {look, face: Uint8Array, preview: canvas}` (it may choose another body of the same kind than `body`; throws an Error with words for the player), `portrait(canvas, look, face|null, {body: true for the whole figure}) -> {stop(), set(look, face)}`, `still(look, face, {width, height, yaw, body}) -> canvas`, `decodeFace(bytes) -> Promise of {body, rgba, shape}` for on_face. For an own picture without the 17 MB that look at photographs, web/portrait.js alone has the last three. Beside them: web/faces.json (tools/person/landmarks.py), web/bodies/ (tools/person/web_bodies.py) and web/vision/ (tools/fetch_vision.sh); the last two are made by tools/web_build.sh and not kept in git.

## HTTP (JSON unless said otherwise; errors are {"error": "words for the player"})

    POST   /api/join            {name, school, look, face?: base64}  -> 201 {token, person}
    GET    /api/me              Bearer token -> {person}      401 when there is no such account
    PUT    /api/me              any of {name, school, look, face|null} -> {person}
    DELETE /api/me              removes the character and everything stored about it
    POST   /api/pair            Bearer -> {code}    8 letters, once, ten minutes: the same account on another device
    POST   /api/pair/claim      {code} -> {token, person}
    GET    /api/face/<id>/<face>   bytes, immutable
    GET    /api/world           {online, people}
    DELETE /api/person/<id>     Bearer ADMIN_KEY
    GET    /api/ws              WebSocket

## WebSocket

Client: first message `{"t":"hello","token":...}`. Server: `{"t":"hi","you":person,"now":unix,"people":[person...]}` or `{"t":"no","why":...}` and closes.
Then server: `{"t":"in","p":person}` somebody came online (or is new), `{"t":"out","p":person}` logged out, `{"t":"look","p":person}` changed, `{"t":"gone","id":n}` deleted, `{"t":"pong","c":number sent,"now":unix}`, `{"t":"bye","why":"elsewhere"}` the same account came in from another window.
Client: `{"t":"ping","c":number}` every 20 s.
Movement is binary, little endian. Client, at most 10 a second and only while something changes: u8 1, u8 state, i8 pitch (127 = 90 degrees), u8 speed (1/20 m/s), u16 heading, u16 view (65536 = full turn), f32 x, y, z (20 bytes).
Server, at most 10 a second, only who moved: u8 2, u8 0, u16 n, f64 unix time, then n times: u32 id, u8 state, i8 pitch, u16 heading, u16 view, u8 speed, u8 0, f32 x, y, z (24 bytes each).
state: bits 0-1 ground, rising, falling; bit 2 crouched; bit 3 first person.

Closing the socket is logging out: the character then walks on by itself.

## Logged out

Where such a character is follows from its id, the place and time it was left at and the clock alone, so that every browser shows the same without the server sending anything: time is cut into slots of ten minutes, which begin at another moment for everybody (hash(id)); every slot belongs to another place of the campus (Low Plaza, College Walk, South Lawn, Butler, Uris, Avery, Revson Plaza ...) and has five legs, one of 200 seconds to get there and four of 100 seconds about there. For each leg hash(id, leg) names a stop on the paths there (nav.bin); it walks from stop to stop at 1.2 to 1.5 m/s and spends the rest of the leg standing, looking about, or with its telephone. The first leg starts from where the player left. `src/stroll.cpp` is the function; `ONLINETEST=1 ./build/morningside` checks it.

## The page and the engine

C functions exported to the page (src/online.cpp); strings are UTF-8:

    on_clock(double unixNow)
    on_me(const char* look)                                 my own look
    on_spawn(float x, float y, float yawDeg)                a free place there. (0, -98), where new characters begin, or no number at all: anywhere on College Walk before Low Library, facing it
    on_wake(int id, double since, float x, float y, float z, float heading)      instead of on_spawn for somebody who comes back: takes over their character where it has wandered to (the arguments of on_away with one's own id). After on_clock
    on_person(int id, const char* look)                     add or change
    on_move(int id, double t, int state, float pitch, float speed, float heading, float view, float x, float y, float z)
    on_away(int id, double since, float x, float y, float z, float heading)      logged out: walks on by itself
    on_gone(int id)
    on_face(int id /* 0: mine */, const uint8_t* rgba /* 512*512*4 */, const int8_t* shape /* 48*48*3 */)
    on_input(float ahead, float aside, float turn, float tilt, int buttons)      touch: -1..1, held until the next call; radians since the last call, turn anticlockwise (to the left), tilt upwards; bits: 1 jog 2 sprint 4 jump 8 crouch (held)
    on_zoom(float clicks); on_keys(int on)                  clicks of a wheel or parts of one, positive nearer, through to first person; 0: the page has the keyboard (menu, player list, typing)
    on_crowd(int most, int close)                           how many of the others are drawn at most (100), and how many of them with the full gait (8): less for weak devices
    const float* on_state()                                 state, pitch, speed, heading, view, x, y, z (of the ground, smooth over steps), camera distance (0: first person)
    const float* on_tags()                                  n, then n times: id, x, y (0..1 of the canvas, above the head), CSS pixels a metre has there, opacity (0 behind walls), distance, 1 if logged out. The player's own, while they see themselves from outside, has id 0. Everybody within 60 m is told, those behind the camera with opacity 0

web_start and the quality tiers are described in web/app.js.
