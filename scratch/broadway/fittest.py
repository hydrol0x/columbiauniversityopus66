# run only the terrain part of cook_world.py with a trial cell table, and look at the result
import sys,os,numpy as np
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ad2a2e1538358379f'; sys.path.insert(0,W+'/tools')
S='/tmp/claude-0/s/948675706019/scratchpad'
src=open(W+'/tools/cook_world.py').read().split('with open(f"{OUT}/terrain.bin"')[0]
sys.argv=['x',S+'/broadway/rawt',S+'/broadway/outt']; exec(src); 
np.save(S+'/broadway/NZ_new.npy',NZ); 
