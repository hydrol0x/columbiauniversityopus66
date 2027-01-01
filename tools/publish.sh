#!/bin/sh
# Makes of the finished build (tools/web_build.sh: build-web/site) the two folders that go online, and says how big they are. Nothing is uploaded: docs/HOSTING.md tells how.
#   build-web/publish/site    the page: goes into the folder columbia/ of the GitHub Pages site
#   build-web/publish/data    the big files: go beside the server at Cloudflare (server/wrangler.toml)
# tools/publish.sh --server https://campus.morningside.workers.dev/ --page https://anish.bio/columbia/        these are also what it takes without being told
#   --data URL     where the big files will be, if not at the server     --out DIR    another place for the two folders, for example to go on with the ones of last time
#   --tiers 01     without the world for strong computers; without 0 telephones and tablets are told that their version comes later                --keep 2     so many older versions stay beside the new one, for those who are walking while it is published
#   --kv           for a key-value store in place of the assets: small files are put together, because there every one of them counts
#   --list-beside  the list of the world's files lies beside the page: for a release that has new code only, and nothing new among the big files
#   --over LIST   a version for trying, over the big files of a version that is online (its world-....json): only what is new lies beside the page. Needs --data
#   --live         with --over: no version for trying but the page for everybody, whose world is in the store already. With --out the folder of last time, so that the versions before stay beside it (--keep)
#   --code-only    with --over: the world cooked here is another than that of LIST and is not looked at; the one of LIST stays whole. Only for a program that can read it: whoever changed what is cooked must not
#   --itself 1     nobody gets more detail than this by itself (1: Standard); more can still be chosen in the settings
#   --no-heads     without whole heads from a photograph (docs/OWNHEADS.md): the way back if they go wrong
#   --no-photos    nobody makes a head from a photograph: for a release without web/vision (tools/fetch_vision.sh). Who has one keeps it
#   --phones-later there is a world for telephones (0), but they are sent away all the same, with a small link to try it
set -e
cd "$(dirname "$0")/.."
[ -f build-web/site/world.json ] || { echo "There is no build-web/site yet: tools/web_build.sh makes it." >&2; exit 1; }
case " $* " in *" --no-photos "*) P=web/bodies/7.bin;; *) P=web/vision/vision_bundle.mjs;; esac
[ -f web/bodies/7.bin ] && [ -f $P ] || { echo "web/bodies or web/vision is missing: SKIPCOOK=1 tools/web_build.sh makes them." >&2; exit 1; }
exec python3 tools/publish.py "$@"
