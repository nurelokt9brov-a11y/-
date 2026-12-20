#!/bin/bash
cd /home/user/-
for try in $(seq 1 20); do
  L=$(cd scripts/bl/story/signal && python3 - <<'PY' 2>/dev/null | tail -1
import sys,os
sys.argv=["x","ch1","meta"]; sys.path.insert(0,os.getcwd())
import film as F
OUT="/home/user/-/out/signal"; ch="final"
S=F.shots_for(ch); n=int(round(F.DUR[ch]*F.FPS)); L=[]
for f in range(0,n,2):
    t=f/F.FPS; s=next((s_ for s_ in S if s_["t0"]<=t<s_["t1"]),S[-1])
    if s["set"]=="green" and not os.path.exists(f"{OUT}/{ch}/f_{f:04d}.png"): L.append(f)
print(",".join(str(x) for x in reversed(L[len(L)//3:])) or "NONE")
PY
)
  echo "$(date +%H:%M) try=$try n=$(echo $L | tr ',' '\n' | wc -l)" >> out/signal/logs/v3_rev.q
  [ "$L" = NONE ] && break
  TAA=6 python3 scripts/bl/story/signal/film.py final green 0.5 2 $L >> out/signal/logs/v3_green_rev.log 2>&1
done
echo done > out/signal/logs/v3_rev.done
