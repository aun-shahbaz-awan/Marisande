// writes supabase/seed.sql from the same data the site uses:  node scripts/seed.mjs
import { writeFileSync } from 'node:fs';
import { CABINS } from '../src/lib/ship.ts'; import { VOYAGES } from '../src/lib/voyages.ts'; import { EXTRAS, FARES, SAILINGS } from '../src/lib/catalog.ts';
const q = s => `'${String(s).replace(/'/g, "''")}'`; const rows = (t, c, r, k) => `insert into ${t} (${c}) values\n${r.map(x => `  (${x.join(', ')})`).join(',\n')}\non conflict (${k}) do nothing;\n`;
writeFileSync(new URL('../supabase/seed.sql', import.meta.url), ['-- Sample data for Marisande. Safe to run twice: rows that exist are left alone.\n',
  rows('voyages', 'id, name, region, nights', VOYAGES.map(v => [q(v.id), q(v.name), q(v.region), v.nights]), 'id'), rows('sailings', 'id, voyage, departs, open', SAILINGS.map(s => [q(s.id), q(s.voyage), q(s.departs), s.open]), 'id'),
  rows('prices', 'id, amount', [...Object.entries(FARES).flatMap(([v, f]) => Object.entries(f).map(([t, n]) => [q(`fare:${v}:${t}`), n])), ...EXTRAS.map(e => [q(`extra:${e.id}`), e.price])], 'id'), rows('cabins', 'no, deck, type, side, sleeps', CABINS.map(c => [q(c.no), c.deck, q(c.type), q(c.side), c.sleeps]), 'no')].join('\n'));
console.log(`${CABINS.length} cabins, ${SAILINGS.length} sailings`);
