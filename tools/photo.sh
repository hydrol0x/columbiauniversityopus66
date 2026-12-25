#!/bin/bash
# tools/photo.sh URL FILE: fetches one picture or page politely, for looking at while an interior is written. One request at a time, a pause between requests to the same site, and a site that says "later" (429, 503) is left alone for as long as it asks.
[ $# -eq 2 ] || { echo "tools/photo.sh URL FILE" >&2; exit 2; }
D=/tmp/photo.d; mkdir -p $D; H=$(printf %s "$1" | sed -E 's#https?://([^/]+).*#\1#'); case "$H" in *.wikimedia.org) K=wikimedia; G=12;; *) K=$H; G=4;; esac
UA="interior-reference-fetcher/1.0 (small personal research script)"
exec 7>$D/$K.lock; flock 7
N=$(date +%s); U=$(cat $D/$K.until 2>/dev/null || echo 0)
if [ "$U" -gt "$N" ]; then W=$((U-N)); if [ $W -gt 60 ]; then echo "$K asked to be left alone for another $W s; do something else and try then" >&2; exit 75; fi; sleep $W; fi
C=$(curl -sL -A "$UA" --max-time 90 -D $D/$K.head -o "$2.part" -w '%{http_code}' "$1"); N=$(date +%s)
case "$C" in
 200) mv "$2.part" "$2"; echo $((N+G)) > $D/$K.until; echo "200 $(stat -c %s "$2") $(file -b "$2" | cut -c1-80)";;
 429|503) R=$(grep -i '^retry-after:' $D/$K.head | tail -1 | tr -dc 0-9); R=${R:-600}; [ "$R" -gt 3600 ] && R=3600; echo $((N+R)) > $D/$K.until; rm -f "$2.part"; echo "$C: $K asks to wait $R s" >&2; exit 75;;
 *) echo $((N+G)) > $D/$K.until; rm -f "$2.part"; echo "$C: not to be had from $H" >&2; exit 1;;
esac
