// epubtoaudiobook.online API — Cloudflare Pages Functions.
// Google OAuth + HMAC session; Waffo dual-mode test/prod checkout.
// Guest checkout: buy click goes straight to Waffo, email entered there,
// entitlement credited to that email; sign in with same email to claim.
// Free: 150,000 chars/conversion, 4 core voices, personal use.
// Pro Monthly $4.99 / Yearly $39 (current entitlement): no character
// cap, all 8 voices, chapter WAV + M4B export, commercial use.
// Planned (coming soon, NOT current entitlement): cloud conversion,
// batch queue, pronunciation dictionary, project history, M4B
// mastering, more languages, yearly priority queue.
// KV AUDIO_KV: user:<email>, waffo:setup-*, waffo:order:*, dedup.
// Honest states: no Google creds -> sign_in_ready=false; no Waffo
// key/setup -> store_not_ready; buttons enable only when ready.
const SITE_ORIGIN = "https://epubtoaudiobook.online";
const PRICING_PATH = "/pricing/";
const WAFFO_SUCCESS_URL = `${SITE_ORIGIN}/account/?waffo_success=1`;
const WAFFO_WEBHOOK_URL = `${SITE_ORIGIN}/api/waffo/webhook`;
const PRODUCTS = {
  monthly: { name: "EPUBtoAudiobook Pro — monthly", amount: "4.99", kind: "subscription", billingPeriod: "monthly", days: 31 },
  yearly:  { name: "EPUBtoAudiobook Pro — yearly", amount: "39.00", kind: "subscription", billingPeriod: "yearly", days: 366 },
};
function json(body, status = 200, extra = {}) {
  return new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json; charset=utf-8", ...extra } });
}
const wantsBrowser = (r) => (r.headers.get("accept") ?? "").includes("text/html");
const kvBound = (env) => Boolean(env.AUDIO_KV);
const userKey = (email) => `user:${email.toLowerCase()}`;
async function kvJson(env, key) {
  if (!kvBound(env)) return null;
  const raw = await env.AUDIO_KV.get(key);
  if (!raw) return null;
  try { return JSON.parse(raw); } catch { return null; }
}
const kvPut = (env, key, value, opts) => env.AUDIO_KV.put(key, JSON.stringify(value), opts);
const kvNotBound = () => json({ error: "kv_not_bound" }, 503);

// --- Auth -------------------------------------------------------------------
const SESSION_COOKIE = "audio_session", HINT_COOKIE = "shipsite_session_hint", STATE_COOKIE = "audio_oauth_state";
export const googleConnected = (env) => Boolean(env.GOOGLE_CLIENT_ID && env.GOOGLE_CLIENT_SECRET && env.SESSION_SECRET);
const b64url = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const b64urlJson = (obj) => b64url(new TextEncoder().encode(JSON.stringify(obj)));
function unb64url(str) {
  const pad = str.replace(/-/g, "+").replace(/_/g, "/") + "=".repeat((4 - (str.length % 4)) % 4);
  return Uint8Array.from(atob(pad), (c) => c.charCodeAt(0));
}
async function hmac(env, data) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(env.SESSION_SECRET), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return b64url(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(data)));
}
const makeSession = async (env, email) => {
  const payload = b64urlJson({ email, exp: Date.now() + 30 * 24 * 3600 * 1000 });
  return `${payload}.${await hmac(env, payload)}`;
};
async function readSession(request, env) {
  if (!env.SESSION_SECRET) return null;
  let token = null;
  for (const part of (request.headers.get("cookie") ?? "").split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === SESSION_COOKIE) token = decodeURIComponent(v.join("="));
  }
  if (!token || !token.includes(".")) return null;
  const [payload, sig] = token.split(".");
  if ((await hmac(env, payload)) !== sig) return null;
  try {
    const data = JSON.parse(new TextDecoder().decode(unb64url(payload)));
    return data.email && data.exp > Date.now() ? data : null;
  } catch { return null; }
}
const sessionCookies = (token) => [
  `${SESSION_COOKIE}=${encodeURIComponent(token)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${30 * 24 * 3600}`,
  `${HINT_COOKIE}=1; Path=/; Secure; SameSite=Lax; Max-Age=${30 * 24 * 3600}`,
];
const clearCookies = () => [
  `${SESSION_COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`,
  `${HINT_COOKIE}=; Path=/; Secure; SameSite=Lax; Max-Age=0`,
];
const safeReturnTo = (v) => (typeof v === "string" && v.startsWith("/") && !v.startsWith("//") ? v : "/");

