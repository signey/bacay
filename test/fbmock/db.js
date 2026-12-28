// Firebase giả tối thiểu: một kho dữ liệu trong trang, ghi lại mọi lần set để test đọc
const st = window.__MOCK || {}; window.__SETS = [];
const get_ = (p) => p.split('/').filter(Boolean).reduce((o, k) => (o == null ? undefined : o[k]), st);
const put = (p, v) => { const ks = p.split('/').filter(Boolean); let o = st; ks.slice(0, -1).forEach((k) => (o = o[k] ||= {})); o[ks.at(-1)] = v; };
const subs = [];
export const getDatabase = () => ({});
export const ref = (db, path) => ({ path });
export const query = (r) => r; export const limitToLast = () => null;
export const onValue = (r, cb) => { subs.push([r.path, cb]); setTimeout(() => cb({ val: () => (r.path === '.info/connected' ? true : r.path === '.info/serverTimeOffset' ? 0 : get_(r.path) ?? null) })); return () => {}; };
export const onChildAdded = () => () => {};
export const get = async (r) => ({ val: () => get_(r.path) ?? null, forEach: () => {} });
export const set = async (r, v) => { window.__SETS.push([r.path, v]); if (r.path.startsWith('bacay/games/') && get_(r.path)) throw new Error('PERMISSION_DENIED'); put(r.path, v); };
export const push = (r) => ({ path: r.path + '/k' + Math.random().toString(36).slice(2) });
export const onDisconnect = () => ({ remove: async () => {} });
export const serverTimestamp = () => Date.now();
export const goOnline = () => {};
export const runTransaction = async (r, fn) => { const nv = fn(get_(r.path) ?? null); if (nv !== undefined) { put(r.path, nv); subs.filter(([p]) => p === r.path).forEach(([, cb]) => cb({ val: () => nv })); } return { committed: true }; };
