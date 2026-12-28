# Firebase giả: trang Thống kê đọc lại biên bản + ván trong phòng, đăng ký mã.
import subprocess, time, sys, json, os, re
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = json.loads(subprocess.check_output(['node', os.path.join(HERE, 'mkstate.mjs')]))
srv = subprocess.Popen([sys.executable,'-m','http.server','8775','--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.8)
errs=[]; fails=[]
def check(c,m): print(('OK   ' if c else 'FAIL ')+m); (None if c else fails.append(m))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844})
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
    # bước 1: chạy game với Firebase giả để có biên bản thật
    mock={'bacay':{'rooms':{'test-rec':S['node']},'presence':{'test-rec':{'u0':{'c':True}}}}}
    for name,f in [('firebase-app.js','app.js'),('firebase-auth.js','auth.js'),('firebase-database.js','db.js')]:
      pg.route(f'https://www.gstatic.com/firebasejs/12.18.0/{name}', lambda route, req, f=f: route.fulfill(path=os.path.join(HERE, f), content_type='text/javascript'))
    pg.add_init_script("window.__MOCK = JSON.parse(sessionStorage.getItem('mock') || 'null') || " + json.dumps(mock) + ";")
    pg.goto('http://127.0.0.1:8775/index.html?room=test-rec'); pg.wait_for_timeout(1500)
    rec = pg.evaluate("() => window.__SETS.find(([p]) => p.startsWith('bacay/games/'))")
    mock['bacay']['games']={'test-rec':{'000001':rec[1]}}
    # bước 2: trang thống kê đọc lại (REST shallow + get)
    pg.route(re.compile(r'.*firebaseio\.com/bacay/(rooms|games)\.json.*|.*firebasedatabase\.app/bacay/(rooms|games)\.json.*'), lambda route, req: route.fulfill(body=json.dumps({'test-rec': True}), content_type='application/json'))
    pg.evaluate("(m) => sessionStorage.setItem('mock', JSON.stringify(m))", mock)
    pg.goto('http://127.0.0.1:8775/stats.html#k=abc'); pg.wait_for_timeout(1500)
    st=pg.inner_text('#status'); print('  status:', st)
    check(st.startswith('1 ván · 1 phòng · 1 ván có bài'), 'trang thống kê đọc được biên bản, không đếm trùng với ván trong phòng')
    sets=pg.evaluate("() => window.__SETS.map(([p, v]) => [p, v])")
    check(['statsUsers/u0','abc'] in sets, 'đăng ký mã truy cập vào statsUsers')
    check(pg.evaluate("() => location.hash") == '', 'xoá mã khỏi thanh địa chỉ sau khi nhớ')
    pg.click('[data-tab="van"]'); pg.wait_for_timeout(300)
    check(len(pg.query_selector_all('.game .prow .cd'))==9, 'tab Từng ván hiện đủ 9 lá bài')
    pg.screenshot(path='/tmp/fb-stats.png')
    b.close()
finally: srv.terminate()
print('errors',errs); print('KẾT QUẢ','ĐẠT' if not fails and not errs else fails)
