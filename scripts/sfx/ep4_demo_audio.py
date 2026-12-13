import numpy as np, wave
from scipy.signal import lfilter
def lp(x,a): return lfilter([a],[1,-(1-a)],x)
sr=44100; rng=np.random.default_rng(4); D=60.0
def T(d): return np.arange(int(d*sr))/sr
def N(d): return rng.standard_normal(int(d*sr))
def add(o,sig,t0,g=1):
    i=int(t0*sr); j=min(len(o),i+len(sig))
    if 0<=i<len(o): o[i:j]+=sig[:j-i]*g
def save(n,o,peak):
    o=o/np.max(np.abs(o))*peak
    with wave.open(n,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((o*32767).astype(np.int16).tobytes())
def whoosh(d=0.35): t=T(d); return lp(N(d),0.2)*np.sin(np.pi*t/d)*0.5
def thud(d=1.2,f=45): t=T(d); return (np.sin(2*np.pi*(f+35*np.exp(-t*10))*t)*1.3+lp(N(d),0.05))*np.exp(-t*4)
def braam(d=2.5,f0=41):
    t=T(d); x=np.zeros_like(t)
    for k,det in enumerate([1,1.007,0.993,2.0]): ph=2*np.pi*f0*det*t; x+=(2*((ph/(2*np.pi))%1)-1)/(1+k*0.6)
    return np.tanh(lp(x,0.08)*3)*np.minimum(1,t/0.03)*np.exp(-t*1.0)
def bell(): t=T(2.5); return sum(np.sin(2*np.pi*f*t)*a for f,a in [(880,1),(2210,0.5),(3300,0.25)])*np.exp(-t*2)*0.5
def crowd(d,lvl): t=T(d); return lp(N(d),0.06)*lvl
o=np.zeros(int(D*sr))
# crowd bed with dynamics
env=np.interp(np.arange(len(o))/sr,[0,3,11.4,11.8,13,20.4,21,43.3,43.8,50,60],[0.6,0.8,0.7,1.0,0.8,0.8,0.15,0.2,1.3,1.0,0.3])
o+=lp(N(D),0.06)*env*0.9
for k in range(40): add(o,lp(N(0.25),0.3)*np.exp(-T(0.25)*8)*0.25,43.5+k*0.15+rng.random()*0.1)  # claps
add(o,braam(3),0.3,0.8)
add(o,thud(1.5,38),3.0,0.6)
for k in range(6): add(o,thud(0.6,60),3.0+k*0.8,0.25)  # footsteps
add(o,bell(),11.6,1.0)
for t0 in [13.0,14.2]: add(o,whoosh(0.3),t0-0.05,1.6)
add(o,whoosh(0.9),15.5,1.8)
add(o,whoosh(0.5),19.2,0.8); t=T(1.8); add(o,np.sin(2*np.pi*(80+200*t/1.8)*t)*np.minimum(1,t)*0.25,18.7)  # riser
add(o,thud(1.8,40),20.45,2.2); add(o,braam(3.5,36),20.45,1.2)
t=T(3); add(o,np.sin(2*np.pi*1800*t)*np.exp(-t*1.2)*0.06,20.5)  # ringing ears
add(o,whoosh(0.6),27.4,1.0)
add(o,thud(2.5,32),30.0,3.0); add(o,lp(N(2.0),0.3)*np.exp(-T(2.0)*2.5)*1.2,30.0); add(o,braam(3,33),30.0,1.0)
for k in range(12): add(o,lp(N(0.08),0.7)*np.exp(-T(0.08)*40)*0.6,30.1+rng.random()*1.2)  # debris
add(o,whoosh(0.8),31.0,1.0); add(o,thud(0.8,70),32.4,1.0)
t=T(2.4); add(o,lp(N(2.4),0.05)*np.sin(np.pi*t/2.4)*0.5,35.0)  # lift strain
add(o,thud(1.0,55),39.6,1.2); add(o,whoosh(0.7),39.7,1.4); add(o,thud(1.2,50),40.7,1.2)
t=T(0.6); add(o,np.sin(2*np.pi*90*t)*np.exp(-t*5)*0.5,40.75)  # rope twang
add(o,braam(4,44),43.4,0.9)
save('public/ep4/sfx/demo.wav',o,0.7)
# music: 100 bpm trap-ish beat, cuts during slow-mo
m=np.zeros(int(D*sr)); bt=60/100
def kick(): t=T(0.4); return np.sin(2*np.pi*(50+90*np.exp(-t*30))*t)*np.exp(-t*7)
def snare(): t=T(0.25); return (lp(N(0.25),0.5)*0.7+np.sin(2*np.pi*190*t)*0.4)*np.exp(-t*16)
def hat(): t=T(0.05); return (N(0.05)-lp(N(0.05),0.3))*np.exp(-t*90)*0.25
def bass(f,d): t=T(d); return np.tanh(np.sin(2*np.pi*f*t)*2)*np.exp(-t*1.2)*0.5
roots=[55,55,65.4,49]
def section(a,b,full=True):
    k=0; t0=a
    while t0<b:
        bar=k//4; beat=k%4
        if beat in (0,) or (full and beat==2 and k%8==6): add(m,kick(),t0)
        if beat in (1,3) and full: add(m,snare(),t0,0.7)
        for h in range(2 if full else 1): add(m,hat(),t0+h*bt/2)
        if beat==0: add(m,bass(roots[bar%4],bt*4),t0)
        k+=1; t0+=bt
section(0.3,11.4,False); section(11.6,20.3,True); section(26.5,29.9,True); section(32.3,39.5,False); section(43.4,57.5,True)
# slow-mo pads
for a,b in [(20.4,26.5),(30.0,32.3),(39.6,43.4)]:
    t=T(b-a); add(m,(np.sin(2*np.pi*110*t)+np.sin(2*np.pi*164.8*t)*0.6+np.sin(2*np.pi*220*t)*0.3)*np.minimum(1,t/0.5)*np.minimum(1,(b-a-t)/0.5)*0.25,a)
fade=np.clip((59.5-np.arange(len(m))/sr)/2.5,0,1); m*=fade
save('public/ep4/sfx/demo_music.wav',m,0.6)
