"""render selected times as preview stills: python3 stills.py <outdir> <t1,t2,...> [scale] [samples]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots as SH
from lib import reset, render_setup, render_to
out = sys.argv[1]; ts = [float(x) for x in sys.argv[2].split(",")]
scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
samples = int(sys.argv[4]) if len(sys.argv) > 4 else 12
os.makedirs(out, exist_ok=True)
cur = None
for t in ts:
    s = SH.shot_at(t)
    if s is not cur:
        reset(); s.build(); render_setup(scale, samples); cur = s
    s.frame(t)
    render_to(os.path.join(out, "t%05.1f.png" % t))
    print("still", t, flush=True)
