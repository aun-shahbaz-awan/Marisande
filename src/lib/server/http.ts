import 'server-only';
import { NextResponse } from 'next/server';
export const json = (d: unknown, status = 200) => NextResponse.json(d, { status, headers: { 'Cache-Control': 'no-store' } });
export const fail = (message: string, status = 400) => json({ error: message }, status);
export async function body(req: Request, max = 40_000): Promise<Record<string, unknown> | null> { const t = await req.text(); if (t.length > max) return null; try { const q = JSON.parse(t); return q && typeof q === 'object' && !Array.isArray(q) ? q : null; } catch { return null; } }
/** changes must come from our own pages */
export function sameSite(req: Request) { const o = req.headers.get('origin'); if (!o) return req.headers.get('sec-fetch-site') !== 'cross-site'; try { const h = req.headers.get('x-forwarded-host') ?? req.headers.get('host'); return new URL(o).host === h; } catch { return false; } }
const hits = new Map<string, number[]>();
/** simple limit for each address, kept in memory */
export function limited(req: Request, name: string, n: number, seconds: number) { const ip = (req.headers.get('x-nf-client-connection-ip') ?? req.headers.get('x-forwarded-for') ?? 'local').split(',')[0].trim(); const k = `${name}:${ip}`, now = Date.now(); const q = (hits.get(k) ?? []).filter(t => now - t < seconds * 1000); q.push(now); hits.set(k, q); if (hits.size > 5000) for (const [a, b] of hits) if (now - b[b.length - 1] > 3600_000) hits.delete(a); return q.length > n; }
export const text = (v: unknown, max: number) => (typeof v === 'string' ? v.replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, max) : '');
