import type { Metadata } from 'next'; import { notFound } from 'next/navigation'; import { CabinView } from '@/components/ship-panels'; import { cabinOf, TYPES } from '@/lib/ship';
type P = { params: Promise<{ no: string }> }; export const generateStaticParams = () => [];
export async function generateMetadata({ params }: P): Promise<Metadata> { const c = cabinOf((await params).no); return c ? { title: `Cabin ${c.no}, ${TYPES[c.type].name.toLowerCase()}`, description: `Deck ${c.deck}, ${c.side} side, ${c.area} m², ${c.lift.metres} m from the lifts. ${TYPES[c.type].line}` } : {}; }
export default async function Page({ params }: P) { const { no } = await params; if (!cabinOf(no)) notFound(); return <CabinView no={no} />; }
