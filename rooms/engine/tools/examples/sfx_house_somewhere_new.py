# WORKED EXAMPLE, read it for ideas and levels. The exact cues of a finished film (house).
import sys, numpy as np; sys.path.insert(0, 'tools'); import sfx as Z; from sfx import hit, place, cut, flt, strms, start, silence, finish, STEP, KNOCK, SR, LOG
start(); sfx, V, N = Z.sfx, Z.V, Z.N
# short forms used in this file
def knock(ts, K, g=-6, pitch=1, hi=None, name='Knocks'): Z.knock(ts, name, [k for k in KNOCK if KNOCK[k][0] == K[0] or KNOCK[k][2] == K[0] or KNOCK[k][1] == K[0]][0], g, pitch, hi)
def steps(T0, T1, K, g, name, dt=.4, **k): Z.steps(T0, T1, [q for q in STEP if STEP[q] is K][0], g, name, dt, **k)
def opend(T, i=0, g=-17): Z.door_open(T, g)
KN, KB, KM = KNOCK['door'], KNOCK['heavy'], KNOCK['soft']; WD, SN, GR = STEP['wood'], STEP['snow'], STEP['gravel']
# ---- places (soft beds) ----
place(0,.95,'wind_2',-22,name='Desert wind'); place(.95,1.85,'sea_waves_2',-19,a=.6,name='Sea'); place(1.85,2.7,'chirping_birds_2',-20,name='Jungle birds'); place(2.7,3.75,'wind_4',-21,name='Mountain wind')
ROOM=[(3.75,7.6),(10.6,15.2)]; 
for a,b in ROOM: place(a,b,'crackling_fire_2',-26,name='Fireplace'); place(a,b,'clock_tick_2',-31,hi=4000)
place(6.8,7.6,'wind_2',-27,fi=.4); place(7.6,10.6,'wind_2',-23,name='Desert wind'); place(10.6,15.2,'wind_2',-33,hi=900); place(15.2,25.45,'wind_2',-24,b=4.9)
place(25.45,27.62,'crackling_fire_2',-29); place(27.62,28.98,'wind_4',-25); place(28.98,33.7,'crackling_fire_2',-26,name='Fireplace'); place(28.98,33.7,'clock_tick_2',-31,hi=4000)
place(33.7,37.85,'sea_waves_2',-19,name='Sea waves'); place(37.85,40.35,'sea_waves_3',-24,a=.8,hi=3500); place(40.35,43.15,'sea_waves_3',-20,a=.8)
place(43.15,50.6,'chirping_birds_2',-22,name='Jungle birds'); place(43.15,50.6,'chirping_birds_3',-25,a=1.2)
place(50.6,53.65,'wind_4',-21,name='Mountain wind'); place(53.65,55,'crackling_fire_2',-28); place(55,61.75,'wind_2',-24,hi=2500); place(61.75,64.75,'wind_2',-29,hi=1200)
place(64.75,66.9,'wind_4',-19,name='Wind rises'); place(66.9,70.7,'wind_3',-16,name='Blizzard',env=[(66.9,-4),(68.4,-4),(70.0,0),(70.4,3),(70.7,1)])
place(70.7,72.55,'wind_3',-27,hi=900); place(72.55,78.3,'wind_3',-22,hi=2200,name='Wind through the door'); place(78.3,80.3,'wind_3',-19)
place(80.3,81.35,'wind_2',-23); place(81.35,82.23,'sea_waves_2',-19,a=.8); place(82.23,83.27,'chirping_birds_2',-20); place(83.27,84.2,'wind_4',-22)
place(84.2,91.4,'wind_3',-22,hi=2400,fo=.05,env=[(84.2,0),(86.4,0),(88.4,5),(88.6,0),(91.4,0)],name='Wind through the door'); place(91.45,92.95,'clock_tick_2',-26,hi=5000)
place(100.2,106.3,'wind_2',-24,hi=2600,name='Soft night wind'); place(106.3,118,'crackling_fire_2',-23,name='Fireplace'); place(106.3,118,'clock_tick_2',-32,hi=4000)
place(118,123.7,'train_2',-21,a=0,b=4.6,fi=.3,fo=.5,hi=3200,name='Train passing',env=[(118,0),(120.5,-5),(123.7,-12)]); place(123.7,128.42,'crackling_fire_2',-25); place(123.7,128.42,'clock_tick_2',-28,hi=4000,name='Quiet clock'); place(129.6,136,'crackling_fire_2',-24); place(129.6,136,'clock_tick_2',-31,hi=4000)
place(136,N/SR,'wind_2',-33,hi=260,lo=40,fo=.8,name='Moon hush')
# ---- hook ----
for i,(t,im,wh) in enumerate([(.24,'impact-heavy-soft','whoosh-fast-medium'),(1.24,'impact-medium-soft','whoosh-fast-soft'),(2.14,'impact-heavy-firm','swish-medium'),(2.99,'impact-deep-soft','whoosh-medium-soft')]): hit(t-.24,wh,-15,'House drops'); hit(t,im,-8,'House lands',hi=3500)
hit(1.26,'props-splash',-11,'Splash')
for t in (3.9,33.85,43.3,50.75,136.15): hit(t,'pop-small-in',-17,'Day title')
# Monday
steps(3.95,6.0,WD,-16,'Footsteps, wood'); opend(6.5,0); hit(9.12,'whoosh-slow-soft',-16,'Wide reveal'); hit(11.62,'foley-glass-touch',-14,'Tea cup'); hit(14.82,'drinking_sipping_2',-15,'Sip of tea',a=2.15,b=2.75,fo=.15)
steps(15.25,16.8,GR,-15,'Footsteps, sand',dt=.42,hi=3800); hit(21.1,'foley-card-touch',-12,'Parcel put down'); hit(21.55,'impact-light-soft',-12,'Postman sits'); hit(21.5,'foley-fabric-slide',-17)
for t in (22.55,22.9): hit(t,'foley-fabric-touch',-13,'Pat pat' if t<22.6 else None)
hit(23.15,'whoosh-slow-medium',-17,'Camera rises')
hit(25.62,'time-clock-fast',-15,'Clock races',b=1.4); hit(26.97,'church_bells_3',-13,'Midnight bell',a=1.55,b=3.6,fo=1.2)
hit(27.62,'bass-rumble-short',-9,'House shakes',lo=35); hit(27.7,'foley-wood-slide',-15); hit(28.33,'whoosh-fast-hard',-9,'House jumps away'); hit(28.36,'appear-poof',-13)
steps(29,29.8,WD,-17,None); hit(30.08,'door_wood_creaks_2',-19,'Door shuts',a=.1,b=.55,hi=5000); hit(30.46,'impact-medium-firm',-8,hi=2600); hit(30.5,'mechanical-latch-heavy',-14); hit(31.4,'move-spin',-17,'Globe spins')
# Tuesday
knock((36.72,36.95,37.18),KN,-5); opend(37.38,1)
t=np.arange(int(1.5*SR))/SR; e=np.minimum(1,t/.12)*np.minimum(1,(1.5-t)/.5); horn=sum(np.tanh(2.2*np.sin(2*np.pi*f*t+.02*np.sin(33*t)))*a for f,a in ((87,1),(110,.8),(130.6,.45)))*e; horn=flt(np.stack([horn,horn],1),50,900); horn*=V*10**(-13/20)/strms(horn.mean(1)).max(); s=int(40.12*SR); sfx[s:s+len(horn)]+=horn; LOG.append([40.12, 1.5, 'Ship horn, far away', 'made in code', horn])
hit(41.45,'foley-glass-touch',-13,'Soup bowl',pitch=.85); hit(42.45,'foley-paper-slide',-13,'Map')
# Wednesday
knock((45.7,45.93,46.16),[KN[2],KN[0],KN[1]],-5,1.12); opend(46.32,2); hit(48.1,'mechanical-ratchet-light',-19,'Compass spins',b=.8); hit(49.42,'foley-paper-touch',-12,'First map'); hit(49.92,'foley-paper-slide',-12,'Second map',pitch=1.15)
# Thursday
knock((53.95,54.2,54.5),KB,-6,.82,2200,'Heavy knocks'); hit(53.97,'foley-wood-touch',-15)
knock((55.25,55.6,55.95),[KB[1],KB[2],KB[0]],-6,.92,3200,'Goat headbutts the door'); opend(56.12,0,-19)
hit(56.98,'sheep_1',-12,'Baby goat bleats',a=.78,b=1.62,pitch=1.38,lo=250,hi=6000,fo=.12); hit(58.42,'foley-fabric-slide',-14,'Mina picks it up'); hit(59.3,'sheep_4',-14,'Baby goat bleats',a=1.42,b=1.92,pitch=1.45,lo=250,hi=6000,fi=.03,fo=.1)
steps(60.8,62.0,SN,-14,'Footsteps, snow',dt=.32); hit(61.85,'time-clock-fast',-16,'Clock races',b=1.45); hit(63.9,'time-clock-fast',-15,b=.8,pitch=1.15)
hit(65.0,'whoosh-slow-soft',-19,'Snow covers the prints',pitch=.8); hit(68.35,'whoosh-slow-hard',-17,'Wind gust',hi=2500)
# Midnight
for i in range(4): hit(70.75+i*.5,'clock_tick_3',-14,'Slow clock' if i==0 else None,a=[.2,1.22,2.2,3.22][i],b=[.4,1.4,2.4,3.4][i],hi=6000)
hit(73.2,'door_wood_creaks_2',-21,'Door strains',a=.1,b=2.2,hi=4200,fo=.5,pitch=.85); hit(77.95,'door_wood_creaks_3',-20,'Door strains',a=1.2,b=2.2,hi=4000,pitch=.8,fi=.1,fo=.4)
for i,t in enumerate((80.3,81.35,82.23,83.27)): hit(t-.05,['swish-soft','swipe-fast-soft','swish-soft','swipe-medium-soft'][i],-15,'Flash cut',pitch=[1,1,1.12,1][i])
hit(83.88,'sheep_4',-15,'Baby goat bleats',a=2.12,b=2.6,pitch=1.5,lo=250,hi=6000,fi=.03,fo=.1); hit(86.9,'reverse-whoosh-long-soft',-16,'Look into the dark'); hit(89.52,'foley-fabric-slide',-14,'Hands come off')
hit(91.03,'door_wood_creaks_5',-17,'Door shuts',a=.15,b=.55,hi=5000,pitch=.9); hit(91.36,'impact-heavy-hard',-3,hi=3000); hit(91.38,'mechanical-lock-heavy',-10)
hit(92.24,'church_bells_3',-8,'Midnight bell',a=1.55,b=4.6,fo=1.8)
hit(92.95,'bass-rumble-long',-7,'Floor shakes',lo=35,b=3.4,fo=.5); hit(94.6,'bass-rumble-medium',-9,lo=35,fo=.4)
rg=np.random.default_rng(4)
for i,t in enumerate(np.arange(93.0,96.1,.175)): hit(t+rg.uniform(-.03,.03),['foley-glass-touch','foley-wood-touch','foley-glass-touch','props-book-close'][i%4],-13-3*(t>95.6)+rg.uniform(-2,1),'Plates jump' if i==0 else None,pitch=rg.uniform(.8,1.35),pan=rg.uniform(-.8,.8))
hit(95.72,'mechanical-switch-heavy',-8,'Lights go out'); hit(95.76,'boom-drop-soft',-10,lo=35)
knock((99.3,99.65),KB,-2,.95,None,'KNOCK. KNOCK.'); opend(100.32,1,-16); hit(101.55,'shimmer-medium-soft',-19,'Mina is back')
steps(103.25,104.1,SN,-15,'Goat walks in',dt=.2); hit(104.42,'sheep_1',-13,'Mother goat bleats',a=.78,b=1.5,pitch=.95,lo=180,hi=5000,fo=.15)
# Soup
for i,t in enumerate((106.75,107.35,108.35,109.35,109.95,111.35,113.05,114.6)): hit(t,'foley-glass-touch',-17-(i%3),'Spoons' if i==0 else None,pitch=[1.5,1.32,1.62][i%3],pan=[-.6,.6,0][i%3])
hit(108.3,'drinking_sipping_3',-17,'Slurp',a=2.1,b=2.45); hit(109.88,'sheep_5',-17,'Goat hum',a=2.2,b=2.75,pitch=1.25,lo=200,fi=.04,fo=.15); hit(111.45,'drinking_sipping_2',-19,a=2.15,b=2.6)
hit(113.4,'swish-soft',-18,'She points'); hit(115.7,'foley-wood-touch',-15,'Old basket',pitch=.8)
hit(118.1,'faller-1s-soft',-19,'House drops',b=.4); hit(118.35,'impact-heavy-soft',-10,'House lands',hi=2600); opend(121.22,2,-18)
steps(123.75,124.5,WD,-17,'Footsteps, wood'); hit(124.8,'foley-fabric-slide',-17,'You crouch',pitch=.9)
hit(128.5,'crying_baby_2',-11,'Baby screams',a=.52,b=1.24,hi=6500,fi=.03,fo=.08); hit(129.2,'crying_baby_2',-13,a=1.56,b=1.98,hi=6500,fi=.03,fo=.06)
hit(131.95,'shimmer-short-soft',-18,'Grandma smiles')
for i,k in enumerate(range(382,386)):
    t=k*np.pi/9
    if 133.1<t<134.7: hit(t,'impact-light-soft',-15,'Little jumps' if i==0 else None,pitch=1.2+.1*(i%2))
hit(135.12,'mechanical-latch-light',-11,'Door handle')
# Friday
for i in range(4): hit(136.1+i*.36,'impact-light-soft',-17,'Moon steps' if i==0 else None,hi=500,pitch=.8)
knock((137.62,137.86,138.1),KM,-6,.95); opend(138.52,0,-17); hit(139.0,'foley-glass-touch',-14,'Soup bowl',pitch=.85); hit(140.55,'sting-playful-short',-14,'End button')
silence(97.0, 99.2)
finish()
