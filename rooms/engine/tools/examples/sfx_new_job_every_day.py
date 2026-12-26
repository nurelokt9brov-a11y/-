# WORKED EXAMPLE, read it for ideas and levels. The exact cues of a finished film (job).
import sys, numpy as np; sys.path.insert(0, 'tools'); import sfx as Z; from sfx import hit, place, cut, flt, strms, start, silence, finish, STEP, KNOCK, SR, LOG
start(); sfx, V, N = Z.sfx, Z.V, Z.N
# short forms used in this file
def knock(ts, K, g=-6, pitch=1, hi=None, name='Knocks'): Z.knock(ts, name, [k for k in KNOCK if KNOCK[k][0] == K[0] or KNOCK[k][2] == K[0] or KNOCK[k][1] == K[0]][0], g, pitch, hi)
def steps(T0, T1, K, g, name, dt=.4, **k): Z.steps(T0, T1, [q for q in STEP if STEP[q] is K][0], g, name, dt, **k)
def opend(T, i=0, g=-17): Z.door_open(T, g)
KN, KB, KM = KNOCK['door'], KNOCK['heavy'], KNOCK['soft']; WD, SN, GR = STEP['wood'], STEP['snow'], STEP['gravel']
sin_on=lambda t: np.sin(t*7)>-.2; TRC='engine_12'
def home(a,b,night=False,g=0):
    place(a,b,'clock_tick_2',-29+g,hi=4000)
    if night: place(a,b,'crickets_2',-34+g,hi=5200,fi=.2,fo=.2)
    else: place(a,b,'chirping_birds_2',-32+g,hi=3000)
def crowd_clap(T,n,g,sp=.19,seed=1):
    r=np.random.default_rng(seed); C=[('clapping_6',.95,1.2),('clapping_6',1.8,2.05),('clapping_6',2.6,2.85),('clapping_6',3.4,3.65)]
    for i in range(n): f,a,b=C[i%4]; hit(T+i*sp+r.uniform(-.02,.02),f,g+r.uniform(-2,1),a=a,b=b,pitch=r.uniform(.9,1.15),pan=r.uniform(-.7,.7))
