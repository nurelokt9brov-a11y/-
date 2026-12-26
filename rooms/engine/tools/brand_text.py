"""Adds the lettering: python3 tools/brand_text.py -> ../../branding/keyhole/*.png"""
import base64, os, sys; sys.path.insert(0, 'tools'); import studio
from playwright.sync_api import sync_playwright
O = '../../branding/keyhole'; os.makedirs(O, exist_ok=True); b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
CSS = f"@font-face{{font-family:L;src:url(data:font/woff2;base64,{b64('tools/fonts/lilita-one-latin-400-normal.woff2')})}}*{{margin:0}}body{{position:relative;overflow:hidden;font-family:L}}img{{display:block;width:100%;height:100%}}.t{{position:absolute;white-space:nowrap;paint-order:stroke fill;-webkit-text-stroke-color:#3a1730;-webkit-text-stroke-linejoin:round}}"
KH = '<path d="M50 14a26 26 0 0 0-14.5 47.6L27 92h46l-8.500-30.400A26 26 0 0 0 50 14z" {}/>'
mark = lambda: '<svg viewBox="0 0 100 106" width="100%" height="100%">' + KH.format('fill="#fff6e2" stroke="#fff6e2" stroke-width="22" stroke-linejoin="round"') + KH.format('fill="#ffd21f" stroke="#3a1730" stroke-width="9" stroke-linejoin="round"') + '</svg>'
bg = lambda f: f'<img src="data:image/jpeg;base64,{b64(f)}">'
def line(s, x, y, z, c, k): return f'<div class="t" style="left:{x}px;top:{y}px;transform:translate(-50%,-50%);font-size:{z}px;color:{c};-webkit-text-stroke-width:{k}px;filter:drop-shadow(0 {z*.045}px 0 #3a1730)">{s}</div>'
J = [('banner', 2560, 1440, lambda: bg('work/brand_banner.jpg') + line('Keyhole', 1280, 622, 218, '#ffffff', 30) + line('Town', 1280, 806, 218, '#ffd84a', 30)),
     ('banner_no_text', 2560, 1440, lambda: bg('work/brand_banner.jpg')),
     ('avatar', 800, 800, lambda: bg('work/brand_avatar.jpg')),
     ('watermark', 300, 300, lambda: f'<div style="width:300px;height:300px">{mark()}</div>'),
     ('thumbnail_rooms', 1280, 720, lambda: bg('work/brand_thumb.jpg') + line('YOU LIED', 440, 112, 190, '#ffe03a', 26))]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=studio.chrome(), args=['--no-sandbox'])
    for n, w, h, f in J:
        g = b.new_page(viewport={'width': w, 'height': h}); g.set_content(f'<style>{CSS}body{{width:{w}px;height:{h}px}}</style>{f()}'); g.evaluate('document.fonts.ready'); g.wait_for_timeout(200)
        g.screenshot(path=f'{O}/{n}.png', omit_background=(n == 'watermark')); g.close()
