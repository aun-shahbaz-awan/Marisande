import 'server-only';
import { createHash, createHmac, randomBytes, timingSafeEqual } from 'node:crypto';
import { cookies } from 'next/headers';
const NAME = 'ms_admin', HOURS = 8;
const pw = () => process.env.ADMIN_PASSWORD ?? ''; const secret = () => process.env.SESSION_SECRET ?? '';
/** null when the admin screen can be used; otherwise what is missing. Never says what the values are. */
export function adminProblem(): string | null { if (pw().length < 10) return 'ADMIN_PASSWORD is not set, or is shorter than 10 characters.'; if (secret().length < 32) return 'SESSION_SECRET is not set, or is shorter than 32 characters.'; return null; }
const sign = (v: string) => createHmac('sha256', `${secret()}:${createHash('sha256').update(pw()).digest('hex')}`).update(v).digest('base64url');
const same = (a: string, b: string) => { const x = createHash('sha256').update(a).digest(), y = createHash('sha256').update(b).digest(); return timingSafeEqual(x, y); };
export const checkPassword = (v: unknown) => !adminProblem() && typeof v === 'string' && v.length < 300 && same(v, pw());
export async function signIn() { const v = `${Date.now() + HOURS * 3600_000}.${randomBytes(12).toString('base64url')}`; (await cookies()).set(NAME, `${v}.${sign(v)}`, { httpOnly: true, sameSite: 'strict', secure: process.env.NODE_ENV === 'production' && process.env.INSECURE_COOKIES !== '1', path: '/', maxAge: HOURS * 3600 }); }
export async function signOut() { (await cookies()).delete(NAME); }
export async function isAdmin() { if (adminProblem()) return false; const c = (await cookies()).get(NAME)?.value; if (!c) return false; const i = c.lastIndexOf('.'); if (i < 0) return false; const v = c.slice(0, i); return same(c.slice(i + 1), sign(v)) && Number(v.split('.')[0]) > Date.now(); }
const HOLD = 'ms_hold';
export async function holder(make: boolean): Promise<string | null> { const J = await cookies(); const raw = J.get(HOLD)?.value; if (raw && /^[\w-]{24,64}$/.test(raw)) return createHash('sha256').update(raw).digest('hex'); if (!make) return null; const v = randomBytes(24).toString('base64url'); J.set(HOLD, v, { httpOnly: true, sameSite: 'lax', secure: process.env.NODE_ENV === 'production' && process.env.INSECURE_COOKIES !== '1', path: '/', maxAge: 60 * 60 * 24 * 30 }); return createHash('sha256').update(v).digest('hex'); }
