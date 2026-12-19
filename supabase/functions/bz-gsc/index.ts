// Supabase Edge Function "bz-gsc": Google Search Console keywords for the brandeeze.com admin (/admin).
// Auth: BRANDEEZE admin session token checked with bz_me (verify_jwt is OFF on purpose; same design as lz-gsc).
// Secrets: GSC_SERVICE_ACCOUNT (shared), optional BZ_GSC_SITE. Without it, tries sc-domain:brandeeze.com then https://brandeeze.com/.
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...CORS, "Content-Type": "application/json" } });
const b64u = (u: Uint8Array) => btoa(String.fromCharCode(...u)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
async function token(sa: { client_email: string; private_key: string }) {
  const now = Math.floor(Date.now() / 1000);
  const enc = (o: unknown) => b64u(new TextEncoder().encode(JSON.stringify(o)));
  const unsigned = enc({ alg: "RS256", typ: "JWT" }) + "." + enc({ iss: sa.client_email, scope: "https://www.googleapis.com/auth/webmasters.readonly", aud: "https://oauth2.googleapis.com/token", iat: now, exp: now + 3600 });
  const pem = sa.private_key.replace(/-----[^-]+-----/g, "").replace(/\s+/g, "");
  const der = Uint8Array.from(atob(pem), (c) => c.charCodeAt(0));
  const key = await crypto.subtle.importKey("pkcs8", der, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const sig = new Uint8Array(await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(unsigned)));
  const r = await fetch("https://oauth2.googleapis.com/token", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: "grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Ajwt-bearer&assertion=" + unsigned + "." + b64u(sig) });
  const j = await r.json();
  if (!j.access_token) throw new Error("Google sign-in failed: " + JSON.stringify(j).slice(0, 200));
  return j.access_token as string;
}
Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  try {
    const { token: tok, from, to } = await req.json();
    const SUPA = Deno.env.get("SUPABASE_URL")!, ANON = Deno.env.get("SUPABASE_ANON_KEY")!;
    const me = await fetch(SUPA + "/rest/v1/rpc/bz_me", { method: "POST", headers: { apikey: ANON, Authorization: "Bearer " + ANON, "Content-Type": "application/json" },
      body: JSON.stringify({ p_tok: tok || "" }) });
    if (!me.ok) return json({ error: "Session expired. Please sign in again." }, 401);
    const raw = Deno.env.get("GSC_SERVICE_ACCOUNT") || "";
    if (!raw) return json({ setup: true });
    const sa = JSON.parse(raw);
    const tk = await token(sa);
    const fixed = Deno.env.get("BZ_GSC_SITE");
    const props = fixed ? [fixed] : ["sc-domain:brandeeze.com", "https://brandeeze.com/", "https://www.brandeeze.com/"];
    let lastErr = "";
    for (const prop of props) {
      const q = async (dims: string[], rowLimit: number) => {
        const r = await fetch("https://www.googleapis.com/webmasters/v3/sites/" + encodeURIComponent(prop) + "/searchAnalytics/query", {
          method: "POST", headers: { Authorization: "Bearer " + tk, "Content-Type": "application/json" },
          body: JSON.stringify({ startDate: from, endDate: to, dimensions: dims, rowLimit }) });
        const j = await r.json();
        if (j.error) throw new Error(j.error.message || "Search Console error");
        return j.rows || [];
      };
      try {
        const [queries, pages, qp, countries, devices, dates] = await Promise.all([q(["query"], 100), q(["page"], 100), q(["query", "page"], 150), q(["country"], 15), q(["device"], 5), q(["date"], 400)]);
        return json({ queries, pages, qp, countries, devices, dates, property: prop, account: sa.client_email });
      } catch (e) { lastErr = String((e as Error).message || e); }
    }
    return json({ error: lastErr, needs_access: true, account: sa.client_email }, 200);
  } catch (e) { return json({ error: String((e as Error).message || e) }, 500); }
});

