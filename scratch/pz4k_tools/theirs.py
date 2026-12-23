import re,sys
for f in sys.argv[1:]:
    s=open(f,encoding='utf8').read(); s,n=re.subn(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n',lambda m:m.group(2),s,flags=re.S); open(f,'w').write(s); print(f,n)
