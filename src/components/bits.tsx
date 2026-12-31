'use client';
import Link from 'next/link';
import type { ReactNode } from 'react';
import type { Status } from '@/lib/types';

export const Mark = ({ size = 34, outer = 'currentColor', inner = 'var(--buff)' }: { size?: number; outer?: string; inner?: string }) => <svg width={size} height={size * .68} viewBox="0 0 100 68" aria-hidden="true"><path d="M0 66 25 0 31 40ZM100 66 75 0 69 40Z" fill={outer} /><path d="M25 0 31 40 50 66ZM75 0 69 40 50 66Z" fill={inner} /></svg>;
/** the ship from the side, drawn from the same measurements as the 3D model (metres, bow to the right) */
export const HULL = 'M-101.4-11.2-101.4-1.6-98 0H97C101-4 107-9 110-12.6L108-12.8C98-12.3 88-11.9 79-11.7 71-11.5 68-8.7 58-8.7H-58C-64-8.7-64-11.2-70-11.2Z';
export const HOUSE = 'M-79.5-11.2V-14.1H-78.6V-22.8H-66V-26.4H-46V-29.4H-43.5V-30.2H28V-29.6H57C60-28.4 62-26.4 64-24.4 68-20.4 71.6-15 73-11.2Z';
export const FUNNEL = 'M-43.8-30.2-46.6-40.2H-38.2C-35-38-32-33-28.6-30.2Z'; export const MAST = 'M38.6-29.8 36.8-41H37.8L42.6-29.8Z';
export function Profile({ className, lit = false }: { className?: string; lit?: boolean }) { return <svg className={className} viewBox="-104 -43 216 45" aria-hidden="true"><path d={HOUSE} className="p-house" /><path d={FUNNEL} className="p-funnel" /><path d={MAST} className="p-house" /><path d={HULL} className="p-hull" />{lit && <g className="p-win">{[-13.2, -16.1, -19, -21.9].map((y, j) => <path key={y} d={`M${-76 + j}${y}H${70 - j * 2.4}`} strokeDasharray="1.5 1.2" />)}</g>}</svg>; }
export const Dots = ({ n, of = 5, label }: { n: number; of?: number; label: string }) => <span className="dots" role="img" aria-label={`${label}: ${n} of ${of}`}>{Array.from({ length: of }, (_, i) => <i key={i} data-on={i < n || undefined} />)}</span>;
export const STATUS: Record<Status, string> = { free: 'Free', held: 'On hold', sold: 'Sold', blocked: 'Requested' };
export function Stepper({ label, value, min, max, on, note }: { label: string; value: number; min: number; max: number; on: (n: number) => void; note?: string }) { return <div className="stepper"><span>{label}{note && <small>{note}</small>}</span><div><button type="button" onClick={() => on(value - 1)} disabled={value <= min} aria-label={`One fewer: ${label.toLowerCase()}`}>−</button><output aria-live="polite" aria-label={label}>{value}</output><button type="button" onClick={() => on(value + 1)} disabled={value >= max} aria-label={`One more: ${label.toLowerCase()}`}>+</button></div></div>; }
export function Choice<T extends string>({ name, value, options, on }: { name: string; value: T; options: { id: T; label: string; note?: string; price?: string }[]; on: (v: T) => void }) { return <fieldset className="choice"><legend>{name}</legend>{options.map(o => <label key={o.id} data-on={o.id === value || undefined}><input type="radio" name={name} checked={o.id === value} onChange={() => on(o.id)} /><span><b>{o.label}</b>{o.note && <small>{o.note}</small>}</span>{o.price && <em>{o.price}</em>}</label>)}</fieldset>; }
export const Go = ({ href, children, quiet }: { href: string; children: ReactNode; quiet?: boolean }) => <Link href={href} className={quiet ? 'btn is-quiet' : 'btn'} scroll={false}>{children}</Link>;
export const Fact = ({ k, children }: { k: string; children: ReactNode }) => <div className="fact"><dt>{k}</dt><dd>{children}</dd></div>;
