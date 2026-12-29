# Đo: chiều cao bàn, khối dưới và từng ô người chơi không đổi qua các giai đoạn của ván
# (3 cỡ máy gồm máy thấp 375x667; 4 và 7 người; xem từ nhà con và từ cái; có lời gạ kèo đang chờ, nhiều kèo, cướp cái)
import subprocess, time, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable,'-m','http.server','8768','--bind','127.0.0.1'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(.8)
fails=[]
M = """() => { const q = (s) => document.querySelector(s), r = (e) => e ? Math.round(e.getBoundingClientRect().height) : 0;
  return { board: r(q('.board')), lower: r(q('.lower')), matw: getComputedStyle(document.getElementById('app')).getPropertyValue('--matw'),
    tiles: [...document.querySelectorAll('.opp')].map((e) => e.dataset.key.slice(4) + ':' + r(e)).join(' ') }; }"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    for (w,h) in [(390,844),(360,740),(375,667)]:
      for n,viewDealer in [(4,False),(7,False),(7,True)]:
        pg=b.new_page(viewport={'width':w,'height':h})
        pg.goto('http://127.0.0.1:8768/index.html?sim'); pg.wait_for_timeout(600)
        J=lambda js: pg.evaluate(f"() => {{ const s = window.__sim, r = s.room; {js} }}")
        J("s.paused = true; return 1")
        J(f"for (let i = r.players.length; i < {n}; i++) s.add(); const t=Date.now(); r.players.forEach(p=>r.setReady(p.id,true,t)); s.emit(); return r.phase")
        pg.wait_for_timeout(300); J("ui=null; return 1")
        if pg.query_selector('[data-act=\"annClose\"]'): pg.click('[data-act=\"annClose\"]')
        J(f"s.setViewer({'r.dealer' if viewDealer else 'r.players.find(p=>p.id!==r.dealer).id'}); return 1"); pg.wait_for_timeout(300)
        out={}
        out['setup']=pg.evaluate(M)
        J("r.setLimits(r.dealer,10000,200000,Date.now()); r.deadline=Date.now()+60000; s.emit(); return 1"); pg.wait_for_timeout(300)
        # mọi người cược + gạ kèo chéo với người xem
        J("const ids=r.round.ids; ids.forEach(i=>{ if(i!==r.dealer) r.placeBet(i,50000); }); const o=ids.filter(i=>i!==s.viewer); o.forEach((i,j)=>{ r.proposeSide(i,s.viewer,20000); if(j>1) r.answerSide(s.viewer,i,true); }); s.emit(); return 1"); pg.wait_for_timeout(400)
        out['bet']=pg.evaluate(M); print('   offers', pg.evaluate("() => document.querySelectorAll('.offer').length"))
        J("r.deadline=Date.now()-1; r.tick(Date.now()); s.emit(); return 1"); pg.wait_for_timeout(3000)
        out['reveal']=pg.evaluate(M)
        J("r.round.ids.forEach(i=>{ if(i!==s.viewer) r.show(i,'all',Date.now()); }); s.emit(); return 1"); pg.wait_for_timeout(500)
        out['reveal2']=pg.evaluate(M)
        J("r.settle(Date.now()); r.deadline=Date.now()+60000; s.emit(); return 1"); pg.wait_for_timeout(1500)
        out['result']=pg.evaluate(M)
        nl = pg.evaluate("() => document.querySelectorAll('.resbar .ln').length")
        tag=f'{w}x{h} {n}p {"cái" if viewDealer else "con"}'
        boards={k:v['board'] for k,v in out.items()}; lows={k:v['lower'] for k,v in out.items()}
        bet_on = {k:v for k,v in out.items() if k!='setup'}
        tiles_same = len(set(v['tiles'] for v in bet_on.values()))==1
        ok = len(set(boards.values()))==1 and tiles_same
        print(('OK  ' if ok else 'FAIL'), tag, 'board', boards, 'lower', lows, 'dòng kết quả', nl)
        if not tiles_same:
            for k,v in bet_on.items(): print('     ', k, v['tiles'])
        if not ok: fails.append(tag)
        pg.close()
    b.close()
finally: srv.terminate()
print('KẾT QUẢ:', 'ĐẠT' if not fails else f'{len(fails)} lỗi {fails}')
