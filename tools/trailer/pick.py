# pick.py NAMES: the named shots of tests/trailer.film, whole, to the screen
import sys
want=sys.argv[1].split(','); head=[]; blocks=[]
for l in open('tests/trailer.film').read().split('\n'):
    if l.startswith('light'): blocks.append([l])
    elif blocks: blocks[-1].append(l)
    else: head.append(l)
print('\n'.join(head+[l for b in blocks if any(l[:5]=='name ' and l[5:] in want for l in b) for l in b]))
