import json,subprocess,time,os,sys
S='/tmp/claude-0/s/948675706019/scratchpad/loc'
Q=sys.argv[1:]
seen=json.load(open(S+'/index.json')) if os.path.exists(S+'/index.json') else {}
for q in Q:
    r=subprocess.run(['curl','-s','--max-time','60',f'https://www.loc.gov/pictures/search/?q={q.replace(" ","+")}&fo=json&c=100'],capture_output=True,text=True).stdout
    try: d=json.loads(r)
    except Exception as e: print(q,'failed',r[:80]); time.sleep(5); continue
    n=0
    for x in d.get('results',[]):
        k=x.get('pk') or x['links']['item']; 
        if k in seen: continue
        seen[k]=dict(title=x.get('title','')[:160],date=x.get('created_published_date',''),img=x.get('image',{}).get('full',''),item=x['links']['item'],q=q); n+=1
    print(q,d['search']['hits'],'new',n); time.sleep(2)
json.dump(seen,open(S+'/index.json','w'),indent=0)
