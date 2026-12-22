cd /tmp/claude-0/s/948675706019/scratchpad/grass/basetree
xvfb-run -a -s "-screen 0 1280x800x24" env PASSTIME=1 DRAWSTATS=1 ./build/morningside --tex 1024 --shots ../base.txt ../base --size 960 540 --frames 8
python3 tools/video_match.py colour 446 684 910 1306 1456 1800 2264 332 328 1444 418 > ../colour_base.txt
