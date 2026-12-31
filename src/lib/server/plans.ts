import 'server-only'; import { cache } from 'react'; import { cleanPlan, unpackPlan, type Plan } from '../plan.ts'; import { store } from './store.ts';
/** a saved plan: either from the store, or carried inside the link itself */
export const loadPlan = cache(async (code: string): Promise<Plan | null> => { if (code[0] === 'x' && code.length > 20) return unpackPlan(code); if (!/^[2-9a-z]{9}$/.test(code)) return null; try { const p = await store().plan(code); return p ? cleanPlan(p) : null; } catch (e) { console.error(e); return null; } });
