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
- Skilleaze HQ link (20 Dec 2026, same as Liveeze): HQ's Puttur team adds BRANDEEZE orders/enquiries in HQ; HQ's edge function
  liveeze-sync copies them here with bz_hq_sync (ids HQ-<id>, source "Skilleaze Puttur") as the website admin account hq-bridge,
  pushes the Puttur team list to bz_settings.puttur_staff (bz_hq_staff), and reads the Puttur office ad spend back (bz_hq_ads).
  Ad expenses have an Office (Brandeeze / Puttur office) and, for Puttur office, a Sales agent (bz_ad_spend.office/agent/agent_name).
