import re,subprocess
g=lambda n,p:subprocess.run(['git','show',f':{n}:{p}'],capture_output=True,text=True,check=True).stdout
def three(b,o,t,sep):      # element-wise merge of lists; new elements of theirs are kept
    B,O,T=[re.split(sep,x) for x in (b,o,t)]; assert len(O)==len(B) or len(T)==len(B),(len(B),len(O),len(T)); R=[]
    for i in range(max(len(O),len(T))):
        b_=B[i] if i<len(B) else None; o_=O[i] if i<len(O) else b_; t_=T[i] if i<len(T) else b_
        if o_==t_: R.append(o_)
        elif t_==b_: R.append(o_)
        elif o_==b_: R.append(t_)
        else: print('BOTH',i,'base',b_,'| ours',o_,'| theirs',t_); R.append(None)
    return B,O,T,R
if __name__=='__main__':
    p='src/world.cpp'; b,o,t=g(1,p),g(2,p),g(3,p)
    kd=lambda s:re.search(r'kDepth\[N_LAYERS\] = \{(.*?)\}',s).group(1); r=three(kd(b),kd(o),kd(t),', '); print('depth',r[3])
    rw=lambda s:re.findall(r'/\* ([A-Z_]+)[^*]*\*/ (\{[^{}]*\})',s[s.index('kMat[M_COUNT]'):s.index('const float kDepth')]); 
    db,do,dt=map(dict,map(rw,(b,o,t)))
    for k in dt: print(k,'ours' if do.get(k)!=db.get(k) else '','theirs' if dt[k]!=db.get(k) else '',do.get(k),dt[k]) if do.get(k)!=dt[k] else None
    sm=lambda s:dict(re.findall(r'\{"(\w+)", (M_\w+)\}',s[s.index('Mat> SM'):s.index('Mat> SM')+3000])); a,c,e=map(sm,(b,o,t)); print('SM',{k:(a.get(k),c.get(k),e.get(k)) for k in {**c,**e} if c.get(k)!=e.get(k)})
