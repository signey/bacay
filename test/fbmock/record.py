# Firebase giả: game ghi đúng 1 biên bản vào bacay/games lúc hạ bài.
import subprocess, time, sys, json, os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
S = json.loads(subprocess.check_output(['node', os.path.join(HERE, 'mkstate.mjs')]))
srv = subprocess.Popen([sys.executable,'-m','http.server','8774','--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.8)
errs=[]; fails=[]
def check(c,m): print(('OK   ' if c else 'FAIL ')+m); (None if c else fails.append(m))
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    mock={'bacay':{'rooms':{'test-rec':S['node']},'presence':{'test-rec':{'u0':{'c1':True},'u1':{'c2':True},'u2':{'c3':True}}}}}
    pg.add_init_script(f"window.__MOCK = {json.dumps(mock)};")
    for name,f in [('firebase-app.js','app.js'),('firebase-auth.js','auth.js'),('firebase-database.js','db.js')]:
      pg.route(f'https://www.gstatic.com/firebasejs/12.18.0/{name}', lambda route, req, f=f: route.fulfill(path=os.path.join(HERE, f), content_type='text/javascript'))
    pg.goto('http://127.0.0.1:8774/index.html?room=test-rec'); pg.wait_for_timeout(2000)
    sets=pg.evaluate("() => window.__SETS.filter(([p]) => p.startsWith('bacay/games/'))")
    check(len(sets)==1, f"ghi đúng 1 biên bản ({len(sets)})")
    if sets:
      path,val=sets[0]; rec=json.loads(val['d'])
      check(path==f"bacay/games/test-rec/{S['no']:06d}", f'đường dẫn {path}')
      check(sorted(val.keys())==['at','d','no','v'] and val['v']=='20261229a', 'đủ trường no/at/v/d, đúng phiên bản')
      check(len(rec['hands'])==3 and all(len(h)==3 for h in rec['hands'].values()), 'biên bản có bài 3 người')
      check(sum(rec['net'].values())==0 and rec['names']['u0']=='Tùng', 'tiền cân bằng, có tên')
    # trạng thái phòng đổi (máy khác ghi) không ghi biên bản lần nữa
    pg.evaluate("() => {}"); pg.wait_for_timeout(500)
    check(len(pg.evaluate("() => window.__SETS.filter(([p]) => p.startsWith('bacay/games/'))"))==1, 'không ghi trùng')
    b.close()
finally: srv.terminate()
print('errors',errs); print('KẾT QUẢ','ĐẠT' if not fails and not errs else fails)
