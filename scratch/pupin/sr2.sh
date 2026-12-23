cd /tmp/claude-0/s/948675706019/scratchpad/pupin
for a in "522.4 .35 sr522" "539.6 .3 sr539" "538.0 .3 sr538" "524.8 .3 sr524"; do set -- $a; [ -f $3.png ] || python3 sr.py $1 $2 $3.png 4; done
