# Putting it online

Two places, because each is good at one thing:

| | where | what lies there |
|---|---|---|
| the page | `columbia/` in the repository of the GitHub Pages site, https://anish.bio/columbia/ | `index.html` and one folder for each version: scripts, styles, the engine; about 2 MB |
| server and big files | one Cloudflare Worker, https://campus.morningside.workers.dev/ | accounts and positions (`server/`), and beside the program, as static assets, the cooked world, the bodies for the portraits and what finds a face in a photo; about 1.7 GB in 5,300 files for all three kinds of device |

A player loads the page from the first and everything else from the second. Any page may read the big files; only the pages named in `ORIGINS` (`server/wrangler.toml`) may ask for people.

## Build

```bash
tools/web_build.sh          # engine, cooked world, page: build-web/site (what it needs is written in it)
tools/publish.sh            # makes build-web/publish/site and build-web/publish/data of it and prints their sizes; uploads nothing
```

`publish.sh` writes the two addresses into the page: `--server URL`, `--data URL` if the big files are not at the server, `--page URL` for the picture that others see when the link is shared. Without them they are the ones in the table. The next version is made the same way into the same folders: the two versions before it stay there (`--keep 2`).

**Without the maker of heads.** `--no-photos` (`NOPHOTOS=1` for `tools/cook/launch.sh`) is for a build without `web/vision`: the door offers the three ready characters, and who has a head of their own keeps it.

**Laptops and desktops first.** `--tiers 12` leaves out the world for telephones. The page then says to telephones and tablets, before anything big is fetched, that their version follows soon (`web/gate.js`), and a weak laptop, which would have been given the world of the telephones, gets the next heavier one with fewer pixels. `--phones-later` with `--tiers 012` sends telephones away too, but with a small link "Try anyway". Each folder of its own (`--out`) keeps its own older versions, so the way over assets and the way over the key-value store do not mix.

**No mix of two versions.** Everything but `index.html` lies under a name or in a folder that is made of its content (`v/ab12.../app.js`, `world-ab12....json`, `w-ab12....bin`), and the page names the world it was made with. So whoever is walking while a new version comes goes on with the old one, and a browser that still has the old `index.html` (GitHub lets it keep that for ten minutes) finds all of its files. Only who comes back to a window after three new versions is told to load the page again. That needs the folders of last time: on another computer, or after deleting `build-web/publish`, copy `columbia/` into `build-web/publish/site` first; the old big files are then missing, and people who are walking at that moment are asked to load the page again.

## Upload: first the server with the big files, then the page

### 1. Server and big files

Once, on any computer with this repository, `build-web/publish/data` and Node:

```bash
cd server && npm ci
npx wrangler login
npx wrangler deploy                       # prints the address; uploads only files that are new
npx wrangler secret put ADMIN_KEY         # a long random word: with it people can be deleted (server/README.md)
```

The address is `https://NAME.ACCOUNT.workers.dev`: NAME is the first line of `server/wrangler.toml` (`campus`), ACCOUNT the one name that the Cloudflare account has for all its Workers (`morningside`; Workers & Pages > Overview > Subdomain). If it turns out different, run `publish.sh` again with `--server`.

`wrangler deploy` refuses to run when the folder with the big files is missing. That is meant so: a deploy without them would take the world away.

**The machine that builds cannot always upload.** The upload of assets uses a key of its own for every deploy; a network that puts its own key into requests to api.cloudflare.com breaks it (answer 401), as it does on the machine where this was written. Then there are two ways.

*Through GitHub* (not tried yet): `.github/workflows/deploy-web.yml`, started by hand under Actions. It takes the big files out of a release, compares their sums and deploys them with the server. The repository needs the secret `CLOUDFLARE_API_TOKEN` ("Edit Cloudflare Workers") and the variable `CLOUDFLARE_ACCOUNT_ID`. The files for the release:

```bash
mkdir -p build-web/parts && tar cf - -C build-web/publish/data . | split -b 1900M -d - build-web/parts/data.tar.
(cd build-web/parts && sha256sum data.tar.* > sums.txt)
```

**An account that has nothing yet.** `tools/one_place.sh https://campus.ACCOUNT.workers.dev/` lays the page beside the big files, so that one address is enough and no website is needed; the action takes that address as `own`. The database of such a place begins empty.

*Out of a key-value store.* The same server hands the big files out of a store if it has one:

