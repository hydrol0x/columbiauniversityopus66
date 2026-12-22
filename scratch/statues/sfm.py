import subprocess,sys,os
os.environ.update(FRAMES='/tmp/claude-0/s/948675706019/scratchpad/all',ELOFTR='/tmp/claude-0/s/948675706019/scratchpad/match/eloftr_outdoor_opt.onnx',MORNINGSIDE_CACHE='/tmp/claude-0/s/948675706019/scratchpad/texcache')
def go(*a): r=subprocess.run(['ven/bin/python',*a],capture_output=True,text=True); print('\n'.join(l for l in (r.stdout+r.stderr[-1500:]).splitlines() if not l[:3] in ('I20','W20')),flush=True)
if sys.argv[1]=='fc':
    go('simjob.py','fr','12797,12857,12917,13036,13096,13216,13336,13396'); go('mvs.py','fr','-9.4','-5.6','6.4','8.7','-.5','2.8','12797,12857,12889,12917,12944,12965,12985,13000,13020,13036,13060,13085,13109,13134,13156,13190,13219,13276,13336,13396,13430,13460'); go('sfm_one.py','fc','6'); go('sfm_one.py','fm','6')
else: go('sfm_one.py',*sys.argv[1:])
