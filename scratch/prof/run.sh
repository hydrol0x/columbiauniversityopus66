cd /home/user/columbiauniversityopus66; S=/tmp/claude-0/s/948675706019/scratchpad
t() { local n=$1; shift; ( TIMEFORMAT="$n user %U sys %S wall %R"; time "$@" >/dev/null 2>&1 ); }
for fr in 1 8; do for l in one five; do t "$l f$fr" xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex 512 --shots $S/prof/$l.txt $S/prof --size 640 360 --frames $fr; done; done
