# mk.py NAME IDS...: list of our views at the time of each photograph (positions only)
import json,sys
S='/tmp/claude-0/s/948675706019/scratchpad/'; J=json.load(open(S+'ownphotos/list.json')); C=json.load(open(S+'skyphoto/allcams.json'))
try:
    for k,v in json.load(open(S+'skyphoto/cams.json')).items():
        if k not in C or v['inl']>=C[k]['inl']: C[k]=dict(cam=v['cam'],fit='h',inl=v['inl'])
    json.dump(C,open(S+'skyphoto/allcams.json','w'),indent=0)
except Exception as e: print(e)
WX={14:'clear',8:'clear',36:'clear',39:'clear',38:'clear',40:'clear',37:'clear',61:'clear',59:'clear',60:'clear',27:'clear',28:'clear',29:'clear',30:'fair',41:'clear',43:'clear',44:'clear',45:'clear',46:'clear',0:'fair',58:'broken',57:'broken',63:'broken',64:'broken',48:'broken',6:'veil',22:'veil',72:'overcast',67:'overcast',15:'clear',55:'wet',20:'broken',4:'clear',62:'clear'}
with open(S+'skytime/'+sys.argv[1]+'.txt','w') as f:
    for i in sys.argv[2:]:
        t=J[int(i)][0]; f.write('p%s at:%s%s-%s%s:%s %s\n'%(i,t[5:7],t[8:10],t[11:13],t[14:16],WX[int(i)],' '.join('%.3f'%q for q in C[i]['cam'])))
