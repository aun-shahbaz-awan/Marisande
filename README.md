# Marisande

A 3D website for an invented cruise line and its ship, **MS Sabine**. Choose a voyage, open the ship deck by deck, step inside the exact cabin, look out at the real view from that side and height at any hour, plan every day, see the live price, and send a booking request with everything attached.

This is a concept project. The company, ship, sailings, prices and trips are sample data. The site says so on every page, on the boarding pass and in shared previews.

## Run it

```bash
pnpm install
cp .env.example .env.local     # then fill in what you need, see below
pnpm dev                       # http://localhost:3000
```

For real speed, run the finished build: `pnpm build && pnpm start`.

| Command | What it does |
| --- | --- |
| `pnpm dev` | development server |
| `pnpm build`, `pnpm start` | finished site |
| `pnpm typecheck` | TypeScript check |
| `pnpm test` | prices, clashes, shared links, sun, cabins, and two people going for one cabin |
| `pnpm test:site` | opens every page in a browser at laptop and phone size and fails on any console problem (the site must be running) |

## Addresses

| Address | Screen |
| --- | --- |
| `/` | the ship at sea |
| `/voyages`, `/voyages/fjords` | the globe, one voyage |
| `/ship`, `/ship/8` | all decks open, one deck |
| `/cabins/8025` | inside that cabin |
| `/compare?a=8025&b=9001` | two cabins side by side |
| `/on-board`, `/on-board/theatre` | places to walk |
| `/days` | timeline |
| `/book` | request and boarding pass |
| `/p/…` | a saved or shared plan |
| `/admin` | prices, dates, availability, requests |
| `/credits` | what everything is made of |

Add these to any address:

- `?q=high`, `?q=medium`, `?q=low` fix the picture quality. Without it the site picks a level and then adjusts the resolution to keep the movement smooth.
- `?speed=1` shows the frames a second, quality level and resolution on this device. Browse as usual and the number stays on screen.
- `/?film=1` hides every menu and plays the 30-second tour in a loop. It works in any shape, also 9:16. To record it, open a window of 1080 × 1920 (or 540 × 960 on a 2× screen) and record one loop.

## Admin

There is no default password. Until both values below are set, `/admin` stays closed and says what is missing.

```bash
ADMIN_PASSWORD=      # at least 10 characters
SESSION_SECRET=      # at least 32 characters
```

Make a secret with `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`. The sign-in lasts 8 hours in a cookie that scripts cannot read. Changing either value signs everyone out. After 8 wrong tries an address waits 15 minutes.

## Where data is kept

**Without a database** everything goes in one file, `.data/marisande.json`. This is right for your own computer. Netlify has no lasting disk, so there the site still works, but it cannot hold cabins or take requests, and shared links carry the whole plan inside the address.

**With Supabase**

1. Make a project, open the SQL editor, run `supabase/schema.sql`, then `supabase/seed.sql`.
2. Set `SUPABASE_URL` and `SUPABASE_SECRET_KEY` (the secret key, never the publishable one) on the server.
3. Restart. The admin screen says "Saved in Supabase".

Row level security is on with no policies, so only the server can read or write.

**Two people, one cabin.** A hold is one row for each cabin and sailing, taken by one database statement (`hold_cabin`). If two people press at the same moment, the row lock puts them in line and the second is told that someone else has it. The file version uses a lock file for the same result. Holds last 15 minutes; a request turns the hold into a booking request in one step.

If you change prices or cabins in `src/lib/catalog.ts` or `src/lib/ship.ts`, write the seed again with `node scripts/seed.mjs`.

## Put it on Netlify

`netlify.toml` is ready. Connect the repository, add the variables above in the site settings, and set `NEXT_PUBLIC_SITE_URL` to the public address so previews in WhatsApp and elsewhere show the right picture.

## Change the models

All models are GLB files in `public/m`, one for each place, loaded only when someone goes there. Each has a small JSON beside it with the places to stand, the floor you can walk on, the door and the light settings.

- **Replace one place**: export your own `spa.glb` with the same origin (middle of the room, floor at 0, x towards the bow, metres), put it in `public/m`, and edit `spa.json`. Materials are matched by name with the list in `src/engine/mats.ts`; a material with a name that is not in the list keeps the look it was exported with.
- **Change ours**: the models are built by Python scripts in `scripts/model`. `ship.py` is the ship, `cabins.py` the four cabins, `venues.py` the five places, `decks.py` the small rooms in the open ship. They need Blender's Python package: `pip install bpy numpy scipy numba pillow mapbox-earcut pyoidn`. Then for example `python scripts/model/cabins.py bake suite 64` and `sh scripts/pack-models.sh suite.raw.glb`. The last number is light quality: higher is cleaner and slower.
- Textures are written by `scripts/textures`.

Light is baked twice for each place, once for the sky and once for the lamps. The site mixes the two, so one file covers every hour from sunrise to night.

## Speed

- Each place is its own file and loads when someone goes there. The decks load quietly after the first picture.
- Repeated things (cabins, chairs, sun beds, guests, boats) are drawn as instances. Furniture further than a few metres away switches to a shape with about a fifth of the triangles.
- The quality level is picked from the graphics chip. If the movement slows down, the resolution drops first, then the sea's mirror picture. A device that still struggles starts one level lower next time.

## Where things are

```
src/app            pages, API, shared preview pictures
src/components     panels, timeline, booking, admin
src/engine         sky, sea, ship, rooms, globe, film (three.js, no React)
src/lib            cabins, voyages, prices, plan, sun; server/ holds the data store and sign-in
supabase           schema and sample data
scripts            models, textures, seed, checks
```

## Known limits

- One ship, four cabin types and five places are finished. Everything else is on the plan and marked as not open.
- Cabins of one type share one interior. The view, height, side, light, noise and price are worked out for each cabin.
- No email is sent and no money is taken.
- Checked in Chrome only. Supabase was checked against a local Postgres, not a live project.
