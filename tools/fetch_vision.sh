#!/bin/sh
# What the page needs to find a face in a photograph: MediaPipe's program and two small models, fetched once into web/vision (17 MB, not kept in git) so that the site serves them itself and no photograph or visitor ever reaches somebody else's server.
# usage: fetch_vision.sh [DIRECTORY]
set -e
cd "$(dirname "$0")/.."; D=${1:-web/vision}; V=1.5.0; M=https://storage.googleapis.com/mediapipe-models; mkdir -p "$D"
get() { [ -s "$D/$2" ] && echo "$3  $D/$2" | sha256sum -c --status 2>/dev/null || { curl -sSfL "$1" -o "$D/$2.new"; echo "$3  $D/$2.new" | sha256sum -c --status || { echo "$2 is not the file it was" >&2; exit 1; }; mv "$D/$2.new" "$D/$2"; }; }
get $M/face_landmarker/face_landmarker/float16/1/face_landmarker.task face_landmarker.task 64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff
get $M/image_segmenter/hair_segmenter/float32/latest/hair_segmenter.tflite hair_segmenter.tflite 2628cf3ce5f695f604cbea2841e00befcaa3624bf80caf3664bef2656d59bf84
cp assets/ownhead/*.* "$D/"      # what the maker of heads needs besides: the model of the head, the mean skin, two segmenters in 16 bits (tools/ownhead)
if [ ! -s "$D/vision_wasm_module_internal.js" ] || [ ! -s "$D/vision_bundle.mjs" ] || [ "$(cat "$D/version" 2>/dev/null)" != $V ]; then
  T=$(mktemp -d); curl -sSfL https://registry.npmjs.org/@mediapipe/tasks-vision/-/tasks-vision-$V.tgz -o "$T/p.tgz"; echo "a7c5ae711487d0d68b30d8d725d8fd468f89b3573a80d37d22879cab57db1350  $T/p.tgz" | sha256sum -c --status || { echo "tasks-vision-$V.tgz is not the file it was" >&2; exit 1; }
  tar xzf "$T/p.tgz" -C "$T"; P=$T/package; cp "$P/vision_bundle.mjs" "$P/LICENSE" "$P/wasm/vision_wasm_internal.js" "$P/wasm/vision_wasm_internal.wasm" "$P/wasm/vision_wasm_module_internal.js" "$P/wasm/vision_wasm_module_internal.wasm" "$D/"
  # It would report every use to its maker once a minute. The page promises that nothing about a visitor goes to anybody else: the list of reports is emptied before it could be sent.
  sed -i.old 's/flush(t,e){if(this.error)/flush(t,e){this.j=[];if(this.error)/; s/^\/\/# sourceMappingURL=.*//' "$D/vision_bundle.mjs"; rm "$D/vision_bundle.mjs.old"; grep -q 'flush(t,e){this.j=\[\];if' "$D/vision_bundle.mjs" || { rm "$D/vision_bundle.mjs"; echo "the reports of tasks-vision could not be switched off" >&2; exit 1; }
  echo $V > "$D/version"; rm -r "$T"
fi
