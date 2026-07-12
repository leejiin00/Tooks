create table reference_looks (
  id uuid primary key default gen_random_uuid(),
  description text,
  style_vector vector(512)
);

create or replace function match_outfit(
  query_embedding vector(512),
  target_user_id uuid,
  target_category text,
  match_count int default 1
)
returns table (
  id uuid,
  user_id uuid,
  image_url text,
  category text,
  similarity float
)
language sql stable
as $$
  select
    id,
    user_id,
    image_url,
    category,
    1 - (embedding <=> query_embedding) as similarity
  from clothing_items
  where user_id = target_user_id
    and category = target_category
  order by embedding <=> query_embedding
  limit match_count;
$$;
