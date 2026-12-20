import sys, os, collections
sys.argv=["x","ch1","meta"]
sys.path.insert(0, os.getcwd())
import film as F
OUT="/home/user/-/out/signal"
tot=collections.Counter(); done=collections.Counter()
for ch in "ch1 ch2 ch3 ch4 ch5 ch6 final".split():
    S=F.shots_for(ch); n=int(round(F.DUR[ch]*F.FPS))
    for f in range(0,n,2):
        t=f/F.FPS; s=next((s_ for s_ in S if s_["t0"]<=t<s_["t1"]),S[-1])
        k=s["set"]; tot[k]+=1
        if os.path.exists(f"{OUT}/{ch}/f_{f:04d}.png"): done[k]+=1
for k in tot: print(k, done[k], "/", tot[k])
print("ALL", sum(done.values()), "/", sum(tot.values()))
