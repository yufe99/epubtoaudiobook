# EPUBtoAudiobook — Google login + Waffo payments

Built 2026-12-30, deployed https://epubtoaudiobook.online in honest
setup state: /api/pay/status environment=test, ready=false,
keysBound=false, sign_in_ready=false. Code functions/_lib/api.js,
frontend assets/account.js, KV epubtoaudiobook-kv (AUDIO_KV,
id in wrangler.toml). SESSION_SECRET set as Pages secret.

## Canonical offer
- Free $0: unlimited local browser conversion (Kokoro), 8 voices,
  chapter WAV + M4B, no account. NOTE: Shipsite concurrently deployed
  a variant capping Free at 150,000 chars/conversion + 4 voices —
  reconcile to ONE canonical offer before Waffo audit (parent task
  said local free unchanged).
- Pro Monthly $4.99/mo: cloud fast lane, more voices/languages,
  batch queue, pronunciation dictionary.
- Pro Yearly $39/yr best value: everything monthly + priority queue.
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
