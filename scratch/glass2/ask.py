# ask.py OUTDIR [reload] VIEW|"NAME LINE"... : pictures from the open engine(s). VIEW FILM:SEC, or NAME=preset,x,y,z,yaw,pitch,fov
import sys,os,time,shutil,re; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); a=sys.argv[1:]; sys.argv=[sys.argv[0]]
import film as F
o='/tmp/claude-0/s/948675706019/scratchpad/glass2/'+a.pop(0); os.makedirs(o,exist_ok=True); D='/tmp/gl2/'; L={'0':[],'1':[]}; N={'0':[],'1':[]}
if a and a[0]=='reload': a.pop(0); L['0'].append('reload'); L['1'].append('reload')
if a and a[0]=='quit': [open(D+'req'+t,'w').write('quit') for t in '01']; sys.exit()
only=os.environ.get('CAM')
for q in a:
    if '@' in q:      # FILM:SEC@preset : the film's camera under another light, saved as FILM_SEC_label
        q,pr=q.split('@',1); f,z=F.view(q); F.size(1920,1080); lab=re.sub('[^a-z0-9]','',pr.lower()); n=f'{f}_{int(z):04d}_{lab}'; L['0'].append(f'{n} {pr} '+' '.join('%.4f'%v for v in F.cam(f,z))); N['0'].append(n); continue
    if '=' in q: n,l=q.split('='); t=only or '0'; L[t].append(n+' '+l.replace(',',' ')); N[t].append(n); continue
    f,s=F.view(q); F.size(1920,1080); t=only or ('1' if f=='tour' else '0'); n=f'{f}_{int(s):04d}'; L[t].append(f'{n} {F.preset(f,s)} '+' '.join('%.4f'%v for v in F.cam(f,s))); N[t].append(n)
for t in '01':
    if not N[t]: continue
    if os.path.exists(D+'ok'+t): os.remove(D+'ok'+t)
    open(D+'tmp'+t,'w').write('\n'.join(L[t])); os.rename(D+'tmp'+t,D+'req'+t)
for t in '01':
    k=time.time()
    while N[t] and not os.path.exists(D+'ok'+t) and time.time()-k<400: time.sleep(.2)
    for n in N[t]: shutil.copy('/tmp/gl2out/'+n+'.png',o+'/'+n+'.png') if os.path.exists('/tmp/gl2out/'+n+'.png') else print('missing',n)
    if N[t]: print(''.join([l for l in open(D+'err'+t) if 'rror' in l or 'pictures' in l or 'warn' in l][-6:]))
