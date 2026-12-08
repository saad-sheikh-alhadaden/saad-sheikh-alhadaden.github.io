create extension if not exists pg_cron;

create table saad_invoicing.temporary_invoice_links (
  share_id uuid primary key,
  request_id uuid not null unique,
  payload text not null check (length(payload) between 45 and 131072),
  expires_at timestamptz not null default (now() + interval '7 days')
);
alter table saad_invoicing.temporary_invoice_links enable row level security;
revoke all on saad_invoicing.temporary_invoice_links from public, anon, authenticated;
create index temporary_invoice_links_expires on saad_invoicing.temporary_invoice_links(expires_at);

create function public.saad_create_invoice_link(p_request_id uuid, p_serial bigint, p_share_id uuid, p_payload text)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  if p_request_id is null or p_serial is null or p_share_id is null
    or p_payload is null or length(p_payload) not between 45 and 131072 then
    return false;
  end if;
  if not exists (
    select 1 from saad_invoicing.invoice_serials
    where request_id = p_request_id and serial = p_serial
      and issued_at >= now() - interval '24 hours'
  ) then return false; end if;
  insert into saad_invoicing.temporary_invoice_links (share_id,request_id,payload)
    values (p_share_id,p_request_id,p_payload) on conflict (request_id) do nothing;
  return exists (
    select 1 from saad_invoicing.temporary_invoice_links
    where request_id = p_request_id and share_id = p_share_id and expires_at > now()
  );
end; $$;
revoke all on function public.saad_create_invoice_link(uuid,bigint,uuid,text) from public, anon, authenticated;
grant execute on function public.saad_create_invoice_link(uuid,bigint,uuid,text) to service_role;

create function public.saad_read_invoice_link(p_share_id uuid)
returns text language sql stable security definer set search_path = '' as $$
  select payload from saad_invoicing.temporary_invoice_links
  where share_id = p_share_id and expires_at > now()
$$;
revoke all on function public.saad_read_invoice_link(uuid) from public, anon, authenticated;
grant execute on function public.saad_read_invoice_link(uuid) to service_role;

select cron.schedule('saad-expire-invoice-links', '17 * * * *',
  'delete from saad_invoicing.temporary_invoice_links where expires_at <= now()');