def gavel(T,g=-5): f,a,b=KB[0]; hit(T-.01,f,g,'Gavel',a=a,b=b,pitch=1.25); hit(T,'impact-medium-firm',g-6,hi=2500)
# HOOK: six jobs, one sound each
for i,t in enumerate((0.02,.65,1.3,1.95,2.6,3.24)): hit(t-.05,['swish-soft','swipe-fast-soft','swish-medium','swipe-medium-soft','swish-soft','swipe-fast-firm'][i],-17,'Job change' if i==0 else None)
place(0,.65,'crackling_fire_2',-24); hit(.3,'foley-paper-touch',-14,'Loaf'); place(.65,1.3,'chirping_birds_2',-21); steps(.7,1.0,GR,-14,None,dt=.22); gavel(1.5,-7); hit(2.02,'digital-radio',-19,'Radio',b=.6); hit(2.66,'mechanical-ratchet-heavy',-18,'Dentist drill',b=.55,pitch=1.9); hit(3.26,'sting-bright-short',-15,'Opera entrance',b=.7)
# MONDAY
home(3.86,9.16); hit(3.95,'rooster_2',-17,'Rooster, far away',a=.3,b=1.8,hi=3500,fo=.2)
for t in (3.92,38.0,47.7,58.9,69.75,74.95,78.95,150.7): hit(t,'pop-small-in',-18,'Day title')
hit(4.07,'move-spring',-17,'Pops up in bed'); hit(4.1,'foley-fabric-slide',-16); hit(6.12,'foley-fabric-touch',-14,'Touches the hat')
for k in range(3): hit(7.42+k*np.pi/7.5,'transform-stretch',-18,'Hat will not come off' if k==0 else None,b=.4,pitch=1+.08*k)
hit(8.62,'pop-medium-out',-15)
place(9.16,21.86,'crackling_fire_2',-25,name='Bakery oven'); 
for i in range(4): hit(9.35+i*.42,'foley-fabric-touch',-12,'Kneading dough' if i==0 else None,pitch=.75+.05*(i%2),hi=2600); hit(9.38+i*.42,'impact-light-soft',-17,hi=900)
for i in range(16): hit(11.25+i*.118,['pop-small-bubble','pop-small-in','pop-small-out'][i%3],-18+(i%3),'Loaves pop up' if i==0 else None,pitch=.8+.035*i,pan=((i*5)%7-3)/4)
steps(11.3,12.9,WD,-17,None,dt=.4); steps(14.2,15.2,WD,-15,'Rosa walks in',dt=.36)
hit(15.42,'props-page-turn',-13,'Crunchy bite',pitch=1.5,b=.35); hit(15.72,'foley-paper-touch',-14,pitch=1.2); hit(17.45,'impact-medium-soft',-9,'She sits down',hi=1800); hit(17.47,'door_wood_creaks_2',-22,a=.1,b=.5,pitch=1.2,hi=5000)
home(21.86,25.42,g=-2); steps(21.95,22.7,WD,-17,None); hit(22.82,'swish-soft',-18); hit(23.05,'pop-large-in',-11,'Hat lands'); hit(24.25,'shimmer-medium-sparkle',-18,'Skill arrives')
hit(25.7,'church_bells_3',-13,'Midnight bell',a=1.55,b=4.0,fo=1.3); hit(26.13,'appear-poof',-10,'Hat vanishes'); home(25.42,37.86,True)
opend(28.05,0,-19); steps(28.1,28.8,WD,-17,None,dt=.3)
for i in range(3): hit(29.32+i*.36,'foley-fabric-touch',-14,'Wipes the flour' if i==0 else None,pitch=1.25)
steps(33.6,34.8,WD,-18,None); hit(36.12,'foley-paper-slide',-11,'Homework'); hit(36.5,'writing-pencil-write',-17,'Neat handwriting',b=1.1)
# TUESDAY
place(37.86,47.54,'chirping_birds_2',-24,name='Farm birds'); place(37.86,41.64,'engine_7',-19,hi=3000,lo=50,name='Tractor engine',env=[(37.86,-3),(39.4,-2),(40.4,2),(41.64,1)])
for i,t in enumerate((38.75,39.65,40.55,41.35)): hit(t,'props-splash',-17,'Mud flies' if i==0 else None,pitch=.6,hi=1800)
place(41.64,45.24,TRC,-18,hi=3200,lo=50,name='Tractor reversing',env=[(41.64,-3),(43,0),(45.24,-2)]); place(45.24,47.54,TRC,-32,hi=700,lo=50); steps(38.0,40.0,GR,-19,None,dt=.45,hi=3000)
hit(44.95,'shimmer-short-soft',-19,'Made it'); hit(45.4,'mechanical-ratchet-light',-14,'Tape measure',b=.6,pitch=1.2); hit(46.62,'mechanical-latch-light',-13); hit(46.85,'mechanical-ratchet-light',-13,'Twice',b=.4,pitch=1.35)
# WEDNESDAY
hit(47.58,'move-spring',-18); gavel(48.3); gavel(48.75)
for i in range(5): hit(49.35+i*np.pi/5.2,'door_wood_creaks_3',-20,'Boat tug of war' if i==0 else None,a=1.4+.1*(i%2),b=1.9+.1*(i%2),pitch=.8+.12*(i%2),hi=3500,fi=.06,fo=.12); hit(49.35+i*np.pi/5.2,'foley-wood-slide',-16,pitch=.85)
hit(52.72,'swish-soft',-17,'You keep the boat'); hit(53.8,'swish-soft',-17,pitch=1.12); hit(56.0,'swish-soft',-21); gavel(57.45,-7); gavel(58.55,-4)
# THURSDAY
hit(58.8,'digital-radio',-19,'Radio on',b=.8); hit(60.45,'swipe-medium-soft',-18); place(60.6,63.06,'chirping_birds_2',-22,name='Valley birds'); 
for i in range(7): hit(60.8+i*np.pi/9,'foley-wood-touch',-16,'Radio dances' if i==0 else None,pitch=1+.2*(i%2)); 
for i in range(5): f,a,b=('clapping_6',.95,1.2); hit(60.72+i*np.pi/6,f,-15,'Claps along' if i==0 else None,a=a,b=b)
place(63.06,69.62,'chirping_birds_2',-25); place(63.06,69.62,'wind_2',-33,hi=900); steps(63.15,64.5,GR,-16,'Footsteps',dt=.4); steps(63.3,64.4,GR,-19,None,dt=.38); hit(69.0,'tone-ding-low',-19,'Suspicious')
# FRIDAY + SATURDAY
steps(69.8,71.1,WD,-17,None); hit(71.45,'mechanical-ratchet-heavy',-14,'Dentist drill',pitch=2.1,b=1.2,fo=.2); hit(73.12,'mechanical-ratchet-heavy',-17,pitch=2.3,b=.8); hit(73.15,'celebration-popper',-17,'Best Friday')
for i in range(4): hit(73.31+i*np.pi/9,'impact-light-soft',-15,hi=1500)
hit(75.05,'sting-bold-short',-15,'Opera entrance'); hit(75.5,'whoosh-slow-medium',-19); hit(76.86,'bass-rumble-medium',-12,'Pizzeria shakes',lo=35,b=1.9,fo=.4)
rg=np.random.default_rng(7)
for i,t in enumerate(np.arange(76.95,78.65,.14)): hit(t,'foley-glass-touch',-15+rg.uniform(-2,1),'Glasses rattle' if i==0 else None,pitch=rg.uniform(1.1,1.8),pan=rg.uniform(-.8,.8))
hit(77.72,'impact-light-firm',-13,'Pizza man ducks')
# SUNDAY
home(78.78,87.42); place(78.78,81.02,'church_bells_1',-26,hi=2200,fo=.6,name='Sunday bells, far away'); hit(79.02,'move-spring',-17,'Pops up in bed'); hit(80.25,'notification-failure-deflate',-17,'No hat')
hit(81.08,'whoosh-fast-soft',-15,'Looks under the bed'); hit(81.5,'swish-soft',-20); hit(81.85,'swish-soft',-20,pitch=1.1); hit(82.15,'whoosh-fast-soft',-17,pitch=1.15); steps(82.4,83.1,WD,-17,None,dt=.3)
for i in range(3): hit(85.45+i*np.pi/11,'foley-fabric-touch',-13,'Pat pat' if i==0 else None)
steps(86.4,87.4,WD,-14,'Mina runs off',dt=.21); place(87.42,88.54,'sea_waves_3',-25,a=.8,hi=1400,name='River'); place(87.42,88.54,'chirping_birds_2',-26)
for i in range(5): f,a,b=WD[i%4]; hit(87.5+i*.21,f,-15,'Wooden bridge' if i==0 else None,a=a,b=b,pitch=.8)
# STORM
R='rain_6'
place(88.54,105.36,R,-20,name='Rain',fi=.7,hi=6000,env=[(88.54,-6),(90.4,0),(95.4,0),(97.9,-2),(98.6,-9),(103.8,-11),(105.36,-8)])
place(90.44,105.36,'sea_waves_3',-21,a=.8,hi=1100,lo=50,name='Flood water',env=[(90.44,0),(95.3,2),(98,0),(99,-8),(105.36,-8)])
hit(88.75,'thunderstorm_6',-13,'First thunder, far',a=1.8,b=4.8,lo=35,fo=1.5); steps(90.5,91.6,GR,-15,'You run',dt=.23); hit(91.55,'thunderstorm_4',-10,'Thunder',a=.82,b=3.8,lo=35,fo=1.5)
hit(93.3,'door_wood_creaks_3',-21,'House creaks',a=1.2,b=2.4,pitch=.65,hi=2500,fi=.1,fo=.4)
for t in np.arange(95.5,98.2,.01):
    if sin_on(t)!=sin_on(t-.01): hit(t,'click-toggle-soft',-18,'Torch blinks' if t<96.3 else None)
