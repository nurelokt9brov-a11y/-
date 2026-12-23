"""Measure Shorts like a computer: cuts, shot length, motion, color, loudness, speech rate.
usage: python3 refstudy.py out.json video1.mp4 video2.mp4 ...   (ours or theirs)"""
import sys, json, subprocess, re, numpy as np
def frames(p, fps=10, w=90, h=160):
    raw = subprocess.run(['ffmpeg','-v','error','-i',p,'-vf',f'fps={fps},scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w,3).astype(np.float32)
def cuts(p):
    o = subprocess.run(['ffmpeg','-i',p,'-vf','scdet=threshold=12','-f','null','-'],capture_output=True,text=True).stderr
    return [float(x) for x in re.findall(r'lavfi\.scd\.time: ([\d.]+)',o)]
def loud(p):
    o = subprocess.run(['ffmpeg','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS',o); lra = re.findall(r'LRA:\s+([\d.]+) LU',o)
    return float(m[-1]) if m else None, float(lra[-1]) if lra else None
res = {}
for p in sys.argv[2:]:
    F = frames(p); n=len(F); dur=n/10
    mx=F.max(-1); mn=F.min(-1); sat=np.where(mx>0,(mx-mn)/np.maximum(mx,1),0)*100
    d=np.abs(np.diff(F,axis=0)).mean((1,2,3))
    c=cuts(p); seg=np.diff([0]+c+[dur])
    I,LRA=loud(p)
    # hook: change in first 1s and first cut time
    res[p]=dict(dur=round(dur,1),cuts=len(c),cuts_per_10s=round(len(c)/dur*10,2),
        shot_med=round(float(np.median(seg)),2),shot_max=round(float(seg.max()),2),first_cut=c[0] if c else None,
        motion=round(float(np.median(d)),2),motion_first1s=round(float(d[:10].mean()),2),
        sat=round(float(sat.mean()),1),bright=round(float(F.mean()/2.55),1),
        contrast=round(float(F.mean(-1).std((1,2)).mean()/2.55),1),
        lufs=I,lra=LRA)
    print(p.split('/')[-1],res[p],flush=True)
json.dump(res,open(sys.argv[1],'w'),indent=1)
