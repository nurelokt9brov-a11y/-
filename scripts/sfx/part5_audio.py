import numpy as np, wave, sys
sys.path.insert(0,'scripts/sfx')
from scipy.signal import lfilter
def lp(x,a): return lfilter([a],[1,-(1-a)],x)
sr=44100; rng=np.random.default_rng(13)
L=0.3
INS=[(6.95,3.55),(17.35,2.88),(32.85,1.05),(41.35,3.4)]
def A(a):
    off=0
    for at,d in INS:
        if a>=at: off+=d+0.4
    return L+a+off
TOT=44.72+sum(d+0.4 for _,d in INS); D=TOT+L+1.2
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
# notification pings
for k in range(14): t=T(0.12); add(out,np.sin(2*np.pi*(1400+k*40)*t)*np.exp(-t*25)*0.25,A(0.2)+k*0.18)
# crowd murmur
def crowd(d,g=1): t=T(d); return (lp(N(d),0.08)*0.6+lp(N(d),0.25)*0.2)*np.minimum(1,t*3)*np.minimum(1,(d-t)*3)*g
add(out,crowd(A(6.95)-A(3.4)),A(3.4))
# locker punches
for k in range(3): add(out,thud(0.5)*0.9,A(6.96)+0.3+k*0.63); t=T(0.4); add(out,np.sin(2*np.pi*310*t)*np.exp(-t*8)*0.3,A(6.96)+0.3+k*0.63)
add(out,crowd(A(13.8)-A(10.0),0.9),A(10.0))
add(out,thud(1.0)*1.4,A(16.0))
# silence then tension heartbeat
tt=A(19.9)
while tt<A(26.1): add(out,hb()*0.7,tt); tt+=0.75
# creak of arms
t=T(2.5); add(out,lp(N(2.5),0.02)*np.exp(-t*0.5)*0.8,A(23.4))
add(out,thud(0.6)*0.8,A(25.9))
# table crack
t=T(1.6); add(out,lp(N(1.6),0.5)*(np.sin(2*np.pi*14*t)>0.3)*np.exp(-t*1.5)*0.6,A(26.6))
add(out,crowd(A(31.3)-A(26.1),1.2),A(26.1))
# night: crickets
d=A(41.75)-A(32.86); t=T(d); cr=np.sin(2*np.pi*4200*t)*(np.sin(2*np.pi*18*t)>0.6)*(np.sin(2*np.pi*0.7*t)>0)*0.05; add(out,cr,A(32.86))
# phone buzz
for k in range(2): t=T(0.4); add(out,np.sin(2*np.pi*180*t)*0.3*(np.sin(2*np.pi*25*t)>0),A(41.35)-0.95+k*0.55)
add(out,braam(3)*1.0,A(41.75))
for st in [3.4,5.4,6.96,10.0,13.8,17.36,19.9,23.2,26.1,31.3,32.86,37.4,41.75]:
    add(out,whoosh(),A(st)-0.15)
save('public/ep3/sfx/part5.wav',out,0.7)
out=np.zeros(int(D*sr))
def pad(fqs,d,a=0.06):
    t=T(d); return sum(np.sin(2*np.pi*fq*t)+0.3*np.sin(4*np.pi*fq*t) for fq in fqs)*a*np.minimum(1,t)*np.minimum(1,(d-t))
# upbeat viral intro
k=0; tt=L
while tt<A(5.4):
    add(out,note([523.3,659.3,784,1046.5][k%4],0.3,0.12),tt); add(out,thud(0.3)*0.25 if k%4==0 else np.zeros(10),tt); tt+=0.2; k+=1
# dax: aggressive
d=A(17.36)-A(6.96); t=T(d); dr=(np.sign(np.sin(2*np.pi*55*t))*0.4+np.sin(2*np.pi*110*t)*0.4)*(np.sin(2*np.pi*2.2*t)>0)
add(out,lp(dr,0.1)*0.3*np.minimum(1,t)*np.minimum(1,(d-t)),A(6.96))
add(out,braam(2.5)*0.9,A(16.0))
# arm wrestle: tension drone
add(out,pad((73.4,77.8,110),A(26.1)-A(17.4),0.09),A(17.4))
# crack + mira: tender
chords=[[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7],[164.8,207.6,246.9]]
k=0; tt=A(26.1)
while tt<A(32.8):
    for fq in chords[k%4]: add(out,note(fq,2.0,0.12),tt)
    tt+=1.2; k+=1
# night: ominous
add(out,pad((55,58.3,82.4),A(41.75)-A(32.86),0.12),A(32.86))
add(out,braam(3,38)*1.0,A(41.75))
save('public/ep3/sfx/part5_music.wav',out,0.8)
print('ok',TOT)
