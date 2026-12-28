// Test số liệu trang Thống kê: gộp ván cũ + biên bản, tổng tiền khớp, đếm bài đặc biệt.
import assert from 'node:assert/strict';
import { demoData, mergeRoom, filterGames, perPlayer, overview, series } from '../stats-core.mjs';
import { Room } from '../engine.mjs';
const rooms = demoData(7, 80, 140);
let games = [];
for (const d of rooms) games.push(...mergeRoom(d.room, d.recs, Room.from(d.state, d.room)));
games = filterGames(games);
const old = rooms[0], neu = rooms[1];
assert.equal(games.filter((g) => g.room === old.room).length, 60, 'phòng cũ: lấy được 60 ván còn trong phòng');
assert.ok(games.filter((g) => g.room === old.room).every((g) => !g.full));
assert.equal(games.filter((g) => g.room === neu.room && g.full).length, neu.recs.length, 'phòng mới: mọi ván đều đủ bài');
assert.equal(games.filter((g) => g.room === neu.room).length, neu.recs.length, 'ván vừa có biên bản vừa có trong phòng không bị đếm hai lần');
// tổng tiền từng người theo thống kê = sổ tiền trong phòng (với phòng mới, mọi ván đều có biên bản)
const st = Room.from(neu.state, neu.room), pp = perPlayer(games.filter((g) => g.room === neu.room));
for (const p of st.players) assert.equal(pp.find((x) => x.name === p.name).net, st.ledger[p.id], `tiền ${p.name} khớp sổ phòng`);
assert.equal(pp.reduce((s, x) => s + x.net, 0), 0);
const ov = overview(games);
assert.equal(ov.games, 60 + neu.recs.length);
assert.equal(ov.cats.reduce((a, b) => a + b, 0), ov.hands);
const se = series(games);
assert.equal(se.pts.length, games.length + 1);
const lastV = se.pts[se.pts.length - 1].v;
for (const x of perPlayer(games)) assert.equal(lastV[x.name], x.net);
// lọc theo người, theo phòng
assert.ok(filterGames(games, { player: 'Hùng' }).every((g) => g.players.some((p) => p.name === 'Hùng')));
assert.equal(filterGames(games, { room: old.room }).length, 60);
console.log('OK stats test', games.length, 'ván');
