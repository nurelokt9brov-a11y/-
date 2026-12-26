# seg.py a b W H ss folder fps : frames a..b seconds, 4 workers, resumable
import sys,os,time; sys.argv=[sys.argv[0]]+sys.argv[1:]; a,b,W,H=map(float,sys.argv[1:5]); ss=float(sys.argv[5]); fd=sys.argv[6]; fps=int(sys.argv[7])
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import studio as S
S.BUDGET=1e9; js,v=S.bundle(); t=time.time(); n0,n1=int(a*fps),int(b*fps); ok=S.frames(js,fd,int(W),int(H),ss,[(f'{k:05d}',round(k/fps,5)) for k in range(n0,n1)]); print('done',ok,n1-n0,'frames',round((time.time()-t)/(n1-n0),3),'s/frame')