```bash
tools/publish.sh --kv --tiers 1 --out build-web/publish-kv                          # small files are put together, because there every file counts; a folder of its own
npx wrangler kv namespace create WORLD                                              # prints an id: into server/wrangler.kv.toml
CLOUDFLARE_API_TOKEN=... python3 tools/kv_up.py build-web/publish-kv/data ACCOUNT ID   # goes on where it was after an interruption
cd server && npx wrangler deploy -c wrangler.kv.toml
```

The free plan has room for 1 GB, 1,000 writes and 100,000 reads a day. The world of tier 1 is 249 files and 784 MB (tier 0 has about 650 MB), two do not fit, and of the next version only as much fits beside it as is new in it (files that are the same are there once). `kv_up.py --tidy` takes the old ones away when the new ones are there. And every file that somebody downloads is then a request to the server, which are counted (below), while assets are not. So it is good enough for showing it to somebody, not for a day with many visitors.

### 2. The page

```bash
rsync -a --delete build-web/publish/site/ ../anish-bio/columbia/      # without rsync: mkdir -p ../anish-bio/columbia && cp -a build-web/publish/site/. ../anish-bio/columbia/
cd ../anish-bio && git add columbia && git commit -m "Campus: new version" && git push
```

After a minute or two it is there. To go back to the version before, take back that commit: its files are all still there.

### 3. Look at it

```bash
curl -s https://campus.morningside.workers.dev/api/world                                   # {"online":0,"all":0}
curl -sI -H 'Origin: https://anish.bio' https://campus.morningside.workers.dev/$(sed -n '$s/ .*//p' build-web/publish/data/versions.txt) | grep -iE 'HTTP|cache|allow-origin'
```

The second must say 200, `immutable` and `access-control-allow-origin: *`. Then in two browsers: join, see each other, leave in one and see the character walk on with "NPC". `https://anish.bio/columbia/?check=1` on an iPhone, an Android telephone and a small laptop. `?fps=1` shows the speed, `?tier=0` to `2` asks for a certain detail.

The same can be tried before any upload, with the real server and both folders on this computer:

```bash
tools/publish.sh --server http://localhost:8791/ --out /tmp/try
NODE_PATH=$(npm root -g) node web/test/live.mjs /tmp/try /tmp/pictures --port 8790
```

`web/test/two.mjs /tmp/try /tmp/pictures` plays it with two visitors, from the door to the deleted character.

## What packs what

Cloudflare packs `.js`, `.json` and `.wasm` by itself for browsers that understand it (seen on a Worker of this account: zstd or gzip, a wasm of 1.9 MB travels as 0.76 MB) and leaves `.bin` and pictures alone. Those are packed already by `tools/web_bundle.py`: the blocks of the world with deflate, pictures as WebP. The engine lies at GitHub, of which that is not known, so it is packed by us and unpacked by `web/loader.js`. Nothing is packed twice, and no file is there in two forms.

What a browser has once it keeps: names never change their content, so the headers (`server/headers.txt`) allow it to keep them for good, and `web/loader.js` puts them into a store of the page's own besides, which is not thrown out as easily.

## What it costs

Nothing to begin with. What is free, as of December 2026:

| | free | what uses it up |
|---|---|---|
| Cloudflare, big files (assets) | any number of requests and bytes; 20,000 files of at most 25 MiB | three versions of the world, if few files stayed the same, are 11,500 files |
| Cloudflare, server | 100,000 requests a day, until midnight UTC | about 55 hours of walking a day in company; the rest is in `server/README.md` |
| GitHub Pages | 1 GB, about 100 GB a month | 2 MB for each new visitor: 50,000 a month |

**When the free requests of a day are used up**, Cloudflare answers for the server with an error until midnight UTC. The big files still come. Whoever opens the page then gets in alone, with a line that says that the others cannot be reached; a new character is registered as soon as the server is back, if the window is still open. Who is walking at that moment walks on alone.

The paid plan of Cloudflare (Workers Paid, 5 dollars a month) has no such end of the day: a million requests a month are in it, and a thousand hours of walking over that cost about 12 cents. It is worth it as soon as more than a dozen people are there every evening. Nothing has to be changed for it but the plan.

A visitor downloads, before they are in, about 56 MB on a telephone, 89 MB on an ordinary computer and 95 MB on a strong one, and besides these the pieces that the first picture shows, 43, 53 and 65 MB (the cook lists them in `gate.txt`, and the page fetches them right after the rest), with two to seven for the light of the hour; afterwards 79 to 137 MB while they walk already, and up to 570 MB more if they walk everywhere. Cloudflare does not charge for that. The player's mobile contract may.

## A domain of its own

The page and the server can move separately.

