import 'server-only';
/** the public address, for links inside previews. Netlify gives URL by itself */
export function siteUrl(): URL { for (const u of [process.env.NEXT_PUBLIC_SITE_URL, process.env.URL, process.env.DEPLOY_PRIME_URL]) if (u) try { return new URL(u); } catch { /* try the next one */ } return new URL('http://localhost:3000'); }
