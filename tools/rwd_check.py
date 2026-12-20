'''RWD 檢查：7 種螢幕 × 一般/大字 × 立體/平面，四組 20 張（最擠的情況）。清單為空＝沒有超出畫面或重疊。'''
import subprocess,time,os
from playwright.sync_api import sync_playwright
import sys; o=sys.argv[1] if len(sys.argv)>1 else '/tmp/rwd'; os.makedirs(o,exist_ok=True)
s=subprocess.Popen(['python3','-m','http.server','8123'],stdout=-3,stderr=-3); time.sleep(1)
MQ="localStorage.setItem('mflip3d.warnSeen','1');localStorage.setItem('mflip3d.marquee',JSON.stringify(['測試公告一二三四五六七八九十','第二則公告']));"
CL="t=>{const b=[...document.querySelectorAll('button')].filter(x=>x.offsetParent&&x.textContent.includes(t)).pop();if(!b)throw t;b.click()}"
def bad(g): return g.evaluate("""()=>{const W=innerWidth,H=innerHeight,r=[];document.querySelectorAll('.stage button,.say,.chip,.start button').forEach(e=>{const b=e.getBoundingClientRect();if(!b.width)return;if(b.right>W+1||b.left<-1||b.bottom>H+1||b.top<0||e.scrollWidth>e.clientWidth+2)r.push((e.className||e.ariaLabel)+':'+e.textContent.slice(0,6)+[b.left,b.top,b.right,b.bottom].map(Math.round))});const t=document.querySelector('#top').getBoundingClientRect(),m=document.querySelector('.bar.b').getBoundingClientRect();if(getComputedStyle(document.querySelector('#top')).display=='grid'&&t.bottom>m.top+2)r.push('rail overlap '+Math.round(t.bottom-m.top));return [document.documentElement.scrollWidth-W,r]}""")
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for n,w,h in [('p',390,780),('s',320,568),('l',667,375),('L',844,390),('m',568,320),('t',820,1100),('d',1366,650)]:
        for xl in (0,1):
            for fl in (0,1):
                g=b.new_page(viewport={'width':w,'height':h}); er=[]; g.on('pageerror',lambda e:er.append(str(e)))
                g.add_init_script("if(!localStorage.getItem('z')){localStorage.setItem('z','1');"+MQ+("localStorage.setItem('mflip3d.fsize','xl');" if xl else '')+"localStorage.setItem('mflip3d.cfg',JSON.stringify({theme:'mix',n:20,team:4,flat:%s,calm:true,pre:true,talk:false,snd:false,look:'m'}))}"%('true' if fl else 'false'))
                g.goto('http://localhost:8123/'); g.wait_for_timeout(2500); k=f'{n}{"x" if xl else ""}{"f" if fl else ""}'
                g.screenshot(path=f'{o}/{k}_h.png'); print(k,'home',bad(g),end=' ')
                g.evaluate(CL,'開始玩'); g.wait_for_timeout(1500); g.screenshot(path=f'{o}/{k}_g.png'); print('play',bad(g),er)
                if not xl and n in 'pL':
                    g.set_viewport_size({'width':h,'height':w}); g.wait_for_timeout(900); g.screenshot(path=f'{o}/{k}_rot.png'); print('  rot',bad(g))
                    print('  hit match',g.evaluate("()=>{const r=[...document.querySelectorAll('#hit button')].map(x=>x.getBoundingClientRect());return [r.length,Math.round(Math.min(...r.map(x=>x.width))),r.every(x=>x.top>=0&&x.bottom<=innerHeight)]}"))
                    g.set_viewport_size({'width':w,'height':h}); g.wait_for_timeout(500)
                if not fl:
                    g.evaluate(CL,'我記好了'); g.wait_for_timeout(900)
                    g.evaluate("""async()=>{const w=m=>new Promise(r=>setTimeout(r,m)),B=()=>[...document.querySelectorAll('#hit button')];for(let z=0;z<60;z++){const c=B().map((b,i)=>i).filter(i=>!B()[i].disabled);if(!c.length)break;const i=c[0];B()[i].click();await w(30);[...document.querySelectorAll('#top button')].find(b=>b.dataset.a=='hint').click();const nm=B()[i].ariaLabel.split('，')[1];let ok=0;for(const j of c.slice(1)){window.M_=window.M_||{};if(M_[j]&&M_[j]!=nm)continue;B()[j].click();await w(30);M_[j]=B()[j].ariaLabel.split('，')[1];if(M_[j]==nm){ok=1;await w(1000);break}const cv=[...document.querySelectorAll('button')].find(x=>x.dataset.a=='cover');if(cv)cv.click();await w(30);B()[i].click();await w(30)}}}"""); g.wait_for_timeout(3500); g.screenshot(path=f'{o}/{k}_end.png'); print('  end',g.evaluate("document.querySelector('#modal').classList.contains('show')"))
                g.close()
s.kill()
