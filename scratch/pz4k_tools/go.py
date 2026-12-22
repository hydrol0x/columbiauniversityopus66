"""go.py TAG "SEC U V W H [name]" ...  crops film|ours from kept renders into pulitzer4k/TAG; prints the list of views when TAG starts with ="""
import sys,subprocess; S='/tmp/claude-0/s/948675706019/scratchpad'
T=sys.argv[1]; A=[a.split() for a in sys.argv[2:]]
if T.startswith('='):
    print(' '.join(dict.fromkeys('tour:'+a[0] for a in A))); sys.exit()
import os; os.makedirs(f'{S}/pulitzer4k/{T}',exist_ok=True)
for a in A: subprocess.run(['python3',S+'/pz4k_tools/cmp.py',f'{S}/pulitzer4k/{T}/{a[0]}{a[5] if len(a)>5 else ""}.jpg',f'{S}/pz4k_r/{T}','tour:'+a[0]]+a[1:5])
