"""python3 p5_snd.py <out.wav> : the fight with the giant, 6 s. Recorded fists, boulders and falling rock; nothing swishes on a cut: wind, earth and choir run on through the cuts"""
import sys, numpy as np
from mighty import Mighty, SR
from real import Real
out = np.zeros((6 * SR, 2)); M = Mighty(out); X = Real(M); D = 36.71
X.play("p3_wind", 0, .10, 1, 60, 1400, dur=6, fin=.3, fout=.5, start=2)                                          # one wind for the whole fight
X.play("c_quake", 0, .50, .62, 25, 500, dur=2.75, fin=.35, fout=1.0); X.play("move_boulder_0", .30, .34, .42, 30, 900, fin=.15, fout=.4); X.play("move_boulder_0", 1.15, .26, .50, 30, 900, fin=.15, fout=.4, pan=-.3); X.rocks(.35, 1.9, .13, .7, 1800, .3, .3, .3)     # the mountain gets up
M.brass(.10, 2.3, D, .22, .7, (1, 1.5, 2)); M.choir(1.25, 2.93, (D * 2, D * 3, D * 4, D * 4.757), .30, 1.5)       # low voices grow, over his eyes, over the blow, up to the silence
X.play("flame_0", 1.84, .22, .55, 40, 1200, fin=.10, fout=.2); X.play("c_quake", 1.9, .16, 1.3, 70, 900, dur=2.25, fin=.5, fout=.3, start=.4)                 # the air burns: a steady low roar
# the fist of the giant: a rock as big as a house on rock
X.punch(2.80, .95, 1.8, ("hit35", "hit21", "hit22"), sub=.7, tail=1.2); X.boulder(2.805, .95, .50); X.boulder(2.84, .55, .72, -.3); [X.split(2.83 + x, g, q, p) for x, g, q, p in ((0, .45, .55, .2), (.11, .32, .7, -.4), (.24, .25, .62, .5))]; X.rocks(2.88, 1.28, .46, .72, 2600)
X.play("st_step", 3.13, .30, .8, 30, 1200, True, fin=.004, fout=.1)                                              # he pushes off
# HIS blow
X.punch(4.40, 1.15, 1.25, ("hit24", "hit36", "hit34"), sub=1.0, tail=1.5); X.punch(4.405, .55, .9, ("hit19", "hit37", "hit25"), sub=0); X.boulder(4.41, .7, .55)
[X.split(4.50 + x, g, q, p) for x, g, q, p in ((0, .22, .8, .3), (.09, .30, .7, -.4), (.16, .34, .62, .5), (.22, .40, .58, -.2), (.28, .48, .52, .3), (.33, .55, .48, -.4))]; X.play("c_quake", 4.46, .40, .8, 25, 500, dur=1.5, fin=.35, fout=.5, start=.8)   # the crack runs through the stone, nearer and nearer
# the mountain comes down
X.boulder(4.90, 1.0, .40); X.boulder(4.93, .8, .55, .3); X.punch(4.90, .75, 2.4, ("hit35", "hit02", "hit22"), sub=1.0, tail=1.1); X.rocks(4.90, 1.1, .85, .62, 2400, -.2, 1.0, .02); X.rocks(4.95, 1.05, .55, .85, 3200, .4, 1.3, .06)
[X.boulder(x, g, q, p) for x, g, q, p in ((5.13, .50, .75, .5), (5.27, .55, .6, -.5), (5.46, .42, .8, .2), (5.63, .40, .65, -.3))]
M.brass(4.91, 1.09, D * .75, .42, .04, (1, 1.5, 2, 3)); M.choir(4.90, 1.1, (D * 2, D * 3, D * 4, D * 4.757), .30, .12)
M.finish(((4.18, 4.372, .012),), -12, .26, sys.argv[1], body=.7, drive=.85)
