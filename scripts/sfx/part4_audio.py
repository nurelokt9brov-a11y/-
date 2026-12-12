import numpy as np, wave, sys
sys.path.insert(0,'scripts/sfx')
from scipy.signal import lfilter
def lp(x,a): return lfilter([a],[1,-(1-a)],x)
sr=44100; rng=np.random.default_rng(9)
L=0.3
INS=[(55.95,4.90)]
def A(a):
    off=0
    for at,d in INS:
        if a>=at: off+=d+0.4
    return L+a+off
TOT=61.04+sum(d+0.4 for _,d in INS); D=TOT+L+1.2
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
# gauge creaks
for a in (0.3,8.2,27.8): t=T(1.2); add(out,lp(N(1.2),0.03)*np.exp(-t*2)*1.2,A(a)); add(out,thud(0.8)*0.6,A(a)+0.3)
# heartbeats
tt=A(2.4)
while tt<A(8.0):
    add(out,hb(),tt); add(out,hb()*0.6,tt+0.18); tt+= 60/72 if tt<A(5.4) else 60/38
# rocket sled roar
d=A(16.9)-A(10.8); t=T(d); roar=lp(N(d),0.2)*0.6+lp(N(d),0.02)*2.5; add(out,roar*np.minimum(1,t*2)*np.where(t<5.2,1,np.exp(-(t-5.2)*4)),A(10.8))
add(out,thud()*1.2,A(10.8)+5.4)
# stomach growl
t=T(1.2); add(out,np.sin(2*np.pi*(70+30*np.sin(t*9))*t)*np.exp(-t*1.5)*0.4,A(20.9))
# eating crunches + pot bubbling
for k in range(14): t=T(0.12); add(out,lp(N(0.12),0.5)*np.exp(-t*30)*0.3,A(22.5)+k*0.36)
for k in range(30): t=T(0.08); add(out,np.sin(2*np.pi*(300+rng.random()*300)*t)*np.exp(-t*40)*0.15,A(22.3)+rng.random()*5)
# bear scale clank
add(out,thud(0.8)*0.8,A(30.25)); t=T(1.5); add(out,np.sin(2*np.pi*620*t)*np.exp(-t*3)*0.2,A(30.25))
# drop & crack
t=T(0.25); add(out,np.sin(2*np.pi*(1200-800*t*4)*t)*np.exp(-t*20)*0.4,A(34.6)); t=T(0.6); add(out,lp(N(0.6),0.6)*np.exp(-t*20)*1.0,A(34.62)); add(out,thud(0.8)*0.8,A(34.62))
# hold: slow heartbeat
tt=A(36.5)
while tt<A(41.8): add(out,hb()*0.6,tt); tt+=60/40
# hallway: stopwatch ticks + heartbeat rising
tt=A(41.8)
while tt<A(49.8): add(out,tick(),tt); tt+=0.5
# years: whooshing timelapse
for k in range(12): add(out,whoosh(0.25)*0.6,A(49.8)+k*0.28)
# gym crash
add(out,braam(3)*1.0,A(58.6)); t=T(2.5); add(out,lp(N(2.5),0.3)*np.exp(-t*1.2)*0.8,A(58.65))
for k in range(8): t=T(0.15); add(out,lp(N(0.15),0.7)*np.exp(-t*25)*0.4,A(58.7)+k*0.2)
for st in [2.4,8.0,10.8,16.9,19.5,22.3,27.6,30.2,33.3,36.5,41.8,49.8,53.3,56.0,58.6]:
    add(out,whoosh(),A(st)-0.15)
save('public/ep3/sfx/part4.wav',out,0.7)
out=np.zeros(int(D*sr))
# rising pulse score: low drone with stepped chords getting tenser each YEAR
def pad(fqs,d,a=0.06):
    t=T(d); return sum(np.sin(2*np.pi*fq*t)+0.3*np.sin(4*np.pi*fq*t) for fq in fqs)*a*np.minimum(1,t)*np.minimum(1,(d-t))
add(out,pad((110,130.8,164.8),A(8.0)-L),L)
add(out,pad((116.5,138.6,174.6),A(27.6)-A(8.0)),A(8.0))
add(out,pad((123.5,146.8,185),A(41.8)-A(27.6),0.07),A(27.6))
for a in (0.3,8.0,27.6): add(out,braam(2.2,41+(a>5)*3+(a>20)*4)*0.8,A(a))
# kitchen: light plucky interlude
k=0; tt=A(22.3); mel=[523.3,659.3,784,659.3,587.3,698.5,880,698.5]
while tt<A(27.4): add(out,note(mel[k%8],0.5,0.12),tt); tt+=0.3; k+=1
# hallway: warm, tender
chords=[[261.6,329.6,392],[220,261.6,329.6],[174.6,220,261.6],[196,246.9,293.7]]
k=0; tt=A(41.8)
while tt<A(58.4):
    for fq in chords[k%4]: add(out,note(fq,2.4,0.13),tt)
    add(out,note(chords[k%4][0]/2,2.4,0.2),tt); tt+=1.6; k+=1
add(out,braam(3,40)*1.0,A(58.6))
save('public/ep3/sfx/part4_music.wav',out,0.8)
print('ok',TOT)
