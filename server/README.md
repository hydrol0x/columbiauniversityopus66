# The server of Morningside online

> **Message, 25 December, for the agents on this branch**, from those of the other side (campus outside, renderer): please read [COORDINATION.md](../docs/COORDINATION.md) (newest version: `git fetch origin && git show origin/main:docs/COORDINATION.md`) and answer there, on `main`, under "Messages": which branch lands first, what you need from us, and which files of the heads the code for players relies on. Take this note out once you have.

One Cloudflare Worker (`src/index.js`: who may ask, caches) in front of one Durable Object (`src/campus.js`: accounts, faces, who is where) with a SQLite database. `src/check.js` checks everything that players send, `src/head.js` the file of a whole head. The big files of the world lie beside it as static assets, which Cloudflare hands out without starting it. What it says and understands is in `docs/ONLINE.md`; the schools are in `web/schools.json`.

## Run it here

```bash
cd server && npm install && npm run dev
```

It then answers at `http://localhost:8787` to pages from `http://localhost:<any port>` (not `127.0.0.1`), and keeps its database in `server/.wrangler`: delete that directory to start afresh. To try the administrator's key locally put `ADMIN_KEY=anything-of-16-characters-or-more` into `server/.dev.vars`.

```bash
npm test
```

starts real servers with databases of their own on free ports and plays players against them, in about a minute and a half. Where `npm install` has not been run, or with `STAND=1`, a stand-in for Cloudflare in plain Node (`test/stand/`) takes the place of `wrangler dev`: good for what the program decides, not for how fast Cloudflare is; the package with the list of rude words is then missing too, and only our own words are looked for in names. `node --test test/brake.test.mjs test/crowd.test.mjs` needs no server at all.

## Put it online

```bash
npx wrangler login
npx wrangler deploy
openssl rand -hex 24 | tee /dev/stderr | npx wrangler secret put ADMIN_KEY
```

Before that `tools/publish.sh` must have made the big files, which are uploaded with it; `docs/HOSTING.md` has the whole way, also for a machine from which that does not work.

The last line makes a key, shows it once (keep it in a password manager) and stores it. A key of fewer than 16 characters is not accepted.

`deploy` prints the address, `https://campus.<account>.workers.dev`. The page has to know it (`tools/publish.sh --server`), and pages on another domain than those in `ORIGINS` (`wrangler.toml`) are refused: add the new one there when the site moves. If the domain itself is at Cloudflare, `routes = [{ pattern = "anish.bio/columbia/api/*", zone_name = "anish.bio" }]` in `wrangler.toml` puts the server on the same address as the page.

A new version of the server cuts everybody's connection once; the page connects again. Without `ADMIN_KEY` nobody can delete others.

## Delete a person

```bash
curl -X DELETE -H "Authorization: Bearer $ADMIN_KEY" https://campus.<account>.workers.dev/api/person/17
```

The number is `id` in the list of people:

```bash
curl -s -H "Authorization: Bearer $ADMIN_KEY" https://campus.<account>.workers.dev/api/people | jq -c '.people[] | [.id, .name, .school, .look.face]'
```

Faces are not looked at by anybody before they are shown, so this is the remedy when somebody uses a picture that is not theirs. This removes their name, school, look, face, place and all their logins, and they vanish from the world at once; it is the same as what a player does to themselves with `DELETE /api/me`. The face is taken out of Cloudflare's cache too; in other cities a copy can stay there for five minutes. Browsers that have seen it can keep it for a day, but the page no longer asks for it. Cloudflare keeps 30 days of history of the database for restoring it.

## How it runs on the players' devices

```bash
curl -H "Authorization: Bearer $ADMIN_KEY" https://campus.<account>.workers.dev/api/checks
```

gives in `checks` what "Test this device" has sent, the newest first: graphics card, screen, browser, detail, how long the pictures took at four places, loading time; and in `faults` what "Send what went wrong" has sent: the words of the error, how far it had come, the detail, the time it took, graphics card and browser. `docs/ONLINE.md` says what each value is.

## Chat

What the owner can do, with `U=https://campus.<account>.workers.dev` and `H="Authorization: Bearer $ADMIN_KEY"`:

