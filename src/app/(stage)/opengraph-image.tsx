import { card, OG } from '@/lib/server/og'; export const size = OG; export const contentType = 'image/png'; export const alt = 'MS Sabine at sea';
export default () => card({ still: 'sea', title: 'Your cabin, before you sail', line: 'MS Sabine, opened deck by deck in live 3D', facts: ['430 cabins', '3 voyages', '5 places to walk'] });
