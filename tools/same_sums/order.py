# calls (round brackets) in which two arguments each draw from a random generator or change something: their order is the compiler's choice
import re,sys,subprocess
KEEP="area_traffic area_vehicles area_riverside area_riders area_shades b_chapel_inside".split()
import glob,os
OUT="flora_lawns masonry_test pushplates surface_test inside_kit inside_things inside_bake".split()
fs=[f for f in sorted(glob.glob('src/*.cpp')) if (lambda n:(n in KEEP) if n.startswith(('b_','area_')) else not(n in OUT or n.startswith('in_')))(os.path.basename(f)[:-4])]+sorted(glob.glob('src/*.h'))+sorted(glob.glob('src/*.inl'))
draw=re.compile(r'\b\w+\.(?:f|range|gauss|i|next)\(|\b(?:rnd|rand|frand|ran|roll)\(')
for f in fs:
    t=open(f,errors='replace').read(); t=re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:' '*len(m[0]) if '\n' not in m[0] else re.sub(r'[^\n]',' ',m[0]),t,flags=re.S); t=re.sub(r'"(?:\\.|[^"\\\n])*"',lambda m:'"'+'_'*(len(m[0])-2)+'"',t)
    st=[]
    for k,c in enumerate(t):
        if c in '([{': st.append([c,k,[],k+1])
        elif c==',' and st: st[-1][2].append(t[st[-1][3]:k]); st[-1][3]=k+1
        elif c in ')]}' and st:
            o,a,args,l=st.pop(); args.append(t[l:k])
            if o=='(' and len(args)>1 and ';' not in t[a:k]:
                p=re.search(r'([\w>:\]]+)\s*$',t[max(0,a-60):a]); n=p[1] if p else ''
                if n in('for','if','while','switch','return',''): continue
                h=[x for x in args if draw.search(x) and not x.strip().startswith('[')]
                if len(h)>1: print(f'{f}:{t.count(chr(10),0,a)+1}: {n}({t[a+1:k][:150]})')
