-- Brandeeze proposals: hosted, shareable, signable proposal pages.
-- Same pattern as the other bz_* tables: RLS on, no policies, reached only through SECURITY DEFINER bz_* functions.

create table if not exists public.bz_proposals (
  id          uuid primary key default gen_random_uuid(),
  slug        text not null unique,            -- client-name + unguessable suffix; the secret part of the URL
  client_name text not null,
  status      text not null default 'Draft'
              check (status in ('Draft','Sent','Viewed','Accepted','Rejected')),
  content     jsonb not null default '{}'::jsonb,  -- title, description, logo_path, og_image_path, sections...
  currency    text not null default 'INR' check (currency in ('INR','AED')),
  created_by  uuid references public.bz_users(id),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  sent_at     timestamptz,
  viewed_at   timestamptz,
  signed_at   timestamptz,
  signed_by_name        text,
  signed_by_designation text,
  signature_path        text,                  -- storage path of the signature PNG (private bucket)
  signed_ip             text,
  signed_user_agent     text,
  terms_accepted_at     timestamptz
);

create table if not exists public.bz_proposal_events (
  id          bigserial primary key,
  proposal_id uuid not null references public.bz_proposals(id) on delete cascade,
  event       text not null,                   -- created, updated, sent, viewed, signed, rejected, link_copied
  meta        jsonb not null default '{}'::jsonb,
  at          timestamptz not null default now()
);

create index if not exists bz_proposal_events_pid on public.bz_proposal_events(proposal_id, at);

alter table public.bz_proposals enable row level security;
alter table public.bz_proposal_events enable row level security;

-- Admin / sales create and edit proposals. Anyone with the link can view (no login).
create or replace function public.bz_proposal_list(p_tok text)
returns json language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare u bz_users := bz_auth(p_tok, array['admin','sales','marketing']);
begin
  return coalesce((select json_agg(x order by x.created_at desc) from (
    select id, slug, client_name, status, currency, created_at, updated_at, sent_at, viewed_at,
           signed_at, signed_by_name, content->>'title' as title
    from bz_proposals) x), '[]'::json);
end $$;

create or replace function public.bz_proposal_save(p_tok text, p_id uuid, p_client text, p_currency text, p_content jsonb)
returns json language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare u bz_users := bz_auth(p_tok, array['admin','sales']); r bz_proposals; v_slug text; begin
  if coalesce(trim(p_client),'') = '' then raise exception 'NAME_REQUIRED'; end if;
  if p_id is null then
    v_slug := regexp_replace(lower(p_client), '[^a-z0-9]+', '-', 'g');
    v_slug := trim(both '-' from v_slug) || '-' || substr(replace(gen_random_uuid()::text,'-',''), 1, 10);
    insert into bz_proposals (slug, client_name, currency, content, created_by)
      values (v_slug, trim(p_client), coalesce(p_currency,'INR'), coalesce(p_content,'{}'::jsonb), u.id)
      returning * into r;
    insert into bz_proposal_events (proposal_id, event, meta) values (r.id, 'created', json_build_object('by', u.username)::jsonb);
  else
    select * into r from bz_proposals where id = p_id for update;
    if r.id is null then raise exception 'NOT_FOUND'; end if;
    if r.signed_at is not null then raise exception 'ALREADY_SIGNED'; end if;   -- signed proposals are read-only
    update bz_proposals set client_name = trim(p_client), currency = coalesce(p_currency, currency),
      content = coalesce(p_content, content), updated_at = now()
      where id = p_id returning * into r;
    insert into bz_proposal_events (proposal_id, event, meta) values (r.id, 'updated', json_build_object('by', u.username)::jsonb);
  end if;
  return json_build_object('id', r.id, 'slug', r.slug, 'status', r.status);
end $$;

-- Admin marks as sent (shared with the client) or rejected.
create or replace function public.bz_proposal_status(p_tok text, p_id uuid, p_status text)
returns json language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare u bz_users := bz_auth(p_tok, array['admin','sales']); r bz_proposals; begin
  if p_status not in ('Draft','Sent','Rejected') then raise exception 'BAD_STATUS'; end if;
  select * into r from bz_proposals where id = p_id for update;
  if r.id is null then raise exception 'NOT_FOUND'; end if;
  if r.signed_at is not null then raise exception 'ALREADY_SIGNED'; end if;
  update bz_proposals set status = p_status, sent_at = case when p_status='Sent' then coalesce(sent_at, now()) else sent_at end, updated_at = now()
    where id = p_id returning * into r;
  insert into bz_proposal_events (proposal_id, event, meta) values (r.id, lower(p_status), json_build_object('by', u.username)::jsonb);
  return json_build_object('id', r.id, 'status', r.status);
