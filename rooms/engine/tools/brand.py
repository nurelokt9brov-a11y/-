"""Channel pictures. python3 tools/brand.py raw   -> work/brand_*.png (3D plates without text)"""
import sys, os, base64, subprocess; sys.path.insert(0, 'tools'); import studio
subprocess.run(['node_modules/.bin/esbuild', 'tools/page_brand.js', '--bundle', '--format=iife', '--outfile=work/brand.js', '--log-level=error'], check=True)
def shot(name, w, h, ss, t):
    p = studio.Page('work/brand.js'); p.ev(f'go({w},{h},{ss})'); studio.jpg(p.ev(f'fr({t},.97)'), f'work/brand_{name}.jpg'); p.close()
a = sys.argv[1:] or ['thumb', 'banner', 'avatar']; ss = float(os.environ.get('SS', 1))
if 'thumb' in a: shot('thumb', 1920, 1080, ss, .5)
if 'banner' in a: shot('banner', 2560, 1440, ss, 1.5)
if 'avatar' in a: shot('avatar', 1600, 1600, ss, 2.5)
for n, t in (('thumbA', 3.5), ('thumbB', 4.5)):
    if n in a: shot(n, 1920, 1080, ss, t)
if 'hero' in a:   # hero alone on a transparent ground
    p = studio.Page('work/brand.js')
    for n, js in (('heroA', "{face:'smug',yaw:.42,headRoll:-.06,t:1,mouthOpen:.45,brow:[.9,.9,-.05,.1],wear:{shoe2:'#ff7a2e'},hands:[{x:-215,y:-640,shape:'open',rot:-2.6},{x:300,y:-820,shape:'point',rot:-.35}]}"),
                  ('heroB', "{face:'wide',yaw:-.25,headRoll:.05,t:1,mouthOpen:1.3,mouthW:1.25,brow:[1.3,1.3,-.35,-.35],wear:{shoe2:'#ff7a2e'},hands:[{x:-265,y:-840,shape:'open',rot:-2.1},{x:265,y:-840,shape:'open',rot:-1.0}]}")):
        d = p.ev(f"solo('tilo',1600,1600,1.42,1880,{js})"); open(f'work/brand_{n}.png', 'wb').write(base64.b64decode(d.split(',')[1]))
    p.close()
