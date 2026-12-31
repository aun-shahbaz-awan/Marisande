import type { Metadata } from 'next'; import { notFound } from 'next/navigation'; import { WalkPanel } from '@/components/walk-panels'; import { WAYS, wayBySlug } from '@/lib/ways';
type P = { params: Promise<{ place: string }> }; export const dynamicParams = false; export const generateStaticParams = () => Object.values(WAYS).map(w => ({ place: w.slug }));
export async function generateMetadata({ params }: P): Promise<Metadata> { const id = wayBySlug((await params).place); return id ? { title: WAYS[id].name, description: `Walk through MS Sabine. ${WAYS[id].line}` } : {}; }
export default async function Page({ params }: P) { const id = wayBySlug((await params).place); if (!id) notFound(); return <WalkPanel id={id} />; }
