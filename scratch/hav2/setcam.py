import json,pickle
C,k=pickle.load(open('/tmp/claude-0/s/948675706019/scratchpad/hav2/ph2.pkl','rb')); p='/tmp/claude-0/s/948675706019/scratchpad/hav2/mycams.json'; m=json.load(open(p)); m['ph:2']={'cam':[float(x) for x in C],'k':k}; json.dump(m,open(p,'w'))
