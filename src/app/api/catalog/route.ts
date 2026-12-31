import { store } from '@/lib/server/store'; import { DEFAULT_PRICES } from '@/lib/plan'; import { json } from '@/lib/server/http';
export const dynamic = 'force-dynamic';
export async function GET() { try { return json({ prices: await store().prices(), source: store().kind }); } catch (e) { console.error(e); return json({ prices: DEFAULT_PRICES, source: 'default' }); } }
