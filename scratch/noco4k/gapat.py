# runs build/morningside --gaps with GAPAT
import subprocess,os
for x in ('-114.5','-111','-108','-104','-101'):
    r=subprocess.run(['xvfb-run','-a','./build/morningside','--gaps'],env=dict(os.environ,GAPAT=x+',132.5,136'),capture_output=True,text=True); print(x); print('\n'.join(l for l in r.stdout.splitlines() if l.startswith('y '))[:1600])
    subprocess.run(['true'])
