import re,sys
# conf.py FILE            list conflicts;  conf.py FILE o t b ...  resolve: o ours, t theirs, b both
f=sys.argv[1]; s=open(f).read(); p=re.compile(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',re.S); c=sys.argv[2:]
if not c:
    for i,m in enumerate(p.finditer(s)): print('####',i); print('OURS\n'+'\n'.join(l[:int(2600)] for l in m[1].split('\n'))); print('THEIRS\n'+'\n'.join(l[:2600] for l in m[2].split('\n')))
else:
    it=iter(c); s=p.sub(lambda m:{'o':m[1],'t':m[2],'b':m[1]+m[2]}[next(it)],s); open(f,'w').write(s)
