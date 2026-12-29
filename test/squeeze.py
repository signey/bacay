# Nặn bài: mở màn nặn, nhấc góc rồi thả (rơi về, chưa lật), kéo quá nửa lá (lật hẳn), chạm 2 lần (lật luôn), hạ hết lên chiếu
import subprocess, time, sys, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/squeeze'; os.makedirs(OUT, exist_ok=True)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8769', '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
errs, fails = [], []
def check(c, m): print(('OK   ' if c else 'FAIL ') + m); (None if c else fails.append(m))
def drag(pg, x0, y0, x1, y1, steps=16, hold=None, release=True):
    pg.mouse.move(x0, y0); pg.mouse.down()
    for i in range(1, steps + 1): pg.mouse.move(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps); pg.wait_for_timeout(16)
    pg.wait_for_timeout(60)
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
            # mở bằng cách vuốt lá úp thứ 2
            c1 = pg.query_selector('.hand .card[data-k="1"]').bounding_box()
            drag(pg, c1['x'] + c1['width'] / 2, c1['y'] + c1['height'] / 2, c1['x'] + c1['width'] / 2, c1['y'] - 30, steps=6)
            pg.wait_for_timeout(350)
            check(pg.evaluate("() => !!document.querySelector('.sq-ov .sq-card[data-k=\"1\"]')"), f'{tag}: vuốt lá úp → mở màn nặn, lá đó nằm trên cùng')
            pg.screenshot(path=f'{OUT}/{tag}-1-open.png')
            box = lambda: pg.query_selector('.sq-card').bounding_box()
            k = pg.evaluate("() => Number(document.querySelector('.sq-card').dataset.k)")
            peeked = lambda kk: pg.evaluate(f"() => {{ const s = window.__sim, r = s.room; return JSON.parse(sessionStorage.getItem('bacay:peek')||'{{}}').s?.[{kk}] === true; }}")
            # 1) nhấc góc dưới phải ~ 1/4 rồi thả → rơi về
            c = box(); x, y = c['x'] + c['width'] - 6, c['y'] + c['height'] - 6
            drag(pg, x, y, x - c['width'] * 0.35, y - c['height'] * 0.3, hold=f'{OUT}/{tag}-2-corner.png')
            pg.wait_for_timeout(400)
            check(not peeked(k) and pg.evaluate("() => getComputedStyle(document.querySelector('.sq-face')).visibility") == 'hidden', f'{tag}: nhấc một góc rồi thả → lá rơi về, chưa tính là đã xem')
            # nhấc mép dưới lên (xem hình), nhấc mép phải sang trái (xem hình), không thả
            c = box()
            drag(pg, c['x'] + c['width'] * 0.5, c['y'] + c['height'] - 4, c['x'] + c['width'] * 0.5, c['y'] + c['height'] * 0.62, hold=f'{OUT}/{tag}-3-bottom.png')
            pg.wait_for_timeout(400)
            c = box()
            drag(pg, c['x'] + c['width'] - 4, c['y'] + c['height'] * 0.5, c['x'] + c['width'] * 0.62, c['y'] + c['height'] * 0.5, hold=f'{OUT}/{tag}-4-side.png')
            pg.wait_for_timeout(400)
            # 2) kéo góc trên trái quá nửa lá → lật hẳn, bay vào ô trên
            c = box()
            drag(pg, c['x'] + 6, c['y'] + 6, c['x'] + c['width'] * 0.95, c['y'] + c['height'] * 0.8, hold=f'{OUT}/{tag}-5-most.png')
            pg.wait_for_timeout(300); pg.screenshot(path=f'{OUT}/{tag}-6-full.png')
            pg.wait_for_timeout(1000)
            check(peeked(k), f'{tag}: kéo góc sâu rồi thả → lật hẳn, tính là đã xem')
            check(pg.evaluate(f"() => !!document.querySelector('.sq-got .card[data-k=\"{k}\"]')"), f'{tag}: lá vừa nặn nằm ở hàng trên')
            k2 = pg.evaluate("() => { const c = document.querySelector('.sq-card'); return c ? Number(c.dataset.k) : -1; }")
            check(k2 >= 0 and k2 != k, f'{tag}: lá kế tiếp lên thay')
            # 3) chạm 2 lần → lật luôn
            c = box(); cx, cy = c['x'] + c['width'] / 2, c['y'] + c['height'] / 2
            pg.mouse.click(cx, cy); pg.wait_for_timeout(120); pg.mouse.click(cx, cy)
            pg.wait_for_timeout(350); pg.screenshot(path=f'{OUT}/{tag}-7-auto.png')
            pg.wait_for_timeout(1300)
            check(peeked(k2), f'{tag}: chạm 2 lần → lật luôn')
            # 4) mép dưới kéo chậm tới giữa lá, dừng rồi mới thả → vẫn lật hẳn (ngưỡng theo độ sâu, không theo tốc độ)
            c = box(); k3 = pg.evaluate("() => Number(document.querySelector('.sq-card').dataset.k)")
            x, y = c['x'] + c['width'] * 0.5, c['y'] + c['height'] - 4
            drag(pg, x, y, x, y - c['height'] * 0.5, steps=30, release=False); pg.wait_for_timeout(400); pg.mouse.up()
            pg.wait_for_timeout(1400)
            check(peeked(k3), f'{tag}: kéo mép dưới tới giữa lá, dừng rồi thả → lật hẳn')
            check(pg.evaluate("() => !!document.querySelector('.sq-fan') && document.querySelectorAll('.sq-got .card').length === 3"), f'{tag}: nặn xong 3 lá → hiện đủ bài + tên bài')
            pg.screenshot(path=f'{OUT}/{tag}-8-done.png')
            pg.click('[data-sq="showAll"]'); pg.wait_for_timeout(600)
            me = J("return s.viewer")
            check(J(f"return r.round.shown['{me}'].every(Boolean)") and not pg.query_selector('.sq-ov'), f'{tag}: Hạ hết lên chiếu từ màn nặn → hạ đủ 3 lá, màn nặn đóng')
            # 5) hết giờ giữa lúc nặn → màn nặn tự đóng
            J("r.phase='result'; r.settle && r.settle(Date.now()); r.deadline=Date.now()+60000; s.emit(); return 1"); pg.wait_for_timeout(300)
            J("r.afterResult(Date.now()); if(r.phase==='setup') r.setLimits(r.dealer,10000,200000,Date.now()); r.deadline=Date.now()-1; r.tick(Date.now()); r.deadline=Date.now()+60000; s.emit(); return r.phase")
            pg.wait_for_timeout(2800)
            if pg.query_selector('[data-act="annClose"]'): pg.click('[data-act="annClose"]'); pg.wait_for_timeout(300)
            pg.click('[data-act="squeeze"]'); pg.wait_for_timeout(300)
            k4 = pg.evaluate("() => Number(document.querySelector('.sq-card').dataset.k)")
            pg.click('[data-sq="flip"]'); pg.wait_for_timeout(1600)
            check(peeked(k4) and pg.evaluate(f"() => !!document.querySelector('.sq-got .card[data-k=\"{k4}\"]')"), f'{tag}: nút Lật luôn → lật lá đang nặn')
            opened = bool(pg.query_selector('.sq-ov'))
            J("r.settle(Date.now()); r.deadline=Date.now()+7000; s.emit(); return 1"); pg.wait_for_timeout(500)
            check(opened and not pg.query_selector('.sq-ov'), f'{tag}: hết giờ lật khi đang nặn → màn nặn tự đóng')
            pg.close()
        b.close()
finally:
    srv.terminate()
print('lỗi console:', errs)
print('KẾT QUẢ:', 'ĐẠT' if not fails and not errs else f'{len(fails)} lỗi')
