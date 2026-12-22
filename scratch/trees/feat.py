"""features_t.json = features.json with the trees of the edited layout (for overlays only)"""
import sys,json,subprocess,importlib.util,os
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/trees'); from geo import *
os.chdir(W); sys.path.insert(0,W+'/tools')
def load(p,n): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
base='198dcb1'; old=B+'/layout_old.py'
if not os.path.exists(old): open(old,'w').write(subprocess.run(['git','show',base+':tools/campus_layout.py'],capture_output=True,text=True).stdout)
N=load(W+'/tools/campus_layout.py','ln').TREES; O=load(old,'lo').TREES
F0=B+'/features_base.json'
if not os.path.exists(F0): open(F0,'w').write(subprocess.run(['git','show',base+':assets/world/features.json'],capture_output=True,text=True).stdout)
F=json.load(open(F0)); K={(round(t[0],1),round(t[1],1)) for t in O}; T=[t for t in F['trees'] if (round(t[0],1),round(t[1],1)) not in K]; print(len(F['trees']),len(T),len(O),len(N)); F['trees']=T+[[t[0],t[1],t[2],t[3],round(gz(t[0],t[1]),2)] for t in N]; json.dump({'trees':F['trees']},open(B+'/features_t.json','w'))
