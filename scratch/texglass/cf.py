import re,sys,subprocess
B=subprocess.run(['git','merge-base','HEAD','origin/main'],capture_output=True,text=True).stdout.strip()
for f in sys.argv[1:]:
    s=open(f).read()
    for k,m in enumerate(re.finditer(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',s,re.S)):
        print(f'######## {f} #{k} line {s[:m.start()].count(chr(10))+1}')
        a,b=m[1].split('\n'),m[2].split('\n'); base=subprocess.run(['git','show',B+':'+f],capture_output=True,text=True).stdout.split('\n')
        for t,L in (('MINE',a),('MAIN',b)):
            for l in L:
                if l and l not in base: print(f'{t}: {l[:1500]}')
