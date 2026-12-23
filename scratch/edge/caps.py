import sys
# lids inside the open cathedral shell are left out until its helper closes it
inn=lambda l:(lambda a:125<float(a[0])<345 and -600<float(a[1])<-395)(l.split())
n=open('assets/world/caps.txt').read().splitlines(); r=n if '--all' in sys.argv else [l for l in n if not inn(l)]; print('lids',len(n),len(r)); open('assets/world/caps.txt','w').write('\n'.join(r)+'\n')
