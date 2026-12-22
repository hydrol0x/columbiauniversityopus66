from hs import *
import json
P=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2b45d180dbc53719/poses_mine.json')); c=P['2264']
f=lambda n,u,v,x=-99.07: print('%-18s y %.2f z %.2f'%((n,)+tuple(onx(u,v,c,x)[1:])))
for n,u,v in (('lampL',118,205),('lampR',168,205),('lampL top',118,195),('lamp bot',115,216),('win1 L lintel',97,141),('win1 R',123,140),('cwin lintel L',139,142),('cwin R',173,143),('win3 L',188,144),('win3 R',217,143),('sill up L1',101,120),('panel z',113,130),('lintel up',125,81),('arch bot',200,82),('corner S',250,150),('corner N',63,170),('frieze L',101,65),('frieze R',236,66),('frieze top',200,64),('cornice bot',200,57),('door L',133,215),('door R',153,215),('win1 b',93,212),('win3 b',192,215)): f(n,u,v)
for n,u,v in (('cornice N corner',79,49),('apex',173,26),('cornice S',256,58)): f(n,u,v,-99.65)
