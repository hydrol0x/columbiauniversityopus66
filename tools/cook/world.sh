S=${LOGS:-/tmp}; cd "$(dirname "$0")/../.."; M=build-web/cooked3; X="xvfb-run -a build/morningside"; ninja -C build 2>&1 | tail -1; git log --oneline -1 | cat; date -u +%T
rm -f $M/far.blk $M/shade0.blk $M/shade1.blk
NOPICS=1 BIRDLIST=1 $X --cook build-web/cooked 3 > $S/5c3.log 2>&1 || { echo COOK3; tail -3 $S/5c3.log; exit 1; }; cp assets/world/seen.blk $M/seen.blk; echo "cook 3 $(date -u +%T)"
FARKEEP=build-web/farkeep $X --far $M $M > $S/5far.log 2>&1 || { echo FAR; exit 1; }; grep "as they were" $S/5far.log; $X --plants $M $M > /dev/null 2>&1 || exit 1; $X --shades $M $M > /dev/null 2>&1 || exit 1; echo "far $(date -u +%T)"
for t in 1 0 2; do NOPICS=1 $X --tex 128 --cooked $M --cook build-web/cooked $t > $S/5c$t.log 2>&1 || { echo COOK $t; exit 1; }; echo "tier $t $(date -u +%T)"; done
(cd build-web; sha1sum cooked3/{world,walk,seen,far,shade0,shade1}.blk cooked{0,1,2}/world.blk | awk '{print substr($1,1,12), $2}'); echo SUMS
tools/gate_lists.sh "1 0 2" build-web/gate_lists; echo "lists $? $(date -u +%T)"
