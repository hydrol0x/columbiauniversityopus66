import sys; sys.path.insert(0,sys.path[0]); from tune import *
secs=list(map(int,sys.argv[1].split(','))); L=mk(); L.ev=.4; i=IDX['M_HERRINGBONE']
for r in map(float,sys.argv[2].split(',')):
    L.m[i,1,1]=r; L.tm.write(L.m.tobytes()); print('=== rough x',r); run(secs,['M_HERRINGBONE'],lambda s:ours(L,s,3))
