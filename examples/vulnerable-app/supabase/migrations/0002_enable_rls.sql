-- Fix VR-001/VR-003: enable RLS and scope rows to owner
alter table profiles enable row level security;
alter table orders enable row level security;

create policy "profiles_select_own" on profiles
  for select using (auth.uid() = id);
create policy "profiles_update_own" on profiles
  for update using (auth.uid() = id) with check (auth.uid() = id);

create policy "orders_select_own" on orders
  for select using (auth.uid() = user_id);
create policy "orders_insert_own" on orders
  for insert with check (auth.uid() = user_id);
