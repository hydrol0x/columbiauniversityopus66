# pick.py NAMES [LIST]: the named shots of tests/trailer.film, each with all that was set before it, to the screen
import sys
want=sys.argv[1].split(','); state={}; on=None; out=[]
for l in open(sys.argv[2] if len(sys.argv)>2 else 'tests/trailer.film').read().split('\n'):
    c=l.split(' ')[0]
    if c=='name':
        on=l[5:] in want
        if on: out+=list(state.values())+[l]
    elif c in ('dolly','at','go','wait'):
        if on: out.append(l)
        state.pop('pass',None)
    elif c and c[0]!='#':
        state.pop(c,None); state[c]=l; on and out.append(l)
print('\n'.join(out))
