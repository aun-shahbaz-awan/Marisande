import type { Metadata } from 'next'; import { notFound } from 'next/navigation'; import { Venue } from '@/components/life-panels'; import { VENUES, type VenueId } from '@/lib/ship';
type P = { params: Promise<{ venue: string }> }; export const dynamicParams = false; export const generateStaticParams = () => Object.keys(VENUES).map(venue => ({ venue }));
export async function generateMetadata({ params }: P): Promise<Metadata> { const v = VENUES[(await params).venue as VenueId]; return v ? { title: v.name, description: `Deck ${v.deck}. ${v.line}` } : {}; }
export default async function Page({ params }: P) { const { venue } = await params; if (!(venue in VENUES)) notFound(); return <Venue id={venue as VenueId} />; }
