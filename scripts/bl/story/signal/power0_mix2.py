import numpy as np, subprocess, wave
class sf:
    @staticmethod
    def read(p):
        w=wave.open(p); sr=w.getframerate(); n=w.getnframes(); sw=w.getsampwidth(); d=w.readframes(n)
        a=np.frombuffer(d,dtype={2:'<i2',4:'<i4'}[sw]).astype(float)/(2**(8*sw-1)); return a.reshape(-1,w.getnchannels())[:,0],sr
    @staticmethod
    def write(p,a,sr):
        a=np.clip(a,-1,1); w=wave.open(p,'w'); w.setnchannels(a.shape[1] if a.ndim>1 else 1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a*32767).astype('<i2').tobytes()); w.close()
from scipy.signal import butter, sosfilt, resample_poly
SR=48000; D=5.6
buf=np.zeros(int(SR*D)); mus=np.zeros_like(buf)
rng=np.random.default_rng(3)
def place(b,x,at,g=1.0):
    i=int(at*SR); n=min(len(x),len(b)-i)
    if n>0: b[i:i+n]+=x[:n]*g
def bp(x,lo,hi,o=4): return sosfilt(butter(o,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def lp(x,f): return sosfilt(butter(4,f,'lowpass',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(4,f,'highpass',fs=SR,output='sos'),x)
t_=lambda d: np.arange(int(d*SR))/SR
def whoosh(d=0.5,lo=300,hi=3000):
    t=t_(d); n=rng.standard_normal(len(t)); e=np.sin(np.pi*t/d)**2
    a=bp(n,lo,hi)*e; return a/np.abs(a).max()
def boom(big=1.0):
    t=t_(2.5); f=55*np.exp(-t*1.5)+30
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*(2.2/big))
    c=hp(rng.standard_normal(len(t)),1500)*np.exp(-t*30)
    m=lp(rng.standard_normal(len(t)),400)*np.exp(-t*4)
    a=s*1.0+c*0.5+m*0.6; return a/np.abs(a).max()
def tink():
    t=t_(0.25); f=rng.uniform(3000,8000)
    return np.sin(2*np.pi*f*t)*np.exp(-t*rng.uniform(20,40))+hp(rng.standard_normal(len(t)),4000)*np.exp(-t*60)*0.5
def beep(f=1800,d=0.09):
    t=t_(d); return np.sign(np.sin(2*np.pi*f*t))*0.3*np.minimum(1,(d-t)*80)
def buzz(d=0.6):
    t=t_(d); return (np.sign(np.sin(2*np.pi*110*t))+0.5*np.sign(np.sin(2*np.pi*167*t)))*0.3*np.minimum(1,(d-t)*20)

TI=1.5
def crack(d=0.6,dens=900):
    n=int(d*SR); a=np.zeros(n)
    for k in range(int(dens*d)):
        i=rng.integers(0,n-200); L=rng.integers(20,180)
        a[i:i+L]+=rng.standard_normal(L)*np.exp(-np.arange(L)/rng.uniform(8,40))*rng.uniform(0.2,1)
    a=hp(a,600)*np.exp(-t_(d)*3); return a/np.abs(a).max()
def smack():
    t=t_(0.25); a=hp(rng.standard_normal(len(t)),900)*np.exp(-t*45)+np.sin(2*np.pi*180*t)*np.exp(-t*30)
    return a/np.abs(a).max()
# crowd ambience + gasp
amb=bp(rng.standard_normal(int(SR*D)),250,1800)*(0.6+0.4*np.sin(2*np.pi*0.7*t_(D)))
place(buf,amb,0,0.06)
t=t_(1.6); gasp=bp(rng.standard_normal(len(t)),350,1400)*np.minimum(1,t/0.25)*np.exp(-t*1.6)
place(buf,gasp/np.abs(gasp).max(),TI+0.25,0.35)
# crouch, take-off
place(buf,lp(rng.standard_normal(int(SR*0.2)),900)*np.exp(-t_(0.2)*20),0.45,0.35)
place(buf,boom(0.35),0.76,0.55); place(buf,crack(0.35,500),0.76,0.3)
# the leap: rising wind + energy hum on the fist
place(buf,whoosh(0.75,200,2500),0.78,0.6)
t=t_(0.75); hum=(np.sign(np.sin(2*np.pi*np.cumsum(70+260*t/0.75)/SR))*0.4+np.sin(2*np.pi*np.cumsum(140+520*t/0.75)/SR))*np.minimum(1,t*4)*(0.7+0.3*np.sin(2*np.pi*25*t))
place(buf,lp(hum,3000),0.78,0.3)
place(buf,whoosh(0.22,600,7000),1.28,0.9)
# IMPACT: smack + double boom + asphalt crunch + glass + rumble
place(buf,smack(),TI,1.0); place(buf,boom(1.4),TI,1.2); place(buf,boom(0.6),TI+0.03,0.5)
place(buf,crack(0.9,1400),TI+0.02,0.55)
for k in range(160):
    place(buf,tink(),TI+0.1+rng.uniform(0,2.6)**1.25,rng.uniform(0.05,0.22))
place(buf,lp(rng.standard_normal(int(SR*2.5)),250)*np.exp(-t_(2.5)*1.1),TI,0.7)
for k in range(30):  # debris landing
    place(buf,lp(rng.standard_normal(int(SR*0.07)),1400)*np.exp(-t_(0.07)*45),TI+0.6+rng.uniform(0,1.8),rng.uniform(0.1,0.3))
# eye close-up: heartbeat in the hush
for at in (2.45,2.85):
    tt=t_(0.3); place(buf,np.sin(2*np.pi*np.cumsum(60*np.exp(-tt*6)+38)/SR)*np.exp(-tt*12),at,0.8)
# shock sting
t=t_(1.0); st=sum(np.sin(2*np.pi*f*t) for f in (880,932,1245))*np.minimum(1,t/0.05)*np.exp(-t*2.5)*0.25
place(buf,st,3.1,0.6)
place(buf,whoosh(1.5,150,900),3.9,0.25)
# music: 128 bpm pulse, out just before the impact, back on the wide
bpm=128; beat=60/bpm
for i in range(int(D/beat*2)):
    at=i*beat/2
    if TI-0.3<at<3.9: continue
    t=t_(beat/2); f=41.2 if (i//8)%2==0 else 49.0
    s_=(np.sign(np.sin(2*np.pi*f*t))*0.5+np.sin(2*np.pi*2*f*t))*np.exp(-t*7)
    place(mus,lp(s_,900),at,0.35)
    if i%4==0:
        tt=t_(0.4); place(mus,np.sin(2*np.pi*np.cumsum(90*np.exp(-tt*12)+45)/SR)*np.exp(-tt*9),at,0.7)
    if i%2==1: place(mus,hp(rng.standard_normal(int(SR*0.05)),7000)*np.exp(-t_(0.05)*80),at,0.25)
voc=np.zeros_like(buf)
a,sr=sf.read("l0_am_michael_16.wav"); a=resample_poly(a,SR,sr) if sr!=SR else a; place(voc,a,1.75,1.0)
env=np.convolve((np.abs(voc)>0.01).astype(float),np.ones(int(SR*0.15))/int(SR*0.15),'same')
duck=1-0.3*np.clip(env*3,0,1)
mix=voc*1.0+(buf*0.7+mus*0.45)*duck
mix/=np.abs(mix).max()*1.05
sf.write("mix.wav",np.stack([mix,mix],1),SR)
print("ok")
