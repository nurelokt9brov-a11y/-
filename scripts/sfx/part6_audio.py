import numpy as np, wave, sys
sys.path.insert(0,'scripts/sfx')
from scipy.signal import lfilter
def lp(x,a): return lfilter([a],[1,-(1-a)],x)
sr=44100; rng=np.random.default_rng(17)
L=0.3
INS=[(7.65,1.65),(43.6,0.59),(43.6,3.37),(43.6,0.84)]
def A(a):
    off=0
    for at,d in INS:
        if a>=at: off+=d+0.4
    return L+a+off
TOT=69.76+sum(d+0.4 for _,d in INS); D=TOT+L+1.4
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
def hb(): t=T(0.35); return np.sin(2*np.pi*(55+20*np.exp(-t*20))*t)*np.exp(-t*14)
def tick(): t=T(0.05); return np.sin(2*np.pi*2400*t)*np.exp(-t*80)*0.3
out=np.zeros(int(D*sr))
# bolt cutter snap
t=T(0.3); add(out,lp(N(0.3),0.7)*np.exp(-t*30)*1.0,A(1.9)); add(out,np.sin(2*np.pi*900*t)*np.exp(-t*20)*0.3,A(1.9))
t=T(0.5); add(out,np.sin(2*np.pi*500*t)*np.exp(-t*10)*0.3,A(2.3))
# footsteps down
for k in range(8): t=T(0.15); add(out,lp(N(0.15),0.2)*np.exp(-t*30)*0.3,A(3.0)+k*0.45)
# dial cranking
for k in range(12): t=T(0.05); add(out,lp(N(0.05),0.8)*np.exp(-t*60)*0.4,A(8.4)+k*0.11)
# machine whine rising + rumble
d=A(62.6)-A(8.6); t=T(d); fq=200+np.minimum(t,6)*120; wh=np.sin(2*np.pi*np.cumsum(fq)/sr)*0.12
rum=lp(N(d),0.01)*2.0
env=np.minimum(1,t*0.5)
add(out,(wh+rum)*env,A(8.6))
add(out,thud(1.5)*1.4,A(16.4))
for k in range(3): add(out,thud(0.8)*0.6,A(16.5)+k*0.15)
# crawling scrapes
for k in range(10): t=T(0.4); add(out,lp(N(0.4),0.3)*np.sin(np.pi*t/0.4)*0.25,A(19.4)+k*0.3)
# house creaks
for k in range(5): t=T(1.0); add(out,np.sin(2*np.pi*(90+40*np.sin(t*7))*t)*np.exp(-t*2)*0.4+lp(N(1.0),0.05)*np.exp(-t*2)*0.6,A(24.5)+k*0.8)
# heavy steps on stairs
tt=A(28.4)
while tt<A(39.5): add(out,thud(0.6)*1.0,tt); t=T(0.3); add(out,lp(N(0.3),0.6)*np.exp(-t*20)*0.4,tt+0.02); tt+=0.9
# heartbeat under gray
tt=A(39.6)
while tt<A(43.6): add(out,hb()*0.9,tt); tt+=0.55
# climbing steps
tt=A(48.3)
while tt<A(56.6): add(out,thud(0.5)*0.8,tt); tt+=0.7
for k in range(6): t=T(0.4); add(out,lp(N(0.4),0.5)*np.exp(-t*10)*0.4,A(49)+k*1.3)
# switches + sparks
for k in range(6): t=T(0.15); add(out,lp(N(0.15),0.8)*np.exp(-t*30)*0.6,A(60.1)+k*0.3); add(out,thud(0.3)*0.4,A(60.1)+k*0.3)
# whale sigh: descending moan
t=T(4.0); fq=180*np.exp(-t*0.5); add(out,np.sin(2*np.pi*np.cumsum(fq)/sr)*np.exp(-t*0.6)*0.5+lp(N(4.0),0.02)*np.exp(-t*0.8)*1.0,A(62.6))
# house sits down
t=T(3.2); add(out,lp(N(3.2),0.015)*np.minimum(1,t)*np.exp(-t*0.5)*2.0,A(66.2)); add(out,thud(1.5)*0.8,A(69.0))
for st in [2.84,7.66,10.38,16.24,22.7,24.4,28.38,32.0,35.0,39.64,43.61,48.16,56.88,62.5,65.6]:
    add(out,whoosh(),A(st)-0.15)
save('public/ep3/sfx/part6.wav',out,0.75)
out=np.zeros(int(D*sr))
def pad(fqs,d,a=0.06):
    t=T(d); return sum(np.sin(2*np.pi*fq*t)+0.3*np.sin(4*np.pi*fq*t) for fq in fqs)*a*np.minimum(1,t)*np.minimum(1,(d-t))
add(out,pad((55,58.3,82.4),A(8.0)-L,0.12),L)
add(out,braam(3,40)*1.0,A(8.6)); add(out,braam(3,45)*1.0,A(13.3)); add(out,braam(3.5,50)*1.1,A(14.6))
# driving pulse through the climb down
d=A(43.6)-A(16.3); t=T(d); base=55*(1+0.3*t/d); dr=np.sin(2*np.pi*np.cumsum(base)/sr)+0.5*np.sin(2*np.pi*np.cumsum(base*1.5)/sr)
dr*=0.16*(0.6+0.4*(np.sin(2*np.pi*1.8*t)>0))*np.minimum(1,t)*np.minimum(1,(d-t)*2)
add(out,dr,A(16.3))
for a in (30.4,33.3,38.2): add(out,braam(2,42+a*0.3)*0.8,A(a))
# emotional swell for lines + lift + climb
chords=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
k=0; tt=A(43.0)
while tt<A(62.4):
    for fq in chords[k%4]: add(out,note(fq,2.6,0.15+0.05*(tt>A(48))),tt); add(out,note(fq*2,1.6,0.05),tt+0.4)
    add(out,note(chords[k%4][0]/2,2.6,0.22),tt); tt+=1.7; k+=1
# resolve
t=T(6.5); add(out,sum(np.sin(2*np.pi*fq*t) for fq in (261.6,329.6,392,523.3))*0.07*np.minimum(1,t)*np.minimum(1,(6.5-t)),A(63.5))
save('public/ep3/sfx/part6_music.wav',out,0.8)
print('ok',TOT)
