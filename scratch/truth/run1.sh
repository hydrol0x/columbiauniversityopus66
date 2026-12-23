# run1.sh NAME: one viewpoint of $S/truth/shots.txt, traced and drawn (on the rented machine)
S=/tmp/claude-0/s/948675706019/scratchpad; mkdir -p $S/truth/o; grep "^$1 " $S/truth/shots.txt > $S/truth/o/$1.txt; read n pr x y r < $S/truth/o/$1.txt
MEASURE=2 TRUTH=${SPP:-48} TRUTHAT=$x,$y xvfb-run -a ./build/morningside --tex 1024 --shots $S/truth/o/$1.txt $S/truth/o --size 960 540 --frames 24 2>&1 | grep -iE "error|^$1:"
