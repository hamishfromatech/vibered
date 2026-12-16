-- 0001_init.sql — initial schema (deliberately insecure)
create table profiles (
  id uuid primary key default gen_random_uuid(),
  email text not null,
  full_name text,
  role text default 'user'
);

create table orders (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references profiles(id),
  total_cents integer not null,
  stripe_session_id text
);

-- FLAW 1: RLS disabled — the anon key can read/write every row.
alter table profiles disable row level security;
alter table orders disable row level security;
