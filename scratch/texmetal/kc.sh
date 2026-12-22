# kc.sh OUTDIR name:view:u:v:w ... (renders with morningside, so slot sends it to the graphics machine)
S=/tmp/claude-0/s/948675706019/scratchpad; O=$S/texmetal/$1; mkdir -p $O; shift
for q in "$@"; do IFS=: read n f s u v w h <<< "$q"; python3 $S/film.py crop $O/$n.jpg $f:$s $u $v $w $h 2>&1 | tail -1; done
