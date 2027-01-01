#!/bin/bash
# Puts a finished web version online, on the computer of whoever owns the Cloudflare account and the website (macOS or Linux, Node 20 or newer, git, 5 GB free):
#   bash go_online.sh TAG WEBSITE            TAG: the release that holds the version; WEBSITE: the folder with the website's repository, in which columbia/ lies
#   bash go_online.sh TAG WEBSITE look       the same without uploading or changing anything
# First the server with the big files, then, when the new world answers, the page. It asks before each of the two. Whoever is walking has to load the page again, once.
# Way back: cd WEBSITE && git revert HEAD && git push, wait two minutes, then in the folder server: npx wrangler rollback
set -eu
TAG=${1:?release, please}; WEB=${2:?folder of the website, please}; LOOK=${3:-}; REPO=hydrol0x/columbiauniversityopus66; FROM=${FROM:-https://github.com/$REPO/releases/download/$TAG}; SERVER=https://campus.morningside.workers.dev/
[ -d "$WEB/columbia" ] && [ -d "$WEB/.git" ] || { echo "$WEB is not the website's repository with a folder columbia"; exit 1; }; WEB=$(cd "$WEB" && pwd)
[ -z "$(git -C "$WEB" status --porcelain -- columbia)" ] || { echo "In $WEB/columbia something is not committed yet. Commit it or put it aside first."; exit 1; }
for p in node npx git curl tar; do command -v $p > /dev/null || { echo "$p is missing on this computer"; exit 1; }; done
D=${DIR:-$HOME/morningside-$TAG}; mkdir -p "$D"; cd "$D"; sum() { if command -v sha256sum > /dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
yes() { [ -z "$LOOK" ] || { echo "(only looking: not done)"; return 1; }; printf '%s [y/N] ' "$1"; read -r a < /dev/tty; [ "$a" = y ] || [ "$a" = Y ] || { echo "Stopped. Nothing further was changed; the same command goes on from here."; exit 0; }; }
echo "1. Fetching $TAG into $D"; curl -fsSL "$FROM/sums.txt" -o sums.txt
while read -r h f; do [ -f "$f" ] && [ "$(sum "$f" | cut -d' ' -f1)" = "$h" ] && { echo "   $f is here"; continue; }; echo "   $f"; curl -f#L --retry 5 --retry-all-errors -C - "$FROM/$f" -o "$f" || { rm -f "$f"; curl -f#L --retry 5 "$FROM/$f" -o "$f"; }; [ "$(sum "$f" | cut -d' ' -f1)" = "$h" ] || { rm -f "$f"; echo "$f did not arrive whole: run the same command again"; exit 1; }; done < sums.txt
echo "2. Unpacking"; rm -rf build-web server site; mkdir -p build-web/publish/data site; cat data.tar.* | tar xf - -C build-web/publish/data; tar xf server.tar; tar xf site.tar -C site
W=$(ls build-web/publish/data | grep '^world-.*json$' | tail -1); V=$(tail -1 site/v/versions.txt); [ -n "$W" ] && [ -f "site/v/$V/config.js" ] && grep -q "$SERVER" "site/v/$V/config.js" || { echo "The release is not for $SERVER"; exit 1; }
echo "   $(find build-web/publish/data -type f | wc -l | tr -d ' ') big files, page v/$V, world $W"
echo "3. Server"; cd server; npm ci --no-audit --no-fund --silent; npx wrangler whoami | grep -q -i "account id\|account name" || { [ -n "$LOOK" ] || npx wrangler login; }
if yes "Put the new server and the big files on Cloudflare now?"; then npx wrangler deploy; fi; cd ..
echo "4. Does the new world answer?"; for i in 1 2 3 4 5 6 7 8 9 10; do c=$(curl -s -o /dev/null -w '%{http_code}' "$SERVER$W" || true); [ "$c" = 200 ] && break; [ -n "$LOOK" ] && break; sleep 6; done; echo "   $c"
[ "$c" = 200 ] || [ -n "$LOOK" ] || { echo "It does not. The page was left as it is. Back to the server of before: cd $D/server && npx wrangler rollback"; exit 1; }
echo "5. Page"; if yes "Put the new page into $WEB/columbia, commit and push?"; then git -C "$WEB" pull --ff-only; cp "$WEB/columbia/v/versions.txt" old.txt 2> /dev/null || : > old.txt; (cd site && tar cf - .) | tar xmf - -C "$WEB/columbia"; { grep -v -x "$V" old.txt || true; echo "$V"; } > "$WEB/columbia/v/versions.txt"; git -C "$WEB" add columbia; git -C "$WEB" commit -q -m "Morningside: page v/$V"; git -C "$WEB" show HEAD:columbia/index.html | grep -q "v/$V/" || { echo "The new index.html did not get into the commit. Nothing was pushed."; exit 1; }; git -C "$WEB" push; echo "Online in a minute or two: https://anish.bio/columbia/"; fi
echo "Done. $D can be deleted once everything works."