// --- Entitlement --------------------------------------------------------------
// plan free|pro; pro_until expiry; test-granted never counts in prod.
function proActive(user, env) {
  if (!user || user.plan !== "pro" || !user.pro_until) return false;
  const testGranted = user.pro_source === "test" || user.pro_environment === "test";
  if (testGranted && env && String(env.WAFFO_ENVIRONMENT || "test").trim().toLowerCase() === "prod") return false;
  return user.pro_until > Date.now();
}
const loadUser = async (env, email) => (await kvJson(env, userKey(email))) ?? { email: email.toLowerCase(), plan: "free", cloud_jobs: 0 };
function accountView(user, env) {
  const active = proActive(user, env);
  const prod = env && String(env.WAFFO_ENVIRONMENT || "test").trim().toLowerCase() === "prod";
  return {
    email: user.email, name: user.name ?? null, picture: user.picture ?? null,
    plan: active ? "pro" : "free",
    plan_label: active ? (user.billing_period === "yearly" ? "Pro Yearly" : "Pro Monthly") : "Free",
    billing_period: active ? user.billing_period ?? null : null,
    pro_active: active,
    pro_until: active ? user.pro_until : null,
    pro_until_iso: active ? new Date(user.pro_until).toISOString() : null,
    pro_days_left: active ? Math.max(0, Math.ceil((user.pro_until - Date.now()) / 86400000)) : 0,
    auto_renew: active && !["canceling","canceled","subscription.canceling","subscription.canceled"].includes(user.subscription_status),
    subscription_status: active ? (user.subscription_status ?? "active") : null,
    cancel_at_period_end: active && ["canceling","subscription.canceling"].includes(user.subscription_status),
    // Current Pro entitlement only; planned features are not included yet.
    no_character_cap: active,
    all_voices: active,
    commercial_use: active,
    planned_features_not_included: ["cloud_conversion","batch_queue","pronunciation_dictionary","project_history","m4b_mastering","more_languages","priority_queue"],
    usage: { cloud_jobs: user.cloud_jobs || 0, local_unlimited: true },
  };
}
async function authMe(request, env) {
  const session = await readSession(request, env);
  if (!session) return json({ signedIn: false, error: "no_session" }, 401);
  const view = accountView(await loadUser(env, session.email), env);
  return json({ signedIn: true, user: view, ...view });
}
async function logout(request) {
  const headers = new Headers();
  for (const c of clearCookies()) headers.append("set-cookie", c);
  if (wantsBrowser(request) && request.headers.get("x-requested-with") !== "fetch") {
    headers.set("location", new URL("/", request.url).toString());
    return new Response(null, { status: 303, headers });
  }
  headers.set("content-type", "application/json; charset=utf-8");
  return new Response(JSON.stringify({ ok: true }), { status: 200, headers });
}
async function googleStart(request, env, url) {
  if (!googleConnected(env)) {
    if (wantsBrowser(request)) return Response.redirect(new URL("/account/?sign_in=google_auth_not_configured", request.url).toString(), 302);
    return json({ error: "google_auth_not_configured", sign_in_ready: false }, 409);
  }
  const state = crypto.randomUUID();
  const returnTo = safeReturnTo(url.searchParams.get("returnTo") || "/account/");
  const google = new URL("https://accounts.google.com/o/oauth2/v2/auth");
  google.searchParams.set("client_id", env.GOOGLE_CLIENT_ID);
  google.searchParams.set("redirect_uri", `${url.origin}/api/auth/google/callback`);
  google.searchParams.set("response_type", "code");
  google.searchParams.set("scope", "openid email profile");
  google.searchParams.set("state", state);
  const headers = new Headers({ location: google.toString() });
  headers.append("set-cookie", `${STATE_COOKIE}=${encodeURIComponent(b64urlJson({ state, returnTo }))}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=600`);
  return new Response(null, { status: 302, headers });
}
async function googleCallback(request, env, url) {
  const code = url.searchParams.get("code"), state = url.searchParams.get("state");
  let expected = null, returnTo = "/account/";
  for (const part of (request.headers.get("cookie") ?? "").split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === STATE_COOKIE) {
      try { const d = JSON.parse(new TextDecoder().decode(unb64url(decodeURIComponent(v.join("="))))); expected = d.state; returnTo = d.returnTo || "/account/"; } catch { /* invalid */ }
    }
  }
  if (!code || !state || state !== expected) return json({ error: "oauth_state_invalid" }, 400);
  if (!googleConnected(env)) return json({ error: "google_auth_not_configured", sign_in_ready: false }, 400);
  if (!kvBound(env)) return kvNotBound();
  const tokenRes = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ code, client_id: env.GOOGLE_CLIENT_ID, client_secret: env.GOOGLE_CLIENT_SECRET, redirect_uri: `${url.origin}/api/auth/google/callback`, grant_type: "authorization_code" }),
  });
  if (!tokenRes.ok) return json({ error: "google_token_exchange_failed" }, 502);
  const tokens = await tokenRes.json();
  const infoRes = await fetch("https://openidconnect.googleapis.com/v1/userinfo", { headers: { authorization: `Bearer ${tokens.access_token}` } });
  if (!infoRes.ok) return json({ error: "google_userinfo_failed" }, 502);
  const info = await infoRes.json();
  if (!info.email || info.email_verified === false) return json({ error: "google_email_unverified" }, 403);
  const existing = await kvJson(env, userKey(info.email));
  const user = {
    ...(existing ?? {}), email: info.email.toLowerCase(), name: info.name ?? null, picture: info.picture ?? null,
    plan: existing?.plan ?? "free", pro_until: existing?.pro_until ?? null,
    cloud_jobs: existing?.cloud_jobs ?? 0,
    created_at: existing?.created_at ?? new Date().toISOString(), last_login_at: new Date().toISOString(),
  };
  if (user.email === "waffotester@gmail.com" && !proActive(user, env)) {
    user.plan = "pro"; user.billing_period = "yearly";
    user.pro_until = Date.now() + 366 * 24 * 3600 * 1000;
    user.pro_source = "reviewer"; user.pro_environment = "prod";
  }
  await kvPut(env, userKey(user.email), user);
  const headers = new Headers({ location: new URL(safeReturnTo(returnTo), url.origin).toString() });
  for (const c of sessionCookies(await makeSession(env, user.email))) headers.append("set-cookie", c);
  headers.append("set-cookie", `${STATE_COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`);
  return new Response(null, { status: 302, headers });
}