1. **The server** gets a name on the new domain, if that is at Cloudflare: `routes = [{ pattern = "campus.example.org", custom_domain = true }]` in `server/wrangler.toml`, then `npx wrangler deploy`. The old workers.dev address goes on working beside it, with the same people: they are in the Durable Object, which belongs to the Worker and not to its address. Never change the name of the Worker, of the class `Campus` or of the object in `server/src/index.js` (`"morningside"`): that would be a new, empty campus. On a domain of one's own Cloudflare also keeps faces in its cache, which it does not do for workers.dev.
2. **Tell the server about the new page**: add `https://example.org` to `ORIGINS` and change `PAGE` in `server/wrangler.toml` (and `wrangler.kv.toml`), deploy.
3. **The page**: `tools/publish.sh --server https://campus.example.org/ --page https://example.org/`, upload `site` there. It works in any folder of any host for plain files, for all of its links are relative.
4. **The people**: who somebody is, is kept in their browser, and browsers keep that for each domain apart. On the new address everybody is asked for their name again; their character is still there and they get it back with a code (list of people > "Use on another device" on the old address, "I already have a character" on the new one). So leave the old page running for some weeks, and do not forward it at once.

## On the day

The owner's tools are one command that needs nothing installed but Node, on any computer with this repository. The key is asked for once and stands in no file:

```bash
read -rs ADMIN_KEY && export ADMIN_KEY      # paste the key, press Enter
node server/owner.mjs reports               # what has been reported, the newest first; close 12, close all
node server/owner.mjs brake                 # what is open and what is closed
```

`lines`, `unsay`, `silence`, `people`, `delete` and `usage` are explained at the top of the file.

### The emergency brake

Each of four things can be closed at once for everybody, without a deploy and without cutting anybody's line: `node server/owner.mjs brake chat closed`, and `open` again. It stays as it is through a sleep of the server and through a new version.

| | what visitors meet while it is closed |
|---|---|
| `join` | nobody new is registered. The page lets them walk about alone and asks again at least every half minute until it is open; whoever has a character comes in as ever. (Its line at the top says "Connection lost", since today's page does not show the server's words in this case.) |
| `chat` | one line to everybody, "Chat is taking a break at the moment", and the same answer to whoever writes. Lines of before are not shown to those who come in |
| `voice` | nothing is passed on any more; whoever has the microphone open reads the same about voice. `VOICE = "0"` in `server/wrangler.toml` takes the button away as well, but needs a deploy |
| `photos` | no new heads from photographs: the form says so and asks to take one of the other characters for now. Heads that are there stay; one that should not be there goes with its character (`delete`) |

Without the command: `curl -X POST -H "Authorization: Bearer $ADMIN_KEY" -d '{"chat":"closed"}' https://campus.morningside.workers.dev/api/brake`.

### Word of a report

Nobody is told of a report unless a secret is set; without it nothing is sent anywhere. It is the address of a webhook, of a channel that only the owner reads:

```bash
cd server && npx wrangler secret put REPORT_HOOK      # https://discord.com/api/webhooks/..., https://hooks.slack.com/services/..., or https://ntfy.sh/ and a long random word
node owner.mjs hook                                   # sends a trial message
```

The message says which kind, when and the number, "Campus: report 12, about a public line, 2027-01-01 17:20 UTC.", and never a name or what was said: that stays in the list. At most one message a minute, in which several are counted together; one that cannot be sent is tried three times. Setting a secret starts the server anew, so everybody's line is cut for a moment: do it before the opening. `npx wrangler secret delete REPORT_HOOK` ends it.

### A rush

There are 200 places. Number 201 reads "The campus is full: 200 people are here right now. Please try again in a few minutes. You can keep exploring while we try to reconnect.", walks about alone, and gets in by itself within about half a minute of a place becoming free; whose turn it is, is chance, there is no queue. A character that was made is kept meanwhile. From 180 on, whoever comes from an address that has 100 of the places is told the same, so that one machine cannot fill the campus; a university behind a single address gets 180.

What 1,000 visitors in ten minutes ask for, worked out from `web/net.js`, `web/app.js` and `server/src` (not measured at Cloudflare). Assumed: 200 inside all the time, 300 in all who get in, 400 waiting on average, most with heads from photographs, 60 heads seen by each:

| | worker | object |
|---|---|---|
| door (number of people, once a minute) | 3,000 | 500 |
| a new character (the browser asks first whether it may, that counts too) | 2,000 | 1,000 |
| coming in | 1,000 | 1,000 |
| heads of others | 18,000 | 3,000 |
| asking again while it is full, every 22 s | 11,000 | 11,000 |
| places, 600 messages a second, 20 count as one | | 18,000 |
| voice, 23 at once without a pause | | 12,000 |
| **ten minutes** | **35,000** | **46,500** |
| **each further hour with 200 inside and 800 waiting** | **about 170,000** | **about 320,000** |

