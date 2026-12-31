import { WAYS } from '@/lib/ways';
import type { MetadataRoute } from 'next';
import { siteUrl } from '@/lib/server/site';
import { VOYAGES } from '@/lib/voyages';
import { VENUES } from '@/lib/ship';
export default function sitemap(): MetadataRoute.Sitemap { const at = (p: string) => ({ url: new URL(p, siteUrl()).href }); return ['/', '/voyages', ...VOYAGES.map(v => `/voyages/${v.id}`), '/ship', ...[4, 5, 6, 7, 8, 9, 10, 11].map(d => `/ship/${d}`), '/on-board', ...Object.keys(VENUES).map(v => `/on-board/${v}`), ...Object.values(WAYS).map(w => `/walk/${w.slug}`), '/days', '/credits'].map(at); }
