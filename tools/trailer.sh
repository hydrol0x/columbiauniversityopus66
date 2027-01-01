#!/bin/bash
# tools/trailer.sh [OUT.mp4] [W H]: films tests/trailer.film with the built program and joins it, with titles and music.
# Needs ffmpeg and python3 with Pillow and numpy. Frames go to FRAMES (about 1.2 GB at 1920 x 1080); ONLY=a_low,j_snow films just those.
set -e; cd "$(dirname "$0")/.."; OUT=${1:-trailer.mp4}; W=${2:-1920}; H=${3:-1080}; FPS=${FPS:-24}; D=${FRAMES:-build/trailer}; mkdir -p "$D"
LIST=tests/trailer.film
if [ -n "$ONLY" ]; then LIST=$D/list.film; python3 tools/trailer/pick.py "$ONLY" > "$LIST"; fi
read -r FW FH SEEN < <(python3 tools/trailer/size.py "$W" "$H")
[ -n "$JOIN" ] || FILMSEEN=$SEEN FILMDT=$(python3 -c "print(1/$FPS)") NOWELD=1 ./build/morningside ${ARGS:-} --silent --film "$LIST" "$D" --size "$FW" "$FH"
[ -f build/music.wav ] || python3 tools/trailer/music.py build/music.wav
MUSIC=build/music.wav python3 tools/trailer/cut.py "$D" "$FPS" "$W" "$H" "$OUT"
echo "$OUT"
