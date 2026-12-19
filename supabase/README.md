# Brandeeze backend (Supabase project ojshkwpvkzrkiwannqkk)

Same design as the Liveeze admin (lz_*), with its own bz_* tables and functions.

- Tables: bz_events, bz_users, bz_sessions, bz_enquiries, bz_enquiry_log, bz_orders, bz_payments, bz_order_log,
  bz_accounts, bz_ad_spend, bz_settings. RLS on, no policies: reached only through SECURITY DEFINER bz_* functions.
- Functions: created on 2026-12-19 as copies of the live lz_* functions (pg_get_functiondef with lz_ -> bz_),
  then bz_web_enquiry replaced to also save the chosen services (service) and company (meta.company).
  To see a definition: select pg_get_functiondef('bz_overview'::regproc);
- Logins are our own (bz_users, bcrypt, 30-day tokens). First visit to /admin creates the owner account.
- Public site: assets/bz-track.js -> bz_track (visitors), contact form -> bz_web_enquiry (CRM).
- Keywords: edge function bz-gsc (functions/bz-gsc), uses the shared GSC_SERVICE_ACCOUNT secret; optional BZ_GSC_SITE.