hit(98.32,'boom-hit-soft',-13,'Mina...',lo=35); hit(104.52,'foley-fabric-slide',-13,'Fists close',pitch=.8); hit(104.3,'riser-1s-soft',-17,'You decide')
place(105.36,106.9,R,-17,name='Rain'); steps(105.4,106.85,GR,-11,'You run',dt=.215); hit(105.4,'thunderstorm_5',-11,'Thunder',a=.72,b=3.4,lo=35,fo=1.4)
place(106.9,113.58,R,-29,hi=700,name='Rain outside the station'); hit(107.0,'swish-soft',-17); hit(107.45,'mechanical-switch-heavy',-5,'RED BUTTON'); hit(107.52,'digital-radio',-19,b=.7); place(107.5,113.5,'digital-static',-39,b=None,hi=5000)
for t,p in ((111.5,1),(112.2,1.12),(112.9,1.26)): hit(t,'tone-ding-low',-19,'One, two, three' if p==1 else None,pitch=p)
place(113.58,121.64,R,-20,name='Rain'); place(113.58,118.1,TRC,-17,hi=2600,lo=45,name='Tractor comes',env=[(113.58,-10),(115.3,-2),(115.4,1),(117.3,2),(118.1,-1)],fo=.05); place(118.1,121.64,TRC,-27,hi=1400,lo=45,env=[(118.1,0),(121.6,-6)])
hit(113.62,'cinematic-drum-big',-13,'Headlights',lo=35); hit(113.7,'shimmer-long-soft',-21)
for t in (115.8,116.5,117.2,117.8,118.9,120.1): hit(t,'foley-wood-touch',-15,'Boat bumps' if t<116 else None,pitch=.7)
steps(118.2,121.6,GR,-14,'Splashing steps',dt=.23,hi=4000)
F='sea_waves_3'; place(121.64,137.26,R,-22,name='Rain',env=[(121.64,0),(127.2,-4),(129.4,0),(132.2,-3),(137.26,-8)]); place(121.64,137.26,F,-20,a=.8,hi=1200,lo=50,name='Flood water',env=[(121.64,0),(127.2,-3),(129.4,2),(132.3,-1),(137.26,-5)])
hit(121.95,'swish-soft',-20,'They look')
for t in (123.2,123.48): hit(t,'impact-medium-soft',-9,'Jump in the boat' if t<123.3 else None,hi=1800); hit(t+.03,'props-splash',-12,pitch=.75)
for i,t in enumerate(np.arange(123.95,132.0,np.pi/4*2/2)):
    if not 125.14<t<129.44: hit(t,'props-splash',-17,'Oars' if i==0 else None,pitch=.62+.08*(i%2),hi=2600)
