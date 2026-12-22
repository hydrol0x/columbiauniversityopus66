import sys,re,io,json,tarfile,os
src=open('/tmp/claude-0/s/948675706019/scratchpad/pod/client.py').read(); cut=re.search(r'^(def main|if __name__)',src,re.M)
sys.argv0=' '.join(sys.argv[1:]); sys.argv=['client.py']; ns={'__name__':'x','__file__':'/tmp/claude-0/s/948675706019/scratchpad/pod/client.py'}; exec(compile(src[:cut.start()] if cut else src,'client','exec'),ns)
B='/home/user/columbiauniversityopus66/assets/bake/'
for p in (sys.argv0 or 'clear dusk golden overcast summer').split():
    with tarfile.open(fileobj=io.BytesIO(ns['call']('/tar',json.dumps([B+'gi0_%s.pak'%p,B+'gi1_%s.pak'%p,B+'sky_%s.pak'%p]).encode()))) as t:
        for x in t:
            d=t.extractfile(x).read(); f=B+os.path.basename(x.name); open(f+'.new','wb').write(d); os.replace(f+'.new',f); os.utime(f,(x.mtime,x.mtime)); print(os.path.basename(f),len(d))
