// Thống kê 3 cây: chuẩn hoá dữ liệu + tính số liệu. Không phụ thuộc DOM/Firebase (chạy được trong Node để test).
//
// Hai nguồn dữ liệu:
//  1) Biên bản đầy đủ: bacay/games/{phòng}/{số ván} (từ bản 20261228a) — có bài, cược, kèo.
//  2) Ván cũ: 60 ván gần nhất nằm trong trạng thái phòng (bacay/rooms/{phòng}.history) — chỉ có cái + tiền từng người.
// Ván có trong (1) thì bỏ bản ở (2). Người chơi gộp theo TÊN (uid đổi khi vào lại máy khác).
import { Room, evaluate, comparePoints, shuffle, seededRng, applyMsg } from './engine.mjs?v=20261228a';

export const CAT_KEYS = ['thuong', 'muoido', 'sap', 'lieng'];
export const gameId = (room, no) => `${room}#${String(no).padStart(6, '0')}`;

// rec: biên bản trong bacay/games (đã JSON.parse)
export function fromRecord(room, rec) {
  const name = (id) => (rec.names && rec.names[id]) || '?';
  const players = rec.ids.map((id) => {
    const h = rec.hands[id] || [];
    const e = rec.ev && rec.ev[id] ? { cat: rec.ev[id][0], points: rec.ev[id][1], mult: rec.ev[id][2] } : evaluate(h);
    return { id, name: name(id), dealer: id === rec.dealer, bet: id === rec.dealer ? 0 : rec.bets[id] || 0, hand: h, cat: e.cat, points: e.points, mult: e.mult, net: rec.net[id] || 0 };
  });
  const sides = (rec.sides || []).map((s) => { // ai thắng kèo: so điểm thuần như lúc tính tiền
    const pa = players.find((p) => p.id === s.a), pb = players.find((p) => p.id === s.b);
    return { a: pa.name, b: pb.name, amt: s.amt, w: comparePoints(pa.hand, pb.hand) > 0 ? pa.name : pb.name };
  });
  return { id: gameId(room, rec.no), room, no: rec.no, at: rec.at || 0, full: true, dealer: name(rec.dealer), players, sides,
    next: rec.next ? name(rec.next) : null, steal: rec.why === 'red10' && rec.next !== rec.dealer, limits: rec.limits || null, v: rec.v };
}
// h: một dòng history trong trạng thái phòng; names: id → tên (theo danh sách người trong phòng lúc này)
export function fromHistory(room, h, names) {
  const name = (id) => names[id] || 'Người cũ';
  const players = Object.entries(h.net).map(([id, net]) => ({ id, name: name(id), dealer: id === h.dealer, net }));
  return { id: gameId(room, h.no), room, no: h.no, at: h.at || 0, full: false, dealer: name(h.dealer), players, sides: [], next: null, steal: false };
}
// Gộp hai nguồn của một phòng. roomObj: trạng thái phòng đã hydrate (có players, history) hoặc null.
export function mergeRoom(room, recs, roomObj) {
  const out = new Map();
  if (roomObj) {
    const names = {}; (roomObj.players || []).forEach((p) => (names[p.id] = p.name));
    for (const h of roomObj.history || []) if (h && h.net) out.set(h.no, fromHistory(room, h, names));
  }
  for (const rec of recs) { try { out.set(rec.no, fromRecord(room, rec)); } catch {} }
  return [...out.values()];
}

// ---------- lọc ----------
export function filterGames(games, { room = '', from = 0, to = Infinity, player = '' } = {}) {
  return games.filter((g) => (!room || g.room === room) && g.at >= from && g.at < to && (!player || g.players.some((p) => p.name === player)))
    .sort((a, b) => a.at - b.at || (a.room < b.room ? -1 : 1) || a.no - b.no);
}

// ---------- số liệu từng người ----------
const blank = (name) => ({
  name, games: 0, net: 0, full: 0,
  dealer: { n: 0, net: 0, won: 0, lost: 0 },  // làm cái: số ván, lời lỗ, số nhà ăn / đền
  con: { n: 0, net: 0, win: 0, bet: 0, betN: 0 }, // làm nhà con: số ván (có bài), lời lỗ, thắng cái, tổng cược
  cats: [0, 0, 0, 0], points: Array(11).fill(0), steals: 0,
  side: { n: 0, win: 0, net: 0 },
  best: null, worst: null,
});
export function perPlayer(games) {
  const M = new Map();
  const P = (n) => { if (!M.has(n)) M.set(n, blank(n)); return M.get(n); };
  for (const g of games) {
    for (const p of g.players) {
      const s = P(p.name);
      s.games++; s.net += p.net;
      if (!s.best || p.net > s.best.net) s.best = { net: p.net, id: g.id };
      if (!s.worst || p.net < s.worst.net) s.worst = { net: p.net, id: g.id };
      if (p.dealer) { s.dealer.n++; s.dealer.net += p.net; }
      if (!g.full) { if (!p.dealer) { s.con.n++; s.con.net += p.net; if (p.net > 0) s.con.win++; } continue; }
      s.full++;
      s.cats[p.cat]++; s.points[p.points]++;
      if (p.dealer) {
        for (const q of g.players) if (!q.dealer) { if (q.net < 0) s.dealer.won++; else s.dealer.lost++; }
      } else {
        s.con.n++; s.con.net += p.net; if (p.net > 0) s.con.win++; s.con.bet += p.bet; s.con.betN++;
      }
    }
    // kèo phụ: tiền kèo đã nằm trong net; ở đây chỉ đếm số kèo / thắng và tiền riêng phần kèo
    for (const k of g.sides) {
      for (const n of [k.a, k.b]) { const s = P(n); s.side.n++; if (k.w === n) { s.side.win++; s.side.net += k.amt; } else s.side.net -= k.amt; }
    }
    if (g.steal && g.next) P(g.next).steals++;
  }
  return [...M.values()].sort((a, b) => b.net - a.net);
}