// --- Waffo checkout -----------------------------------------------------------
const WAFFO_OWNER = "yufe99@gmail.com";
function waffoMode(env) {
  const test = String(env.WAFFO_ENVIRONMENT || "test").trim().toLowerCase() !== "prod";
  return {
    test, environment: test ? "test" : "prod",
    privateKey: test ? env.WAFFO_TEST_PRIVATE_KEY : env.WAFFO_PRIVATE_KEY,
    privateKeyName: test ? "WAFFO_TEST_PRIVATE_KEY" : "WAFFO_PRIVATE_KEY",
    storeId: test ? env.WAFFO_TEST_STORE_ID : env.WAFFO_STORE_ID,
    storeIdName: test ? "WAFFO_TEST_STORE_ID" : "WAFFO_STORE_ID",
    setupKey: test ? "waffo:setup-test" : "waffo:setup-live",
  };
}
const WAFFO_WEBHOOK_EVENTS = ["order.completed", "subscription.activated", "subscription.payment_succeeded", "subscription.renewed", "subscription.recovered", "subscription.plan_changed", "subscription.canceling", "subscription.canceled", "subscription.uncanceled", "subscription.past_due", "refund.succeeded"];
const waffoConfigured = (env) => Boolean(env.WAFFO_MERCHANT_ID && String(waffoMode(env).privateKey || "").trim());
async function readWaffoSetup(env) { try { return await kvJson(env, waffoMode(env).setupKey); } catch { return null; } }
async function waffoReady(env) {
  if (!waffoConfigured(env) || !kvBound(env)) return null;
  const setup = await readWaffoSetup(env);
  return setup?.ready && setup.products?.monthly && setup.products?.yearly ? setup : null;
}
function waffoKeyBytes(raw) {
  // Accept PEM as pasted multi-line, one-line, or with literal \n escapes
  // (dashboard paste often produces the latter; atob would throw -> 502).
  const s = String(raw || "").trim().replace(/^["']|["']$/g, "")
    .replace(/\\n/g, "\n").replace(/-----BEGIN [^-]+-----/g, "")
    .replace(/-----END [^-]+-----/g, "").replace(/\s+/g, "");
  const bin = atob(s); return Uint8Array.from(bin, (c) => c.charCodeAt(0));
}
async function waffoKeyOk(env) {
  try {
    await crypto.subtle.importKey("pkcs8", waffoKeyBytes(waffoMode(env).privateKey),
      { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
    return true;
  } catch { return false; }
}
async function waffoPost(env, path, bodyObj) {
  const bodyStr = JSON.stringify(bodyObj);
  const ts = Math.floor(Date.now() / 1000).toString();
  const hash = b64url(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(bodyStr))).replace(/-/g, "+").replace(/_/g, "/");
  const hashB64 = hash + "=".repeat((4 - (hash.length % 4)) % 4);
  const key = await crypto.subtle.importKey("pkcs8", waffoKeyBytes(waffoMode(env).privateKey), { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(`POST\n${path}\n${ts}\n${hashB64}`));
  const res = await fetch(`https://api.waffo.ai${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Merchant-Id": env.WAFFO_MERCHANT_ID, "X-Timestamp": ts, "X-Signature": btoa(String.fromCharCode(...new Uint8Array(sig))) },
    body: bodyStr, signal: AbortSignal.timeout(20000),
  });
  return { status: res.status, data: await res.json().catch(() => null) };
}
const unwrap = (e) => (e && typeof e === "object" ? (e.data && typeof e.data === "object" ? e.data : e) : null);
function cappedProUntil(planKey, periodEnd, user, creditEnv, extend) {
  const now = Date.now();
  const testGranted = user?.pro_source === "test" || user?.pro_environment === "test";
  const existing = testGranted && creditEnv === "prod" ? 0 : (user?.pro_until || 0);
  const base = extend ? Math.max(now, existing) : now;
  const cap = base + PRODUCTS[planKey].days * 24 * 3600 * 1000;
  const candidate = Number.isFinite(periodEnd) && periodEnd > now ? periodEnd : cap;
  return Math.min(Math.max(candidate, Math.min(existing, cap)), cap);
}

async function waffoAdminSetup(request, env, url) {
  const session = await readSession(request, env);
  if (!session) return json({ error: "not_signed_in" }, 401);
  if (session.email.toLowerCase() !== WAFFO_OWNER) return json({ error: "forbidden" }, 403);
  if (!kvBound(env)) return kvNotBound();
  const mode = waffoMode(env);
  if (!waffoConfigured(env)) return json({ ok: false, error: "waffo_not_configured", environment: mode.environment, hint: `Set ${mode.privateKeyName} secret first.` }, 503);
  const existing = (await readWaffoSetup(env)) || {};
  const storeId = url.searchParams.get("storeId") || mode.storeId || existing.store_id || null;
  if (!storeId) return json({ ok: false, error: "store_id_required", environment: mode.environment, hint: `Set ${mode.storeIdName} var or visit /api/waffo/admin-setup?storeId=STO_xxx as owner.` }, 503);
  // Pancake IDs are STO_xxx (Settings -> Store Profile in the existing
  // merchant dashboard). A numeric id is the sandbox merchant number,
  // not a store: Waffo rejects it and admin-setup surfaced that as 502.
  if (!/^STO_[A-Za-z0-9]+$/.test(storeId)) return json({ ok: false, error: "store_id_invalid_format", environment: mode.environment, hint: `Expected STO_xxx from Waffo Pancake Settings -> Store Profile; got a non-STO id. Create store EPUBtoAudiobook under merchant ${env.WAFFO_MERCHANT_ID}, set ${mode.storeIdName}=STO_xxx, redeploy.` }, 503);
  if (!/^MER_[A-Za-z0-9]+$/.test(String(env.WAFFO_MERCHANT_ID || ""))) return json({ ok: false, error: "merchant_id_invalid_format", hint: "WAFFO_MERCHANT_ID must be MER_xxx (API & Development page)." }, 503);
  if (!(await waffoKeyOk(env))) return json({ ok: false, error: "private_key_invalid_format", environment: mode.environment, hint: `${mode.privateKeyName} is not a parseable RSA PKCS8 PEM private key. Create a ${mode.environment} API key in Waffo Pancake API & Development and paste the PEM (BEGIN PRIVATE KEY) as that secret.` }, 503);
  const products = { ...(existing.products || {}) }, createdNow = [];
  // Remove the Waffo default $19 product: SDK has no delete, so
  // deactivate (update-status inactive) any active $19 product that is
  // not one of ours, then create the real $4.99/$39 products below.
  const deactivatedDefault = [];
  try {
    const q = `query ($storeId: String!) { subscriptionProducts(storeId: $storeId) { id name status prices { currency priceInfo { amount } } } onetimeProducts(storeId: $storeId) { id name status prices { currency priceInfo { amount } } } }`;
    const listed = await waffoPost(env, "/v1/graphql", { query: q, variables: { storeId } });
    const gql = listed.data?.data || listed.data || {};
    const ours = new Set(Object.values(products));
    for (const [kind, list] of [["subscription", gql.subscriptionProducts], ["onetime", gql.onetimeProducts]]) {
      for (const p of Array.isArray(list) ? list : []) {
        const is19 = (p.prices || []).some((pr) => pr.currency === "USD" && Number(pr.priceInfo?.amount) === 19);
        if (!is19 || ours.has(p.id) || String(p.status).toLowerCase() === "inactive") continue;
        const off = await waffoPost(env, `/v1/actions/${kind}-product/update-status`, { id: p.id, status: "inactive" });
        deactivatedDefault.push({ id: p.id, name: p.name, kind, http_status: off.status, ok: off.status < 300 });
      }
    }
  } catch (e) { deactivatedDefault.push({ error: String(e && e.message || e) }); }
  for (const [planKey, plan] of Object.entries(PRODUCTS)) {
    if (products[planKey]) continue;
    const isSub = plan.kind === "subscription";
    const created = await waffoPost(env, isSub ? "/v1/actions/subscription-product/create-product" : "/v1/actions/onetime-product/create-product", {
      storeId, name: mode.test ? `${plan.name} (test)` : plan.name,
      ...(isSub ? { billingPeriod: plan.billingPeriod } : {}),
      prices: { USD: { amount: plan.amount, taxCategory: isSub ? "saas" : "digital_goods" } },
      successUrl: WAFFO_SUCCESS_URL,
    });
    const d = unwrap(created.data); const product = (d && (d.product || d)) || {};
    if (created.status >= 300 || !product.id) return json({ ok: false, step: `create_${planKey}`, http_status: created.status, response: created.data }, 502);
    const pub = await waffoPost(env, isSub ? "/v1/actions/subscription-product/publish-product" : "/v1/actions/onetime-product/publish-product", { id: product.id });
    if (pub.status >= 300) products[planKey + "_publish_warning"] = pub.status;
    products[planKey] = product.id; createdNow.push(planKey);
  }
  let webhookRegistered = Boolean(existing.webhook_registered && existing.store_id === storeId && existing.webhook_events_v === 1);
  if (!webhookRegistered) {
    const hook = await waffoPost(env, "/v1/actions/store/add-webhook", { storeId, channel: "http", url: WAFFO_WEBHOOK_URL, events: WAFFO_WEBHOOK_EVENTS, testMode: mode.test });
    if (hook.status >= 300) return json({ ok: false, step: "add_webhook", http_status: hook.status, response: hook.data }, 502);
    webhookRegistered = true;
  }
  const setup = { store_id: storeId, products, ready: Boolean(products.monthly && products.yearly),
    webhook_url: WAFFO_WEBHOOK_URL, webhook_registered: webhookRegistered, webhook_events_v: 1, webhook_events: WAFFO_WEBHOOK_EVENTS,
    environment: mode.environment, test_mode: mode.test, at: new Date().toISOString() };
  await kvPut(env, mode.setupKey, setup);
  return json({ ok: true, environment: mode.environment, test_mode: mode.test, created_now: createdNow, deactivated_default_19: deactivatedDefault, setup });
}

// Guest checkout (Alexander 2026-12-29): clicking pay goes straight to
// the Waffo checkout — no sign-in wall, no confirmation step. Guests
// enter their email at checkout; the webhook binds the entitlement to
// that buyer email, and signing in with the same email afterwards
// claims it (Pro subscription). Signed-in buyers
// keep the prefilled-email path. Test mode stays owner-only.
const checkoutHits = new Map();
function checkoutRateLimited(request) {
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  const now = Date.now();
  const hits = (checkoutHits.get(ip) || []).filter((t) => now - t < 60000);
  hits.push(now);
  checkoutHits.set(ip, hits);
  return hits.length > 20;
}
async function waffoCheckout(request, env) {
  if (request.method !== "POST") return json({ error: "method_not_allowed" }, 405);
  if (checkoutRateLimited(request)) return json({ error: "rate_limited" }, 429);
  const session = await readSession(request, env);
  let body = {}; try { body = await request.json(); } catch { /* default */ }
  const alias = { pro: "monthly", "pro-annual": "yearly", annual: "yearly", };
  const planKey = alias[body.plan] || body.plan || "monthly";
  if (!PRODUCTS[planKey]) return json({ error: "unknown_plan" }, 400);
  const mode = waffoMode(env);
  if (mode.test && (!session || session.email.toLowerCase() !== WAFFO_OWNER)) return json({ error: "test_mode_owner_only", environment: "test" }, 403);
  if (!kvBound(env)) return kvNotBound();
  const setup = await waffoReady(env);
  if (!setup) return json({ error: "store_not_ready", environment: mode.environment }, 503);
  const email = session ? session.email.toLowerCase() : null;
  const orderId = `ord_${Date.now().toString(36)}_${crypto.randomUUID().slice(0, 8)}`;
  const order = { id: orderId, email, guest: !email, plan: planKey,
    amount: PRODUCTS[planKey].amount, currency: "USD", status: "pending", created_at: new Date().toISOString(),
    environment: mode.environment, test_mode: mode.test, source: mode.test ? "test" : "waffo" };
  await kvPut(env, `waffo:order:${orderId}`, order);
  const sess = await waffoPost(env, "/v1/actions/checkout/create-session", {
    productId: setup.products[planKey], currency: "USD",
    ...(email ? { buyerEmail: email } : {}),
    successUrl: email ? WAFFO_SUCCESS_URL : `${WAFFO_SUCCESS_URL}&guest=1`,
    orderMerchantExternalId: orderId, metadata: { plan: planKey, email: email || "", environment: mode.environment },
  });
  const d = unwrap(sess.data);
  const checkoutUrl = d && (d.checkoutUrl || (d.session && d.session.checkoutUrl));
  if (sess.status >= 300 || !checkoutUrl) return json({ error: "checkout_failed", http_status: sess.status, response: sess.data }, 502);
  order.waffo_session_id = d.sessionId || null;
  await kvPut(env, `waffo:order:${orderId}`, order);
  const providerId = d.sessionId || d.id || d.checkoutId || checkoutUrl;
  const checkoutProps = { plan_id: planKey, provider: "waffo" };
  const derivedOrderId = await providerOrderId(providerId);
  if (derivedOrderId) checkoutProps.order_id = derivedOrderId;
  if (request.headers.get("x-shipsite-probe")) checkoutProps.probe = 1;
  if (mode.test) checkoutProps.test = true;
  await writeServerEvent(env, "checkout_started", checkoutProps);
  return json({ checkout_url: checkoutUrl, order_id: orderId, plan: planKey, amount: PRODUCTS[planKey].amount, environment: mode.environment, test_mode: mode.test });
}

// Waffo platform public keys (official SDK; test then production).
const WAFFO_WEBHOOK_KEYS = [
  "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAxnmRY6yMMA3lVqmAU6ZGb1sjL/+r/z6E+ZjkXaDAKiqOhk9rpazni0bNsGXwmftTPk9jy2wn+j6JHODD/WH/SCnSfvKkLIjy4Hk7BuCgB174C0ydan7J+KgXLkOwgCAxxB68t2tezldwo74ZpXgnF49opzMvQ9prEwIAWOE+kV9iK6gx/AckSMtHIHpUesoPDkldpmFHlB2qpf1vsFTZ5kD6DmGl+2GIVK01aChy2lk8pLv0yUMu18v44sLkO5M44TkGPJD9qG09wrvVG2wpOTVCn1n5pP8P+HRLcgzbUB3OlZVfdFurn6EZwtyL4ZD9kdkQ4EZE/9inKcp3c1h4xwIDAQAB",
  "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAz+xApdTIb4ua+DgZKQ54iBsD82ybyhGCLRETONW4Jgbb3A8DUM1LqBk6r/CmTOCHqLalTQHNigvP3R5zkDNXiRJz6gA4MJ/+8K0+mnEE2RISQzN+Qu65TNd6svb+INm/kMaftY4uIXr6y6kchtTJdwnQhcKdAL2v7h7IFnkVelQsKxDdb2PqX8xX/qwd01iXvMcpCCaXovUwZsxH2QN5ZKBTseJivbhUeyJCco4fdUyxOMHe2ybCVhyvim2uxAl1nkvL5L8RCWMCAV55LLo09OhmLahz/DYNu13YLVP6dvIT09ZFBYU6Owj1NxdinTynlJCFS9VYwBgmftosSE1UdwIDAQAB",
];
async function verifyWaffoWebhook(raw, header) {
  if (!header) return null;
  let t = "", v1 = "";
  for (const pair of header.split(",")) {
    const i = pair.indexOf("="); if (i < 0) continue;
    const k = pair.slice(0, i).trim(), v = pair.slice(i + 1).trim();
    if (k === "t") t = v; else if (k === "v1") v1 = v;
  }
  if (!t || !v1) return null;
  const ts = Number(t);
  if (!Number.isNaN(ts) && Math.abs(Date.now() - ts) > 5 * 60 * 1000) return null;
  let sig; try { sig = waffoKeyBytes(v1); } catch { return null; }
  for (let i = 0; i < WAFFO_WEBHOOK_KEYS.length; i++) {
    try {
      const key = await crypto.subtle.importKey("spki", waffoKeyBytes(WAFFO_WEBHOOK_KEYS[i]), { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
      if (await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, sig, new TextEncoder().encode(`${t}.${raw}`))) return i === 0 ? "test" : "prod";
    } catch { /* next */ }
  }
  return null;
}

async function waffoWebhook(request, env) {
  if (request.method !== "POST") return json({ error: "method_not_allowed" }, 405);
  const raw = await request.text();
  const hookEnv = await verifyWaffoWebhook(raw, request.headers.get("X-Waffo-Signature"));
  if (!hookEnv) return new Response("invalid signature", { status: 401 });
  if (!kvBound(env)) return kvNotBound();
  let evt; try { evt = JSON.parse(raw); } catch { return new Response("bad json", { status: 400 }); }
  const type = evt.eventType || request.headers.get("X-Waffo-Event") || evt.type || "";
  const done = (result, extra = {}) => json({ received: true, result, ...extra });
  if (!WAFFO_WEBHOOK_EVENTS.includes(type)) return done("ignored_type", { ignored: type });
  const d = (evt.data && typeof evt.data === "object") ? evt.data : {};
  const externalId = d.orderMerchantExternalId || d.merchantExternalId || (d.order && d.order.merchantExternalId) || evt.orderMerchantExternalId || null;
  const eventId = evt.id || d.orderId || externalId;
  if (eventId) {
    const dedupKey = `waffo:dedup:${hookEnv}-${eventId}`;
    if (await kvJson(env, dedupKey).catch(() => null)) return done("duplicate");
    await kvPut(env, dedupKey, { at: new Date().toISOString(), type });
  }
  const order = externalId ? await kvJson(env, `waffo:order:${externalId}`).catch(() => null) : null;
  const meta = d.orderMetadata || d.metadata || {};
  // Guest orders have no email until Waffo reports the checkout email;
  // the entitlement binds to that buyer email (claim by signing in with it).
  const email = (order?.email || d.buyerEmail || d.customerEmail || d.buyer?.email || d.order?.buyerEmail || meta.email || "").toLowerCase();
  if (order && email && !order.email) order.email = email;
  const planKey = order?.plan || meta.plan || null;
  if (!email || !PRODUCTS[planKey]) return done("no_buyer_or_plan", { warning: "no_buyer_or_plan" });
  if (hookEnv === "test" && email !== WAFFO_OWNER) return done("ignored_test_non_owner", { environment: "test" });
  const user = await loadUser(env, email);
  if (!user.created_at) user.created_at = new Date().toISOString();

  if (type === "refund.succeeded") {
    if (order) { order.status = "refunded"; order.refunded_at = new Date().toISOString(); await kvPut(env, `waffo:order:${order.id}`, order); }
    user.updated_at = new Date().toISOString();
    await kvPut(env, userKey(email), user);
    const refundProps = { plan: planKey, amount_usd: eventAmount(d, order?.amount ?? PRODUCTS[planKey].amount) };
    if (hookEnv === "test") refundProps.test = true;
    await writeServerEvent(env, "refund", refundProps, { sid: meta.shipsite_sid });
    return done("refund_recorded", { environment: hookEnv });
  }
  if (["subscription.canceling", "subscription.canceled", "subscription.past_due", "subscription.uncanceled"].includes(type)) {
    // Access runs to pro_until (already paid period); record status only.
    user.subscription_status = type === "subscription.uncanceled" ? "active" : type.replace("subscription.", "");
    if (typeof d.orderId === "string" && d.orderId.startsWith("ORD_")) user.waffo_order_id = d.orderId;
    user.updated_at = new Date().toISOString();
    await kvPut(env, userKey(email), user);
    return done("status_recorded", { environment: hookEnv });
  }
  if (order?.status === "credited" && !["subscription.renewed", "subscription.recovered"].includes(type)) return done("already_credited");
  if (hookEnv === "test" && user.pro_environment === "prod" && user.plan === "pro") return done("ignored_test_over_prod", { environment: "test" });
  const periodEnd = Date.parse(d.currentPeriodEnd || d.current_period_end || (d.subscription && d.subscription.currentPeriodEnd) || "");
  user.plan = "pro";
  user.pro_until = cappedProUntil(planKey, periodEnd, user, hookEnv, ["subscription.renewed", "subscription.recovered"].includes(type));
  user.waffo_plan = planKey;
  user.billing_period = planKey;
  user.pro_source = hookEnv === "test" ? "test" : "waffo";
  user.pro_environment = hookEnv;
  user.subscription_status = "active";
  if (typeof d.orderId === "string" && d.orderId.startsWith("ORD_")) user.waffo_order_id = d.orderId;
  user.updated_at = new Date().toISOString();
  await kvPut(env, userKey(email), user);
  if (order) { order.status = "credited"; order.credited_at = new Date().toISOString(); await kvPut(env, `waffo:order:${order.id}`, order); }
  const purchaseProps = { plan: planKey, amount_usd: eventAmount(d, order?.amount ?? PRODUCTS[planKey].amount) };
  if (hookEnv === "test") purchaseProps.test = true;
  await writeServerEvent(env, "purchase", purchaseProps, { sid: meta.shipsite_sid });
  return done("credited", { plan: planKey, environment: hookEnv, ...accountView(user, env) });
}

// Self-service cancel: Waffo Pancake merchant API
// POST /v1/actions/subscription-order/cancel-order {orderId: ORD_xxx}
// (docs.waffo.ai cancel-subscription; official SDK client.orders
// .cancelSubscription). Active -> "canceling", takes effect at period
// end, so pro_until is deliberately left untouched. Legacy subscribers
// have no ORD_ id stored (webhook did not capture it before 2026-12-28),
// so fall back to the same GraphQL subscriptionOrders lookup the
// reconcile flow uses on sister sites. Any failure leaves local state
// unchanged and returns the email fallback instead of faking success.
const cancelFallback = (user) => ({
  fallback: "email",
  email: "hello@epubtoaudiobook.online",
  subject: "Cancel Pro",
  instructions: "Email hello@epubtoaudiobook.online from your account email with subject \"Cancel Pro\" at least 24 hours before renewal; access continues to the end of the paid period.",
});
async function findWaffoOrderId(env, email) {
  const setup = await waffoReady(env);
  if (!setup) return null;
  const mode = waffoMode(env);
  const query = `query ($storeId: String!) { subscriptionOrders(storeId: $storeId) { id buyerEmail status billingPeriod currentPeriodEnd testMode createdAt subscriptionProduct { id name } } }`;
  const res = await waffoPost(env, "/v1/graphql", { query, variables: { storeId: setup.store_id } });
  const orders = res.data?.data?.subscriptionOrders || res.data?.subscriptionOrders || [];
  if (res.status >= 300 || !Array.isArray(orders)) return null;
  const productIds = new Set([setup.products.monthly, setup.products.yearly]);
  const mine = orders.filter((o) => String(o.buyerEmail || "").toLowerCase() === email
    && productIds.has(o.subscriptionProduct?.id) && Boolean(o.testMode) === mode.test
    && ["active", "past_due", "pending"].includes(String(o.status || "").toLowerCase()));
  mine.sort((a, b) => Date.parse(b.currentPeriodEnd || b.createdAt || 0) - Date.parse(a.currentPeriodEnd || a.createdAt || 0));
  return mine[0]?.id || null;
}
async function waffoCancel(request, env) {
  if (request.method !== "POST") return json({ error: "method_not_allowed" }, 405);
  const session = await readSession(request, env);
  if (!session) return json({ error: "auth_required", sign_in: "/api/auth/google/start?returnTo=/account/" }, 401);
  if (!kvBound(env)) return kvNotBound();
  const user = await loadUser(env, session.email);
  if (!proActive(user, env)) return json({ ok: false, error: "no_active_subscription" }, 400);
  const accessUntil = new Date(user.pro_until).toISOString();
  if (["canceling", "canceled", "subscription.canceling", "subscription.canceled"].includes(user.subscription_status)) {
    return json({ ok: true, already_canceling: true, status: "canceling", access_until: accessUntil, ...accountView(user, env) });
  }
  if (user.pro_source === "reviewer" || !waffoConfigured(env)) {
    return json({ ok: false, error: "no_billing_subscription_on_file", access_until: accessUntil, ...cancelFallback(user) }, 409);
  }
  let orderId = typeof user.waffo_order_id === "string" && user.waffo_order_id.startsWith("ORD_") ? user.waffo_order_id : null;
  if (!orderId) { try { orderId = await findWaffoOrderId(env, session.email.toLowerCase()); } catch { orderId = null; } }
  if (!orderId) return json({ ok: false, error: "subscription_order_not_found", access_until: accessUntil, ...cancelFallback(user) }, 409);
  let res;
  try { res = await waffoPost(env, "/v1/actions/subscription-order/cancel-order", { orderId }); }
  catch { return json({ ok: false, error: "cancel_request_failed", access_until: accessUntil, ...cancelFallback(user) }, 502); }
  const d = unwrap(res.data) || {};
  if (res.status >= 300 || !["canceling", "canceled"].includes(d.status)) {
    const msg = res.data?.errors?.[0]?.message || d.message || null;
    // Already canceling/canceled at Waffo counts as done, not an error.
    if (msg && /current status: (canceling|canceled)/.test(msg)) {
      user.subscription_status = "canceling"; user.waffo_order_id = orderId;
      user.cancel_requested_at = user.cancel_requested_at || new Date().toISOString();
      user.updated_at = new Date().toISOString();
      await kvPut(env, userKey(session.email), user);
      return json({ ok: true, already_canceling: true, status: "canceling", access_until: accessUntil, ...accountView(user, env) });
    }
    return json({ ok: false, error: "cancel_failed", http_status: res.status, waffo_message: msg, access_until: accessUntil, ...cancelFallback(user) }, 502);
  }
  user.subscription_status = d.status; // canceling (period end) | canceled
  user.waffo_order_id = orderId;
  user.cancel_requested_at = new Date().toISOString();
  user.updated_at = new Date().toISOString();
  // pro_until unchanged: entitlement runs to the end of the paid period.
  await kvPut(env, userKey(session.email), user);
  return json({ ok: true, status: d.status, access_until: accessUntil, ...accountView(user, env) });
}

async function waffoReconcile(request, env) {
  const session = await readSession(request, env);
  if (!session) return json({ error: "auth_required" }, 401);
  if (!kvBound(env)) return kvNotBound();
  const user = await loadUser(env, session.email);
  const view = accountView(user, env);
  return json({ ok: true, upgraded: view.pro_active, ...view,
    environment: waffoMode(env).environment,
    hint: "If you just paid, the webhook may still be in flight — wait a minute and reload. If it persists, email hello@epubtoaudiobook.online with your order id." });
}
async function payStatus(env) {
  const mode = waffoMode(env);
  const setup = await waffoReady(env);
  return json({
    keysBound: waffoConfigured(env), ready: Boolean(setup),
    environment: mode.environment, test_mode: mode.test,
    mode: setup ? (mode.test ? "test" : "live") : "setup",
    provider: "waffo", sign_in_ready: googleConnected(env),
    products: Object.entries(PRODUCTS).map(([plan, p]) => ({ plan, name: p.name, amount: p.amount, currency: "USD", kind: p.kind, billingPeriod: p.billingPeriod ?? null })),
  });
}


const SERVER_ONLY_EVENTS = new Set([
  "purchase", "refund", "paid_task", "checkout_started", "checkout_completed",
  "checkout_expired", "payment_failed", "checkout_error",
]);
const EVENT_NAME_RE = /^[a-z][a-z0-9_]{1,39}$/;
const HEX16_RE = /^[0-9a-f]{16}$/;
const HEX40_RE = /^[0-9a-f]{40}$/;

function randomHex16() {
  const bytes = crypto.getRandomValues(new Uint8Array(8));
  let out = "";
  for (const b of bytes) out += b.toString(16).padStart(2, "0");
  return out;
}
const newEventId = (prefix) => `${prefix}${randomHex16()}`;

function trustedEventMarker(env) {
  const marker = {};
  const version = typeof env?.SHIPSITE_EVENT_VERSION === "string" ? env.SHIPSITE_EVENT_VERSION.trim() : "";
  if (version && /^[A-Za-z0-9._:-]{1,80}$/.test(version)) {
    marker.site_version_id = version;
    return marker;
  }
  const commit = typeof env?.CF_PAGES_COMMIT_SHA === "string" ? env.CF_PAGES_COMMIT_SHA.trim().toLowerCase() : "";
  if (HEX40_RE.test(commit)) marker.site_commit_sha = commit;
  return marker;
}

function applyTrustedMarker(env, props) {
  const marker = trustedEventMarker(env);
  delete props.site_version_id;
  delete props.site_commit_sha;
  if (marker.site_version_id) props.site_version_id = marker.site_version_id;
  if (marker.site_commit_sha) props.site_commit_sha = marker.site_commit_sha;
  return props;
}

function sanitizeProps(input) {
  const out = {};
  if (!input || typeof input !== "object" || Array.isArray(input)) return out;
  let count = 0;
  for (const [key, value] of Object.entries(input)) {
    if (count >= 24) break;
    if (typeof key !== "string" || !/^[a-z][a-z0-9_]{0,39}$/.test(key)) continue;
    if (value === undefined || value === null) continue;
    if (typeof value === "number") {
      if (Number.isFinite(value)) { out[key] = value; count++; }
    } else if (typeof value === "boolean") {
      out[key] = value; count++;
    } else if (typeof value === "string") {
      out[key] = value.slice(0, 200); count++;
    }
  }
  return out;
}

function cleanPath(value) {
  let s = typeof value === "string" ? value.trim() : "/";
  if (!s) s = "/";
  const q = s.indexOf("?");
  if (q >= 0) s = s.slice(0, q);
  const h = s.indexOf("#");
  if (h >= 0) s = s.slice(0, h);
  if (!s.startsWith("/")) s = `/${s}`;
  return s.slice(0, 300);
}

function cleanSid(value) {
  return typeof value === "string" && HEX16_RE.test(value) ? value : "";
}

async function storeEvent(env, row) {
  if (!env || !env.DB || typeof env.DB.prepare !== "function") return false;
  try {
    await env.DB.prepare(
      "INSERT INTO shipsite_events (id, name, path, props, occurred_at, sid) VALUES (?, ?, ?, ?, ?, ?)"
    ).bind(row.id, row.name, row.path, JSON.stringify(row.props || {}), row.occurred_at, row.sid || "").run();
    return true;
  } catch {
    return false;
  }
}

async function writeServerEvent(env, name, props, opts = {}) {
  const eventProps = applyTrustedMarker(env, sanitizeProps(props));
  if (opts.probe) eventProps.probe = 1;
  if (opts.test) eventProps.test = true;
  return storeEvent(env, {
    id: newEventId("evs_"),
    name,
    path: cleanPath(opts.path),
    props: eventProps,
    occurred_at: new Date().toISOString(),
    sid: cleanSid(opts.sid),
  });
}

async function providerOrderId(value) {
  if (!value) return undefined;
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(String(value)));
  return b64url(digest);
}

function eventAmount(data, fallback) {
  const candidates = [
    data?.amount, data?.refundAmount, data?.amountRefunded,
    data?.refund?.amount, data?.order?.amount, data?.total, data?.price,
    fallback,
  ];
  for (const candidate of candidates) {
    if (candidate === undefined || candidate === null || candidate === "") continue;
    const n = typeof candidate === "number" ? candidate : Number(candidate);
    if (Number.isFinite(n) && n >= 0) return n;
  }
  return 0;
}

async function siteEvents(request, env) {
  if (request.method !== "POST") return json({ error: "method_not_allowed" }, 405);
  let body;
  try { body = await request.json(); } catch { return json({ error: "bad_json" }, 400); }
  if (!body || typeof body !== "object" || Array.isArray(body)) return json({ error: "bad_body" }, 400);
  const name = typeof body.name === "string" ? body.name.trim() : "";
  if (!EVENT_NAME_RE.test(name)) return json({ error: "invalid_name" }, 400);
  if (SERVER_ONLY_EVENTS.has(name)) return json({ error: "server_only_event" }, 400);
  const props = applyTrustedMarker(env, sanitizeProps(body.props));
  if (request.headers.get("x-shipsite-probe") || request.headers.get("x-shipsite-qa-visit")) props.probe = 1;
  const stored = await storeEvent(env, {
    id: newEventId("evt_"),
    name,
    path: cleanPath(body.path),
    props,
    occurred_at: new Date().toISOString(),
    sid: cleanSid(body.sid),
  });
  return json({ ok: true, stored });
}

export async function handleApi(request, env) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";
  if (path === "/api/auth/config") return json({ sign_in_ready: googleConnected(env), google: googleConnected(env) ? { clientId: env.GOOGLE_CLIENT_ID } : null });
  if (path === "/api/auth/google/start" || path === "/api/auth/google" || path === "/auth/google") return googleStart(request, env, url);
  if (path === "/api/auth/google/callback" || path === "/auth/google/callback") return googleCallback(request, env, url);
  if (path === "/api/auth/me" || path === "/auth/me") return authMe(request, env);
  if (path === "/api/auth/logout" || path === "/auth/logout") return logout(request);
  if (path === "/api/subscribe") return subscribe(request, env);
  if (path === "/api/pay/status") return payStatus(env);
  if (path === "/api/waffo/admin-setup") return waffoAdminSetup(request, env, url);
  if (path === "/api/waffo/checkout" || path === "/api/pay/checkout") return waffoCheckout(request, env);
  if (path === "/api/waffo/webhook") return waffoWebhook(request, env);
  if (path === "/api/pay/reconcile" || path === "/api/waffo/reconcile") return waffoReconcile(request, env);
  if (path === "/api/pay/cancel" || path === "/api/waffo/cancel-subscription") return waffoCancel(request, env);
  if (path === "/api/_site/events") return siteEvents(request, env);
  return json({ error: "not_found" }, 404);
}