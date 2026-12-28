import * as E from '../../engine.mjs';
import * as C from '../../room-core.mjs';
const r = new E.Room('test-rec'); const rng = E.seededRng(3); let now = Date.now() - 20000;
['u0', 'u1', 'u2'].forEach((id, i) => r.join(id, ['Tùng', 'Việt', 'VA'][i]));
['u0', 'u1', 'u2'].forEach((id) => r.setReady(id, true, now, rng));
r.setLimits(r.dealer, 10000, 100000, now);
now += E.BET_MS; r.tick(now, rng); now += E.DEAL_MS + E.REVEAL_MS; r.tick(now, rng);
r.deadline = Date.now() + 600000; // giữ ở màn kết quả trong lúc test
console.log(JSON.stringify({ node: C.serialize(r), no: r.round.no }));
