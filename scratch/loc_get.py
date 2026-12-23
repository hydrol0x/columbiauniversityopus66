import json,os,re,subprocess,time
S='/tmp/claude-0/s/948675706019/scratchpad/loc'; d=json.load(open(S+'/index.json')); os.makedirs(S+'/img',exist_ok=True); L=[]
bad=re.compile(r'(missouri|south carolina|, mo\.?|mississippi|lincoln school|125th|district of columbia|washington, d|british columbia|convocation|canteen|bain news|cartoon|football|track|crew|cemetery|general grant national|philippines|virginia|, d\.c|harlem hospital)',re.I)
good=re.compile(r"(columbia univ|low (memorial )?library|barnard college|grant'?s tomb|riverside (church|park|dr)|morningside|st\.? john the divine|cathedral of (st|saint)|st\.? luke'?s|union theological|teachers'? college|claremont ave|11[0-6]th st|12[0-3](th|st|nd|rd) st|tom's rest|kent hall|earl hall|schermerhorn|avery hall|fayerweather|alma mater|sakura|butler library)",re.I)
for k,v in d.items():
    t=v['title']; u=v['img']
    if not u or 'notdigitized' in u or bad.search(t) or not good.search(t): continue
    if not re.search(r'new york|manhattan|n\.y|columbia univ|broadway|amsterdam|riverside|morningside|barnard|divine|grant',t,re.I): continue
    u=u if u.startswith('http') else 'https:'+u; u=u.replace('_150px.jpg','v.jpg'); L.append((k,t,v['date'],u))
L.sort(key=lambda q:(0 if '/vrg/' in q[3] else 1 if '/highsm/' in q[3] else 2 if 'habs' in q[3] else 3,q[1])); print(len(L))
out=open(S+'/list.txt','w')
for k,t,dt,u in L[:420]:
    f=re.sub(r'[^a-z0-9]+','_',t.lower())[:70].strip('_')+'_'+os.path.basename(u); p=S+'/img/'+f
    big=u.replace('r.jpg','v.jpg').replace('pr.jpg','pv.jpg') if '/vrg/' in u or '/highsm/' in u else u
    if not os.path.exists(p):
        for w in dict.fromkeys((big,u)):
            r=subprocess.run(['curl','-sf','--max-time','60','-o',p,w]); 
            if r.returncode==0 and os.path.getsize(p)>4000: break
        time.sleep(.6)
    if os.path.exists(p): out.write(f'{f} | {t} | {dt} | {u}\n'); out.flush()
print('done',len(os.listdir(S+'/img')))
