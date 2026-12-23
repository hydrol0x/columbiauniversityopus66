import sys; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/'); import probe as P
L='light.frag'; O='spec = spec * (1. - .45 * po) + .16 * exp(-8.5 * nv) * po;'; N=lambda a,b,c:[(L,O,f"spec = spec * (1. - {a} * po) + {b} * exp(-{c} * nv) * po;")]
P.table(['tour:744','tour:750','tour:476','tour:1882','tour:1336','tour:328','tour:152','tour:168','tour:492','tour:584','tour:864','drone1:70','drone1:56','drone1:162','drone2:550','drone2:480'],
 [('base',[]),('low',N('.80','.16','8.5')),('steep',N('.80','.20','14.')),('none',N('1.','0.','1.'))],['HERRINGBONE','HEX','SLAB','LAWN','STEP','GRANITE','DECKBRICK'],P.S+'probeo/c')
