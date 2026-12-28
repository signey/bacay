// Mô phỏng các ván có từ 2 nhà 10 đỏ: kiểm tra tiền và người cướp cái. Chạy: node test/steal.mjs ./engine.mjs
const E = await import(new URL(process.argv[2] || '../engine.mjs', process.argv[2] ? 'file://' + process.cwd() + '/' : import.meta.url).href);
const rng = E.seededRng(7); let bad = 0, n = 0, steals = 0, keep = 0;
for (let t = 0; t < 200000; t++) {
  const r = new E.Room('m'); const ids = ['a', 'b', 'c', 'd'];
  ids.forEach((id) => r.join(id, id)); r.dealer = 'a'; r.phase = 'reveal'; r.limits = { min: 10000, max: 100000 };
  const d = E.shuffle(E.makeDeck(), rng), hands = {}; ids.forEach((id, i) => (hands[id] = d.slice(i * 3, i * 3 + 3)));
  const ev = Object.fromEntries(ids.map((i) => [i, E.evaluate(hands[i])]));
  if (ids.filter((i) => ev[i].cat === 1).length < 2) continue; // chỉ xét ván có ≥ 2 nhà 10 đỏ
  n++;
  r.round = { no: 1, ids, dealer: 'a', bets: { b: 10000, c: 10000, d: 10000 }, sides: [], hands, shown: {} };
  r.settle(0);
  const res = r.round.result;
  for (const p of ['b', 'c', 'd']) {
    const w = E.compareHands(hands[p], hands.a) > 0;
    const exp = (w ? 1 : -1) * 10000 * (w ? ev[p] : ev.a).mult;
    if (res.net[p] !== exp) { bad++; if (bad < 4) console.log('tiền sai', p, hands[p].map(E.cardLabel), hands.a.map(E.cardLabel), res.net[p], exp); }
  }
  let expD = 'a';
  { const c = ids.filter((i) => ev[i].red10).sort((x, y) => E.compareHands(hands[y], hands[x])); if (c.length) expD = c[0]; }
  if (res.nextDealer !== expD) { bad++; console.log('cái sai'); }
  if (expD === 'a') keep++; else steals++;
}
console.log('| ván có ≥2 nhà 10 đỏ:', n, '| sai:', bad, '| cái giữ:', keep, '| cướp cái:', steals);
