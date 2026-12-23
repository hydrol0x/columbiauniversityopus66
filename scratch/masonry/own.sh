# morningside own views: list file, out folder, [NOCORNERS]
[ -n "$3" ] && export $3
xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $1 $2 --size 1600 900 --frames 6 2>&1 | grep -iE "error|earl:|corners" 
