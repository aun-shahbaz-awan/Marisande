import { availability } from '@/lib/server/store'; import { holder } from '@/lib/server/auth'; import { fail, json } from '@/lib/server/http';
export const dynamic = 'force-dynamic';
export async function GET(req: Request) { const s = new URL(req.url).searchParams.get('sailing') ?? ''; if (!/^[a-z]+-\d{4}-\d\d-\d\d$/.test(s)) return fail('Choose a sailing first.'); try { return json(await availability(s, await holder(false))); } catch (e) { console.error(e); return fail('Could not read which cabins are free. Try again in a moment.', 503); } }
