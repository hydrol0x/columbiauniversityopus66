#!/bin/sh
# What the page needs to find a face in a photograph: MediaPipe's program and two small models, and Google's net GLR for the shape of a head (17 MB each once they are packed for the way), fetched once into web/vision (not kept in git) so that the site serves them itself and no photograph or visitor ever reaches somebody else's server.
# usage: fetch_vision.sh [DIRECTORY]
set -e
cd "$(dirname "$0")/.."; D=${1:-web/vision}; V=1.5.0; M=https://storage.googleapis.com/mediapipe-models; mkdir -p "$D"
get() { [ -s "$D/$2" ] && echo "$3  $D/$2" | sha256sum -c --status 2>/dev/null || { curl -sSfL "$1" -o "$D/$2.new"; echo "$3  $D/$2.new" | sha256sum -c --status || { echo "$2 is not the file it was" >&2; exit 1; }; mv "$D/$2.new" "$D/$2"; }; }
get $M/face_landmarker/face_landmarker/float16/1/face_landmarker.task face_landmarker.task 64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff
get $M/image_segmenter/hair_segmenter/float32/latest/hair_segmenter.tflite hair_segmenter.tflite 2628cf3ce5f695f604cbea2841e00befcaa3624bf80caf3664bef2656d59bf84
# GLR small, 729 points of a head and how sure each is (Apache 2.0, huggingface.co/google/glr-v4, this very state of it). Its weights in 16 bits and its answers in rows, so that MediaPipe's program runs it too: tools/ownhead/half.py, the same file to the bit wherever it is made. For that it wants numpy, and out of two packages for Python what describes such files; they are read where they lie and not installed
N=glr_small_half.tflite; if ! echo "bcb2ce16280f4c48ef9a65526ddffdc8ee61540fa8d46f3657416a3da7d9147f  $D/$N" | sha256sum -c --status 2>/dev/null; then
  T=$(mktemp -d); K=$D; D=$T; P=https://files.pythonhosted.org/packages
  get https://huggingface.co/google/glr-v4/resolve/e7139c988ea7c1c6f0fc481fc0a5d7198f0f217a/v4_0/tflite/glr_head_small/model.tflite glr.tflite 3bc19356b095dd4973e9781c771eb0838787f7dc5c3e1544b56c7670d01cb174
  get $P/ef/f5/a409613de36092e33f4670a85cbb060fc82b3b2b7096cdcd821c5585a597/ai_edge_litert-2.5.0-cp313-cp313-win_arm64.whl litert.whl d825e9ac26e33e475135720d62f964f584b2a3cba77b667dcde502d43eee6f21      # the smallest of them: only one file of Python in it is read, and that is the same in all
  get $P/e8/2d/d2a548598be01649e2d46231d151a6c56d10b964d94043a335ae56ea2d92/flatbuffers-25.12.19-py2.py3-none-any.whl flatbuffers.whl 7634f50c427838bb021c2d66a3d1168e9d199b0607e6329399f04846d42e20b4
  D=$K; PYTHONPATH="$T/litert.whl:$T/flatbuffers.whl" python3 tools/ownhead/half.py "$T/glr.tflite" "$T/$N" 4096 flat; echo "bcb2ce16280f4c48ef9a65526ddffdc8ee61540fa8d46f3657416a3da7d9147f  $T/$N" | sha256sum -c --status || { echo "$N did not come out as it should" >&2; exit 1; }; mv "$T/$N" "$D/$N"; rm -r "$T"
fi
cp assets/ownhead/*.* "$D/"      # what the maker of heads needs besides: the model of the head, the mean skin, two segmenters in 16 bits (tools/ownhead)
if [ ! -s "$D/vision_wasm_module_internal.js" ] || [ ! -s "$D/vision_bundle.mjs" ] || [ "$(cat "$D/version" 2>/dev/null)" != $V ]; then
  T=$(mktemp -d); curl -sSfL https://registry.npmjs.org/@mediapipe/tasks-vision/-/tasks-vision-$V.tgz -o "$T/p.tgz"; echo "a7c5ae711487d0d68b30d8d725d8fd468f89b3573a80d37d22879cab57db1350  $T/p.tgz" | sha256sum -c --status || { echo "tasks-vision-$V.tgz is not the file it was" >&2; exit 1; }
  tar xzf "$T/p.tgz" -C "$T"; P=$T/package; cp "$P/vision_bundle.mjs" "$P/LICENSE" "$P/wasm/vision_wasm_internal.js" "$P/wasm/vision_wasm_internal.wasm" "$P/wasm/vision_wasm_module_internal.js" "$P/wasm/vision_wasm_module_internal.wasm" "$D/"
  # It would report every use to its maker once a minute. The page promises that nothing about a visitor goes to anybody else: the list of reports is emptied before it could be sent.
  sed -i.old 's/flush(t,e){if(this.error)/flush(t,e){this.j=[];if(this.error)/; s/^\/\/# sourceMappingURL=.*//' "$D/vision_bundle.mjs"; rm "$D/vision_bundle.mjs.old"; grep -q 'flush(t,e){this.j=\[\];if' "$D/vision_bundle.mjs" || { rm "$D/vision_bundle.mjs"; echo "the reports of tasks-vision could not be switched off" >&2; exit 1; }
  echo $V > "$D/version"; rm -r "$T"
fi
