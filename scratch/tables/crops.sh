# bash crops.sh PREFIX name view U V W ... (runs morningside through video_match)
S=/tmp/claude-0/s/948675706019/scratchpad; P=$1; shift
while [ $# -ge 5 ]; do python3 $S/film.py crop $S/tables/${P}_$1.jpg $2 $3 $4 $5 || echo fail $1; shift 5; done