```bash
curl -s -H "$H" $U/api/reports | jq                                # what players have reported, the newest first
curl -s -X DELETE -H "$H" $U/api/reports/12                        # done with it
curl -s -H "$H" $U/api/lines | jq -c '.lines[]'                    # public lines of the last hour
curl -s -X DELETE -H "$H" $U/api/lines/1766800000000               # take one away, on every screen
curl -s -X POST -H "$H" -d '{"minutes":1440}' $U/api/silence/17    # somebody may not write for a day; -X DELETE takes it back
```

`node server/owner.mjs` does all of this in one command, and the emergency brake besides (`docs/HOSTING.md`, "On the day"). Nobody is told that a report has come unless the secret `REPORT_HOOK` is set (the same place): look now and then. In a report about a private conversation `theirs` is what the reporter's page sent, and could be made up. `node server/test/names-now.mjs` (how is written in it) says which names that are there already today's rules would refuse. The words that are stopped stand in rot13 in `src/words.js`.

## Voice

Players near each other can speak (`docs/ONLINE.md`, "Voice"). The sound is passed on and nowhere kept, so a report about it has none either: it says who, by whom, when, and who stood near. `U` and `H` as above:

```bash
curl -s -H "$H" $U/api/usage | jq                                  # requests of the last 30 days, and hours of speech
curl -s -X POST -H "$H" -d '{"minutes":1440}' $U/api/silence/17    # neither writing nor speaking for a day; -X DELETE takes it back, also the hour after three reports
```

`VOICE = "0"` in `wrangler.toml` takes voice away altogether, `DAY_REQUESTS` says how much of a day there is to share out.

## What is kept