end $$;

-- Public read by unguessable slug. Records the first view and moves Sent -> Viewed.
create or replace function public.bz_proposal_public(p_slug text)
returns json language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare r bz_proposals; begin
  select * into r from bz_proposals where slug = p_slug;
  if r.id is null or r.status = 'Draft' then return null; end if;       -- drafts are never public
  if r.viewed_at is null then
    update bz_proposals set viewed_at = now(), status = case when status = 'Sent' then 'Viewed' else status end where id = r.id;
  end if;
  insert into bz_proposal_events (proposal_id, event) values (r.id, 'page_view');
  return json_build_object('slug', r.slug, 'client_name', r.client_name, 'status', r.status,
    'currency', r.currency, 'content', r.content, 'signed_at', r.signed_at, 'signed_by_name', r.signed_by_name);
end $$;

-- Client signs. Locks the proposal and stores the approval record.
create or replace function public.bz_proposal_sign(p_slug text, p_name text, p_designation text, p_signature_path text,
  p_accept_terms boolean, p_ip text, p_user_agent text)
returns json language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare r bz_proposals; begin
  if not coalesce(p_accept_terms, false) then raise exception 'TERMS_REQUIRED'; end if;
  if coalesce(trim(p_name),'') = '' then raise exception 'NAME_REQUIRED'; end if;
  if coalesce(p_signature_path,'') = '' then raise exception 'SIGNATURE_REQUIRED'; end if;
  select * into r from bz_proposals where slug = p_slug for update;
  if r.id is null or r.status in ('Draft','Rejected') then raise exception 'NOT_FOUND'; end if;
  if r.signed_at is not null then raise exception 'ALREADY_SIGNED'; end if;
  update bz_proposals set status = 'Accepted', signed_at = now(), signed_by_name = trim(p_name),
      signed_by_designation = nullif(trim(coalesce(p_designation,'')), ''), signature_path = p_signature_path,
      signed_ip = p_ip, signed_user_agent = left(p_user_agent, 300), terms_accepted_at = now(), updated_at = now()
    where id = r.id returning * into r;
  insert into bz_proposal_events (proposal_id, event, meta) values (r.id, 'signed', json_build_object('name', r.signed_by_name)::jsonb);
  return json_build_object('status', r.status, 'signed_at', r.signed_at);
end $$;

-- Admin view of one proposal, including approval details.
create or replace function public.bz_proposal_get(p_tok text, p_id uuid)
returns json language plpgsql security definer set search_path to 'public', 'extensions' as $$
declare u bz_users := bz_auth(p_tok, array['admin','sales','marketing']); begin
  return (select json_build_object('id', p.id, 'slug', p.slug, 'client_name', p.client_name, 'status', p.status,
      'currency', p.currency, 'content', p.content, 'created_at', p.created_at, 'updated_at', p.updated_at,
      'sent_at', p.sent_at, 'viewed_at', p.viewed_at, 'signed_at', p.signed_at, 'signed_by_name', p.signed_by_name,
      'signed_by_designation', p.signed_by_designation, 'signature_path', p.signature_path, 'signed_ip', p.signed_ip,
      'terms_accepted_at', p.terms_accepted_at,
      'events', coalesce((select json_agg(e order by e.at) from bz_proposal_events e where e.proposal_id = p.id), '[]'::json))
    from bz_proposals p where p.id = p_id);
end $$;

revoke all on function public.bz_proposal_list(text) from public, anon;
revoke all on function public.bz_proposal_save(text, uuid, text, text, jsonb) from public, anon;
revoke all on function public.bz_proposal_status(text, uuid, text) from public, anon;
revoke all on function public.bz_proposal_get(text, uuid) from public, anon;
grant execute on function public.bz_proposal_public(text) to anon, authenticated;
grant execute on function public.bz_proposal_sign(text, text, text, text, boolean, text, text) to anon, authenticated;
