# Sound mix of "Every Lie Became a Room". Run from rooms/engine:  python3 ../sound/my_sfx.py
import sys, os, numpy as np; sys.path.insert(0, 'tools'); import sfx as Z; from sfx import *
start('public/vo.wav'); V, N = Z.V, Z.N; END = N / SR
HOME, NIGHT = 'clock_tick_2', 'crickets_2'
def home(a, b, night=0):
    place(a, b, HOME, -31, 'Kitchen clock', hi=4000)
    if night: place(a, b, NIGHT, -33, 'Crickets outside', hi=6000)
    else: place(a, b, 'chirping_birds_2', -33, 'Birds outside', hi=5000)
def bath(a, b): place(a, b, 'pouring_water_2', -27, 'Forty taps', hi=3500); place(a, b, 'wind_2', -31, hi=500)
def dog(a, b): # slow heavy breathing of a giant
    place(a, b, 'wind_2', -30, 'Big room', hi=600)
    t = a + .1
    while t < b - .5: hit(t, 'wind_4', -21, 'Giant dog breathes' if t < a + .2 else None, a=.5, b=1.5, pitch=.7, hi=700, fi=.35, fo=.5); t += 1.6
def soup(a, b): place(a, b, 'sea_waves_2', -23, 'Warm lake', hi=3800, a=.6); [hit(t, 'pop-large-bubble', -21, 'Soup bubbles' if i == 0 else None, pitch=.7 + .1 * (i % 3), hi=2500) for i, t in enumerate(np.arange(a + .5, b, 1.1))]
def ward(a, b): place(a, b, 'wind_2', -33, 'Hospital air', hi=450)
def click(t, g=-6): hit(t, 'mechanical-lock-heavy', g, 'CLICK'); hit(t + .03, 'click-latch-firm', g - 4); hit(t + .02, 'impact-medium-firm', g - 9, hi=1500)
def vanish(t): hit(t, 'transform-shrink', -15, 'Door vanishes'); hit(t + .12, 'appear-poof', -14)
def appear(t): hit(t - .02, 'foley-wood-slide', -16, 'Door appears', hi=4000); hit(t + .18, 'impact-medium-soft', -13, hi=2200)
# ---- places ----
home(0, 1.72); dog(1.72, 2.55); soup(2.55, 3.32); home(3.32, 4.6)
place(4.6, 10.7, NIGHT, -30, 'Crickets outside', hi=6000); home(10.7, 16.08, 1); bath(16.08, 25.95); home(25.95, 55.65, 1); home(55.65, 58.58); home(58.58, 60.9, 1); home(60.9, 63.25)
place(63.25, 68.75, 'chirping_birds_3', -31, 'Schoolyard', hi=5000); dog(68.75, 71.9); home(71.9, 73.62); dog(73.62, 75.48); home(75.48, 83.02); soup(83.02, 93.92); place(93.92, 96.42, 'laughing_4', -30, 'Party next room', hi=2200); home(96.42, 102.3); ward(102.3, 108.92); home(108.92, 123.5); home(123.5, 134.32, 1)
# the house leans: creaks and a low rumble that grows
place(134.32, 161.95, 'bass-rumble-long', -25, 'House strains', lo=32, hi=220, env=[(134.3, -8), (139, 0), (146, 3), (148, -4), (161.9, -2)]); place(134.32, 161.95, 'wind_2', -29, hi=900); place(163.8, 166.52, 'wind_2', -28, hi=900)
for i, t in enumerate([135.5, 137.0, 139.1, 142.2, 145.2, 146.3, 150.9, 159.6, 161.0, 164.9]): hit(t, ['door_wood_creaks_1', 'door_wood_creaks_3', 'door_wood_creaks_5'][i % 3], -16, 'Beams creak' if i % 3 == 0 else None, pitch=.6 + .08 * (i % 3), hi=2600, fi=.05, fo=.25)
dog(166.52, 180.58); soup(180.58, 185.26); ward(185.26, 190.75); place(190.75, 211.72, HOME, -33, 'One quiet clock', hi=2500, env=[(190.7, -14), (192, 0), (211, 0)])
place(217.38, 242.6, 'bass-rumble-long', -25, 'House tips', lo=32, hi=220, env=[(217.4, 4), (221, 0), (231, -5), (242.4, -14)]); place(217.38, 242.6, 'wind_2', -29, hi=900, env=[(217.4, 3), (242, -10)])
ward(214.2, 215.22); soup(215.22, 216.15); dog(216.15, 217.38); home(243.3, 251.75, 1); home(251.75, 259.05); place(259.05, 273.9, NIGHT, -35, 'Soft night', hi=3000); home(273.9, 277.5); place(277.5, END, NIGHT, -31, 'Crickets outside', hi=6000)
# ---- hook ----
for i, t in enumerate([.15, .42, .69, .96, 1.23]): hit(t - .03, 'mechanical-latch-heavy', -13, 'Five doors land' if i == 0 else None, pitch=.9 + .06 * i); hit(t, 'impact-medium-soft', -12, pitch=.85 + .07 * i, hi=2600)
hit(2.05, 'thunderstorm_4', -13, 'Dog leans in', a=.82, b=1.6, pitch=1.3, lo=40, hi=500, fo=.3); hit(2.62, 'props-splash', -13, 'Splash')
for t in (4.75, 63.4, 75.65, 94.05, 109.1): hit(t, 'pop-small-in', -18, 'Day title')
# ---- Monday ----
steps(7.6, 8.3, 'wood', -21); click(12.12); appear(12.2); steps(13.45, 14.4, 'wood', -17); door_open(15.25); 
for t in (15.6, 15.85, 16.1): hit(t, 'pop-medium-bubble', -18, hi=4000)
hit(17.4, 'whoosh-slow-soft', -17, 'Hall opens up'); 
for i, t in enumerate((19.8, 20.2, 20.6)): hit(t, 'props-drip', -18, 'Taps drip' if i == 0 else None, pitch=1 + .1 * i)
for i, t in enumerate(np.arange(21.2, 24.6, .42)): hit(t, 'foley-fabric-slide', -17, 'Wading in foam' if i == 0 else None, pitch=.8 + .07 * (i % 3), hi=3000)
hit(24.95, 'pop-large-out', -11, 'Boot pops off'); hit(25.0, 'impact-light-soft', -13); door_shut(26.65, -10); steps(26.7, 27.45, 'wood', -16, dt=.22)
for i, t in enumerate((27.9, 41.2, 78.65, 234.3)): hit(t, 'drinking_sipping_2', -17, 'Sip of soup', a=2.15, b=2.75, fo=.15, pitch=1 - .04 * i)
for i, t in enumerate((39.2, 41.0, 50.6, 52.9, 54.2, 54.7, 55.2, 269.2)): hit(t, 'foley-fabric-touch' if i % 2 else 'foley-fabric-slide', -17, 'Shirt folded' if i % 3 == 0 else None)
click(43.81); vanish(44.02); hit(47.98, 'impact-light-soft', -14, 'Odd boot on'); steps(55.8, 57.9, 'wood', -18)
hit(58.7, 'time-clock-fast', -17, 'Clock races', b=1.6)
for i, t in enumerate(np.arange(58.8, 60.8, .26)): hit(t, 'writing-pencil-draw', -19, 'Toothbrush' if i == 0 else None, a=0, b=.2, pitch=1.3 + .1 * (i % 2), hi=6000)
hit(61.15, 'click-snap-soft', -14, 'One second')
# ---- Tuesday ----
hit(64.7, 'foley-fabric-slide', -18); hit(67.1, 'click-latch-soft', -16, 'Far click'); hit(68.95, 'thunderstorm_4', -9, 'Giant dog', a=.82, b=1.9, pitch=1.25, lo=40, hi=520, fo=.4); hit(69.8, 'whoosh-slow-soft', -17)
hit(72.25, 'impact-heavy-soft', -8, 'Thump behind the door', hi=900); hit(72.8, 'impact-heavy-firm', -8, hi=900); hit(72.75, 'foley-paper-slide', -15, 'Paper under the door')
for i, t in enumerate((74.1, 74.4, 74.7, 75.0, 178.4, 178.7, 179.0)): hit(t, ['foley-paper-touch', 'props-page-turn', 'foley-paper-slide'][i % 3], -12, 'Paper eaten' if i in (0, 4) else None, pitch=.75 + .06 * (i % 3))
# ---- Wednesday ----
for t in (76.2, 76.7, 77.1): hit(t, 'foley-glass-touch', -19, 'Spoon in the pot' if t < 76.3 else None, pitch=.8)
hit(79.75, 'transform-deflate', -18, 'Swallow'); click(82.46); appear(82.55); hit(83.05, 'whoosh-slow-medium', -18); hit(89.45, 'foley-wood-touch', -18); hit(92.3, 'pouring_water_3', -15, 'Lake rises', b=1.5, pitch=.75, fi=.2, fo=.4); hit(92.3, 'bass-rumble-short', -14, lo=35)
# ---- Thursday ----
hit(94.3, 'celebration-popper', -15, 'Party popper'); hit(97.05, 'click-clap-soft', -13, 'Slaps forehead'); hit(97.9, 'phone-ring-classic', -20, 'Phone', b=.4); hit(100.62, 'wind_4', -15, 'Fake cough', a=.4, b=.65, hi=1800); hit(100.85, 'wind_4', -16, a=.4, b=.6, hi=1800); click(101.12, -9); appear(101.1); door_open(101.6); hit(102.35, 'whoosh-slow-soft', -17)
steps(104.3, 106.3, 'wood', -19, hi=2500); steps(106.5, 108.85, 'wood', -16, dt=.2); steps(106.6, 108.85, 'wood', -19, 'Nurse runs', dt=.17)
# ---- Friday ----
for t in (110.1, 110.55, 111.0): hit(t, 'foley-fabric-touch', -14, 'Tug on the sleeve' if t < 110.2 else None)
hit(113.0, 'transform-inflate', -20, 'Chimney puffs'); hit(115.15, 'foley-wood-touch', -14, 'Stands like a house'); click(120.72, -8); appear(120.85); steps(121.5, 123.4, 'wood', -17); hit(122.4, 'door_wood_creaks_1', -18, 'Door opens a little', a=.75, b=1.5, hi=4500, fi=.05, fo=.2)
steps(123.6, 124.6, 'wood', -17); hit(124.85, 'foley-fabric-slide', -14, 'Coat'); hit(131.6, 'click-clip-soft', -14, 'Key in her hair'); hit(132.2, 'click-clip-medium', -15); steps(133.2, 134.2, 'wood', -17); door_shut(134.25, -13)
# ---- the house leans ----
hit(135.4, 'door_wood_creaks_3', -9, 'THE HOUSE LEANS', a=1.5, b=2.9, pitch=.55, hi=2200, fi=.1, fo=.4); hit(137.55, 'foley-glass-slide', -13, 'Plate slides', pitch=.8); hit(138.9, 'glass_breaking_2', -10, 'Plate breaks', b=1.2, fo=.3); hit(139.65, 'foley-wood-slide', -10, 'Table slides', pitch=.6); hit(140.6, 'impact-heavy-firm', -9, hi=1800)
for i, t in enumerate(np.arange(140.85, 142.1, .13)): hit(t, 'click-snap-firm', -13 - i % 3, 'Crack runs up the wall' if i == 0 else None, pitch=.55 + .05 * (i % 4), hi=3500)
hit(149.3, 'foley-fabric-slide', -18); steps(149.25, 150.1, 'wood', -16, dt=.3); hit(150.75, 'mechanical-switch-heavy', -13, 'Phone picked up'); hit(152.35, 'bass-sub-drop-short', -11, 'Sees it'); hit(155.65, 'tone-ding-low', -17, 'One small shoe'); hit(164.55, 'mechanical-switch-heavy', -12, 'Phone put down'); steps(165.2, 165.7, 'wood', -15, dt=.24); door_open(165.75, -13); hit(166.55, 'whoosh-slow-medium', -16)
# ---- through the rooms ----
hit(172.0, 'thunderstorm_4', -12, 'Dog looks up', a=.82, b=1.7, pitch=1.35, lo=40, hi=480, fo=.4); hit(175.25, 'foley-paper-slide', -13, 'Homework comes out'); hit(178.28, 'impact-heavy-soft', -8, 'One big bite', hi=1500)
for i, t in enumerate(np.arange(180.9, 182.7, .7)): hit(t, 'props-splash', -16, 'Oar' if i == 0 else None, pitch=.8 + .08 * i, hi=4000)
hit(183.2, 'drinking_sipping_2', -15, 'Tastes the lake', a=2.15, b=2.7); steps(185.35, 186.95, 'wood', -15, dt=.2); steps(187.0, 188.55, 'wood', -14, 'Two pairs of feet', dt=.14); hit(189.85, 'tone-ding-high', -16, 'Perfect'); steps(191.0, 192.2, 'wood', -20, dt=.48)
# ---- later ----
hit(200.1, 'clock_tick_2', -20, 'Clock with no numbers', b=1.5, hi=4000); steps(204.3, 205.1, 'wood', -20, dt=.45); hit(210.6, 'foley-wood-touch', -19); hit(212.0, 'swish-medium', -14, 'Up on your back'); steps(212.2, 219.2, 'wood', -14, 'Running', dt=.2); hit(214.75, 'swish-soft', -15); hit(215.35, 'whoosh-medium-medium', -12, 'Jump over the soup'); hit(216.35, 'thunderstorm_4', -13, 'Under the dog', a=.82, b=1.6, pitch=1.3, lo=40, hi=480, fo=.3); hit(217.5, 'door_wood_creaks_3', -9, 'House tips over', a=1.5, b=2.9, pitch=.5, hi=2200, fi=.1, fo=.4); hit(218.4, 'impact-heavy-hard', -11, hi=1200); hit(219.75, 'mechanical-switch-heavy', -10, 'Phone grabbed')
# ---- the truth: every click takes a door away ----
for i, t in enumerate((223.50, 230.90, 237.14, 242.22)): click(t); vanish(t + .14); hit(t + .3, 'door_wood_creaks_1', -17, 'House straightens a little', a=.75, b=1.4, pitch=.7 + .06 * i, hi=2200, fi=.08, fo=.25)
hit(241.4, 'foley-fabric-slide', -15, 'Hug'); hit(242.8, 'door_wood_creaks_5', -13, a=0, b=.6, pitch=.6, hi=2000, fo=.2); hit(243.25, 'impact-deep-hard', -4, 'THE HOUSE SITS DOWN', lo=35, hi=2600); hit(243.25, 'bass-sub-drop-short', -9, lo=32); hit(243.55, 'foley-glass-touch', -17, 'Things settle'); hit(243.8, 'foley-wood-touch', -17)
steps(244.9, 245.5, 'wood', -19); hit(246.0, 'impact-deep-soft', -10, 'One door left', hi=1500); hit(249.0, 'tone-ding-low', -20, 'Brass')
# ---- Mama's room ----
steps(251.8, 253.4, 'wood', -18, 'Mama walks slowly', dt=.52); hit(257.55, 'click-clip-firm', -11, 'Key comes out'); hit(257.65, 'shimmer-short-soft', -19); hit(258.55, 'mechanical-lock-heavy', -11, 'Key turns'); door_open(258.85, -14); hit(272.5, 'click-rocker-soft', -14, 'Lamp off'); hit(271.7, 'foley-fabric-slide', -18, 'Blanket')
place(271.2, 273.9, 'wind_4', -29, 'Asleep', hi=600, env=[(271.2, -8), (272, 0), (272.8, -8), (273.6, 0), (273.9, -8)]); door_shut(275.85, -13); click(276.78, -7); vanish(276.95)
hit(278.5, 'laughing_3', -24, 'Pip giggles', b=.7, fo=.2) ; steps(278.35, 279.1, 'wood', -18); hit(284.6, 'click-clip-soft', -16, 'Toothbrush')
finish(gain=1.3, title='Every Lie Became a Room')
