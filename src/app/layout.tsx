import type { Metadata, Viewport } from 'next';
import '@fontsource-variable/ysabeau-office/wght.css';
import '@fontsource-variable/sofia-sans-extra-condensed/wght.css';
import './globals.css';
import { siteUrl } from '@/lib/server/site';
export const metadata: Metadata = { metadataBase: siteUrl(), title: { default: 'Marisande. Your cabin, before you sail', template: '%s | Marisande' }, description: 'Open MS Sabine deck by deck, step inside the exact cabin you want and see its real view at any hour. A concept project with sample data.', applicationName: 'Marisande', openGraph: { siteName: 'Marisande', type: 'website', locale: 'en_GB' }, twitter: { card: 'summary_large_image' } };
export const viewport: Viewport = { width: 'device-width', initialScale: 1, viewportFit: 'cover', themeColor: '#113d3a' };
export default function Root({ children }: { children: React.ReactNode }) { return <html lang="en"><body>{children}</body></html>; }
