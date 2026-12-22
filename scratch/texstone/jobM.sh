# before set: main's own code and sheets, same frames, same light. Built outside the work tree.
. /tmp/claude-0/s/948675706019/scratchpad/texstone/env.inc
M=/tmp/msrc_texstone; mkdir -p $M; rsync -a --delete --exclude .git --exclude build $REPO/ $M/ 2>/dev/null || { rm -rf $M; mkdir -p $M; (cd $REPO; tar c --exclude=.git --exclude=./build .) | tar x -C $M; }
cp -r $S/texstone/mainfiles/. $M/; cd $M; cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release >/dev/null; ninja -C build | tail -1
FRAMES=6 python3 $S/reshoot.py $S/texstone/shots0 $@