*Free plan* (100,000 a day for the worker and as many for the object): over after less than half an hour of this, and then the server is gone until midnight UTC. Voice stops before that, at 40,000. *Paid plan* (5 dollars a month; 10 million for the worker and a million for the object are in it, then 30 and 15 cents a million): twelve such hours are 2 and 3.8 million, about 45 cents over. Time in memory does not grow with the crowd: 75 GB-s in ten minutes, 10,800 a day at most, of 13,000 a day that are free and 400,000 a month that are in the paid plan. Rows written: about 20,000 for the newcomers and 4,000 for places in ten minutes; on the free plan (100,000 a day) a whole day with 200 people would end at that too. The prices are those written down in December 2026 and from memory, they could not be looked up on the day of this calculation: check them on the page of Cloudflare.

**So: the paid plan before the opening, and `DAY_REQUESTS = "0"` with it**, or voice rests after an hour or two.

The work of the object itself is small (`CROWD=1 node --test server/test/crowd.test.mjs`, on a machine that was busy with other things): with 200 who all walk, a tick of 200 ms takes half a millisecond in our program, with 23 voices in a dense crowd 22 ms; coming in with a list of 1,600 characters about 10 ms. What Cloudflare's runtime needs for taking in and sending messages is not in that; `server/README.md`, "Limits", has it from `wrangler dev`.

### Before the opening

1. The paid plan of Workers, and `DAY_REQUESTS = "0"` in `server/wrangler.toml`.
2. `ADMIN_KEY` is set and at hand: `node server/owner.mjs reports` answers.
3. `REPORT_HOOK`, if word of reports is wanted, and `node server/owner.mjs hook`.
4. Who looks at the reports in the first hours, and who may pull the brake.
5. The server of this version is deployed (that cuts everybody's line once); the database takes one small table more, and every character stays.

## If something is wrong

| what one sees | why |
|---|---|
| "The campus could not be fetched" at the door | the address of the big files is wrong, or the Worker is not there: open the second `curl` above |
| "The campus has been renewed since this page was opened" for everybody | the page was uploaded before the big files, or `data` was made anew without the older versions |
| everybody is alone, "The others cannot be reached" | the page's address is not in `ORIGINS` (the console of the browser says 403), or the free requests are used up (429, error 1027) |
| error 1101 or "Exceeded" in the log (`npx wrangler tail`) | the limits of the Durable Object, `server/README.md` |

Somebody has to be removed: `server/README.md`, "Delete a person".

## Trying a version

Before everybody gets a new version, one person can try it beside the live one: a page of its own in a folder nobody is told, a server of its own with an empty database, and the big files of the version that is online, unchanged.

```bash
curl -o live.json https://anish.bio/columbia/world-....json      # the list of the live version: its name stands in the live page's config.js
tools/publish.sh --over live.json --out build-web/try --tiers 12 --itself 1 --server https://campus-try.ACCOUNT.workers.dev/ --data https://campus.morningside.workers.dev/ --page https://anish.bio/columbia/FOLDER/
cd server && npx wrangler deploy --config wrangler.try.toml      # campus-try, without big files; it answers nobody yet
npx wrangler secret put TRY_KEY --config wrangler.try.toml      # 20 to 64 letters, digits, - and _: the lock
```

`build-web/try/site` goes into FOLDER as it is. Only what the program needs anew lies in it (shaders, what heads share, the maker of heads, bodies: about 60 MB); `publish.py` refuses when the world itself differs in more than that. Such a page

- remembers who one is, what was fetched and which details ran under names of its own (`SPACE` in `web/config.js`): it lies at the same host as the live page, and without that it would hand the live key to the other server and throw it away;
- is opened with `https://anish.bio/columbia/FOLDER/#KEY`, on each device once: it remembers the key, takes it out of the address bar and sends it with every call. Without it there is one sentence and nothing else, and the server answers 401 to everything (`server/src/key.js`). This is the lock; the name of the folder is none, since the repository of the pages can be read;
- tells search engines to pass it by.

FOLDER is thought up when it is put online and written down nowhere in this repository. Away again: delete the folder, `npx wrangler delete --config wrangler.try.toml`.

Tried here first: `node web/test/two.mjs DIR OUT --tiers 21 --photo FILE --config wrangler.try.toml --key SOME-KEY-OF-20-LETTERS` (whatever `--server` it was built with: the test puts its own in its place, so the very files that go online can be tried); the lock by itself: `server/test/key.test.mjs`.
