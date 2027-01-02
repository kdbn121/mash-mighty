// The only file that talks to your server. Made by MASH App and Website Builder.
// Never put a secret key in an app: everybody can read it out of the download.
export type Values = Record<string, string>;
const FORMS: string = __FORMS__;
const LOGIN: string = __LOGIN__;

async function post(url: string, body: Values) {
  const stop = new AbortController(), t = setTimeout(() => stop.abort(), 15000);
  try {
    return await fetch(url, { method: 'POST', signal: stop.signal, headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) });
  } finally { clearTimeout(t); }
}

/** false: no server is connected yet. Throws when sending fails. */
export async function send(form: string, v: Values) {
  if (!FORMS) return false;
  const r = await post(FORMS, { ...v, form });
  if (!r.ok) throw new Error(String(r.status));
  return true;
}

/** Your server answers POST /login and /signup with {"token": "..."} and POST /forgot with 200 for every address. */
let token = '';
export const getToken = () => token;
export async function account(mode: 'login' | 'signup' | 'forgot', v: Values): Promise<'ok' | 'wrong' | 'preview'> {
  if (!LOGIN) return 'preview';
  const r = await post(`${LOGIN}/${mode}`, v);
  if (mode === 'login' && (r.status === 401 || r.status === 403)) return 'wrong';
  if (!r.ok) throw new Error(String(r.status));
  // To stay signed in after a restart: npx expo install expo-secure-store, then save the token there.
  if (mode !== 'forgot') token = (await r.json()).token ?? '';
  return 'ok';
}
