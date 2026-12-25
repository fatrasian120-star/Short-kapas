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
# suasana: burung siang, jangkrik malam
for t in np.arange(.3,49,2.7): add(t+rng.uniform(0,1),chirp(),.035)
for t in np.arange(58,81,3.1): add(t+rng.uniform(0,1),chirp(),.03)
for t in np.arange(50.3,54.4,.45): 
    c=env(np.sin(2*np.pi*4300*tt(.18))*(np.sin(2*np.pi*55*tt(.18))>0),.01,.05);add(t,c,.07)
for t in np.arange(5,6.8,.3): add(t,noise(.35,300,1800),.05)
# langkah
for a,b,s,g in[(1.2,5.6,.36,.16),(6.4,11,.62,.15),(21.5,23.8,.2,.2),(34.8,36.5,.34,.16),(58.7,60.5,.2,.22),(73,75,.21,.2),(76.6,78.9,.45,.08)]:
    for t in np.arange(a,b,s): add(t,step(),g)
add(.15,sweep(230,150,.5,6),.1);add(8.0,sweep(420,140,.7,3),.1)
add(12.9,pop(),.2);add(14.65,ding(),.22);add(17.4,pop(),.25);add(19.95,pop(),.3);add(20.0,ding(),.1)
for t in np.arange(24.2,27.4,1.12): add(t,noise(.3,200,2500),.22);add(t+.45,thud(),.18)
for i in range(10): add(27.9+i*.36,thud(),.16);add(27.55+i*.36,pop(),.08)
add(31.2,noise(.7,100,1500),.2);add(31.6,noise(3.3,1500,7000),.07)
for t in (32,32.7,33.4,34.1): add(t,sweep(900,1400,.15),.06)
add(36.6,laugh(),.14);add(38.6,laugh(185),.12)
add(47.6,boing(),.1)
add(52.4,whoosh(2.1),.22);add(52.7,sweep(120,380,1.6,3),.07)
t=54.5;ay=sweep(500,900,.35,5)+0;add(t,ay,.05);add(t+.5,sweep(900,620,.45,6),.06)
for k in range(8): add(54.5+k*.507,thud(),.09)
for i,t in enumerate(np.arange(58.9,73,.42)): add(t+rng.uniform(0,.2),meow(rng.uniform(500,820)),.05 if t<61 else .075 if i%3==0 else .035)
add(60.9,whoosh(.6),.18);add(61.0,boing(),.14)
add(68.0,pop(),.2);add(70.9,boing(),.14)
add(75.3,sweep(600,110,.9,4),.13);add(76.5,whoosh(.5),.15)
for t in np.arange(76.8,78.8,.45): add(t,sweep(700,500,.08),.07)
add(79.0,thud(),.3);add(79.6,laugh(210),.16);add(79.8,laugh(150),.14)
for i in range(9): add(79.2+i*.3,meow(rng.uniform(550,850)),.07)
out=np.clip(out,-1,1)
w=wave.open(sys.argv[1],'w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close()
