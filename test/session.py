# Kiểm tra Phiên mới / Mời vào phòng: link mời, mã phòng mới, chuyển phòng, khoá khi đang ván.
import subprocess, time, sys
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8771','--bind','127.0.0.1'],cwd=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.8)
errs=[]; fails=[]
def check(c,m): print(('OK   ' if c else 'FAIL ')+m); (None if c else fails.append(m))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2); ctx.grant_permissions(['clipboard-read','clipboard-write'])
    pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8771/index.html?sim&room=nha-signey-7k2q'); pg.wait_for_timeout(800)
    check('nha-signey-7k2q' in pg.inner_text('.lobby-wrap'), 'phòng chờ ghi tên phòng')
    pg.click('.lobby-wrap [data-act="share"]'); pg.wait_for_timeout(400)
    link = pg.inner_text('.linkbox'); print('  link:', link)
    check(link.endswith('/index.html?room=nha-signey-7k2q'), 'link mời không kèm ?sim / ?p')
    pg.screenshot(path='/tmp/ns-share.png')
    pg.click('[data-act="copyLink"]'); pg.wait_for_timeout(400)
    clip = pg.evaluate("() => navigator.clipboard.readText()")
    check(clip == link, 'Chép link: đúng link vào bộ nhớ tạm')
    pg.wait_for_timeout(300)
    pg.click('[data-act="menu"]'); pg.wait_for_timeout(400)
    pg.screenshot(path='/tmp/ns-menu.png')
    pg.click('[data-act="newSession"]'); pg.wait_for_timeout(400)
    pg.screenshot(path='/tmp/ns-confirm.png')
    nid = pg.inner_text('.ov.sheet .subt b'); print('  new id:', nid)
    import re
    check(re.fullmatch(r'bacay-\d{8}-[a-z2-9]{4}', nid) is not None, 'mã phòng mới dạng bacay-YYYYMMDD-xxxx')
    pg.click('[data-act="newGo"]'); pg.wait_for_timeout(1200)
    check(f'room={nid}' in pg.url and 'sim' in pg.url, f'chuyển sang phòng mới, vẫn ở chế độ thử ({pg.url})')
    check(nid in pg.inner_text('.lobby-wrap'), 'phòng chờ mới hiện đúng tên phòng')
    # đang ván thì khoá Phiên mới
    pg.click('[data-act="ready"]')
    for _ in range(400):
      if pg.evaluate("() => window.__sim.room.phase") in ('bet','reveal'): break
      if pg.evaluate("() => window.__sim.room.phase") == 'setup': pg.evaluate("() => { const r = window.__sim.room; r.setLimits(r.dealer, 10000, 100000, Date.now()); window.__sim.setViewer(window.__sim.viewer); }")
      pg.wait_for_timeout(100)
    if pg.query_selector('.ann'): pg.click('[data-act="annClose"]')
    pg.click('[data-act="menu"]'); pg.wait_for_timeout(400)
    check(pg.evaluate("() => document.querySelector('[data-act=\"newSession\"]').disabled"), 'đang đặt cược / lật bài thì Phiên mới bị khoá')
    pg.screenshot(path='/tmp/ns-busy.png')
    b.close()
finally: srv.terminate()
print('errors', errs); print('KẾT QUẢ', 'ĐẠT' if not fails and not errs else fails)
