M=/tmp/claude-0/s/948675706019/scratchpad/m5
shot(){ xvfb-run -a ./build/morningside --shots $M/E.txt $M/$1 --size 1512 900 --frames 64 $2 > $M/$1.log 2>&1; }
ninja -C build 2>&1 | grep -E "error|FAILED"; shot Enew "--scale 1"; shot Enew2 "--scale 1"
rm -rf /tmp/keep; mkdir /tmp/keep; cp -r src shaders /tmp/keep/; cp $M/old/src/* src/ ; cp $M/old/shaders/* shaders/; touch src/*; ninja -C build 2>&1 | grep -E "error|FAILED"; shot Eold
cp /tmp/keep/src/* src/; cp /tmp/keep/shaders/* shaders/; touch src/*; ninja -C build 2>&1 | grep -E "error|FAILED"; echo done
