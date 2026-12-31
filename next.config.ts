import type { NextConfig } from 'next';
const keep = [{ key: 'Cache-Control', value: 'public, max-age=604800, stale-while-revalidate=2592000' }];
const dev = process.env.NODE_ENV !== 'production';
const csp = ["default-src 'self'", `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' blob:${dev ? " 'unsafe-eval'" : ''}`, "style-src 'self' 'unsafe-inline'", "img-src 'self' data: blob:", "font-src 'self' data:", `connect-src 'self' data: blob:${dev ? ' ws:' : ''}`, "worker-src 'self' blob:", "object-src 'none'", "base-uri 'self'", "form-action 'self'", "frame-ancestors 'self'"].join('; ');
const config: NextConfig = {
  poweredByHeader: false, reactStrictMode: true, turbopack: { root: __dirname },
  outputFileTracingIncludes: { '/**/opengraph-image*': ['./src/assets/**/*', './public/still/**/*'] },
  async headers() { return [
    { source: '/(.*)', headers: [{ key: 'Content-Security-Policy', value: csp }, { key: 'X-Content-Type-Options', value: 'nosniff' }, { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' }, { key: 'X-Frame-Options', value: 'SAMEORIGIN' }, { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' }] },
    { source: '/m/:f*', headers: keep }, { source: '/t/:f*', headers: keep }, { source: '/still/:f*', headers: keep },
  ]; },
};
export default config;
