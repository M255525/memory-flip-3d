# 用 Three.js 把模型拍成縮圖（thumbs/*.webp），給平面模式、「聊一聊」和圖示使用
import base64, io, os, re, subprocess, sys, time
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); ids = re.findall(r"\['([a-z]+)',", open(R+'/data.js').read())
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8972', '-d', R], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
JS = '''async ids=>{const T=THREE,r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(512,512);const s=new T.Scene();s.add(new T.HemisphereLight('#fff','#c9d2cb',2.1));const d=new T.DirectionalLight('#fff4e0',2.2);d.position.set(-3,6,6);s.add(d);const c=new T.PerspectiveCamera(22,1,.1,50);c.position.set(0,1.9,3.3);c.lookAt(0,.5,0);const g=await new T.GLTFLoader().loadAsync('/blender/models.glb'),o={};for(const n of ids){const m=g.scene.getObjectByName(n);const p=m.parent;s.add(m);m.rotation.y=-.3;r.render(s,c);o[n]=r.domElement.toDataURL('image/png');s.remove(m)}return o}'''
try:
  with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); g = b.new_page(); g.route('**/app.js', lambda r: r.abort()); g.goto('http://localhost:8972/index.html', wait_until='domcontentloaded'); g.wait_for_function('window.THREE'); out = g.evaluate(JS, ids); b.close()
finally: srv.kill()
im = {}
for n, u in out.items():
    i = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGBA'); i = i.crop(i.getbbox()); k = max(i.size); q = Image.new('RGBA', (k, k)); q.paste(i, ((k-i.width)//2, (k-i.height)//2)); im[n] = q; q.resize((240, 240), Image.LANCZOS).save(f'{R}/thumbs/{n}.webp', quality=86)
def icon(n, pad):
    k = 4; N = n*k; a = Image.new('RGB', (N, N), '#0F5C66'); d = ImageDraw.Draw(a); f = lambda v: int(N*(pad+(1-2*pad)*v))
    d.rounded_rectangle([f(.06), f(.16), f(.56), f(.80)], N//18, fill='#FFFFFF'); d.rounded_rectangle([f(.095), f(.195), f(.525), f(.765)], N//24, fill='#C5162E')
    import math
    for cx, cy, r, c in ((.22, .34, .085, '#F47AA0'), (.22, .62, .085, '#FFB25B')):
        for t in range(6): A = t*math.pi/3; x, y = cx+r*.6*math.cos(A), cy+r*.6*math.sin(A); d.ellipse([f(x-r*.5), f(y-r*.5), f(x+r*.5), f(y+r*.5)], fill=c)
        d.ellipse([f(cx-r*.3), f(cy-r*.3), f(cx+r*.3), f(cy+r*.3)], fill='#FFD23F')
    d.rounded_rectangle([f(.40), f(.24), f(.94), f(.90)], N//18, fill='#FFFDF6', outline='#FFD23F', width=N//50); s = f(.90)-f(.44)+N//14; m = im['pineapple'].resize((s, s), Image.LANCZOS); a.paste(m, (f(.67)-s//2, f(.56)-s//2), m); return a.resize((n, n), Image.LANCZOS)
icon(192, .0).save(R+'/icons/icon-192.png'); icon(512, .0).save(R+'/icons/icon-512.png'); icon(512, .13).save(R+'/icons/icon-maskable-512.png'); print(len(out), '張')
