import sys,re,difflib
def tok(s): return re.findall(r'[^,;(){} ]+|[,;(){}]| +',s)
def dd(a,b,n=160):
    out=[]
    for op,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op!='equal': out.append('  @%d -[%s] +[%s]'%(i,''.join(a[i:j])[:n],''.join(b[k:l])[:n]))
    return out
for f in sys.argv[1:]:
    t=open(f).read()
    for h,m in enumerate(re.finditer(r'<<<<<<< [^\n]*\n(.*?)\|\|\|\|\|\|\| [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',t,re.S)):
        o,b,th=[x.split('\n')[:-1] for x in m.groups()]; print('###',f,'hunk',h,'line',t[:m.start()].count('\n')+1,'ours/base/theirs lines',len(o),len(b),len(th))
        for name,x in (('OURS',o),('THEIRS',th)):
            print(name)
            sm=difflib.SequenceMatcher(None,b,x,autojunk=False)
            for op,i,j,k,l in sm.get_opcodes():
                if op=='equal': continue
                if op=='replace' and j-i==l-k:
                    for p,q in zip(b[i:j],x[k:l]): print(' ~line'); print('\n'.join(dd(tok(p),tok(q))[:14]))
                else:
                    for p in b[i:j]: print(' -',p[:260])
                    for q in x[k:l]: print(' +',q[:260])
