import numpy as np, wave
from scipy.signal import lfilter
def lp(x,a): return lfilter([a],[1,-(1-a)],x)
sr=44100; rng=np.random.default_rng(5)
L=0.3; SH=8.0
def A(a): return L+(a if a<21.3 else a+SH)
D=61.65+SH+L+1.1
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
out=np.zeros(int(D*sr))
for k in range(6): t=T(0.08); add(out,np.sin(2*np.pi*1000*t)*np.exp(-t*30)*0.25,L+0.2+k*0.42)
for k in range(6): t=T(0.08); add(out,np.sin(2*np.pi*1000*t)*np.exp(-t*30)*0.2,L+5.0+k*0.42)
t=T(4.4); add(out,(np.sin(2*np.pi*90*t)+0.3*np.sin(2*np.pi*180*t))*0.12+lp(N(4.4),0.05)*0.1,A(11.9))
t=T(0.6); add(out,(lp(N(0.6),0.3)*np.exp(-t*10)+np.sin(2*np.pi*80*t)*np.exp(-t*8))*1.2,A(15.0))
for k in range(4): t=T(0.5); add(out,(np.sin(2*np.pi*1450*t)+0.6*np.sin(2*np.pi*2300*t))*np.exp(-t*12)*0.5+lp(N(0.5),0.4)*np.exp(-t*25)*0.5,L+19.3+k*0.425)
for k in range(6): t=T(0.15); add(out,lp(N(0.15),0.2)*np.exp(-t*30)*0.3,A(16.4)+k*0.42)
add(out,thud()*0.9,A(27.4))
t=T(1.8); add(out,lp(N(1.8),0.02)*np.minimum(1,t*2)*np.exp(-t*0.8)*1.5,A(27.5))
for tt in (A(31.6),A(37.4),A(41.9),A(52.4)): add(out,thud()*1.1,tt)
add(out,thud(1.5)*1.3,A(45.2))
for k in range(10): t=T(0.25); add(out,np.sin(2*np.pi*50*t)*np.exp(-t*20)*0.8,A(48.6)+k*0.4)
t=T(6.1); jet=lp(N(6.1),0.12)*0.7+lp(N(6.1),0.01)*2; add(out,jet*np.minimum(1,t*3)*np.minimum(1,(6.1-t)*3),A(52.4))
for st in [2.6,5.0,7.5,9.8,11.9,16.3,18.9,21.6,25.4,22.8+SH,26.4+SH,31.6+SH,34.8+SH,37.4+SH,41.9+SH,48.5+SH,52.4+SH,58.5+SH]:
    add(out,whoosh(),L+st-0.15)
save('public/ep3/sfx/part2.wav',out,0.7)
out=np.zeros(int(D*sr))
chords=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
k=0; tt=L
while tt<L+11.6:
    for fq in chords[k%4]: add(out,note(fq,2.2,0.22),tt)
    add(out,note(chords[k%4][0]/2,2.2,0.3),tt); tt+=1.45; k+=1
for i in range(int(4.4/0.18)):
    fq=[440,523.3,659.3,784][i%4]*(0.5 if i>17 else 1); t=T(0.17); add(out,np.sign(np.sin(2*np.pi*fq*t))*np.exp(-t*12)*0.08,A(11.9)+i*0.18)
add(out,braam()*0.9,A(15.0))
t=T(5.3); add(out,(np.sin(2*np.pi*110*t)+np.sin(2*np.pi*164.8*t)*0.6+np.sin(2*np.pi*207.6*t)*0.4)*0.09*np.minimum(1,t)*np.minimum(1,(5.3-t)),A(16.3))
t=T(9.2); add(out,sum(np.sin(2*np.pi*fq*t) for fq in (196,246.9,293.7))*0.06*np.minimum(1,t)*np.minimum(1,(9.2-t)),L+21.4)
t=T(3.6); add(out,sum(np.sin(2*np.pi*fq*t+np.sin(t*3)) for fq in (523.3,659.3,784))*0.04*np.minimum(1,t)*np.minimum(1,(3.6-t)),A(22.8))
add(out,braam(3,55)*0.7,A(27.5))
t=T(26.9); base=55*(1+0.25*t/26.9); dr=np.sin(2*np.pi*np.cumsum(base)/sr)+0.5*np.sin(2*np.pi*np.cumsum(base*1.5)/sr)
dr*=0.16*(0.6+0.4*(np.sin(2*np.pi*1.6*t)>0))*np.minimum(1,t)*np.minimum(1,(26.9-t)*2)
add(out,dr,A(31.6))
add(out,braam(3)*1.0,A(52.4))
t=T(4.2); add(out,sum(np.sin(2*np.pi*fq*t) for fq in (261.6,329.6,392))*0.07*np.minimum(1,t)*np.minimum(1,(4.2-t)),A(58.5))
save('public/ep3/sfx/part2_music.wav',out,0.8)
print('ok')
