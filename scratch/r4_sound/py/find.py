import json,re,sys,csv
M='/tmp/claude-0/s/948675706019/scratchpad/r4_sound/meta/'
L={}
for s in('dev','eval'):
    for r in csv.DictReader(open(M+f'FSD50K.ground_truth/{s}.csv')): L[r['fname']]=(s,r['labels'])
D={}
for s in('dev','eval'):
    for k,v in json.load(open(M+f'FSD50K.metadata/{s}_clips_info_FSD50K.json')).items():
        if 'zero' in v['license']: D[k]=dict(v,set=s,labels=L.get(k,('',''))[1])
if __name__=='__main__':
    lab,rx,n=sys.argv[1],re.compile(sys.argv[2],re.I),int(sys.argv[3]); neg=re.compile(sys.argv[4],re.I) if len(sys.argv)>4 else None; c=0
    for k,v in D.items():
        t=v['title']+' | '+re.sub(r'<[^>]+>|\s+',' ',v['description'])+' | '+' '.join(v['tags'])
        if (lab=='-' or re.search(lab,v['labels'])) and rx.search(t) and not(neg and neg.search(t)):
            c+=1
            if c<=n: print(k,v['set'][0],v['uploader'],'|',t[:230].replace('\n',' '),'|',v['labels'][:60])
    print(c,'hits')
