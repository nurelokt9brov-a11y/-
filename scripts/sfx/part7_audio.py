import numpy as np, wave, sys
sys.path.insert(0,'scripts/sfx')
from scipy.signal import lfilter
def lp(x,a): return lfilter([a],[1,-(1-a)],x)
sr=44100; rng=np.random.default_rng(19)
L=0.3
INS=[(17.35,2.22),(17.35,0.42),(25.88,2.3),(25.88,2.12),(25.88,1.88)]
def A(a):
    off=0
    for at,d in INS:
        if a>=at: off+=d+0.4
    return L+a+off
TOT=45.52+sum(d+0.4 for _,d in INS); D=TOT+L+2.5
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
# hospital beeps
for k in range(9): t=T(0.1); add(out,np.sin(2*np.pi*1000*t)*np.exp(-t*30)*0.15,A(0.2)+k*0.6)
# fork clinks
for k in range(5): t=T(0.2); add(out,np.sin(2*np.pi*2600*t)*np.exp(-t*25)*0.12,A(0.6)+k*0.84)
# ball: metallic ring
t=T(2.5); add(out,(np.sin(2*np.pi*520*t)+0.5*np.sin(2*np.pi*1310*t))*np.exp(-t*1.5)*0.2,A(5.5))
# birds morning
for k in range(10): t=T(0.15); add(out,np.sin(2*np.pi*(3000+800*np.sin(t*60))*t)*np.exp(-t*12)*0.08,A(10.5)+k*0.42)
# bus arrives
d=A(17.0)-A(14.7); t=T(d); add(out,lp(N(d),0.04)*np.minimum(1,t)*1.2,A(14.7)); t=T(0.8); add(out,lp(N(0.8),0.5)*np.exp(-t*6)*0.5,A(16.8))
# GO: whoosh + wind
add(out,whoosh(0.5)*2.0,A(17.4)); t=T(1.5); add(out,lp(N(1.5),0.2)*np.exp(-t*2)*0.6,A(17.5))
# cafeteria murmur
d=A(32.0)-A(23.0); t=T(d); add(out,(lp(N(d),0.08)*0.4)*np.minimum(1,t)*np.minimum(1,(d-t)),A(23.0))
# paper slide
t=T(0.6); add(out,lp(N(0.6),0.4)*np.sin(np.pi*t/0.6)*0.3,A(26.1))
# pencil scribbles at night
for k in range(14): t=T(0.18); add(out,lp(N(0.18),0.6)*np.exp(-t*10)*0.15,A(35.8)+k*0.32)
# button press (gentle)
t=T(0.4); add(out,np.sin(2*np.pi*180*t)*np.exp(-t*12)*0.4,A(44.1)); t=T(0.3); add(out,np.sin(2*np.pi*1500*t)*np.exp(-t*20)*0.2,A(44.15))
for st in [5.36,10.34,14.7,17.36,20.8,23.02,25.89,32.0,38.1,41.7]:
    add(out,whoosh(),A(st)-0.15)
save('public/ep3/sfx/part7.wav',out,0.65)
out=np.zeros(int(D*sr))
chords=[[261.6,329.6,392],[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7]]
k=0; tt=L
while tt<A(14.6):
    for fq in chords[k%4]: add(out,note(fq,2.2,0.12),tt)
    add(out,note(chords[k%4][0]/2,2.2,0.2),tt); tt+=1.5; k+=1
# monday: upbeat
k=0; tt=A(14.7); mel=[523.3,659.3,784,659.3,880,784,659.3,587.3]
while tt<A(23.0): add(out,note(mel[k%8],0.4,0.12),tt); add(out,note(mel[k%8]/4,0.4,0.15),tt) if k%2==0 else None; tt+=0.25; k+=1
add(out,braam(1.5,55)*0.6,A(17.4))
# lunch: warm
k=0; tt=A(23.0)
while tt<A(32.0):
    for fq in chords[k%4]: add(out,note(fq*2,1.2,0.08),tt); add(out,note(fq,1.8,0.1),tt)
    tt+=0.9; k+=1
# night: mischievous pizzicato
k=0; tt=A(32.0); pm=[392,466.2,523.3,466.2,392,349.2,392,311.1]
while tt<A(41.7): add(out,note(pm[k%8],0.25,0.16),tt); tt+=0.3; k+=1
add(out,braam(2.5,48)*0.6,A(40.0))
# end sting
t=T(4.0); add(out,sum(np.sin(2*np.pi*fq*t) for fq in (261.6,329.6,392,523.3))*0.08*np.minimum(1,t*2)*np.minimum(1,(4.0-t)),A(42.0))
save('public/ep3/sfx/part7_music.wav',out,0.8)
print('ok',TOT)
