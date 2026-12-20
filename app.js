/* 立體記憶翻牌：規則、介面、五件套。不計時、不扣分。 */
(function(){
'use strict';
var PRE_ = 'mflip3d.', COUNTER = 'https://visitor-badge.laobi.icu/badge?page_id=m255525.memoryflip3d', $ = function(i){ return document.getElementById(i); }, IT = {};
ITEMS.forEach(function(i){ IT[i.id] = i; });
function esc(s){ return String(s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function lsGet(k){ try{ return localStorage.getItem(PRE_+k); }catch(e){ return null; } }
function lsSet(k, v){ try{ localStorage.setItem(PRE_+k, v); }catch(e){} }
function lsDel(k){ try{ localStorage.removeItem(PRE_+k); }catch(e){} }
function lsJson(k, d){ try{ var v = JSON.parse(lsGet(k)); return v == null ? d : v; }catch(e){ return d; } }
var ios = /iPad|iPhone|iPod/.test(navigator.userAgent), standalone = window.matchMedia('(display-mode: standalone)').matches || navigator.standalone, mq = window.matchMedia('(prefers-reduced-motion: reduce)');

/* 設定 */
var THEME = {fruit:['蔬果','芒果鳳梨'], old:['古早物','電話電鍋'], mix:['混合','兩種都有']}, SIZE = {6:'輕鬆', 12:'剛好', 16:'動腦', 20:'挑戰'}, LOOK = {slow:['久一點',5000], mid:['一般',3000], hand:['自己按',0]};
var D = {theme:'fruit', n:6, team:1, look:'mid', pre:true, talk:true, snd:true, flat:false, calm:mq.matches}, C = Object.assign({}, D), sv = lsJson('cfg', {}) || {};
Object.keys(D).forEach(function(k){ if(typeof sv[k] === typeof D[k]) C[k] = sv[k]; }); if(!THEME[C.theme]) C.theme = 'fruit'; if(!SIZE[C.n]) C.n = 6; if(!(C.team >= 1 && C.team <= 4)) C.team = 1; if(!LOOK[C.look]) C.look = 'mid';
function saveC(){ lsSet('cfg', JSON.stringify(C)); }
var G = null, S = null, noGL = false, tm = [];
function later(f, ms){ var t = setTimeout(f, ms); tm.push(t); return t; } function stopT(){ tm.forEach(clearTimeout); tm = []; }
function flat(){ return C.flat || noGL; }

/* 聲音：朗讀與音效 */
var ac = null, voice = null; function pickV(){ try{ var v = speechSynthesis.getVoices(); voice = v.filter(function(x){ return /zh[-_]TW/i.test(x.lang); })[0] || v.filter(function(x){ return /^zh/i.test(x.lang) && !/HK/i.test(x.lang); })[0] || null; }catch(e){} }
if('speechSynthesis' in window){ pickV(); try{ speechSynthesis.addEventListener('voiceschanged', pickV); }catch(e){} }
function talk(t){ if(!C.talk || !('speechSynthesis' in window)) return; try{ speechSynthesis.cancel(); var u = new SpeechSynthesisUtterance(t); u.lang = 'zh-TW'; u.rate = .9; if(voice) u.voice = voice; speechSynthesis.speak(u); }catch(e){} }
function tone(f, a, d, g){ if(!C.snd) return; try{ ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if(ac.state === 'suspended') ac.resume(); var o = ac.createOscillator(), v = ac.createGain(), t = ac.currentTime+a; o.type = 'triangle'; o.frequency.value = f; v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g || .18, t+.01); v.gain.exponentialRampToValueAtTime(.001, t+d); o.connect(v).connect(ac.destination); o.start(t); o.stop(t+d+.05); }catch(e){} }
var SFX = {flip:function(){ tone(440, 0, .12, .1); }, ok:function(){ [659, 784, 1047].forEach(function(f, i){ tone(f, i*.11, .35); }); }, no:function(){ tone(330, 0, .2, .08); }, win:function(){ [523, 659, 784, 1047, 784, 1047].forEach(function(f, i){ tone(f, i*.14, .4); }); }};

/* 首頁 */
function opt(k, list, cls){ return '<div class="opts '+(cls || '')+'">'+list.map(function(a){ return '<button data-set="'+k+'" data-val="'+a[0]+'" aria-pressed="'+(String(C[k]) === String(a[0]))+'">'+a[1]+(a[2] ? '<small>'+a[2]+'</small>' : '')+'</button>'; }).join('')+'</div>'; }
function home(keep){ stopT(); S = null; document.body.dataset.v = 'home'; $('home').innerHTML = '<h1>立體記憶翻牌</h1><p class="lead">翻開兩張一樣的就配對成功。慢慢來，不計時。</p><fieldset><legend>想看什麼？</legend>'+opt('theme', Object.keys(THEME).map(function(k){ return [k].concat(THEME[k]); }))+'</fieldset><fieldset><legend>幾張牌？</legend>'+opt('n', Object.keys(SIZE).map(function(k){ return [k, k+' 張', SIZE[k]]; }), 'four')+'</fieldset><fieldset><legend>幾個人玩？</legend>'+opt('team', [[1,'自己玩'],[2,'2 組'],[3,'3 組'],[4,'4 組']], 'four')+'</fieldset><button class="btn red big" data-a="start">▶ 開始玩</button><div class="foot"><button class="link" data-a="settings">⚙ 設定</button><a href="manual.html">怎麼玩</a><button class="link" data-a="warn">使用警語</button><button class="link" data-a="feedback">意見回饋</button><a href="manual.html#creator">創作者：Mark Tsai（蔡豐全）</a></div>'; if(!keep) demo(); }
function demo(){ // 首頁右側展示：六張翻開的牌
  $('hit').innerHTML = ''; if(flat() || !G || !G.ok) return; var L = {fruit:['pineapple','watermelon','mango','grape','waxapple','corn'], old:['phone','tv','radio','cooker','lantern','clock'], mix:['phone','pineapple','lantern','watermelon','bicycle','mango']}[C.theme]; G.deal(L.map(function(i){ return IT[i]; })); G.pads(8, 8); L.forEach(function(_, i){ if(i !== 4) later(function(){ if(!S) G.open(i, true); }, 250+i*260); }); }

/* 遊戲 */
function shuffle(a){ for(var i = a.length-1; i > 0; i--){ var j = Math.floor(Math.random()*(i+1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
function deck(){ var last = lsJson('seen', []) || [], pool = ITEMS.filter(function(i){ return C.theme === 'mix' || i.t === C.theme; }); shuffle(pool); pool.sort(function(a, b){ return last.lastIndexOf(a.id)-last.lastIndexOf(b.id); }); var p = pool.slice(0, C.n/2); lsSet('seen', JSON.stringify(last.concat(p.map(function(i){ return i.id; })).slice(-24))); return shuffle(p.concat(p)); }
function start(){ stopT(); if(!flat() && !(G && G.ok)){ toast('模型還在載入，請等一下'); return; } try{ if('speechSynthesis' in window) speechSynthesis.cancel(); }catch(e){} var L = deck(); S = {L:L, st:L.map(function(){ return 0; }), up:[], moves:0, pairs:0, turn:0, score:[0,0,0,0], lock:'deal', hint:0}; document.body.dataset.v = 'play'; document.body.classList.toggle('flat', flat()); window.scrollTo(0, 0); hits(); top_(); if(!flat()){ G.deal(L); } pads(); C.pre ? preview() : go(); }
function preview(){ S.lock = 'pre'; say('先看一遍，記住位置', '<button class="btn" data-a="begin">我記好了</button>'); talk('先看一遍，記住位置'); S.L.forEach(function(_, i){ later(function(){ show(i, true); }, 200+i*70); }); }
function go(){ if(!S) return; stopT(); S.L.forEach(function(_, i){ if(S.st[i] !== 2) show(i, false); }); S.lock = ''; turnSay(); }
function who(i){ return '第 '+(i+1)+' 組'; }
function turnSay(){ say(C.team > 1 ? who(S.turn)+'，請翻兩張牌' : S.moves ? '再翻兩張牌' : '請翻兩張牌'); if(C.team > 1) talk('換'+who(S.turn)); else if(!S.moves) talk('請翻兩張牌'); }
function show(i, on){ S.st[i] = on ? Math.max(1, S.st[i]) : 0; if(!flat()) G.open(i, on); mark(i); }
function mark(i){ var b = $('hit').children[i]; if(!b) return; var o = S.st[i]; b.setAttribute('aria-label', '第 '+(i+1)+' 張，'+(o ? S.L[i].n+(o === 2 ? '，已配對' : '') : '蓋著')); b.disabled = o === 2; if(flat()){ b.className = (o ? 'op ' : '')+(o === 2 ? 'ok' : ''); b.innerHTML = o ? '<img src="thumbs/'+S.L[i].id+'.webp" alt="">'+S.L[i].n : ''; } }
function hits(){ $('hit').innerHTML = S.L.map(function(_, i){ return '<button data-card="'+i+'"></button>'; }).join(''); S.L.forEach(function(_, i){ mark(i); }); place(); }
function place(){ if(!S || !$('hit').children.length) return; var h = $('hit'); if(flat()){ var n = S.L.length, w = h.clientWidth, H = h.clientHeight-190, best = null; for(var c = 2; c <= n; c++){ if(n%c) continue; var s = Math.min((w-30)/c-11, (H/(n/c)-11)/1.15); if(!best || s > best.s) best = {c:c, s:s}; } h.style.gridTemplateColumns = 'repeat('+best.c+','+Math.floor(best.s)+'px)'; h.style.gridAutoRows = Math.floor(best.s*1.15)+'px'; return; } h.removeAttribute('style'); if(G.n !== S.L.length) return; for(var i = 0; i < S.L.length; i++){ var r = G.rect(i), b = h.children[i].style; b.left = r[0]+'px'; b.top = r[1]+'px'; b.width = r[2]+'px'; b.height = r[3]+'px'; } }
function pads(){ if(S && G && G.ok && !flat()) G.pads($('top').offsetHeight+4, document.querySelector('.bar.b').offsetHeight+4); place(); }
function top_(){ var t = C.team > 1 ? S.score.slice(0, C.team).map(function(s, i){ return '<div class="chip team'+(i === S.turn ? ' on' : '')+'">'+who(i)+' <b>'+s+'</b></div>'; }).join('') : '<div class="chip">找到 <b>'+S.pairs+'</b> / '+S.L.length/2+' 對</div>'; $('top').innerHTML = t+'<span class="sp"></span><button class="btn" data-a="hint"><i>💡</i><span>提示</span></button><button class="btn" data-a="peek"><i>👀</i><span>再看<u>一遍</u></span></button><button class="btn" data-a="leave">離開</button>'; }
function say(t, x, ok){ $('say').className = 'say'+(ok ? ' ok' : ''); $('say').innerHTML = '<span>'+t+'</span>'+(x || ''); }
function close_(){ if(!S || S.lock !== 'miss') return; stopT(); S.up.forEach(function(i){ show(i, false); }); S.up = []; S.lock = ''; if(C.team > 1){ S.turn = (S.turn+1)%C.team; top_(); } turnSay(); }
function tap(i){ if(!S) return; if(S.lock === 'miss'){ var two = S.up.indexOf(i) >= 0; close_(); if(two) return; } if(S.lock || S.st[i]) return; unhint(); show(i, true); SFX.flip(); S.up.push(i); var n = S.L[i].n;
  if(S.up.length === 1){ talk(n); say(n+'。再找一張一樣的'); return; }
  S.moves++; var a = S.up[0]; if(S.L[a].id === S.L[i].id){ S.lock = 'ok'; S.pairs++; S.score[S.turn]++; S.up = []; say('找到一對：'+n, '', true); later(function(){ S.st[a] = S.st[i] = 2; mark(a); mark(i); SFX.ok(); talk('答對了，'+n); if(!flat()){ [a, i].forEach(function(q){ G.glow(q, '#FFD23F'); G.hop(q); }); } top_(); if(S.pairs === S.L.length/2) later(win, 1900); else { S.lock = ''; later(function(){ if(S && !S.lock && !S.up.length) say(C.team > 1 ? who(S.turn)+'答對了，再翻一次' : '再翻兩張牌'); }, 1900); } }, flat() ? 250 : 900); }
  else { S.lock = 'miss'; later(function(){ SFX.no(); }, 500); talk(n); var ms = LOOK[C.look][1]; say('不一樣，記住位置就好', '<button class="btn" data-a="cover">蓋回去</button>'); if(ms) later(close_, ms+(flat() ? 0 : 700)); } }
var hl = []; function unhint(){ hl.forEach(function(i){ if(S.st[i] === 2) return; if(flat()) $('hit').children[i].classList.remove('hi'); else G.glow(i, null); }); hl = []; }
function hint(){ if(!S || S.lock === 'pre' || S.lock === 'ok' || S.lock === 'win') return; if(S.lock === 'miss') close_(); unhint(); var a = S.up[0]; if(a === undefined){ var c = S.L.map(function(_, i){ return i; }).filter(function(i){ return !S.st[i]; }); a = c[Math.floor(Math.random()*c.length)]; } var b = -1; S.L.forEach(function(x, i){ if(i !== a && x.id === S.L[a].id) b = i; }); hl = S.up.length ? [b] : [a, b]; S.hint++; hl.forEach(function(i){ if(flat()) $('hit').children[i].classList.add('hi'); else G.glow(i, '#FFD23F'); }); say('試試看發亮的牌'); talk('試試看發亮的牌'); }
function peek(){ if(!S || (S.lock && S.lock !== 'miss')) return; if(S.lock === 'miss') close_(); stopT(); unhint(); S.up.forEach(function(i){ show(i, false); }); S.up = []; S.hint++; preview(); }
function win(){ if(!S) return; S.lock = 'win'; SFX.win(); if(!flat()) G.party(); var key = C.theme+C.n, last = lsJson('last', {}) || {}, p = last[key], today = new Date(), dk = today.getFullYear()+'-'+(today.getMonth()+1)+'-'+today.getDate(), day = lsJson('day', {}) || {}; day = day.d === dk ? {d:dk, n:(+day.n || 0)+1} : {d:dk, n:1}; lsSet('day', JSON.stringify(day)); last[key] = S.moves; if(C.team === 1) lsSet('last', JSON.stringify(last));
  var m = Math.max.apply(0, S.score), w = []; S.score.slice(0, C.team).forEach(function(s, i){ if(s === m) w.push(who(i)); }); var big = C.team > 1 ? (w.length > 1 ? w.join('、')+' 平手' : w[0]+'找到最多對') : '全部找到了！', sub = C.team > 1 ? S.score.slice(0, C.team).map(function(s, i){ return who(i)+' '+s+' 對'; }).join('，') : '這次翻了 '+S.moves+' 回'+(p && S.moves < p ? '，比上次少 '+(p-S.moves)+' 回' : '')+'。今天玩了 '+day.n+' 局。';
  var ids = []; S.L.forEach(function(x){ if(ids.indexOf(x.id) < 0) ids.push(x.id); }); shuffle(ids); var keys = Object.keys(SIZE).map(Number), up = keys[keys.indexOf(C.n)+1]; talk(big+'，真棒');
  say('全部找到了！', '', true); later(function(){ if(!S) return; document.body.dataset.v = 'end'; document.body.dataset.v = 'play'; openModal('<div class="end"><h2>'+big+'</h2><p>'+sub+'</p><h3 style="margin-top:.8rem">休息一下，聊一聊</h3><div class="talk">'+ids.slice(0, 2).map(function(i){ return '<div><img src="thumbs/'+i+'.webp" alt=""><span><b>'+IT[i].n+'</b>'+IT[i].q+'</span></div>'; }).join('')+'</div><div class="vstack"><button class="btn red big" data-a="again">再玩一次</button>'+(up ? '<button class="btn alt" data-a="harder">換 '+up+' 張（'+SIZE[up]+'）</button>' : '')+'<button class="btn alt" data-a="home">回首頁</button></div></div>'); }, C.calm || flat() ? 900 : 2600); }

/* 對話框、設定 */
var back = null, toastT;
function openModal(h){ if(!$('modal').classList.contains('show')) back = document.activeElement; $('modalBox').innerHTML = h; $('modal').classList.add('show'); $('modalBox').scrollTop = 0; var f = $('modalBox').querySelector('button,a,summary'); if(f) f.focus({preventScroll:true}); }
function closeModal(){ $('modal').classList.remove('show'); if(back && back.isConnected) back.focus(); }
function dismiss(){ if(S && S.lock === 'win') home(); closeModal(); }
function toast(m){ var o = document.querySelector('.toast'); if(o) o.remove(); var t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = m; document.body.appendChild(t); clearTimeout(toastT); toastT = setTimeout(function(){ t.remove(); }, 3000); }
function showWarn(){ openModal('<h2>使用警語</h2><ul><li>這是休閒遊戲，<b>不能檢測、預防或治療失智症</b>，翻得快或慢都不代表健康狀況。記性有明顯變化，請找醫師評估。</li><li>玩 20～30 分鐘就休息一下，看看遠方、站起來走走。</li><li>看 3D 畫面會頭暈的話，請到「設定」改用平面畫面，或關掉動畫。</li><li>朗讀聲音由手機或電腦提供，每台的聲音不同，有的裝置可能沒有中文語音。</li><li>遊戲紀錄只存在這台裝置，不會上傳。</li></ul><div class="vstack"><button class="btn big" data-a="close">我知道了</button></div>'); }
function sw(k, on, off){ return '<button class="btn'+(C[k] ? '' : ' alt')+'" data-tg="'+k+'" aria-pressed="'+C[k]+'">'+(C[k] ? on : off)+'</button>'; }
function sec(id, t, b){ return '<details class="set-sec" data-sec="'+id+'"><summary><span class="sst">'+t+'</span></summary><div class="set-body">'+b+'</div></details>'; }
function settings(force){ var xl = lsGet('fsize') === 'xl', top = force ? $('modalBox').scrollTop : 0;
  openModal('<h2>⚙ 設定</h2>'+sec('play', '🎴 玩法', '<div class="row">開始前先看一遍'+sw('pre', '要', '不要')+'</div><p style="font-weight:700;margin:.6rem 0 .3rem">翻錯時，牌打開多久？</p>'+opt('look', Object.keys(LOOK).map(function(k){ return [k, LOOK[k][0]]; })))+sec('view', '🔊 聲音與畫面', '<div class="row">唸出名稱'+sw('talk', '開', '關')+'</div><div class="row">音效'+sw('snd', '開', '關')+'</div><div class="row">大字'+'<button class="btn'+(xl ? '' : ' alt')+'" data-a="fs" aria-pressed="'+xl+'">'+(xl ? '開' : '關')+'</button></div><div class="row">減少動畫'+sw('calm', '開', '關')+'</div><div class="row">平面畫面（省電）'+(noGL ? '<span>這台裝置只能用平面</span>' : sw('flat', '開', '關'))+'</div>')+sec('about', 'ℹ 關於本工具', '<p>創作者 Mark Tsai（蔡豐全）<br><a href="manual.html#creator">創作者資料與聯絡方式</a></p><div class="vstack"><a class="btn alt" href="manual.html">📖 操作手冊</a><button class="btn alt" data-a="feedback">💬 意見回饋</button><button class="btn alt" data-a="warn">⚠ 使用警語</button>'+(standalone ? '' : '<button class="btn alt" data-a="install">📲 加入主畫面</button>')+'<button class="btn alt" data-a="wipe">清除遊戲紀錄</button></div><p style="margin-top:.6rem">訪客數 <img src="'+COUNTER+'" alt="訪客次數" height="22" loading="lazy" style="vertical-align:middle"></p>')+'<div class="vstack"><button class="btn big" data-a="close">完成</button></div>');
  var open = lsJson('fold', ['play']) || []; document.querySelectorAll('.set-sec').forEach(function(d){ d.open = d.dataset.sec === force || open.indexOf(d.dataset.sec) >= 0; d.addEventListener('toggle', function(){ lsSet('fold', JSON.stringify(Array.prototype.filter.call(document.querySelectorAll('.set-sec'), function(x){ return x.open; }).map(function(x){ return x.dataset.sec; }))); }); }); $('modalBox').scrollTop = top; }
function applyView(){ document.documentElement.dataset.fsize = lsGet('fsize') === 'xl' ? 'xl' : 'm'; }
var ACT = { start:start, begin:go, cover:close_, hint:hint, peek:peek, settings:function(){ settings(); }, warn:showWarn, close:dismiss,
  leave:function(){ if(S && S.moves && S.lock !== 'win') openModal('<h2>要離開這一局嗎？</h2><p>這局的進度不會保留。</p><div class="vstack"><button class="btn big" data-a="close">繼續玩</button><button class="btn alt" data-a="home">回首頁</button></div>'); else home(); }, home:function(){ closeModal(); home(); }, again:function(){ closeModal(); start(); }, harder:function(){ var k = Object.keys(SIZE).map(Number); C.n = k[k.indexOf(C.n)+1] || C.n; saveC(); closeModal(); start(); },
  feedback:function(){ closeModal(); if(window.MKFeedback) MKFeedback.open(); else toast('回饋功能還在載入，請稍後再試'); }, fs:function(){ lsSet('fsize', lsGet('fsize') === 'xl' ? 'm' : 'xl'); applyView(); settings('view'); },
  wipe:function(){ ['last','day','seen'].forEach(lsDel); toast('遊戲紀錄已清除'); }, install:function(){ if(window._dp){ window._dp.prompt(); window._dp = null; return; } openModal('<h2>📲 加入主畫面</h2><p>'+(ios ? '用 Safari 開啟，按分享按鈕，再選「加入主畫面」。' : '按瀏覽器右上角的選單，選「安裝應用程式」或「加到主畫面」。')+'</p><div class="vstack"><button class="btn big" data-a="close">知道了</button></div>'); } };
document.addEventListener('click', function(ev){ if(ev.target === $('modal')){ dismiss(); return; } var t = ev.target.closest('button'); if(!t) return; var d = t.dataset;
  if(d.card !== undefined) tap(+d.card); else if(d.a && ACT[d.a]) ACT[d.a]();
  else if(d.set){ var v = d.set === 'n' || d.set === 'team' ? +d.val : d.val, inM = !!t.closest('#modal'), ch = C[d.set] !== v; C[d.set] = v; saveC(); if(inM) settings('play'); else { var st = $('home').scrollTop; home(!(ch && d.set === 'theme')); $('home').scrollTop = st; var f = document.querySelector('[data-set="'+d.set+'"][data-val="'+d.val+'"]'); if(f) f.focus({preventScroll:true}); } }
  else if(d.tg){ C[d.tg] = !C[d.tg]; saveC(); if(d.tg === 'calm' && G && G.ok) G.calm(C.calm); settings(d.tg === 'pre' ? 'play' : 'view'); if(d.tg === 'talk' && C.talk) talk('聲音打開了'); if(d.tg === 'flat'){ if(!C.flat && !G) boot(); if(S && S.lock !== 'win'){ home(true); toast('換了畫面，請重新開始'); } document.body.classList.toggle('flat', flat()); if(!S) demo(); } } });
document.addEventListener('keydown', function(e){ if($('modal').classList.contains('show')){ if(e.key === 'Escape') dismiss(); if(e.key === 'Tab'){ var f = Array.prototype.filter.call($('modalBox').querySelectorAll('button,a[href],summary'), function(x){ return x.offsetParent; }); if(!f.length) return; if(e.shiftKey && document.activeElement === f[0]){ e.preventDefault(); f[f.length-1].focus(); } else if(!e.shiftKey && document.activeElement === f[f.length-1]){ e.preventDefault(); f[0].focus(); } } return; }
  var i = e.target.dataset && e.target.dataset.card; if(i === undefined || !/^Arrow/.test(e.key)) return; e.preventDefault(); var a = e.target.getBoundingClientRect(), b = null; Array.prototype.forEach.call($('hit').children, function(x){ if(x === e.target || x.disabled) return; var r = x.getBoundingClientRect(), dx = r.left-a.left, dy = r.top-a.top, h = /Left|Right/.test(e.key), m = h ? dx : dy, o = Math.abs(h ? dy : dx); if(/Left|Up/.test(e.key)) m = -m; if(m < 5) return; var s = m+o*3; if(!b || s < b.s) b = {s:s, x:x}; }); if(b) b.x.focus(); });
window.addEventListener('resize', function(){ setTimeout(pads, 60); });

/* 跑馬燈（工作區共用公告，不可關；每秒 90px） */
function initMarquee(){
  var URL_ = "https://script.google.com/macros/s/AKfycbwKX0DNNbY8y4nf90BFTHtxgfqJcHHcZasRrgycl4QAe52_hkjMWSkYk4xOsqU-JPCROw/exec";
  var REFRESH = 20 * 60 * 1000, bar = $('marqueeBar'), track = $('marqueeTrack'), lastKey = null;
  function appendText(c, text){ var re = /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, li = 0, m; while((m = re.exec(text))){ if(m.index > li) c.appendChild(document.createTextNode(text.slice(li, m.index))); var a = document.createElement('a'); a.href = m[2]; a.textContent = m[1]; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.style.color = 'inherit'; a.style.textDecoration = 'underline'; c.appendChild(a); li = re.lastIndex; } if(li < text.length) c.appendChild(document.createTextNode(text.slice(li))); }
  function renderM(items){
    if(!items || !items.length) return;
    var k = JSON.stringify(items); if(k === lastKey) return; lastKey = k; track.innerHTML = '';
    var fr = document.createDocumentFragment();
    function pass(){ items.forEach(function(it, i){ if(i > 0) fr.appendChild(document.createTextNode('　★　')); appendText(fr, String(it)); }); }
    pass(); fr.appendChild(document.createTextNode('　★　')); pass(); track.appendChild(fr);
    bar.classList.add('show'); document.body.classList.add('has-marquee');
    track.style.animationDuration = Math.max(track.scrollWidth / 2 / 90, 10) + 's';
  }
  function fetchM(){ fetch(URL_, {method:'POST', body:JSON.stringify({serial:''})}).then(function(r){ return r.json(); }).then(function(d){ if(d && Array.isArray(d.marquee) && d.marquee.length){ lsSet('marquee', JSON.stringify(d.marquee)); renderM(d.marquee); } }).catch(function(){}); }
  renderM(lsJson('marquee', [])); fetchM(); setInterval(fetchM, REFRESH);
}

window.addEventListener('beforeinstallprompt', function(e){ e.preventDefault(); window._dp = e; });
if('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) navigator.serviceWorker.register('service-worker.js').catch(function(){});
function fail(){ noGL = true; G = null; $('load').hidden = true; document.body.classList.add('flat'); if(!S) $('hit').innerHTML = '<p style="color:#fff;font-weight:700;padding:1rem">這台裝置用平面畫面玩</p>'; }
function boot(){ if(C.flat){ $('load').hidden = true; document.body.classList.add('flat'); return; } try{ var t = document.createElement('canvas'); if(!t.getContext('webgl2')) throw 0; document.body.classList.remove('flat'); G = MFScene($('cv'), {calm:C.calm, onLayout:function(){ if(S) place(); }}); }catch(e){ fail(); return; }
  G.ready(function(){ G.ok = true; $('load').hidden = true; var go_ = function(){ if(!S) demo(); }; if(document.fonts && document.fonts.load) Promise.race([document.fonts.load('900 100px "Noto Sans TC"', ITEMS.map(function(i){ return i.n; }).join('')), new Promise(function(r){ setTimeout(r, 2500); })]).then(go_, go_); else go_(); }, fail); }
applyView(); home(true); boot(); initMarquee(); if(!lsGet('warnSeen')){ lsSet('warnSeen', '1'); showWarn(); }
window._tool = {get S(){ return S; }, get C(){ return C; }, get G(){ return G; }, tap:tap}; // 測試掛鉤
})();
