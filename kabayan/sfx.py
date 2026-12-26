import numpy as np,wave,sys
SR=44100;D=82.0;rng=np.random.default_rng(3);out=np.zeros(int(SR*D))
def add(t,x,g=1.0):
    i=int(t*SR);n=min(len(x),len(out)-i)
    if n>0: out[i:i+n]+=x[:n]*g
def tt(d): return np.arange(int(d*SR))/SR
def env(x,a=.005,r=.05):
    n=len(x);e=np.ones(n);na=min(n,int(a*SR));nr=min(n,int(r*SR));e[:na]=np.linspace(0,1,na);e[n-nr:]*=np.linspace(1,0,nr);return x*e
def sweep(f0,f1,d,h=1):
    t=tt(d);f=np.linspace(f0,f1,len(t));p=2*np.pi*np.cumsum(f)/SR;return env(sum(np.sin(p*k)/k for k in range(1,h+1)),.008,d*.4)
def noise(d,lo,hi):
    n=int(d*SR);X=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);X*=((f>lo)&(f<hi));x=np.fft.irfft(X,n);return env(x/(np.abs(x).max()+1e-9),.01,d*.3)
def thud(): return sweep(160,45,.22)+noise(.22,60,700)*.4
def step(): return noise(.07,100,900)
def pop(): return sweep(300,900,.09)
def boing(): t=tt(.55);return env(np.sin(2*np.pi*(220*t+18*np.sin(2*np.pi*9*t))),.01,.3)
def ding(): t=tt(1.0);return env((np.sin(2*np.pi*1568*t)+.6*np.sin(2*np.pi*2093*t)+.3*np.sin(2*np.pi*3136*t))*np.exp(-t*4),.002,.2)
def chirp(): 
    x=np.zeros(int(.4*SR))
    for k in range(3):
        s=sweep(2600+rng.uniform(-300,500),3800,.07);i=int(k*.11*SR);x[i:i+len(s)]+=s
    return x
def meow(f=600):
    d=rng.uniform(.35,.6);t=tt(d);fr=f*(1+.35*np.sin(np.pi*t/d))*(1-.2*t/d);p=2*np.pi*np.cumsum(fr)/SR
    return env(np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p)*(t/d),.05,.15)
def laugh(f=170):
    x=np.zeros(int(1.6*SR))
    for k in range(7):
        s=sweep(f*1.35-k*6,f,.13,8);i=int(k*.19*SR);x[i:i+len(s)]+=s*(1-k*.08)
    return x*.5
def whoosh(d=.8): return noise(d,300,3000)*np.sin(np.pi*tt(d)/d)
# waktu mengikuti transkrip narasi
for t in np.arange(.3,44,2.7): add(t+rng.uniform(0,1),chirp(),.03)
for t in np.arange(47.5,81,3.1): add(t+rng.uniform(0,.8),chirp(),.028)
for t in np.arange(44.2,47.3,.45): add(t,env(np.sin(2*np.pi*4300*tt(.18))*(np.sin(2*np.pi*55*tt(.18))>0),.01,.05),.06)
for t in np.arange(5.2,6.4,.3): add(t,noise(.35,300,1800),.04)
for a,b,st,g in[(2.1,5.2,.24,.14),(6.5,8.9,.5,.13),(9.3,10.9,.55,.12),(21.3,23.9,.17,.18),(31.3,32.7,.34,.15),(52.45,54.3,.2,.2),(69.5,71.5,.21,.18),(75.6,79,.45,.07)]:
    for t in np.arange(a,b,st): add(t,step(),g)
add(5.5,pop(),.14);add(5.75,ding(),.07);add(9.8,sweep(420,140,.7,3),.09)
add(11.6,ding(),.2);add(11.6,pop(),.15);add(13.0,pop(),.22);add(16.65,pop(),.28);add(16.7,ding(),.09)
for k in range(5): add(20.1+k*.22,sweep(500,900,.12),.05)
add(21.3,whoosh(.7),.12)
for t in (24.1,24.6): add(t,noise(.3,200,2500),.2);add(t+.35,thud(),.16)
for i in range(10): add(25.3+i*.3,pop(),.07);add(25.6+i*.3,thud(),.14)
add(28.6,noise(.6,100,1500),.18);add(28.8,noise(2.5,1500,7000),.06)
for t in (29.2,29.9,30.6): add(t,sweep(900,1400,.15),.05)
add(32.8,laugh(),.1);add(33.6,laugh(185),.08)
add(37.95,boing(),.08)
add(44.5,whoosh(2.2),.18);add(44.8,sweep(120,380,1.6,3),.06)
add(47.45,sweep(500,900,.35,5),.05);add(47.75,sweep(900,620,.45,6),.05)
for k in range(9): add(47.4+k*.507,thud(),.07)
for i,t in enumerate(np.arange(52.8,69,.55)): add(t+rng.uniform(0,.2),meow(rng.uniform(500,820)),.07 if within else .03) if False else add(t+rng.uniform(0,.2),meow(rng.uniform(500,820)),.07 if 54.3<t<57.1 else .025)
add(54.5,whoosh(.5),.14);add(54.6,boing(),.11)
add(65.85,pop(),.16);add(69.05,boing(),.09)
add(73.0,sweep(600,110,.9,4),.11);add(75.4,whoosh(.5),.13)
for t in np.arange(76,79,.5): add(t,sweep(700,500,.08),.06)
add(79.7,thud(),.22);add(80.2,laugh(210),.09)
for i in range(6): add(80.2+i*.22,meow(rng.uniform(550,850)),.05)
out=np.clip(out,-1,1)
w=wave.open(sys.argv[1],'w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close()