// ---------- tổng quan ----------
export function overview(games) {
  const rooms = new Set(games.map((g) => g.room));
  const full = games.filter((g) => g.full);
  const cats = [0, 0, 0, 0];
  let hands = 0, flow = 0, sides = 0, sideAmt = 0, steals = 0;
  for (const g of full) {
    for (const p of g.players) { cats[p.cat]++; hands++; }
    sides += g.sides.length; sideAmt += g.sides.reduce((s, k) => s + k.amt, 0);
    if (g.steal) steals++;
  }
  for (const g of games) flow += g.players.reduce((s, p) => s + (p.net > 0 ? p.net : 0), 0);
  const first = games.length ? games[0].at : 0, last = games.length ? games[games.length - 1].at : 0;
  return { games: games.length, full: full.length, rooms: rooms.size, hands, cats, flow, sides, sideAmt, steals, first, last };
}

// ---------- tiền cộng dồn theo thời gian (cho biểu đồ) ----------
export function series(games) {
  const names = [...new Set(games.flatMap((g) => g.players.map((p) => p.name)))];
  const cur = Object.fromEntries(names.map((n) => [n, 0]));
  const pts = [{ at: games.length ? games[0].at : 0, v: { ...cur } }];
  for (const g of games) { for (const p of g.players) cur[p.name] += p.net; pts.push({ at: g.at, id: g.id, v: { ...cur } }); }
  return { names, pts };
}

// ---------- dữ liệu thử (xem trang mà không cần Firebase) ----------
// Mô phỏng 2 phòng: phòng cũ chỉ có 60 ván trong history (như dữ liệu trước bản này), phòng mới có biên bản đầy đủ.
export function demoData(seed = 7, nOld = 80, nNew = 140) {
  const rng = seededRng(seed);
  const names = ['Tùng', 'Việt', 'VA', 'Duy', 'Hùng'];
  const play = (room, n, start, withRec) => {
    const r = new Room(room); let now = start;
    const ids = names.map((_, i) => `u${i}`);
    names.forEach((nm, i) => applyMsg(r, ids[i], { type: 'join', name: nm }, now, rng));
    if (rng() < 0.5) r.setOnline('u4', false);
    ids.forEach((id) => applyMsg(r, id, { type: 'ready' }, now, rng));
    const recs = [];
    while (r.roundNo < n || r.phase === 'reveal' || r.phase === 'bet') {
      if (r.phase === 'setup') applyMsg(r, r.dealer, { type: 'limits', min: 10000, max: 200000 }, now, rng);
      if (r.phase === 'bet') {
        for (const id of r.round.ids) if (id !== r.dealer && rng() < 0.85) applyMsg(r, id, { type: 'bet', amount: [10000, 20000, 50000, 100000, 200000][Math.floor(rng() * 5)] }, now, rng);
        if (rng() < 0.3) { const [a, b] = shuffle(r.round.ids, rng); applyMsg(r, a, { type: 'side', to: b, amount: 50000 }, now, rng); applyMsg(r, b, { type: 'sideAns', from: a, accept: rng() < 0.7 }, now, rng); }
      }
      now = Math.max(now + 1000, r.deadline) + Math.floor(rng() * 4000);
      r.tick(now, rng);
      if (r.phase === 'result' && withRec) { const rec = r.gameRecord(); if (rec && (!recs.length || recs[recs.length - 1].no !== rec.no)) recs.push(JSON.parse(JSON.stringify(rec))); }
      if (r.phase === 'result' && r.roundNo % 35 === 0) now += 3600e3 * 2; // nghỉ giữa các buổi
      if (r.phase === 'lobby') ids.forEach((id) => applyMsg(r, id, { type: 'ready' }, now, rng));
    }
    return { room, recs, state: JSON.parse(JSON.stringify(r)) };
  };
  const day = 86400e3, base = Date.UTC(2026, 11, 12, 13);
  return [play('nha-signey-7k2q', nOld, base, false), play('bacay-20261227-k4mz', nNew, base + 15 * day, true)];
}
