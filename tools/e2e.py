# 端對端測試。公告、回饋與外部連線都用假資料。
import json, os, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); shots = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(shots, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8971', '-d', root], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
U = 'http://localhost:8971/index.html'; n = 0; errs = []; sent = []
def ok(c, m):
    global n
    assert c, m
    n += 1
def net(r):
    u = r.request.url
    if 'localhost' in u: r.continue_()
    elif 'AKfycbw9fECFVK7q' in u: sent.append(json.loads(r.request.post_data)); r.fulfill(status=200, headers={'access-control-allow-origin': '*'}, json={'ok': True, 'id': 'T1'})
    elif 'script.google.com' in u: r.fulfill(status=200, headers={'access-control-allow-origin': '*'}, json={'marquee': ['測試公告 [連結](https://example.com)']})
    else: r.abort()
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
SAY = "window._said=[];if(window.speechSynthesis)speechSynthesis.speak=u=>_said.push(u.text);"
def pairs(g): L = g.evaluate('_tool.S.L.map(x=>x.id)'); d = {}; [d.setdefault(x, []).append(i) for i, x in enumerate(L)]; return list(d.values())
def wait(g, js, t=15000): g.wait_for_function(js, timeout=t)
def solve(g, pr):
    for a, b in pr: wait(g, '!_tool.S.lock'); g.click(f'[data-card="{a}"]'); g.click(f'[data-card="{b}"]'); wait(g, f'_tool.S.st[{b}]===2')
try:
  with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); cx = b.new_context(viewport={'width': 1366, 'height': 768}); cx.add_init_script(SAY); cx.route('**/*', net); g = cx.new_page(); g.on('pageerror', lambda e: errs.append(str(e)))
    g.goto(U.replace('index', 'manual')); g.evaluate("localStorage.setItem('sss.state','x')"); ok(g.locator('#creator .mk-creator table').count() == 1, '手冊創作者'); g.goto(U); g.wait_for_timeout(800); ok('失智' in g.inner_text('#modalBox'), '首訪警語'); g.click('#modalBox [data-a=close]'); wait(g, '_tool.G&&_tool.G.ok'); g.wait_for_timeout(5000); g.screenshot(path=f'{shots}/01-home.png'); ok(g.evaluate("document.getElementById('marqueeBar').classList.contains('show')"), '跑馬燈')
    # 6 張：看一遍 → 翻錯 → 自動蓋回 → 配對 → 完成
    g.click('[data-a=start]'); g.wait_for_timeout(2500); ok(g.evaluate('_tool.S.st.every(x=>x===1)'), '先看一遍'); g.screenshot(path=f'{shots}/02-preview.png'); g.click('[data-a=begin]'); ok(g.evaluate('_tool.S.st.every(x=>x===0)'), '蓋回'); pr = pairs(g); ok(len(pr) == 3 and all(len(x) == 2 for x in pr), '三對')
    g.wait_for_timeout(900); g.click(f'[data-card="{pr[0][0]}"]'); ok(g.evaluate("_said[_said.length-1]") == g.evaluate(f'_tool.S.L[{pr[0][0]}].n'), '唸名稱'); ok(g.get_attribute(f'[data-card="{pr[0][0]}"]', 'aria-label').endswith(g.evaluate(f'_tool.S.L[{pr[0][0]}].n')), '報讀標籤'); g.click(f'[data-card="{pr[0][0]}"]'); ok(g.evaluate('_tool.S.up.length') == 1, '同一張不算兩次'); g.click(f'[data-card="{pr[1][0]}"]'); ok(g.evaluate('_tool.S.lock') == 'miss', '翻錯'); g.wait_for_timeout(1300); g.screenshot(path=f'{shots}/03-miss.png'); wait(g, "_tool.S.lock===''"); ok(g.evaluate('_tool.S.st.every(x=>x===0)'), '自動蓋回')
    # 翻錯後直接點下一張
    g.click(f'[data-card="{pr[0][0]}"]'); g.click(f'[data-card="{pr[1][0]}"]'); g.click(f'[data-card="{pr[2][0]}"]'); ok(g.evaluate('_tool.S.up') == [pr[2][0]], '不用等就能翻下一張'); g.click('[data-a=hint]'); g.wait_for_timeout(700); g.screenshot(path=f'{shots}/04-hint.png'); g.click(f'[data-card="{pr[2][1]}"]'); wait(g, f'_tool.S.st[{pr[2][1]}]===2'); ok(g.evaluate('_tool.S.pairs') == 1, '配對')
    wait(g, "!_tool.S.lock"); g.click('[data-a=peek]'); g.wait_for_timeout(600); ok(g.evaluate('_tool.S.st.filter(x=>x===2).length') == 2 and g.evaluate('_tool.S.st.every(x=>x>0)'), '再看一遍'); g.click('[data-a=begin]'); g.wait_for_timeout(700); solve(g, pr[:2]); g.wait_for_timeout(1500); g.wait_for_selector('.end', timeout=15000); g.wait_for_timeout(400); g.screenshot(path=f'{shots}/05-end.png'); ok('全部找到' in g.inner_text('.end') and g.locator('.talk img').count() == 2, '完成畫面'); ok(g.evaluate("[...document.querySelectorAll('.talk img')].every(i=>i.naturalWidth===240)"), '縮圖')
    g.click('[data-a=harder]'); g.wait_for_timeout(300); ok(g.evaluate('_tool.S.L.length') == 12, '換 12 張'); g.click('[data-a=begin]'); g.wait_for_timeout(700); g.click(f'[data-card="0"]'); g.focus('[data-card="1"]'); g.keyboard.press('ArrowRight'); ok(g.evaluate('document.activeElement.dataset.card') == '2', '方向鍵'); q = [i for i in range(12) if g.evaluate(f'_tool.S.L[{i}].id') != g.evaluate('_tool.S.L[0].id')][0]; g.focus(f'[data-card="{q}"]'); g.keyboard.press('Enter'); ok(g.evaluate('_tool.S.moves') == 1, '鍵盤翻牌'); g.click('#top [data-a=leave]'); ok('要離開' in g.inner_text('#modalBox'), '離開確認'); g.click('#modalBox [data-a=home]')
    # 分組、四種張數、三種主題
    for th in ['fruit', 'old', 'mix']:
        for k in [16, 20]: g.click(f'[data-set=theme][data-val={th}]'); g.click(f'[data-set=n][data-val="{k}"]'); g.click('[data-a=start]'); g.wait_for_timeout(200); ok(len(pairs(g)) == k/2, f'{th}{k}'); box = g.evaluate("[...document.querySelectorAll('#hit button')].map(b=>{const r=b.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"); T = g.evaluate("document.getElementById('top').getBoundingClientRect().bottom"); B = g.evaluate("document.querySelector('.bar.b').getBoundingClientRect().top"); ok(all(x[0] >= 0 and x[2] <= 1366 and x[1] >= T-2 and x[3] <= B+2 for x in box), f'牌在畫面內 {th}{k}'); (g.wait_for_timeout(3500), g.screenshot(path=f'{shots}/06-{th}{k}.png')) if k == 20 else None; g.click('#top [data-a=leave]')
    g.click('[data-set=n][data-val="6"]'); g.click('[data-set=team][data-val="2"]'); g.click('[data-a=start]'); g.click('[data-a=begin]'); g.wait_for_timeout(600); pr = pairs(g); g.click(f'[data-card="{pr[0][0]}"]'); g.click(f'[data-card="{pr[1][0]}"]'); wait(g, "_tool.S.lock===''"); ok(g.evaluate('_tool.S.turn') == 1, '翻錯換組'); solve(g, pr[:1]); ok(g.evaluate('_tool.S.turn') == 1 and g.evaluate('_tool.S.score[1]') == 1, '答對續翻'); g.wait_for_timeout(600); g.screenshot(path=f'{shots}/07-team.png'); solve(g, pr[1:]); g.wait_for_selector('.end', timeout=15000); ok('第 2 組' in g.inner_text('.end'), '分組結果'); g.click('[data-a=home]')
    # 設定：自己按、關先看、平面模式
    g.click('#home [data-a=settings]'); g.click('[data-set=look][data-val=hand]'); g.click('[data-tg=pre]'); g.evaluate("document.querySelector('[data-sec=view]').open=true"); g.click('[data-tg=flat]'); g.wait_for_timeout(200); g.screenshot(path=f'{shots}/08-settings.png'); g.click('#modalBox [data-a=close]'); g.click('[data-set=team][data-val="1"]'); g.click('[data-a=start]'); ok(g.evaluate('_tool.S.lock') == '', '直接開始'); pr = pairs(g); g.click(f'[data-card="{pr[0][0]}"]'); g.click(f'[data-card="{pr[1][0]}"]'); g.wait_for_timeout(4500); ok(g.evaluate('_tool.S.lock') == 'miss', '自己按才蓋'); g.screenshot(path=f'{shots}/09-flat.png'); g.click('[data-a=cover]'); solve(g, pr); g.wait_for_selector('.end', timeout=9000); g.click('[data-a=home]'); g.click('#home [data-a=settings]'); g.click('[data-tg=flat]'); g.click('#modalBox [data-a=close]'); g.wait_for_timeout(2500); ok(g.evaluate("!document.body.classList.contains('flat')"), '換回立體')
    # 意見回饋
    fb = g.get_by_role('button', name='意見回饋').last; ok(fb.is_visible(), '回饋浮動鈕'); fb.click(); g.locator('textarea[name=msg]').fill('自動測試'); g.wait_for_timeout(3500); g.get_by_role('button', name='送出').click(); g.get_by_text('收到了').wait_for(timeout=5000); ok(sent[0]['tool'] == 'memory-flip-3d', '回饋送出'); g.evaluate('MKFeedback.close()'); g.click('[data-a=start]'); ok(not g.locator('#mkfb-host').is_visible(), '玩時隱藏'); g.click('#top [data-a=leave]')
    g.reload(); g.wait_for_timeout(1500); ok(not g.evaluate("document.getElementById('modal').classList.contains('show')"), '警語只跳一次'); ok(g.evaluate('_tool.C.look') == 'hand', '設定保留'); ok(g.evaluate("localStorage.getItem('sss.state')") == 'x' and g.evaluate("Object.keys(localStorage).every(k=>/^(mflip3d|mkfb|sss)\\./.test(k))"), '不碰其他工具'); ok(any(k.startswith('memory-flip-3d-shell') for k in g.evaluate('navigator.serviceWorker.ready.then(()=>caches.keys())')), 'SW'); cx.close()
    # 手機
    for vp in [(390, 800), (360, 640), (800, 1180), (740, 360)]:
        cx = b.new_context(viewport={'width': vp[0], 'height': vp[1]}, has_touch=True, is_mobile=True, device_scale_factor=2); cx.add_init_script(SAY); cx.route('**/*', net); g = cx.new_page(); g.on('pageerror', lambda e: errs.append('M '+str(e))); g.goto(U); g.wait_for_timeout(700); g.tap('#modalBox [data-a=close]'); wait(g, '_tool.G&&_tool.G.ok'); g.wait_for_timeout(2500); g.screenshot(path=f'{shots}/10-m{vp[0]}-home.png'); ok(g.evaluate('document.documentElement.scrollWidth') <= vp[0], '橫捲')
        g.tap('[data-set=n][data-val="20"]'); g.tap('[data-a=start]'); g.wait_for_timeout(3500); g.screenshot(path=f'{shots}/11-m{vp[0]}-20.png'); r = g.evaluate("[...document.querySelectorAll('#hit button')].map(b=>{const r=b.getBoundingClientRect();return [r.width,r.height,r.left,r.right]})"); ok(min(x[0] for x in r) >= 40 and min(x[1] for x in r) >= 40 and all(x[2] >= -1 and x[3] <= vp[0]+1 for x in r), f'牌夠大 {vp} {min(x[0] for x in r):.0f}x{min(x[1] for x in r):.0f}'); g.tap('[data-a=begin]'); g.wait_for_timeout(600); g.tap('[data-card="3"]'); ok(g.evaluate('_tool.S.up') == [3], '觸控'); cx.close()
    # 點兩下開檔、沒有 WebGL
    g = b.new_page(); g.on('pageerror', lambda e: errs.append('F '+str(e))); g.route('http*://**', lambda r: r.abort()); g.goto('file://'+root+'/index.html'); wait(g, '_tool.G&&_tool.G.ok'); ok(True, 'file://'); b.close()
    b = p.chromium.launch(args=['--disable-gpu', '--disable-3d-apis']); g = b.new_page(); g.on('pageerror', lambda e: errs.append('N '+str(e))); g.route('http*://**', lambda r: r.continue_() if 'localhost' in r.request.url else r.abort()); g.goto(U); g.wait_for_timeout(800); g.click('#modalBox [data-a=close]'); g.click('[data-a=start]'); ok(g.evaluate("document.body.classList.contains('flat')"), '無 WebGL 改平面'); b.close(); ok(not errs, errs)
  print(f'{n} 項通過；截圖在 {shots}')
finally: srv.kill()
