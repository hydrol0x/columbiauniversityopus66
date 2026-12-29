#!/bin/bash
# Picture jobs for the Mac: takes the pictures of every list in tools/jobs that has none yet on the branch claude/mac-pictures and puts them there, one folder a list.
#   bash tools/mac_jobs.sh           all that is missing
#   bash tools/mac_jobs.sh NAME      only tools/jobs/NAME.txt, again if need be
# Only our own renders go there. REMOTE=name for another place than origin; DRY=1 takes the pictures and sends nothing.
set -e; cd "$(dirname "$0")/.."; R=${REMOTE:-origin}; B=claude/mac-pictures; REF=refs/remotes/$R/$B; git fetch -q "$R" "+refs/heads/$B:$REF" 2> /dev/null || true
at=$(git rev-parse --short HEAD); [ -z "$(git status --porcelain --untracked-files=no)" ] || at="$at with changes"
for L in tools/jobs/*.txt; do
    N=$(basename "$L" .txt); [ -z "$1" ] || [ "$1" = "$N" ] || continue
    [ -z "$1" ] && [ "$(git rev-parse -q --verify "$REF:$N/list.txt" || true)" = "$(git hash-object "$L")" ] && continue
    echo "$N: $(grep -vcE '^(#|people|size|tier|$)' "$L") pictures"; O=$(mktemp -d); T0=$(date +%s)
    ./build/morningside --shots "$L" "$O" --size 1600 900 --frames 32 > "$O/log.txt" 2>&1 < /dev/null || echo "$N: the run did not finish, see log.txt"
    if command -v sips > /dev/null; then for f in "$O"/*.jpg; do [ -f "$f" ] && sips -s format jpeg -s formatOptions 75 "$f" --out "$f" > /dev/null; done; fi
    cp "$L" "$O/list.txt"; { echo "version: $at"; echo "seconds: $(($(date +%s) - T0))"; } > "$O/about.txt"; sed -i.bak "s|$HOME|~|g" "$O/log.txt"; rm -f "$O/log.txt.bak"
    echo "$N: $(ls "$O" | grep -c jpg) pictures after $(($(date +%s) - T0)) s in $O"; [ -n "$DRY" ] && continue
    I=$(mktemp -u); P=$(git rev-parse -q --verify "$REF" || true); [ -n "$P" ] && { GIT_INDEX_FILE=$I git read-tree "$P"; GIT_INDEX_FILE=$I git rm -r -q --cached --ignore-unmatch "$N" > /dev/null; }
    for f in "$O"/*; do GIT_INDEX_FILE=$I git update-index --add --cacheinfo "100644,$(git hash-object -w "$f"),$N/$(basename "$f")"; done
    C=$(git commit-tree "$(GIT_INDEX_FILE=$I git write-tree)" ${P:+-p "$P"} -m "Pictures: $N at $at"); rm -f "$I"; git push -q "$R" "$C:refs/heads/$B"; git update-ref "$REF" "$C"; echo "$N: sent"
done
