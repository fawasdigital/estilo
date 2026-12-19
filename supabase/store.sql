-- Estilo store schema: products, variants (size/color), customers, orders, order_items, admins.
-- Run in Supabase Dashboard > SQL Editor.

-- ---------- admins ----------
create table if not exists public.admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email text not null,
  created_at timestamptz not null default now()
);

-- security definer so policies can check admin status without recursion
create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (select 1 from public.admins where user_id = auth.uid());
$$;

-- ---------- products ----------
create table if not exists public.products (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique,
  name text not null,
  description text,
  price numeric(10,2) not null check (price >= 0),
  image_url text,
  active boolean not null default true,
  created_at timestamptz not null default now()
);

-- ---------- variants (size + color) ----------
create table if not exists public.variants (
  id uuid primary key default gen_random_uuid(),
  product_id uuid not null references public.products(id) on delete cascade,
  size text not null,
  color text not null,
  sku text unique,
  price numeric(10,2) check (price >= 0), -- optional override
  stock integer not null default 0 check (stock >= 0),
  created_at timestamptz not null default now(),
  unique (product_id, size, color)
);

-- ---------- customers ----------
create table if not exists public.customers (
  id uuid primary key default gen_random_uuid(),
  user_id uuid unique references auth.users(id) on delete set null,
  name text not null,
  email text not null,
  phone text,
  address_line text,
  city text,
  state text,
  pincode text,
  created_at timestamptz not null default now()
);

-- ---------- orders ----------
create table if not exists public.orders (
  id uuid primary key default gen_random_uuid(),
  order_number bigint generated always as identity,
  customer_id uuid references public.customers(id) on delete set null,
  status text not null default 'pending'
    check (status in ('pending','paid','processing','shipped','delivered','cancelled','refunded')),
  subtotal numeric(10,2) not null check (subtotal >= 0),
  shipping numeric(10,2) not null default 0 check (shipping >= 0),
  total numeric(10,2) not null check (total >= 0),
  payment_provider text,
  payment_id text,
  shipping_name text,
  shipping_phone text,
  shipping_address text,
  shipping_city text,
  shipping_state text,
  shipping_pincode text,
  tracking_number text,
  created_at timestamptz not null default now()
);

-- ---------- order_items ----------
create table if not exists public.order_items (
  id uuid primary key default gen_random_uuid(),
  order_id uuid not null references public.orders(id) on delete cascade,
  variant_id uuid references public.variants(id) on delete set null,
  product_name text not null,
  size text not null,
  color text not null,
  unit_price numeric(10,2) not null check (unit_price >= 0),
  quantity integer not null check (quantity > 0)
);

create index if not exists variants_product_idx on public.variants(product_id);
create index if not exists orders_customer_idx on public.orders(customer_id);
create index if not exists order_items_order_idx on public.order_items(order_id);

-- ---------- row level security ----------
alter table public.admins enable row level security;
alter table public.products enable row level security;
alter table public.variants enable row level security;
alter table public.customers enable row level security;
alter table public.orders enable row level security;
alter table public.order_items enable row level security;

grant select on public.products, public.variants to anon, authenticated;
grant select, insert, update, delete on public.products, public.variants to authenticated;
grant select, insert, update, delete on public.customers, public.orders, public.order_items to authenticated;
grant select on public.admins to authenticated;

-- admins: can read own row; rows are added only via SQL editor (service role)
drop policy if exists "Admins read own row" on public.admins;
create policy "Admins read own row" on public.admins
  for select to authenticated using (user_id = auth.uid());

-- catalog: public reads active items, admins manage everything
drop policy if exists "Public reads active products" on public.products;
create policy "Public reads active products" on public.products
  for select to anon, authenticated using (active or public.is_admin());

drop policy if exists "Admins manage products" on public.products;
create policy "Admins manage products" on public.products
  for all to authenticated using (public.is_admin()) with check (public.is_admin());

drop policy if exists "Public reads variants of active products" on public.variants;
create policy "Public reads variants of active products" on public.variants
  for select to anon, authenticated
  using (public.is_admin() or exists (
    select 1 from public.products p where p.id = product_id and p.active));

drop policy if exists "Admins manage variants" on public.variants;
create policy "Admins manage variants" on public.variants
  for all to authenticated using (public.is_admin()) with check (public.is_admin());

-- customers: see/update own row, admins see all
drop policy if exists "Customers own row" on public.customers;
create policy "Customers own row" on public.customers
  for all to authenticated
  using (user_id = auth.uid() or public.is_admin())
  with check (user_id = auth.uid() or public.is_admin());

-- orders: customers see own, admins manage all
-- (guest checkout / payment confirmation should go through a server route using the service role key)
drop policy if exists "Customers read own orders" on public.orders;
create policy "Customers read own orders" on public.orders
  for select to authenticated
  using (public.is_admin() or customer_id in (select id from public.customers where user_id = auth.uid()));

drop policy if exists "Admins manage orders" on public.orders;
create policy "Admins manage orders" on public.orders
  for all to authenticated using (public.is_admin()) with check (public.is_admin());

drop policy if exists "Customers read own order items" on public.order_items;
create policy "Customers read own order items" on public.order_items
  for select to authenticated
  using (public.is_admin() or order_id in (
    select o.id from public.orders o
    join public.customers c on c.id = o.customer_id
    where c.user_id = auth.uid()));

drop policy if exists "Admins manage order items" on public.order_items;
create policy "Admins manage order items" on public.order_items
  for all to authenticated using (public.is_admin()) with check (public.is_admin());

-- Make yourself admin AFTER signing up in the app (replace the email):
-- insert into public.admins (user_id, email)
-- select id, email from auth.users where email = 'you@example.com';
