# Kiểm tra điểm cộng dồn khi lật một phần bài (của mình, của cái, của người khác).
import subprocess, time, sys
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8772','--bind','127.0.0.1'],cwd=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.8)
errs=[]; fails=[]
def check(c,m): print(('OK   ' if c else 'FAIL ')+m); (None if c else fails.append(m))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto('http://127.0.0.1:8772/index.html?sim'); pg.wait_for_timeout(800)
    room = lambda js: pg.evaluate(f"() => {{ const s = window.__sim, r = s.room; {js} }}")
    pg.click('[data-act="ready"]')
    for _ in range(300):
      ph=room("return r.phase")
      if ph=='setup': room("r.setLimits(r.dealer,10000,200000,Date.now()); const nd=r.round.ids.find(i=>i!==r.dealer); s.setViewer(nd); return 1")
      if ph=='reveal': break
      pg.wait_for_timeout(100)
    pg.wait_for_timeout(2700)
    if pg.query_selector('.ann'): pg.click('[data-act="annClose"]')
    # chặn bot tự hạ để kiểm soát: cho cái hạ 1 lá, một người hạ 2 lá
    room("s.paused = true; const o=r.round.ids.filter(i=>i!==s.viewer&&i!==r.dealer); r.round.shown[r.dealer]=[true,false,false]; r.round.shown[o[0]]=[true,true,false]; r.round.shown[o[1]]=[false,false,false]; r.bump(); s.setViewer(s.viewer); return 1")
    pg.wait_for_timeout(200)
    pg.dblclick('.hand .card[data-k="0"]'); pg.wait_for_timeout(400)
    tip=pg.inner_text('.hand-tip'); print('  tip:', tip)
    me_c=room("return r.round.hands[s.viewer][0]")
    exp=(me_c//4+1)%10 or 10
    check(f'{exp} điểm · 1/3 lá' in tip, 'lật riêng 1 lá: tay bài hiện điểm cộng dồn 1/3 lá')
    d=room("return r.round.hands[r.dealer][0]")
    mat=pg.inner_text('.mz[data-zone]'); print('  mat cái:', mat.replace('\n',' | '))
    check(f'{(d//4+1)%10 or 10} điểm · 1/3 lá' in mat, 'cái hạ 1 lá: chiếu hiện điểm 1/3 lá')
    pp=pg.evaluate("() => [...document.querySelectorAll('.opp .pp')].map(e=>e.textContent)"); print('  ô:', pp)
    o0=room("const o=r.round.ids.filter(i=>i!==s.viewer&&i!==r.dealer); const h=r.round.hands[o[0]]; return ((h[0]>>2)+1+(h[1]>>2)+1)%10||10")
    check(any(f'{o0} điểm · 2/3 lá'==x for x in pp), 'người khác hạ 2 lá: ô hiện điểm 2/3 lá')
    pg.screenshot(path='/tmp/partial-1.png')
    pg.click('[data-act="peekAll"]'); pg.wait_for_timeout(400)
    tip=pg.inner_text('.hand-tip'); print('  tip all:', tip)
    check('/3 lá' not in tip and ('điểm' in tip or 'Liêng' in tip or 'Sáp' in tip or '10 đỏ' in tip), 'lật đủ 3 lá: hiện tên bài đầy đủ')
    # kéo 1 lá lên chiếu → chiếu mình hiện điểm
    el=pg.query_selector('.hand .card[data-k="1"]').bounding_box(); m=pg.query_selector('.matcell').bounding_box()
    sx,sy=el['x']+el['width']/2, el['y']+el['height']/2; tx,ty=m['x']+m['width']/2, m['y']+m['height']/2
    pg.mouse.move(sx,sy); pg.mouse.down()
    for i in range(1,11): pg.mouse.move(sx+(tx-sx)*i/10, sy+(ty-sy)*i/10); pg.wait_for_timeout(16)
    pg.mouse.up(); pg.wait_for_timeout(500)
    mine=pg.inner_text(f'.mz[data-zone="{room("return s.viewer")}"]'); print('  mat mình:', mine.replace('\n',' | '))
    c1=room("return r.round.hands[s.viewer][1]")
    check(f'{(c1//4+1)%10 or 10} điểm · 1/3 lá' in mine, 'hạ 1 lá lên chiếu: chiếu hiện điểm lá đó')
    pg.screenshot(path='/tmp/partial-2.png')
    b.close()
finally: srv.terminate()
print('errors',errs); print('KẾT QUẢ','ĐẠT' if not fails and not errs else fails)
