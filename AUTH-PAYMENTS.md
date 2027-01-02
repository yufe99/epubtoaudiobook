# EPUBtoAudiobook — Google login + Waffo payments

Built 2026-12-30, deployed https://epubtoaudiobook.online.
2026-12-30 16:52 CST: WAFFO_TEST_STORE_ID/WAFFO_STORE_ID=
STO_4686tDBiJ3fyDjFHHSUoUa in wrangler.toml, redeployed
(bfa7f8bf.epubtoaudiobook.pages.dev), pushed to GitHub.
Live /api/pay/status: environment=test, keysBound=true,
sign_in_ready=true, ready=false (admin-setup not yet run).
admin-setup now deactivates Waffo default $19 product
(update-status inactive; SDK has no delete) before creating
$4.99 monthly / $39 yearly + webhook. Webhook credited path
fixed to actually grant Pro (plan/pro_until/source).
NEXT (owner signed-in browser): open
https://epubtoaudiobook.online/api/waffo/admin-setup
as yufe99@gmail.com, verify ok + deactivated_default_19,
then pay/status ready=true, test checkout monthly+yearly.
Code functions/_lib/api.js,
frontend assets/account.js, KV epubtoaudiobook-kv (AUDIO_KV,
id in wrangler.toml). SESSION_SECRET set as Pages secret.

## Canonical offer
- Free $0: 150,000 characters/conversion, standard speed, 4 core
  voices, chapter WAV + basic M4B, personal use, no account.
- Pro Monthly $4.99/mo (current): no character cap, all 8 voices,
  chapter WAV + M4B, commercial use.
- Pro Yearly $39/yr best value: everything monthly, two months free.
- Planned (coming soon, NOT current entitlement): cloud conversion,
  batch queue, pronunciation dictionary, project history, M4B
  mastering, more languages, yearly priority queue. Named only in
  Terms as planned; removed from pricing/marketing/FAQ/account/API
  2026-12-31 after Waffo return.
- Guest checkout straight to Waffo; claim by Google sign-in with
  checkout email. Auto-renew; cancel hello@epubtoaudiobook.online
  subject "Cancel Pro" >=24h before renewal; 14-day refund.
  Reviewer waffotester@gmail.com auto-Pro Yearly.

## Browser steps remaining (Alexander local Chrome; secrets paste only)
1. Google Cloud Console: OAuth Web client, redirect
   https://epubtoaudiobook.online/api/auth/google/callback
   (+ www if used). Put GOOGLE_CLIENT_ID in wrangler.toml vars,
   Alexander pastes GOOGLE_CLIENT_SECRET via
   `wrangler pages secret put GOOGLE_CLIENT_SECRET --project-name epubtoaudiobook`.
   Redeploy, verify sign_in_ready=true + real login header/account.
2. Waffo: create store EPUBtoAudiobook, test private key pasted by
   Alexander as WAFFO_TEST_PRIVATE_KEY secret; WAFFO_TEST_STORE_ID var.
   Signed in as yufe99@gmail.com open /api/waffo/admin-setup?storeId=STO_xxx
   (creates monthly/yearly products + webhook 10 events).
   Verify /api/pay/status ready=true test_mode=true.
3. Test checkout monthly+yearly (test card, owner only in test),
   guest + signed-in paths, confirm /account/ plan/expiry, reconcile fallback.
4. Whole-site consistency sweep live (home/pricing/terms/privacy/FAQ),
   resolve Free-cap conflict above, footer hello@ plain text
   (disable CF email obfuscation if auditor sees protected).
5. Submit Waffo audit in logged-in browser. After approval:
   WAFFO_PRIVATE_KEY prod secret + WAFFO_STORE_ID, flip
   WAFFO_ENVIRONMENT=prod, redeploy, admin-setup, verify live
   checkout amounts $4.99/$39, sweep stale test copy.

## 2026-12-31 prod flip
Waffo audit approved. WAFFO_PRIVATE_KEY secret already bound in
Pages production. WAFFO_ENVIRONMENT=prod in wrangler.toml, deployed
039d4fe3.epubtoaudiobook.pages.dev, pushed GitHub bca2cb4.
Live /api/pay/status: environment=prod, test_mode=false,
keysBound=true, sign_in_ready=true, ready=false, mode=setup,
products $4.99 monthly / $39.00 yearly. NEXT: owner yufe99@gmail.com
signed in on site opens /api/waffo/admin-setup (creates live
products+webhook, setup-live KV), then pay/status ready=true mode=live,
verify checkout amounts. Until then checkout button disabled honest.
