# Ep5 short: SFX track + light baroque music bed, aligned to voice word times.
import numpy as np, wave
SR=44100; DUR=54.5; N=int(SR*DUR)
rng=np.random.default_rng(5)
def env(n,a=0.005,r=0.3):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def add(buf,t,x,g=1.0):
    i=int(t*SR); x=x[:max(0,len(buf)-i)]; buf[i:i+len(x)]+=x*g
def lp(x,k=8):
    return np.convolve(x,np.ones(k)/k,'same')
def tone(f,d,r=0.4,h=(1,0.5,0.25)):
    n=int(d*SR); t=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*(i+1)*t) for i,a in enumerate(h))*env(n,0.003,r)
def bell(d=2.5):
    n=int(d*SR); t=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/dd) for f,a,dd in [(220,1,1.6),(440*1.2,0.5,1.0),(660*1.01,0.35,0.7),(880*1.5,0.2,0.4)])
def whoosh(d=0.35):
    n=int(d*SR); x=lp(rng.standard_normal(n),6); w=np.sin(np.pi*np.arange(n)/n)**2; return x*w*0.25
def thud(d=0.3):
    n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(90-50*t/d)*t)*env(n,0.002,0.08)+lp(rng.standard_normal(n),20)*env(n,0.001,0.03)*0.6
def clink(): return tone(2400,0.4,0.12,(1,0.6,0.3))+tone(3170,0.4,0.08,(0.5,))
def slam(): n=int(0.25*SR); return lp(rng.standard_normal(n),3)*env(n,0.001,0.04)+thud(0.25)*0.7
def slide(d=0.25): n=int(d*SR); return lp(rng.standard_normal(n),2)*0.15*np.sin(np.pi*np.arange(n)/n)
def pop(): return tone(600,0.12,0.04,(1,))*0.6
def bleat():
    n=int(0.5*SR); t=np.arange(n)/SR; f=520+30*np.sin(2*np.pi*28*t); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.02,0.25)*0.35
def chomp(): n=int(0.12*SR); return lp(rng.standard_normal(n),4)*env(n,0.002,0.03)*0.5
def frost():
    n=int(0.8*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*f*t) for f in (2093,2637,3136))*np.exp(-t/0.35)*0.12
fx=np.zeros(N)
cuts=[2.9,5.0,6.4,9.7,11.0,12.9,15.3,17.0,19.4,22.3,23.8,26.8,28.1,35.5,37.6,40.4,44.1,46.7,49.1,50.4,51.9]
for c in cuts: add(fx,c-0.18,whoosh(),0.5)
add(fx,0.0,whoosh(0.6),0.6)
add(fx,3.76,bell(),0.55); add(fx,4.9,bell(),0.25)
add(fx,8.3,chomp(),1); add(fx,9.9,bleat(),1); add(fx,10.9,bleat(),0.7)
add(fx,11.22,thud(),0.9); add(fx,12.24,clink(),0.3)
add(fx,14.1,slam(),0.9); add(fx,14.15,pop(),0.7); add(fx,14.3,slide(),1); add(fx,14.62,clink(),0.6); add(fx,15.18,clink(),0.6); add(fx,14.8,thud(),0.4)
add(fx,24.05,slide(0.5),0.6); add(fx,25.88,frost(),1)
for t0 in [28.15,28.4,28.65,28.9,29.95,31.0,31.95,32.8,33.55,34.35,35.05]: add(fx,t0,slide(0.3),1.0); add(fx,t0+0.3,thud(0.15),0.25)
add(fx,35.75,slide(0.5),0.6); add(fx,36.72,pop(),0.8)
add(fx,43.16,pop(),0.5); add(fx,45.66,whoosh(0.25),0.6)
for k in range(5): add(fx,46.8+k*0.385,chomp(),0.7)
add(fx,47.96,thud(0.2),0.6)
add(fx,51.2,thud(0.2),0.4); add(fx,53.2,chomp(),1.2)
# music: light minuet-ish arpeggio, 112 bpm, ducked; stops at 47.96 for the silence gag, back at 49.1
mu=np.zeros(N); beat=60/112
prog=[[262,330,392],[220,262,330],[175,220,262],[196,247,294]]
t=0.0; i=0
while t<DUR:
    ch=prog[(i//6)%4]; f=ch[i%3]*(2 if (i%6)>=3 else 1)
    if not (47.96<=t<49.1): add(mu,t,tone(f,0.5,0.18,(1,0.3,0.15)),0.25)
    if i%6==0 and not (47.96<=t<49.1): add(mu,t,tone(ch[0]/2,1.2,0.5,(1,0.4)),0.25)
    t+=beat/2; i+=1
fade=np.ones(N); a=int(54.0*SR); fade[a:]=np.linspace(1,0,N-a)
def save(p,x):
    x=x*fade; x=x/max(1e-9,np.abs(x).max())*0.8
    with wave.open(p,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
save('public/ep5/sfx.wav',fx); save('public/ep5/music.wav',mu)
print('ok')
