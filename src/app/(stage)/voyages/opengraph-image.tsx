import { card, OG } from '@/lib/server/og'; export const size = OG; export const contentType = 'image/png'; export const alt = 'Three voyages';
export default () => card({ still: 'fjords', title: 'Three voyages', line: 'The Gulf, the Mediterranean, the fjords', facts: ['7 or 9 nights', 'One ship'] });
