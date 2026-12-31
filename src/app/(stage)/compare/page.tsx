import type { Metadata } from 'next'; import { Compare } from '@/components/ship-panels'; import { cabinOf } from '@/lib/ship';
type P = { searchParams: Promise<Record<string, string | string[] | undefined>> }; const one = (v: string | string[] | undefined) => cabinOf(Array.isArray(v) ? v[0] : v)?.no ?? null;
export async function generateMetadata({ searchParams }: P): Promise<Metadata> { const q = await searchParams; const a = one(q.a), b = one(q.b); return { title: a && b ? `Cabin ${a} or ${b}` : 'Compare two cabins' }; }
export default async function Page({ searchParams }: P) { const q = await searchParams; return <Compare a={one(q.a)} b={one(q.b)} />; }
