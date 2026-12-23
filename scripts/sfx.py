"""Synthesised sound effects (no downloads), timed in frames against show.py.  python sfx.py sfx.wav"""
import sys,os,wave
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import show
SR=44100; rng=np.random.default_rng(3); mix=np.zeros(int((show.TOTAL/24+1)*SR))
def T(d): return np.arange(int(d*SR))/SR
def noise(d,lo,hi):
    n=int(d*SR); F=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); F[(f<lo)|(f>hi)]=0
    x=np.fft.irfft(F,n); return x/(np.abs(x).max()+1e-9)
def sweep(d,f0,f1): t=T(d); return np.sin(2*np.pi*(f0*t+(f1-f0)*t*t/(2*d)))
def env(x,a=0.005,r=5.0):
    t=np.arange(len(x))/SR; return x*np.minimum(1,t/a)*np.exp(-r*t)
def add(f,x,g):
    i=int((f-1)/24*SR); x=x[:len(mix)-i]; x=x.copy(); k=min(len(x),200); x[-k:]*=np.linspace(1,0,k); mix[i:i+len(x)]+=g*x
def thud(f,g=0.6): add(f,env(sweep(0.45,120,40),0.002,9)+0.35*env(noise(0.45,60,900),0.002,18),g)
def whoosh(f,d=0.45,g=0.22): x=noise(d,400,3500); add(f,x*np.sin(np.pi*T(d)[:len(x)]/d)**2,g)
def pop(f,g=0.3,p=520): add(f,env(sweep(0.12,p,p*2.2),0.003,28),g)
def coin(f,g=0.16): t=T(0.4); add(f,env(np.sin(2*np.pi*2093*t)+0.7*np.sin(2*np.pi*3136*t)+0.4*np.sin(2*np.pi*4700*t),0.001,11),g)
def ding(f,g=0.22):
    for k,p in enumerate((1047,1319,1568,2093)): t=T(0.9); add(f+k*2.2,env(np.sin(2*np.pi*p*t)+0.3*np.sin(4*np.pi*p*t),0.004,4),g)
def boing(f,g=0.3): t=T(0.55); add(f,env(np.sin(2*np.pi*(210*t+14*np.sin(2*np.pi*13*t))),0.004,6),g)
def creak(f,d=0.7,g=0.12):
    t=T(d); saw=((t*(70+30*np.sin(3*t)))%1)*2-1; add(f,saw*(0.5+0.5*np.sign(np.sin(2*np.pi*23*t)))*np.sin(np.pi*t/d),g)
def rip(f,g=0.4):
    x=noise(0.55,1500,9000); t=T(0.55)[:len(x)]; add(f,x*(rng.random(len(x)//441+1).repeat(441)[:len(x)])*np.exp(-3*t),g)
def voice(d,p0,p1,vib=0.02):
    t=T(d); p=np.linspace(p0,p1,len(t))*(1+vib*np.sin(2*np.pi*6*t)); ph=2*np.pi*np.cumsum(p)/SR
    return sum(np.sin(k*ph)/k for k in range(1,7))
def laugh(f,n,g=0.05,dur=1.4):
    for _ in range(n):
        base=rng.uniform(170,420); start=f+rng.uniform(0,6)
        for j in range(int(dur*6)):
            add(start+j*rng.uniform(3.6,4.4),env(voice(0.11,base*1.15,base*0.9),0.01,14),g)
def cheer(f,d,g=0.16):
    x=noise(d,500,2600); t=T(d)[:len(x)]; add(f,x*np.minimum(1,t/0.25)*np.minimum(1,(d-t)/0.5),g*0.6)
    for _ in range(9): add(f+rng.uniform(0,10),env(voice(rng.uniform(.5,1.0),rng.uniform(250,450),rng.uniform(350,600)),0.08,2.2),g*0.22)
def clap(f0,f1,g=0.2):
    for f in np.arange(f0,f1,1.7):
        x=noise(0.05,900,4500); add(f+rng.uniform(-.6,.6),env(x,0.001,90),g*rng.uniform(.5,1))
def cluck(f,g=0.07):
    for j in range(3): add(f+j*3.2,env(voice(0.07,700,480),0.004,30),g)
# quiet market bed under everything
bed=noise(show.TOTAL/24,120,900); t=T(show.TOTAL/24)[:len(bed)]; mix[:len(bed)]+=0.018*bed*(0.7+0.3*np.sin(t*1.7)*np.sin(t*0.53))
for f in (20,210,520,700,1380): cluck(f)
# 1 hook
creak(20,0.3,0.06); whoosh(46,0.7,0.28); thud(80,0.7); pop(82,0.25,300); pop(116,0.2,260); pop(178,0.25,700); pop(194,0.25,700); ding(214,0.12)
# 2 per kilo
pop(234,0.25)
for f in (305,328,348): thud(f,0.3); creak(f,0.35,0.08)
for i in range(14): coin(300+i*4+12,0.1)
whoosh(380,1.2,0.12); add(400,env(voice(0.7,330,200,0.04),0.05,2),0.07)
# 3 days
for f in (438,536,602): pop(f,0.35); ding(f+2,0.08)
whoosh(458,0.6); thud(476,0.55)
for i in range(3): whoosh(548+i*8,0.45,0.16); thud(561+i*8,0.45)
pop(579,0.3,800)
for i in range(8): whoosh(604+i*17,0.4,0.14); thud(617+i*17,0.45+0.03*i)
whoosh(757,0.9,0.15); pop(781,0.3,240); coin(799,0.2); coin(803,0.2); ding(800,0.12)
# 4 record
creak(850,1.0,0.13); thud(880,0.55); ding(887,0.3); boing(898,0.15); cheer(930,3.2); clap(940,1008); laugh(948,5)
# 5 hoist
for f in (1072,1090,1108,1126): creak(f,0.6,0.16)
ding(1058,0.1); add(1112,env(voice(0.8,280,430,0.05),0.1,1.5),0.07); creak(1160,0.7,0.14)
# 6 rip and rocks
creak(1180,0.8,0.2); pop(1199,0.4,180); rip(1202,0.55); whoosh(1210,0.5,0.3); thud(1239,0.9); boing(1240,0.2)
for i in range(30):
    f=1262+i*2.6
    thud(f,0.5 if i%3 else 0.75)
    if i in (2,9,17): boing(f+1,0.28)
for i in range(6): pop(1298+i*9,0.12,1200+i*120)
cheer(1262,1.0,0.08)
# 7 lesson
pop(1363,0.2,220); add(1368,env(voice(0.9,300,150,0.05),0.05,1.6),0.08); pop(1415,0.2,600); ding(1443,0.28); boing(1508,0.3)
laugh(1524,7,0.05,2.0); clap(1530,1575,0.14)
mix=np.tanh(mix*1.2); mix*=0.89/max(np.abs(mix).max(),1e-9); mix=mix[:int(show.TOTAL/24*SR)]
with wave.open(sys.argv[1],"w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print("ok",len(mix)/SR,"s")
