import type { Metadata } from 'next'; import { notFound } from 'next/navigation'; import { Voyage } from '@/components/voyage-panels'; import { VOYAGES, voyageOf, type VoyageId } from '@/lib/voyages';
type P = { params: Promise<{ id: string }> }; export const dynamicParams = false; export const generateStaticParams = () => VOYAGES.map(v => ({ id: v.id }));
export async function generateMetadata({ params }: P): Promise<Metadata> { const v = voyageOf((await params).id); return v ? { title: `${v.name}, ${v.nights} nights`, description: `${v.region}, ${v.season}. ${v.line}` } : {}; }
export default async function Page({ params }: P) { const { id } = await params; if (!voyageOf(id)) notFound(); return <Voyage id={id as VoyageId} />; }
