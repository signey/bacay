# Nặn bài ngay trên lá ở tay: chạm 1 lần không lật (chỉ nhắc), chạm 2 lần lật luôn, nhấc góc rồi thả (rơi về),
# kéo mép dưới tới giữa lá rồi thả (lật hẳn, lá nằm ngược đầu), kéo mép phải sang trái (lật hẳn, lá thẳng), rồi kéo lá lên chiếu;
# hết giờ giữa lúc đang nặn thì không lỗi
import subprocess, time, sys, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/squeeze'; os.makedirs(OUT, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8769', '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
errs, fails = [], []
def check(c, m): print(('OK   ' if c else 'FAIL ') + m); (None if c else fails.append(m))
def drag(pg, x0, y0, x1, y1, steps=16, hold=None, release=True, pause=60):
    pg.mouse.move(x0, y0); pg.mouse.down()
    for i in range(1, steps + 1): pg.mouse.move(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); pg.wait_for_timeout(16)
    pg.wait_for_timeout(pause)
    if hold: pg.screenshot(path=hold)
    if release: pg.mouse.up()
try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        for (W, H) in [(390, 844), (375, 667)]:
            pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.goto('http://127.0.0.1:8769/index.html?sim'); pg.wait_for_timeout(600)
            pg.add_style_tag(content='.sim{display:none!important}')
            J = lambda js: pg.evaluate(f"() => {{ const s = window.__sim, r = s.room; {js} }}")
            J("s.paused = true; const t=Date.now(); r.players.forEach(p=>r.setReady(p.id,true,t)); s.emit(); return 1"); pg.wait_for_timeout(300)
            if pg.query_selector('[data-act="annClose"]'): pg.click('[data-act="annClose"]')
            J("s.setViewer(r.players.find(p=>p.id!==r.dealer).id); r.setLimits(r.dealer,10000,200000,Date.now()); r.deadline=Date.now()-1; r.tick(Date.now()); r.deadline=Date.now()+120000; s.emit(); return 1")
            pg.wait_for_timeout(3000)
            tag = f'{W}x{H}'
            up = lambda k: pg.evaluate(f"() => !!document.querySelector('.hand .card.up[data-k=\"{k}\"]')")
            box = lambda k: pg.query_selector(f'.hand .card[data-k="{k}"]').bounding_box()
            check(not pg.query_selector('[data-act="squeeze"]') and not pg.query_selector('.sq-ov'), f'{tag}: không còn nút Nặn / màn riêng')
            pg.screenshot(path=f'{OUT}/{tag}-0.png')
            # chạm 1 lần: không lật
            c = box(0); pg.mouse.click(c['x'] + c['width'] / 2, c['y'] + c['height'] / 2); pg.wait_for_timeout(500)
            check(not up(0), f'{tag}: chạm 1 lần không lật')
            # chạm 2 lần: lật
            pg.dblclick('.hand .card[data-k="0"]'); pg.wait_for_timeout(500)
            check(up(0), f'{tag}: chạm 2 lần → lật')
            # nhấc góc dưới phải một chút rồi thả → rơi về
            c = box(1); x, y = c['x'] + c['width'] - 3, c['y'] + c['height'] - 3
            drag(pg, x, y, x - c['width'] * 0.35, y - c['height'] * 0.28, hold=f'{OUT}/{tag}-1-corner.png')
            pg.wait_for_timeout(400)
            check(not up(1) and pg.evaluate("() => getComputedStyle(document.querySelector('.hand .card[data-k=\"1\"] .sq-face')).visibility") == 'hidden', f'{tag}: nhấc góc rồi thả → lá rơi về, chưa lật')
            # kéo mép dưới lên (chụp lúc đang nhấc), tới giữa lá, dừng rồi thả → lật hẳn, nằm ngược đầu
            c = box(1); x, y = c['x'] + c['width'] / 2, c['y'] + c['height'] - 3
            drag(pg, x, y, x, y - c['height'] * 0.3, steps=12, hold=f'{OUT}/{tag}-2-bottom.png', release=False)
            for i in range(1, 9): pg.mouse.move(x, y - c['height'] * (0.3 + 0.22 * i / 8)); pg.wait_for_timeout(16)
            pg.wait_for_timeout(400); pg.mouse.up(); pg.wait_for_timeout(700)
            check(up(1) and pg.evaluate("() => document.querySelector('.hand .card[data-k=\"1\"]').classList.contains('r180')"), f'{tag}: kéo mép dưới tới giữa lá rồi thả → lật hẳn, lá nằm ngược đầu như bài thật')
            # mép phải kéo sang trái (chụp lúc đang nhấc) → lật hẳn, lá thẳng
            c = box(2); x, y = c['x'] + c['width'] - 3, c['y'] + c['height'] * 0.45
            drag(pg, x, y, x - c['width'] * 0.32, y, steps=12, hold=f'{OUT}/{tag}-3-side.png', release=False)
            for i in range(1, 9): pg.mouse.move(x - c['width'] * (0.32 + 0.3 * i / 8), y); pg.wait_for_timeout(16)
            pg.wait_for_timeout(100); pg.mouse.up(); pg.wait_for_timeout(700)
            check(up(2) and not pg.evaluate("() => document.querySelector('.hand .card[data-k=\"2\"]').classList.contains('r180')"), f'{tag}: kéo mép phải sang trái rồi thả → lật hẳn, lá thẳng')
            tip = pg.inner_text('.hand-tip')
            check('điểm' in tip, f'{tag}: dòng dưới hiện điểm bài ({tip})')
            pg.screenshot(path=f'{OUT}/{tag}-4-allup.png')
            # lá ngửa vẫn kéo lên chiếu được
            c = box(1); m = pg.query_selector('.matcell').bounding_box()
            drag(pg, c['x'] + c['width'] / 2, c['y'] + c['height'] / 2, m['x'] + m['width'] / 2, m['y'] + m['height'] / 2, steps=12)
            pg.wait_for_timeout(600)
            me = J("return s.viewer")
            check(J(f"return r.round.shown['{me}'][1]") is True, f'{tag}: lá đã nặn kéo lên chiếu được')
            # ván mới: đang nặn dở thì hết giờ → không lỗi, tay bài biến mất bình thường
            J("r.settle(Date.now()); r.deadline=Date.now()+60000; s.emit(); return 1"); pg.wait_for_timeout(300)
            J("r.afterResult(Date.now()); if(r.phase==='setup') r.setLimits(r.dealer,10000,200000,Date.now()); r.deadline=Date.now()-1; r.tick(Date.now()); r.deadline=Date.now()+60000; s.emit(); return r.phase")
            pg.wait_for_timeout(2800)
            if pg.query_selector('[data-act="annClose"]'): pg.click('[data-act="annClose"]'); pg.wait_for_timeout(300)
            c = box(0); x, y = c['x'] + c['width'] / 2, c['y'] + c['height'] - 3
            drag(pg, x, y, x, y - c['height'] * 0.3, release=False)
            J("r.settle(Date.now()); r.deadline=Date.now()+7000; s.emit(); return 1"); pg.wait_for_timeout(300)
            pg.mouse.up(); pg.wait_for_timeout(400)
            check(pg.query_selector('.resbar') is not None and not pg.query_selector('.hand'), f'{tag}: hết giờ giữa lúc đang nặn → sang kết quả bình thường')
            pg.close()
        b.close()
finally:
    srv.terminate()
print('lỗi console:', errs)
print('KẾT QUẢ:', 'ĐẠT' if not fails and not errs else f'{len(fails)} lỗi')
