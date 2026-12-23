import os; os.environ['DG']='0'
exec(open('/tmp/claude-0/s/948675706019/scratchpad/uris4k_t/sf.py').read())
V={v_['q']:v_ for v_ in Vw}
def ray(q,u,w): v_=V[q]; X=(u/2-v_['tx'])/v_['s']-1920; Y=(w/2-v_['ty'])/v_['s']-1080; d=np.array([X/v_['f'],Y/v_['f'],1.])@v_['B']; return v_['p'],nz(d)
def meet(L):
    A=np.zeros((3,3)); b=np.zeros(3)
    for q,u,w in L: o,d=ray(q,u,w); P=np.eye(3)-np.outer(d,d); A+=P; b+=P@o
    x=np.linalg.solve(A,b); return x,[round(float(np.linalg.norm(np.cross(x-ray(*l)[0],ray(*l)[1]))),2) for l in L]
print('hole',meet([('drone2:388',232,146),('drone1:222',243,152),('kid:1284',316,163)]))
for q in V: print(q,'line az',round(float(np.degrees(np.arctan2(*(V[q]['p'][:2]-[0,53])[::-1]))),0))
