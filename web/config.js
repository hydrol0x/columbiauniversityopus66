// Where the accounts and the other players are. The page itself is plain files and may lie anywhere.
// WORKER: the address of the server when the page is not handed out by the server itself, for example 'https://name.account.workers.dev/'. The deploy step fills it in (nothing else has to change).
const WORKER = '';

const here = new URL('.', location.href), local = ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname), ask = new URLSearchParams(location.search);
const slash = s => s.endsWith('/') ? s : s + '/';
export const LOCAL = local;
export const SERVER = slash(local && ask.get('server') || (local || location.hostname.endsWith('.workers.dev') || !WORKER ? here.href : WORKER));
