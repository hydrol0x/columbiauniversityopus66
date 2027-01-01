# an own score for the trailer: piano, strings-like pad, low pulse; 80 to the minute, 41 bars of 3 s. python3 -I music.py OUT.wav
import numpy as np, sys, wave
R=48000; BAR=3.0; N=int(R*126); L=np.zeros(N); Rr=np.zeros(N); rng=np.random.default_rng(4)
hz=lambda m:440*2**((m-69)/12)
def put(s,t,pan,g):
    i=max(0,int(t*R)); n=min(len(s),N-i)
    if n<=0: return
    L[i:i+n]+=s[:n]*g*np.cos((pan+1)*np.pi/4); Rr[i:i+n]+=s[:n]*g*np.sin((pan+1)*np.pi/4)
def piano(m,v,d=4.5):
    t=np.arange(int(d*R))/R; f=hz(m); s=0
    for k in range(1,11):
        fk=f*k*np.sqrt(1+.00035*k*k)
        if fk>15000: break
        a=v**(.4*(k-1)/3)*k**-1.25; tau=(3.2*(220/f)**.45)/(1+.35*(k-1))
        for dt in (-.35,.3): s=s+a*.5*np.sin(2*np.pi*(fk+dt*.5)*t+rng.uniform(0,6))*(.75*np.exp(-t/tau)+.25*np.exp(-t/(tau*3)))
    k=int(.018*R); noise=np.convolve(rng.normal(size=k*3),np.ones(24)/24,'same')*np.exp(-np.arange(k*3)/k); s[:k*3]+=noise*.05*v
    s*=np.minimum(1,t/.004); s*=np.minimum(1,(d-t)/.4); return s*v
def pad(m,d,bright):
    t=np.arange(int(d*R))/R; f=hz(m); s=0
    for det in (-.09,-.03,.04,.1):
        ph=2*np.pi*hz(m+det)*t+.9*np.sin(2*np.pi*(4.7+det)*t+rng.uniform(0,6))*.02*f/100
        for k in range(1,9): s=s+np.sin(k*ph+rng.uniform(0,6))*k**-(2.3-bright)/4
    e=np.minimum(1,t/1.6)*np.minimum(1,(d-t)/1.8); return s*np.clip(e,0,1)**1.3
# D major: D  Bm7  G  A / D/F#  G  Em7  Asus ; (bass, chord)
P=[(38,[62,66,69,73]),(35,[62,66,69,71]),(43,[62,67,71,74]),(45,[61,64,69,76]),(42,[62,66,69,74]),(43,[62,67,71,78]),(40,[59,64,67,74]),(45,[62,64,69,76])]
#  card, first light, the flight, the walk, round the north, the rooms (quiet), street and snow, the walk through the year, the river, the title, the end
B=[P[k] for k in (0, 0,2, 3,0,1,2, 3,4, 5,6,7, 0,1,2,7, 1,2,4,5,6,7, 1,2, 0,7, 0,1,2,3,4,5,7, 2,3,7, 0,1,2, 0,0)]
E=[.18, .30,.38, .46,.58,.66,.70, .52,.56, .58,.62,.70, .76,.82,.86,.80, .48,.44,.44,.48,.50,.54, .58,.64, .70,.78, .88,.94,.98,1.,1.03,1.05,1.05, .90,.94,1., 1.05,1.08,1., .58,.35]
TOP=[69, 69,74, 73,78,78,74, 76,81, 78,79,76, 81,78,83,81, 71,74,78,74,79,76, 78,79, 81,81, 86,83,83,81,86,86,88, 90,88,85, 86,83,83, 86,86]
END=39      # the first bar of the end card
for b,((bass,ch),e) in enumerate(zip(B,E)):
    t0=b*BAR
    put(piano(bass,.5+.4*e,6),t0,-.15,.55*e+.12); 
    if 3<=b<16 or b>=22: put(piano(bass+12,.5*e,5),t0,-.1,.3*e)
    if b<END:
        seq=[0,1,2,3,2,1,2,3] if b>=4 else [0,2,1,3]
        for k,i in enumerate(seq):
            if b==END-1 and k>3: break
            put(piano(ch[i]+(12 if (12<=b<16 or b>=24) and k%4==3 else 0),.35+.4*e*(1 if k%4==0 else .8)+rng.uniform(-.04,.04)),t0+k*BAR/len(seq)+rng.uniform(-.006,.006),.35*(i-1.5)/1.5,.30*(.5+.5*e))
    put(piano(TOP[b],.45+.45*e,5),t0+.004,.2,.42*(.4+.6*e))
    if b>=3:
        g=.030*(e**1.6); d=BAR+1.6
        for m in ch: put(pad(m,d,.15+.35*e),t0-.5,.5*np.sin(m),g)
        put(pad(bass+12,d,.1),t0-.5,0,g*1.5); 
        if b>=4: put(pad(bass,d,.0),t0-.5,0,g*1.8)
        if b>=24 or 3<=b<7: 
            for m in ch[1:]: put(pad(m+12,d,.3),t0-.5,-.5*np.sin(m),g*.55)
    if 4<=b<16 or 23<=b<END:
        t=np.arange(int(.9*R))/R; th=np.sin(2*np.pi*(44*t+14*(1-np.exp(-t/.03))*.1))*np.exp(-t/.28)
        for q in (0,2): put(th,t0+q*BAR/4,0,.30*e**2)
# a hall: two different tails of falling noise
n=int(3.4*R); t=np.arange(n)/R
def tail(seed):
    x=np.random.default_rng(seed).normal(size=n); X=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/R); X*=1/(1+(f/3800)**2)*np.minimum(1,f/180); return np.fft.irfft(X,n)*np.exp(-t/.85)*np.minimum(1,t/.02)
def conv(a,b): m=len(a)+len(b); k=1<<int(np.ceil(np.log2(m))); return np.fft.irfft(np.fft.rfft(a,k)*np.fft.rfft(b,k),k)[:len(a)]
a,b=tail(1),tail(2); a/=np.sqrt((a*a).sum()); b/=np.sqrt((b*b).sum())
wl,wr=conv(L,a),conv(Rr,b); L=L+.42*wl; Rr=Rr+.42*wr
m=max(abs(L).max(),abs(Rr).max()); L=np.tanh(1.5*L/m)/np.tanh(1.5); Rr=np.tanh(1.5*Rr/m)/np.tanh(1.5)
x=np.stack([L,Rr],1)*.82; x[-R*2:]*=np.linspace(1,0,R*2)[:,None]
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); print('ok',x.shape,abs(x).max())