for i,t in enumerate(np.arange(123.9,132.1,2*np.pi/4.2)): hit(t,'door_wood_creaks_3',-18+(2 if 125.1<t<129.5 else 0),'Rope pulls tight' if i==0 else None,a=1.5,b=2.1,pitch=.72+.06*(i%3),hi=3000,fi=.08,fo=.2)
hit(125.16,'foley-fabric-slide',-13,'Grip'); hit(129.44,'thunderstorm_4',-13,'Thunder',a=.82,b=3.6,lo=35,fo=1.5)
hit(132.38,'swish-soft',-15,'Mina jumps'); hit(132.93,'impact-light-firm',-10,hi=2500); hit(133.0,'foley-fabric-slide',-12,'Hug'); hit(133.42,'swish-soft',-17); hit(133.95,'impact-light-soft',-11,'Grandma lands'); hit(134.05,'shimmer-medium-soft',-20)
steps(134.5,135.1,GR,-17,None,dt=.24)
# BAKERY, everybody
place(137.26,150.56,'crackling_fire_1',-23,hi=5000,name='Warm ovens'); place(137.26,141.94,'rain_6',-36,hi=500)
hit(137.3,'mechanical-latch-heavy',-14,'Oven door'); hit(137.45,'transform-inflate',-19); steps(137.5,138.3,WD,-18,None); steps(139.7,141.5,WD,-18,None)
for i,t in enumerate((138.9,139.65,140.5,141.3)): hit(t,'props-page-turn',-17,'Eating bread' if i==0 else None,pitch=1.4+.1*(i%2),b=.3)
for t in (142.35,142.85): hit(t,'foley-fabric-touch',-14,'Nudge' if t<142.5 else None)
steps(144.6,145.5,WD,-17,None,dt=.36); hit(146.02,'foley-paper-touch',-11,'Hot loaf in your hands'); hit(146.1,'shimmer-short-soft',-19)
crowd_clap(149.35,7,-15); hit(149.6,'celebration-applause-small',-17,'Everybody claps',b=1.5,fo=.6)
# MONDAY AGAIN
home(150.56,154.98); hit(150.66,'rooster_2',-17,'Rooster again',a=.3,b=1.8,hi=3500,fo=.2); hit(150.82,'move-spring',-17,'Pops up in bed'); hit(152.78,'notification-success-pluck',-17,'Normal day'); steps(153.7,155.0,WD,-12,'You run out',dt=.215); opend(154.02,1,-16)
home(154.98,171,g=1)
for i in range(5): hit(155.4+i*1.848,'foley-glass-touch',-16,'Cereal spoon' if i==0 else None,pitch=1.45+.1*(i%2)) if 155.4+i*1.848<159 else None
steps(155.1,156.2,WD,-16,None,dt=.24); hit(156.58,'move-bounce',-17,'You freeze',b=.5); hit(158.6,'swish-soft',-20)
hit(162.1,'foley-paper-slide',-11,'The homework again'); hit(162.45,'writing-pen-tick',-16)
hit(164.3,'faller-1s-soft',-19,'You look down'); 
for i,t in enumerate(np.arange(166.02,166.95,np.pi/11)): hit(t,'foley-fabric-touch',-13,'Slippers' if i==0 else None,pitch=.85)
hit(167.76,'mechanical-ratchet-heavy',-11,'Your back cracks',b=.16,pitch=.9); hit(167.95,'door_wood_creaks_2',-19,a=.1,b=.9,pitch=.8,hi=4000,fo=.3); steps(167.2,170.6,WD,-19,'Grandpa walks to school',dt=.42); opend(168.62,2,-19); hit(170.05,'sting-playful-short',-14,'End button')
finish()
