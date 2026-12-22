# srv.sh start|stop : one persistent renderer for this worktree (kept idle between commands)
U=/tmp/claude-0/s/948675706019/scratchpad/uppercampus; D=$U/srv
case $1 in
start) $0 stop; mkdir -p $D; rm -f $D/in $D/out; mkfifo $D/in; (cd ${WT:-$PWD}; MEASURE=1 LP_NUM_THREADS=${LP:-3} setsid nohup xvfb-run -a -s "-screen 0 1280x800x24" ./build/morningside --tex ${TEX:-256} --shots - $D --size ${SZ:-640 360} --frames ${FR:-2} < <(exec 3<>$D/in; echo $BASHPID > $D/catpid; exec cat <&3) > $D/out 2>$D/err & echo $! > $D/pid);;
stop) [ -f $D/pid ] && { kill -- -$(cat $D/pid) 2>/dev/null; kill $(cat $D/catpid) 2>/dev/null;  rm -f $D/pid; } ; true;;
esac
