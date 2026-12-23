import re,sys
from find import D
lab,rx=sys.argv[1],re.compile(sys.argv[2],re.I); neg=re.compile(sys.argv[3],re.I) if len(sys.argv)>3 else None; w=int(sys.argv[4]) if len(sys.argv)>4 else 110
for k,v in D.items():
    d=re.sub(r'<[^>]+>|\s+',' ',v['description']); t=v['title']+' '+d+' '+' '.join(v['tags'])
    if (lab=='-' or re.search(lab,v['labels'])) and rx.search(t) and not(neg and neg.search(t)): print(k,v['uploader'][:12],'|',v['title'][:45],'|',d[:w])
