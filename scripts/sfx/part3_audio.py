import numpy as np, wave
from scipy.signal import lfilter
def lp(x,a): return lfilter([a],[1,-(1-a)],x)
sr=44100; rng=np.random.default_rng(7)
L=0.3
INS=[(20.3,4.08),(40.9,4.65),(46.0,1.57),(50.9,4.10)]
def A(a):
    off=0
    for at,d in INS:
        if a>=at: off+=d+0.4
    return L+a+off
TOT=56.27+sum(d+0.4 for _,d in INS)
D=TOT+L+1.2
def T(d): return np.arange(int(d*sr))/sr
def N(d): return rng.standard_normal(int(d*sr))
def add(out,sig,t0,g=1):
    i=int(t0*sr); j=min(len(out),i+len(sig))
    if 0<=i<len(out): out[i:j]+=sig[:j-i]*g
def save(name,out,peak):
    out=out/np.max(np.abs(out))*peak
    with wave.open(name,'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((out*32767).astype(np.int16).tobytes())
def braam(d=2.5,f0=43):
    t=T(d); x=np.zeros_like(t)
    for k,det in enumerate([1,1.007,0.993,2.0,2.01]):
        ph=2*np.pi*f0*det*t; x+=(2*((ph/(2*np.pi))%1)-1)/(1+k*0.6)
    return np.tanh(lp(x,0.08)*3)*np.minimum(1,t/0.03)*np.exp(-t*1.1)
def note(fq,d=1.6,a=0.3):
    t=T(d); return (np.sin(2*np.pi*fq*t)+0.35*np.sin(4*np.pi*fq*t)+0.1*np.sin(6*np.pi*fq*t))*np.exp(-t*2.2)*a
def whoosh(d=0.4): t=T(d); return lp(N(d),0.15)*np.sin(np.pi*t/d)*0.35
def thud(d=1.2): t=T(d); return (np.sin(2*np.pi*(45+30*np.exp(-t*10))*t)*1.2+lp(N(d),0.05))*np.exp(-t*4)
def crack(d=0.5): t=T(d); return lp(N(d),0.6)*np.exp(-t*25)*1.2+np.sin(2*np.pi*120*t)*np.exp(-t*15)*0.6
def splash(d=1.2): t=T(d); return lp(N(d),0.3)*np.exp(-t*3)*np.minimum(1,t*40)*0.8
out=np.zeros(int(D*sr))
# footsteps / hops outside
for k in range(9): t=T(0.15); add(out,lp(N(0.15),0.2)*np.exp(-t*30)*0.35,L+0.6+k*0.6)
add(out,crack(0.9)*1.3,A(7.85)); add(out,thud()*0.5,A(7.85))         # door rip
add(out,crack()*1.0,A(10.3))                        # pencil
add(out,splash()*1.2,A(12.3)); add(out,thud(0.5)*0.4,A(12.75))  # juice to ceiling
for k in range(14): t=T(0.12); add(out,lp(N(0.12),0.25)*np.exp(-t*35)*0.2,A(14.1)+k*0.28)  # hallway rush
for k in range(6): t=T(0.3); add(out,lp(N(0.3),0.4)*np.exp(-t*12)*0.25,A(18.4)+k*0.3)   # laughs (noise chuckles)
for k in range(20): t=T(0.12); add(out,lp(N(0.12),0.25)*np.exp(-t*35)*0.35,A(20.31)+k*0.29)  # sprint steps
add(out,whoosh(0.5)*1.5,A(28.3)); add(out,splash(1.5)*1.0,A(28.6)); add(out,thud(0.8)*0.5,A(29.4))
t=T(0.5); add(out,np.sin(2*np.pi*(900-500*t)*t)*np.exp(-t*4)*0.15,A(29.6))  # sad trombone-ish blip
for k in range(5): t=T(0.2); add(out,lp(N(0.2),0.5)*np.exp(-t*20)*0.15,A(46.3)+k*0.8)  # pen scratches
add(out,thud(1.5)*0.8,A(43.5))
for st in [6.2,9.6,11.9,14.1,18.1,20.3,26.4,32.5,37.4,40.9,43.5,46.0,50.9,53.3]:
    add(out,whoosh(),A(st)-0.15)
save('public/ep3/sfx/part3.wav',out,0.7)
out=np.zeros(int(D*sr))
# bright plucky intro
chords=[[261.6,329.6,392],[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7]]
k=0; tt=L
while tt<A(14.0):
    for fq in chords[k%4]: add(out,note(fq*2,0.6,0.12),tt); add(out,note(fq*2,0.6,0.08),tt+0.36)
    add(out,note(chords[k%4][0]/2,1.4,0.3),tt); tt+=0.72; k+=1
# melancholy pad hallway
t=T(6.0); add(out,sum(np.sin(2*np.pi*fq*t) for fq in (220,261.6,329.6))*0.07*np.minimum(1,t)*np.minimum(1,(6-t)),A(14.1))
# Dax: aggressive drive
d=A(32.5)-A(20.3); t=T(d); base=55; dr=(np.sign(np.sin(2*np.pi*base*t))*0.4+np.sin(2*np.pi*base*2*t)*0.4)*(np.sin(2*np.pi*2.2*t)>0)
add(out,lp(dr,0.1)*0.35*np.minimum(1,t)*np.minimum(1,(d-t)),A(20.3))
add(out,braam()*0.8,A(20.31)); add(out,braam(2,40)*0.8,A(28.55))
# Mira: soft piano
k=0; tt=A(32.5)
mel=[523.3,659.3,587.3,493.9,523.3,440,392,440]
while tt<A(40.9):
    add(out,note(mel[k%8],1.5,0.16),tt); add(out,note(mel[k%8]/4,2.0,0.18),tt) if k%2==0 else None; tt+=0.62; k+=1
# secret: dark
t=T(A(46.0)-A(40.91)); add(out,(np.sin(2*np.pi*49*t)+0.5*np.sin(2*np.pi*73.4*t))*0.18*np.minimum(1,t)*np.minimum(1,(len(t)/sr-t)),A(40.91))
# drawing reveal: warm swell
k=0; tt=A(46.01)
while tt<D-0.5:
    ch=chords[(k//2)%4]
    for fq in ch: add(out,note(fq,1.8,0.14),tt)
    add(out,note(mel[k%8],1.2,0.12),tt+0.3); tt+=0.8; k+=1
save('public/ep3/sfx/part3_music.wav',out,0.8)
print('ok',TOT)
