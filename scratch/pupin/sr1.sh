cd /tmp/claude-0/s/948675706019/scratchpad/pupin
for a in "497.0 .35 sr497" "509.6 .35 sr509" "522.4 .35 sr522" "485.0 .4 sr485"; do set -- $a; python3 sr.py $1 $2 $3.png 4; done
