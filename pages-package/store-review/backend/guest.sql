-- Add public browser ratings without changing existing invitations or reviews.
create table saad_review_private.guest_review_windows (
  slot integer primary key check (slot between 0 and 143),
  bucket bigint not null, total integer not null check (total between 1 and 150)
);
alter table saad_review_private.guest_review_windows enable row level security;
revoke all on saad_review_private.guest_review_windows from public, anon, authenticated;

create function public.saad_reviews_guest_dispatch(op text, args jsonb default '{}'::jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  tok text; h text; ck text; k bytea; val integer; msg text; shared boolean;
  rev saad_review_private.reviews; window_id bigint; allocated integer;
begin
  if session_user not in ('postgres','supabase_admin') and
     coalesce(nullif(current_setting('request.jwt.claims', true),'')::jsonb->>'role','') <> 'service_role' then
    raise exception 'forbidden' using errcode='42501';
  end if;
  if op not in ('guest_read','guest_save') then return '{"error":"unsupported_action"}'::jsonb; end if;
  tok := coalesce(args->>'token','');
  if tok !~ '^[a-f0-9]{64}$' then return '{"error":"invalid_link"}'::jsonb; end if;
  h := encode(extensions.digest(convert_to('guest-review:'||tok,'UTF8'),'sha256'),'hex');
  if op = 'guest_read' then
    select * into rev from saad_review_private.reviews where token_hash=h;
  else
    if coalesce(args->>'rating','') !~ '^[1-5]$' then return '{"error":"invalid_rating"}'::jsonb; end if;
    val := (args->>'rating')::int;
    msg := btrim(coalesce(args->>'comment',''));
    if char_length(msg)>600 then return '{"error":"invalid_comment"}'::jsonb; end if;
    shared := (args->>'share_comment' = 'true' and msg<>'') is true;
    perform pg_advisory_xact_lock(hashtextextended(h,213014));
    if not exists(select 1 from saad_review_private.reviews where token_hash=h) then
      window_id := floor(extract(epoch from statement_timestamp())/600)::bigint;
      insert into saad_review_private.guest_review_windows as w(slot,bucket,total)
        values((window_id%144)::integer,window_id,1)
        on conflict(slot) do update set
          bucket=excluded.bucket, total=case when w.bucket=excluded.bucket then w.total+1 else 1 end
          where w.bucket<excluded.bucket or (w.bucket=excluded.bucket and w.total<150)
        returning total into allocated;
      if allocated is null then return '{"error":"rate_limited"}'::jsonb; end if;
      select key into k from saad_review_private.secret where id;
      ck := encode(extensions.hmac(convert_to('guest-review-key:'||tok,'UTF8'),k,'sha256'),'hex');
      insert into saad_review_private.reviews(customer_key,token_hash,rating,comment,share_comment,updated_at)
        values(ck,h,val,msg,shared,now())
        returning * into rev;
    else
      update saad_review_private.reviews
        set published_comment=(published_comment and share_comment and shared and comment=msg and rating=val),
            rating=val,comment=msg,share_comment=shared,updated_at=now()
        where token_hash=h returning * into rev;
    end if;
  end if;
  return jsonb_build_object('rating',rev.rating,'comment',coalesce(rev.comment,''),'share_comment',coalesce(rev.share_comment,false));
end $$;
revoke all on function public.saad_reviews_guest_dispatch(text,jsonb) from public,anon,authenticated;
grant execute on function public.saad_reviews_guest_dispatch(text,jsonb) to service_role;
