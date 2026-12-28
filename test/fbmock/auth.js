const user = { uid: 'u0', getIdToken: async () => 't' };
export const getAuth = () => ({});
export const onAuthStateChanged = (a, cb) => { setTimeout(() => cb(user)); return () => {}; };
export const signInAnonymously = async () => ({ user });
