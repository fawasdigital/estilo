create table if not exists public.quotes (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null,
  phone text not null,
  product text not null,
  quantity text,
  message text,
  created_at timestamptz not null default now()
);

alter table public.quotes enable row level security;

grant insert on table public.quotes to anon, authenticated;

drop policy if exists "Anyone can send a quote" on public.quotes;
create policy "Anyone can send a quote"
  on public.quotes
  for insert
  to anon, authenticated
  with check (
    char_length(name) between 1 and 200
    and char_length(email) between 3 and 320
    and char_length(phone) between 5 and 40
    and char_length(product) between 1 and 200
    and (quantity is null or char_length(quantity) <= 40)
    and (message is null or char_length(message) <= 4000)
  );
