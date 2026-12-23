cd $1; mkdir -p /tmp/tbx; echo "s -37 143 48.7 160 10 55 evening" | xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots - /tmp/tbx --size 640 360 --frames 4 2>&1 | grep -v "^street\|^riverside\|^edging" | tail -25 | cut -c1-600
# morningside
