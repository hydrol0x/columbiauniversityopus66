import re,glob,os,struct,sys
names=[]
for t in re.search(r'enum Mat[^{]*\{(.*?)\}',re.sub(r'//.*','',open('src/world.h').read()),re.S).group(1).split(','):
    n=t.split('=')[0].strip()
    if n and n not in('M_LAYERS','M_COUNT'): names.append(n)
V=names.index('M_VERDIGRIS'); print('verdigris id',V,'of',len(names))
