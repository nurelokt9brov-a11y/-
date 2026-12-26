"""Channel pictures. python3 tools/brand.py raw   -> work/brand_*.png (3D plates without text)"""
import sys, os, base64, subprocess; sys.path.insert(0, 'tools'); import studio
subprocess.run(['node_modules/.bin/esbuild', 'tools/page_brand.js', '--bundle', '--format=iife', '--outfile=work/brand.js', '--log-level=error'], check=True)
def shot(name, w, h, ss, t):
    p = studio.Page('work/brand.js'); p.ev(f'go({w},{h},{ss})'); studio.jpg(p.ev(f'fr({t},.97)'), f'work/brand_{name}.jpg'); p.close()
a = sys.argv[1:] or ['thumb', 'banner', 'avatar']; ss = float(os.environ.get('SS', 1))
if 'thumb' in a: shot('thumb', 1920, 1080, ss, .5)
if 'banner' in a: shot('banner', 2560, 1440, ss, 1.5)
if 'avatar' in a: shot('avatar', 1600, 1600, ss, 2.5)
