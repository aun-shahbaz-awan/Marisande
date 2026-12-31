-- Marisande: tables for voyages, cabins, prices, availability, saved plans and booking requests.
-- Run this once in the Supabase SQL editor, then run seed.sql.
-- Row level security is on and there are no policies, so only the server's secret key can read or write.

create table if not exists voyages  ( id text primary key, name text not null, region text not null, nights int not null check (nights between 1 and 60) );
create table if not exists sailings ( id text primary key, voyage text not null references voyages(id), departs date not null, open boolean not null default true );
create table if not exists cabins   ( no text primary key, deck int not null, type text not null check (type in ('inside','sea','balcony','suite')), side text not null check (side in ('port','starboard')), sleeps int not null );
create table if not exists prices   ( id text primary key, amount numeric(10,2) not null check (amount >= 0), updated_at timestamptz not null default now() );

create table if not exists requests (
  id uuid primary key default gen_random_uuid(), ref text not null unique, sailing text not null references sailings(id), cabin text not null references cabins(no),
  plan jsonb not null, guest jsonb not null, total numeric(12,2) not null, status text not null default 'new' check (status in ('new','contacted','confirmed','declined')), note text not null default '', created_at timestamptz not null default now()
);
create index if not exists requests_created on requests (created_at desc);

-- One row per cabin and sailing. The primary key is what makes a double hold impossible.
create table if not exists cabin_states (
  sailing text not null references sailings(id) on delete cascade, cabin text not null references cabins(no), status text not null check (status in ('free','held','sold','blocked')),
  holder text, until timestamptz, request uuid references requests(id) on delete set null, updated_at timestamptz not null default now(), primary key (sailing, cabin)
);
create index if not exists cabin_states_holder on cabin_states (holder) where holder is not null;

create table if not exists plans ( code text primary key, plan jsonb not null, created_at timestamptz not null default now() );

alter table voyages enable row level security; alter table sailings enable row level security; alter table cabins enable row level security; alter table prices enable row level security;
alter table requests enable row level security; alter table cabin_states enable row level security; alter table plans enable row level security;

-- Take or renew a hold. Two people asking at the same moment are put in line by the row lock;
-- the second one finds the cabin held and gets no row back.
create or replace function hold_cabin(p_sailing text, p_cabin text, p_holder text, p_minutes int default 15)
returns table (held_until timestamptz) language plpgsql security definer set search_path = public as $$
declare v_until timestamptz := now() + make_interval(mins => least(greatest(p_minutes, 1), 60));
begin
  return query
  insert into cabin_states as s (sailing, cabin, status, holder, until, updated_at) values (p_sailing, p_cabin, 'held', p_holder, v_until, now())
  on conflict (sailing, cabin) do update set status = 'held', holder = excluded.holder, until = excluded.until, updated_at = now()
    where s.status = 'free' or (s.status = 'held' and (s.until < now() or s.holder = p_holder))
  returning s.until;
  if found then -- one hold for each visitor: let the others go
    delete from cabin_states c where c.holder = p_holder and c.status = 'held' and not (c.sailing = p_sailing and c.cabin = p_cabin);
  end if;
end $$;

create or replace function release_cabin(p_holder text) returns void language sql security definer set search_path = public as $$
  delete from cabin_states where holder = p_holder and status = 'held';
$$;

-- Turn a hold into a request in one step. Fails if the cabin is no longer this visitor's.
create or replace function place_request(p_ref text, p_sailing text, p_cabin text, p_holder text, p_plan jsonb, p_guest jsonb, p_total numeric)
returns uuid language plpgsql security definer set search_path = public as $$
declare v_id uuid; v_ok boolean;
begin
  select true into v_ok from cabin_states where sailing = p_sailing and cabin = p_cabin and status = 'held' and holder = p_holder and until > now() for update;
  if v_ok is not true then return null; end if;
  insert into requests (ref, sailing, cabin, plan, guest, total) values (p_ref, p_sailing, p_cabin, p_plan, p_guest, p_total) returning id into v_id;
  update cabin_states set status = 'blocked', holder = null, until = null, request = v_id, updated_at = now() where sailing = p_sailing and cabin = p_cabin;
  return v_id;
end $$;

revoke all on function hold_cabin(text, text, text, int) from public; revoke all on function release_cabin(text) from public; revoke all on function place_request(text, text, text, text, jsonb, jsonb, numeric) from public;
do $$ begin if exists (select 1 from pg_roles where rolname = 'service_role') then
  revoke all on function hold_cabin(text, text, text, int), release_cabin(text), place_request(text, text, text, text, jsonb, jsonb, numeric) from anon, authenticated;
  grant execute on function hold_cabin(text, text, text, int), release_cabin(text), place_request(text, text, text, text, jsonb, jsonb, numeric) to service_role; end if; end $$;