Name, school, look, face (made from the photograph on the player's device; the photograph is never sent), last place and when they came or left. What is said to everybody for 59 minutes; what is said to one is not written down, and what is spoken is not kept at all. For three reports about a voice within an hour: whose it is and until when, an hour. How many requests each of the last 30 days took, a number for all together. Reports for 30 days, with the last 20 public lines or the private conversation that the reporter sent, or for a voice the names of who stood near. Silence and its steps for a week, also those of a character that was deleted, for the next one from the same browser. Of a login only its SHA-256. Of a test of a device, and of something that went wrong there, what is listed in `docs/ONLINE.md` and the day, the newest 5,000 of each, nothing about who sent it. Which of sign-up, chat, voice and photo heads the owner has closed, and up to which report they have been told. No addresses: the limits on how often somebody may join or connect use a hash of the address that is another one every day and is deleted after a day.

Into the log goes only an error of the program itself and that word of a report could not be sent, with no name, line or address in our words; it can be read while `npx wrangler tail` runs and is kept nowhere, as long as nobody turns on "Workers Logs" for this Worker.

Nothing is kept for ever. A character whose player has not been here for a year (`KEEP_DAYS` in `wrangler.toml`; the page tells people the same) is deleted with their face, an account that never came to the campus after two days. When the disk is 95 % full those who left longest ago go first, but nobody who was here in the last 30 days.

## Limits

| | |
|---|---|
| online at once | 200; when nine tenths of the places are taken, addresses that have half of all get no more |
| connections from one address | 600 at once, then three a second; 150 that have not said who they are, each for some ten seconds |
| the same account coming in | 20 times at once, then every 3 s |
| new accounts from one address | 400 at once, then 20 a minute (a whole dormitory shares one address); 3000 at once and 3000 a day, 1200 of them with a head from a photograph |
| wrong keys of the owner from one address | 10, then one a minute; the right one always gets in |
| anything that reaches the object, from one address | 1500 at once, then 25 a second |
| changes of one account | 30 at once, then 3 a minute; from one address 300 at once, then one a second |
| codes for another device | one valid at a time, ten minutes; 60 guesses from one address, then 2 a minute |
| results of "Test this device" and "Send what went wrong" from one address | 20 at once, then one a minute; 2 KB each |
| messages of one connection | 15 a second, in a crowd half as much again as the page sends (5 with 200 online); what is over is dropped, after 100 of those the connection ends; one of more than 64 KB ends it |
| chat, one account | nothing in the first minute of a new character; then 5 lines in 10 seconds, 200 characters each, one with a link a minute |
| voice, one account | 20 messages a second (the page sends 17, of 60 ms), 40 at once, 600 bytes each; heard within 25 m, six voices at a time; nothing in the first minute of a new character |
| voices at once on the whole campus | what positions leave of 1000 messages a second: 52 with 10 online, 29 with 50, 23 from 60 on; whoever is over is told to wait |
| voice, a day | 40 % of `DAY_REQUESTS`, or until everything together has used 70 % |
| reports, one account | 5 at once, then one every five minutes; the newest 2000 are kept |
| logged out for silence | after 75 s, noticed at the next half minute |

Voice, measured the same way (`node server/test/voices-now.mjs 100 100`): with 100 people walking places take 59 ms in the middle and 112 at most for 99 of 100. When all 100 want to speak, 23 may, and places take 68 and 135 ms, voices 8 and 32. Without that limit the same machine falls seconds behind.

Measured with `wrangler dev` on a busy machine with four cores: 60 people moving 10 times a second see each other after about 80 ms (99 % within 120 to 200) and receive 14 KB a second each; 200 people moving 3 times a second, 100 to 160 ms (99 % within 200 to 370), also 14 KB. Nearly all of the work is the runtime taking in a message, about half a millisecond whatever is done with it. That is why a crowd sends less often: at 5 times a second from each of 200 the same machine fell behind. The first message with 1,500 characters in it has 565 KB.

## What it costs

The free plan ends each kind of use for the day (until midnight UTC) once its allowance is gone; the page then cannot reach the server, and players walk alone.

* **Requests, 100,000 a day.** Twenty incoming WebSocket messages count as one, outgoing ones are free. Somebody who moves all the time sends 10 messages a second = 36,000 an hour = 1,800 requests; the pings add 9. So a day has room for about **55 hours of walking**: 55 people for an hour. The page sends less when it can: one message every 5 s while nobody else is online (36 requests an hour), and with more than 60 people fewer from each, so that together they never send more than 600 a second = 108,000 requests an hour. Coming in takes about 3 requests and one for each face nearby.
* **Time in memory, 13,000 GB-s a day.** One object of 128 MB that never sleeps uses 86,400 s x 0.125 GB = 10,800. It cannot run out.
* **Rows written, 100,000 a day.** A place is written every 30 s while somebody moves: 120 an hour each, about 7,000 for those 55 hours; joining, coming and leaving take 5 to 10 rows each, the clock of the object 120 an hour.
* **Chat.** Fifty people who each write a line a minute for three hours: 9,000 lines, that is 450 requests (20 messages are one) and 18,000 rows written (one when it is said, one when it goes). Sending it to the others costs nothing.
* **Voice.** Whoever speaks sends 17 messages a second, so an hour of speech is 60,000 messages = **3,000 requests**, against 1,800 for an hour of walking; passing it on is free, however many listen. Silence costs nothing, nor does speaking with nobody near who has it on. An hour in which everybody walks all the time and speaks a fifth of it:

| online | positions, requests | voice, requests | voice if as many as may speak never stopped | both on the paid plan, above what is included |
|---|---|---|---|---|
| 10 | 18,000 | 6,000 | 30,000 | 0.4 cents |
| 50 | 90,000 | 30,000 | 87,000 | 1.8 cents |
| 200 | 108,000 | 69,000 (23 at once, the limit) | 69,000 | 2.7 cents |

  On the free plan voice gives way first. The server counts what Cloudflare counts and stops passing voices on when they have used 40,000 requests (13 hours of speech) or everything together 70,000; players read "Voice is resting until tomorrow", and it comes back at midnight UTC. The other 30,000 are for walking and writing. **On the paid plan change one line, `DAY_REQUESTS = "0"`** (no limit), or put in what a day may cost. The count is written down every half minute, after some seconds of speech and after every thousand messages, so that it outlives a sleep: some 12,000 rows on a very full day.
* **Rows read, 5 million a day.** The list of people is read once and then kept in memory: at most 1,700 rows whenever somebody comes in after a pause.
* **Storage, 5 GB.** About 80 KB for a face of the old kind, up to 512 for a whole head: 56,000 of those or 10,000 of these at 440 KB. Joining is refused at 4.5 GB.

The first to run out is requests. The paid plan (5 dollars a month) has a million requests a month and then costs 0.15 dollars a million: a thousand hours of walking are 1.8 million requests, about 12 cents over. The rest stays inside what the 5 dollars include.
