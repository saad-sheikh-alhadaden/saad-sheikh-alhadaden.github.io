create schema if not exists saad_review_private;
revoke all on schema saad_review_private from public, anon, authenticated;
create table if not exists saad_review_private.secret (id boolean primary key default true check(id), key bytea not null);
insert into saad_review_private.secret (key) values (extensions.gen_random_bytes(32)) on conflict do nothing;
create table if not exists saad_review_private.reviews (
  customer_key text primary key check (length(customer_key)=64),
  token_hash text not null unique check (length(token_hash)=64),
  created_at timestamptz not null default now(), updated_at timestamptz,
  rating smallint check (rating between 1 and 5),
  comment text not null default '' check (char_length(comment)<=600),
  share_comment boolean not null default false,
  published_comment boolean not null default false
);
alter table saad_review_private.secret enable row level security;
alter table saad_review_private.reviews enable row level security;
revoke all on all tables in schema saad_review_private from public, anon, authenticated;
create or replace function public.saad_reviews_dispatch(op text, args jsonb default '{}'::jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  phone text; ck text; tok text; h text; rev saad_review_private.reviews;
  val int; msg text; shared boolean; k bytea; result jsonb;
  today date; supplied text; issued text; previous_code text;
begin
  if session_user not in ('postgres','supabase_admin') and coalesce(nullif(current_setting('request.jwt.claims', true),'')::jsonb->>'role','') <> 'service_role' then
    raise exception 'forbidden' using errcode='42501';
  end if;
  if op = 'stats' then
    return jsonb_build_object(
      'count', (select count(*) from saad_review_private.reviews where rating is not null),
      'average', (select round(avg(rating),1) from saad_review_private.reviews),
      'comments', coalesce((select jsonb_agg(jsonb_build_object('rating',q.rating,'comment',q.comment) order by q.updated_at desc) from
        (select rating,comment,updated_at from saad_review_private.reviews where published_comment and share_comment and rating is not null and comment<>'' order by updated_at desc limit 3) q), '[]'::jsonb));
  elsif op in ('admin_invite','verify_code') then
    phone := coalesce(args->>'phone','');
    if phone !~ '^[1-9][0-9]{7,14}$' then
      if op = 'verify_code' then return '{"error":"invalid_code"}'::jsonb; end if;
      return '{"error":"invalid_phone"}'::jsonb;
    end if;
    select key into k from saad_review_private.secret where id;
    ck := encode(extensions.hmac(convert_to('customer:' || phone,'UTF8'),k,'sha256'),'hex');
    tok := encode(extensions.hmac(convert_to('invite:' || phone,'UTF8'),k,'sha256'),'hex');
    h := encode(extensions.digest(convert_to(tok,'UTF8'),'sha256'),'hex');
    today := (now() at time zone 'UTC')::date;
    issued := upper(substr(encode(extensions.hmac(convert_to('daily-code:' || phone || ':' || to_char(today,'YYYY-MM-DD'),'UTF8'),k,'sha256'),'hex'),1,12));
    if op = 'admin_invite' then
      insert into saad_review_private.reviews(customer_key,token_hash) values(ck,h) on conflict(customer_key) do nothing;
      return jsonb_build_object('token',tok,'code',issued);
    end if;
    supplied := coalesce(args->>'code','');
    previous_code := upper(substr(encode(extensions.hmac(convert_to('daily-code:' || phone || ':' || to_char(today-1,'YYYY-MM-DD'),'UTF8'),k,'sha256'),'hex'),1,12));
    if supplied !~ '^[A-F0-9]{12}$' or supplied not in (issued, previous_code)
       or not exists(select 1 from saad_review_private.reviews where customer_key=ck and token_hash=h) then
      return '{"error":"invalid_code"}'::jsonb;
    end if;
    return jsonb_build_object('token',tok);
  elsif op in ('read','save') then
    tok := coalesce(args->>'token','');
    if tok !~ '^[a-f0-9]{64}$' then return '{"error":"invalid_link"}'::jsonb; end if;
    h := encode(extensions.digest(convert_to(tok,'UTF8'),'sha256'),'hex');
    if op = 'save' then
      if coalesce(args->>'rating','') !~ '^[1-5]$' then return '{"error":"invalid_rating"}'::jsonb; end if;
      val := (args->>'rating')::int;
      msg := btrim(coalesce(args->>'comment',''));
      if char_length(msg)>600 then return '{"error":"invalid_comment"}'::jsonb; end if;
      shared := (args->>'share_comment' = 'true' and msg<>'') is true;
      update saad_review_private.reviews set published_comment=(published_comment and share_comment and shared and comment=msg and rating=val),
        rating=val, comment=msg, share_comment=shared, updated_at=now() where token_hash=h returning * into rev;
    else
      select * into rev from saad_review_private.reviews where token_hash=h;
    end if;
    if rev.customer_key is null then return '{"error":"invalid_link"}'::jsonb; end if;
    return jsonb_build_object('rating',rev.rating,'comment',rev.comment,'share_comment',rev.share_comment);
  elsif op = 'admin_feedback' then
    select coalesce(jsonb_agg(jsonb_build_object('id',q.customer_key,'rating',q.rating,'comment',q.comment,'share_comment',q.share_comment,'published_comment',q.published_comment,'updated_at',q.updated_at) order by q.updated_at desc),'[]'::jsonb)
    into result from (select customer_key,rating,comment,share_comment,published_comment,updated_at from saad_review_private.reviews where rating is not null order by updated_at desc limit 100) q;
    return result;
  elsif op = 'admin_moderate' then
    if coalesce(args->>'id','') !~ '^[a-f0-9]{64}$' then return '{"error":"not_found"}'::jsonb; end if;
    update saad_review_private.reviews set published_comment= ((args->>'publish'='true') is true and share_comment and comment<>'')
      where customer_key=args->>'id' and rating is not null and to_jsonb(updated_at)#>>'{}' = args->>'updated_at' returning * into rev;
    if rev.customer_key is null then return '{"error":"not_found"}'::jsonb; end if;
    return jsonb_build_object('published_comment',rev.published_comment);
  end if;
  return '{"error":"unsupported_action"}'::jsonb;
end $$;
revoke all on function public.saad_reviews_dispatch(text,jsonb) from public,anon,authenticated;
grant execute on function public.saad_reviews_dispatch(text,jsonb) to service_role;
