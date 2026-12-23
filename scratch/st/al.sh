# render Alma from the solved cameras: al.sh NAME
S=/tmp/claude-0/s/948675706019/scratchpad; cd $S/st
python3 rs.py $1 2560 1440 $(python3 - <<'P'
import json
S='/tmp/claude-0/s/948675706019/scratchpad/st/'
print(' '.join('%s=%s@%su_%s.jpg'%(k,','.join('%.4f'%a for a in c),S,k) for k,c in json.load(open(S+'apose.json')).items()))
P
) 240 256
