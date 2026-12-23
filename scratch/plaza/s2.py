exec(open('/tmp/claude-0/s/948675706019/scratchpad/plaza/solve.py').read().split("print('step edges")[0])
print('--- floor points')
for n,U,V in (('doorstep front L',1310,1590),('doorstep front R',1870,1545),('W jamb foot outer',2822,1482),('W jamb foot inner',2768,1482),('gate foot',2070,1515),('stone at gate',2100,1552)): print(n,np.round(onplane('z',46.75,U,V),3))
