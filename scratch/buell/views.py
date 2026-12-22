import json,sys,subprocess,os
P=json.load(open(os.environ['POSES'])); out=sys.argv[1]; L=[]
X={'south':'south overcast 63 -46.5 1.7 112 24 80','east':'east overcast 84 -36 1.7 172 8 55','se':'se overcast 80 -47 1.7 150 10 50','dusk':'dusk dusk 62 -11 1.7 -103 8 58','sw':'sw overcast 41 -47 1.7 38 9 55','air':'air overcast 84 -58 74 135 -32 45','airn':'airn overcast 46 -6 72 -62 -35 45','es':'es overcast 77 -40.5 1.7 172 12 60','roofn':'roofn overcast 58 -6 13 -90 0 45','door':'door overcast 57.9 -17.2 1.6 -90 5 60','ne':'ne overcast 78 -14 1.7 -135 6 50'}
for a in sys.argv[2:]:
    if a in X: L.append(X[a])
    else: p=P[a]; L.append('f%s overcast %.3f %.3f %.3f %.3f %.3f %.3f'%(a,*p[:6]))
os.makedirs(out,exist_ok=True); open(out+'/l.txt','w').write('\n'.join(L)+'\n')
subprocess.run(['xvfb-run','-a','-s','-screen 0 1280x800x24','./build/morningside','--tex','512','--shots',out+'/l.txt',out,'--size','960','540','--frames','4'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); print(os.listdir(out))
