#!/bin/bash
# From a finished main to the two folders that go online (docs/LAUNCH.md), in stages that can be taken up again. Nothing is uploaded.
#   setsid nohup tools/cook/launch.sh [STAGE] > /dev/null 2>&1 &        STAGE: begin there again. Look: tail build-web/all.txt; where it stops, the last line says why
#   stages: native engine cook far plants see tiers second bundle page visit publish
#   The tree has to be clean and its `assets` its own: see and second write to assets/world, and what they write has to be committed
#   FARTIME=S    the far squares get so many seconds (nearest first); then it goes on with those that are finished, the others stay as the older light version
#   ONLY=1       this stage and no other           TIERS="1 0 2" (without it 1 and 0)           QUICK=1 packs in a tenth of the time, some percent more bytes           KEEP3=1 the world of tier 3 is not deleted before the bundle
#   PREV=DIR     build-web of an earlier run: its far squares and packed pieces are taken, so that only what has changed is made again
#   ENGINE=CMD   builds build-web/engine.js, engine.wasm and press.wasm in another way than tools/web_build.sh (emscripten 3.1.60 or newer)           VISIT=CMD   is called with the folder of the page, a folder for pictures and the tier
#   NOPHOTOS=1   the page goes out without the maker of heads (no web/vision here)
#   SERVER= DATA= PAGE=   the real addresses, by hand; without them the last stage makes a trial for this computer
cd "$(dirname "$0")/../.." || exit 1; T=$PWD; P=${PREV:-build-web}; TIERS=${TIERS:-1 0}; B=build-web; M=$B/cooked3; LOG=$T/$B/all.txt; mkdir -p $B/{farkeep,tmp,site,done}
say() { echo "$(date -u +%T) $*" | tee -a $LOG; }; die() { kill $W 2>/dev/null; say "STOPPED in $ST: $*"; exit 1; }; X="build/morningside"; [ -n "$DISPLAY" ] || X="xvfb-run -a $X"; T0=0; export T
A() { if [ -n "$AVAIL" ]; then $AVAIL; else awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; fi; }      # AVAIL=CMD says in another way how many MB are free
all="native engine cook far plants see tiers second bundle page visit publish"; [[ " $all " == *" ${1:-native} "* ]] || { echo "stages: $all"; exit 2; }; run=${all#*${1:-native}}; run="${1:-native}$run"; [ -n "$ONLY" ] && run=${1:-native}
stage() { [[ " $run " == *" $1 "* ]] || return 1; ST=$1; local a; a=$(A); [ $a -ge $2 ] || die "$a MB free, $2 needed"; say "$1: begins, $a MB free"; T0=$SECONDS; watch & W=$!; }
# beside every stage: the most that one program of this tree took, the most this tree's build-web held, and the least the machine had left
watch() { local m=0 d=0 f=999999 r k; while :; do for k in $(pgrep -f 'morningside|web_bundle|em\+\+|wasm-opt|chrome-headless|cc1plus|node '); do [ "$(readlink /proc/$k/cwd 2>/dev/null)" = "$T" ] || continue; r=$(awk '/^VmRSS/{print int($2/1024)}' /proc/$k/status 2>/dev/null); [ "${r:-0}" -gt $m ] && m=$r; done; r=$(A); [ ${r:-999999} -lt $f ] && f=$r; r=$(du -sm $B 2>/dev/null | cut -f1); [ ${r:-0} -gt $d ] && d=$r; echo "$m $d $f" > $B/done/$ST.mem; sleep 1; done; }
over() { kill $W 2>/dev/null; read m d f < $B/done/$ST.mem; say "$ST: done in $((SECONDS - T0)) s. Largest program $m MB, folder up to $d MB, least free $f MB. $*"; }
[ -L assets ] && [ -z "$ASSETS" ] && { echo "assets in $T is a link into another tree, and the stages see and second write to assets/world: give a tree with assets of its own, or ASSETS=1 if that other tree may be changed"; exit 2; }
[ -e assets/world/seen.blk ] || { echo "no assets in $T"; exit 2; }; say "== $(git log -1 --format='%h %s' | cut -c1-90), tiers $TIERS"
[ $B -ef $P ] || { for d in farkeep tmp; do [ -d $P/$d ] && [ -z "$(ls $B/$d)" ] && cp -al $P/$d/. $B/$d/; done; }
if stage native 2000; then [ -f build/build.ninja ] || cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release > build-web/cmake.txt 2>&1; ninja -C build > $B/native.txt 2>&1 || die "$(grep -m1 error $B/native.txt)"; python3 tools/check_shaders.py > $B/shaders.txt 2>&1 || die "shaders"; over; fi
if stage engine 2000; then rm -f $B/done/engine.txt; sed '/^if \[ -z "$SKIPCOOK"/,$d' tools/web_build.sh > $B/engine.sh; ${ENGINE:-sh $B/engine.sh} > $B/engine.txt 2>&1 || die "$(grep -m1 -i error $B/engine.txt || tail -1 $B/engine.txt)"
  for f in engine.js engine.wasm press.wasm; do [ -s $B/$f ] || die "$f is missing, see $B/engine.txt"; done; emcc --version | head -1 | grep -o '[0-9]*\.[0-9]*\.[0-9]*' | head -1 > $B/done/engine.txt; over "emscripten $(cat $B/done/engine.txt), engine $(stat -c %s $B/engine.wasm) bytes"; fi
if stage cook ${COOKMB:-9500}; then rm -rf $M; NOPICS=1 BIRDLIST=1 $X --cook $B/cooked 3 > $B/c3.txt 2>&1 || die "$(tail -1 $B/c3.txt | cut -c1-120)"; cp assets/world/seen.blk $M/seen.blk; over "$(du -sm $M | cut -f1) MB written"; fi
if stage far ${FARMB:-4000}; then O=$B/farout; rm -rf $O; mkdir $O; F="$X --far $M $O"; export FARKEEP=$B/farkeep      # into a folder of its own: a world that is half way through keeps the far squares it has
  if [ -z "$FARNOW" ]; then timeout -k 5 ${FARTIME:-20000} $F > $B/far.txt 2>&1; r=$?; n=$(ls $FARKEEP | wc -l)
    if [ $r = 124 ]; then [ -z "$FARMORE" ] || die "time is up, $n squares are kept, begin here again"; say "  time is up, $n squares are kept: with those"; export FARNOW=1; elif [ $r != 0 ]; then die "$n squares are kept, begin here again: $(tail -1 $B/far.txt | cut -c1-90)"; fi; fi
  [ -z "$FARNOW" ] || $F > $B/farnow.txt 2>&1 || die "$(tail -1 $B/farnow.txt | cut -c1-120)"; unset FARNOW
  rm -f $M/far.blk $M/shade?.blk $M/squarefar*.blk $M/squarefine*.blk; mv $O/* $M/; rmdir $O; over "$(cat $B/far.txt $B/farnow.txt 2>/dev/null | grep -a 'as they were' | tail -1), $(ls $M | grep -c squarefar) squares in the world"; fi
if stage plants ${FARMB:-4000}; then $X --plants $M $M > $B/plants.txt 2>&1 || die "$(tail -1 $B/plants.txt | cut -c1-120)"; over "$(tail -1 $B/plants.txt | cut -c1-120)"; fi
if stage see 4000; then REACH=$B/ways.txt $X --cooked $M --walk tests/walks.txt > $B/walks.txt 2>&1; [ -s $B/ways.txt ] || die "no places to stand: $(tail -1 $B/walks.txt | cut -c1-120)"; a=$(stat -c %s $M/seen.blk); AGAIN=${AGAIN:-2} WAYS=$B/ways.txt $X --see $M 4 -200,-340,215,340 > $B/see.txt 2>&1 || die "$(tail -1 $B/see.txt | cut -c1-120)"; cp $M/seen.blk assets/world/seen.blk; over "$a bytes before, $(stat -c %s $M/seen.blk) now. COMMIT assets/world/seen.blk. Walks: $(tail -1 $B/walks.txt | cut -c1-120)"; fi
tiers() { for t in $TIERS; do NOPICS=1 $X --tex 128 --cooked $M --cook $B/cooked $t > $B/ct$t.txt 2>&1 || die "tier $t: $(tail -1 $B/ct$t.txt)"; rm -f $B/cooked$t/gate.txt*; say "  tier $t: $(du -sm $B/cooked$t | cut -f1) MB"; done; tools/gate_lists.sh "$TIERS" > $B/gates.txt 2>&1 || die "lists: $(tail -1 $B/gates.txt)"; }
if stage tiers 5000; then tiers; over; fi
if stage second 5000; then n=0; for t in $TIERS; do cmp -s $B/cooked$t/gate.txt.things assets/world/gate$t.txt || { n=$((n + 1)); cp $B/cooked$t/gate.txt.things assets/world/gate$t.txt || die "assets/world cannot be written to"; }; done; if [ $n = 0 ]; then over "the lists of the first picture are as they were"; else tiers; over "$n lists were new: cooked again. COMMIT assets/world/gate*.txt"; fi; fi
if stage bundle 2500; then [ -n "$KEEP3" ] || rm -rf $M; python3 tools/web_bundle.py > $B/bundle.txt 2>&1 || die "$(tail -1 $B/bundle.txt)"; grep '^tier' $B/bundle.txt | cut -c1-230 | while read l; do say "  $l"; done; over "$(du -sm $B/site | cut -f1) MB"; fi
if stage page 1500; then
  [ ! -s $B/engine.wasm ] || python3 tools/cook/engine_in.py $B || die "the new engine does not go into $B/site"      # built again after the bundle: the page would go on with the old one
  [ -f web/bodies/7.bin ] || python3 tools/person/web_bodies.py web/bodies > $B/bodies.txt 2>&1 || die bodies; tools/ownhead/build.sh page $B/ownhead > $B/own.txt 2>&1 || die "$(tail -1 $B/own.txt)"; cp $B/ownhead/own.js $B/ownhead/own.wasm web/ownhead/; tools/licences.sh > /dev/null || die licences; (cd web && tar cf - --exclude=./dev --exclude=./test .) | tar xf - -C $B/site
  F=assets/ownhead/shared; mkdir -p $B/site/ownhead; cp $F/face.bin $B/site/ownhead/; python3 -c "
from PIL import Image
for n, s in (('skin_n', 2048), ('fine_0eye_n', 1024), ('fine_1hair_n', 1024)): Image.open(f'$F/{n}.jpg').convert('RGB').resize((s, s), Image.LANCZOS).save(f'$B/site/ownhead/{n}.jpg', quality=88)" || die heads; over; fi
if stage visit 4000; then [ -n "$VISIT" ] || die "no VISIT=CMD given: open the page of $B/site by hand, or begin again at publish"; for t in $TIERS; do $VISIT $T/$B/site $B/visit_$t $t > $B/visit_$t.txt 2>&1 || die "tier $t: $(tail -1 $B/visit_$t.txt | cut -c1-160)"; ! grep -o "at the door: [0-9]* needed" $B/visit_$t.txt | grep -qv ": 0 needed" || die "tier $t: $(grep -m1 -o "at the door: .*" $B/visit_$t.txt)"; say "  tier $t: $(tail -1 $B/visit_$t.txt | cut -c1-160)"; done; over "LOOK at $B/visit_*/"; fi
if stage publish 1500; then
  [ -n "$NOPHOTOS" ] || [ -f web/vision/vision_bundle.mjs ] || die "web/vision is missing (tools/fetch_vision.sh fetches it: the owner decides; NOPHOTOS=1 goes without). Everything before is finished"
  # Local addresses unless told otherwise: a trial for this computer. The folders for the partner need the real ones, and whoever starts that gives them by hand: SERVER=... DATA=... PAGE=... OUT=.../publish. They are written into the page, publish.py asks nobody
  U=http://127.0.0.1; v=$(cat $B/done/engine.txt 2>/dev/null); [ -z "$SERVER$DATA$PAGE" ] || [ "$(printf '3.1.60\n%s\n' "${v:-0}" | sort -V | head -1)" = 3.1.60 ] || die "the engine was built with emscripten ${v:-of unknown version}: only local addresses, a rehearsal"
  tools/publish.sh --server ${SERVER:-$U:8791/} --data ${DATA:-$U:8791/} --page ${PAGE:-$U:8790/columbia/} --out ${OUT:-$T/$B/try} ${NOPHOTOS:+--no-photos} > $B/publish.txt 2>&1 || die "$(tail -1 $B/publish.txt)"; over "$(head -4 $B/publish.txt | tr '\n' ' ' | cut -c1-300)"; fi
say "end"
