import type { MetadataRoute } from 'next';
import { siteUrl } from '@/lib/server/site';
export default function robots(): MetadataRoute.Robots { return { rules: { userAgent: '*', allow: '/', disallow: ['/admin', '/api/', '/p/', '/book'] }, sitemap: new URL('/sitemap.xml', siteUrl()).href }; }
