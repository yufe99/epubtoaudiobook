// Production analytics loaders + one shared first-party event reporter.
// Vendor ids are static so measurement never depends on an API or database.
(function () {
  "use strict";

  const PRODUCTION_HOST = "epubtoaudiobook.online";
  const isProduction = location.hostname === PRODUCTION_HOST;

  // Static public ids. Keep these in production code; never fetch them.
  const analyticsTags = {
    clarity: "10160d1bmut",
    plausible: {
      src: "https://plausible.shipsolo.io/js/script.js",
      domain: "epubtoaudiobook.online"
    }
  };

  const SERVER_ONLY = {
    checkout_started: true,
    checkout_completed: true,
    checkout_expired: true,
    payment_failed: true,
    purchase: true,
    refund: true,
    paid_task: true
  };
  const NAME_RE = /^[a-z][a-z0-9_]{1,39}$/;

  function readInitialConsent() {
    if (navigator && navigator.globalPrivacyControl === true) return false;
    const g = window.__shipsiteAnalyticsConsent;
    if (g === false || g === "denied") return false;
    if (g === true || g === "granted") return true;
    const root = document.documentElement;
    if (root && root.dataset) {
      if (root.dataset.analyticsConsent === "denied") return false;
      if (root.dataset.analyticsConsent === "granted") return true;
    }
    // Default is anonymous aggregate counting (no browser storage, no sid).
    return true;
  }

  let consentGranted = readInitialConsent();
  let pageViewSent = false;

  function hasScript(fragment) {
    const scripts = document.getElementsByTagName("script");
    for (let i = 0; i < scripts.length; i++) {
      const src = scripts[i].src || scripts[i].getAttribute("src") || "";
      if (src.indexOf(fragment) !== -1) return true;
    }
    return false;
  }

  function appendScript(src, attrs) {
    const s = document.createElement("script");
    s.src = src;
    if (attrs && attrs.defer) s.defer = true;
    else s.async = true;
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (k === "defer") return;
        s.setAttribute(k, attrs[k]);
      });
    }
    (document.head || document.documentElement).appendChild(s);
    return s;
  }

  function loadClarity() {
    if (!analyticsTags.clarity) return;
    if (hasScript("clarity.ms/tag/") || typeof window.clarity === "function") return;
    window.clarity = window.clarity || function () {
      (window.clarity.q = window.clarity.q || []).push(arguments);
    };
    appendScript("https://www.clarity.ms/tag/" + encodeURIComponent(analyticsTags.clarity));
  }

  function loadGtm() {
    const id = analyticsTags.gtm;
    if (!id) return;
    if (hasScript("googletagmanager.com/gtm.js")) return;
    window.dataLayer = window.dataLayer || [];
    if (!window.__shipsiteGtmStarted) {
      window.__shipsiteGtmStarted = true;
      window.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
    }
    appendScript("https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(id));
  }

  function loadCloudflareBeacon() {
    const token = analyticsTags.cloudflare;
    if (!token) return;
    if (hasScript("static.cloudflareinsights.com/beacon.min.js")) return;
    appendScript("https://static.cloudflareinsights.com/beacon.min.js", {
      "data-cf-beacon": JSON.stringify({ token: token }),
      defer: true
    });
  }

  function loadPlausible() {
    const cfg = analyticsTags.plausible;
    if (!cfg || !cfg.domain) return;
    if (hasScript("plausible.io/js/script") || hasScript("plausible.shipsolo.io/js/script")) return;
    if (typeof window.plausible !== "function") {
      window.plausible = function () {
        (window.plausible.q = window.plausible.q || []).push(arguments);
      };
    }
    appendScript(cfg.src || "https://plausible.io/js/script.js", {
      "data-domain": cfg.domain,
      defer: true
    });
  }

  function loadVendors() {
    if (!isProduction || !consentGranted) return;
    loadClarity();
    loadGtm();
    loadCloudflareBeacon();
    loadPlausible();
  }

  function sanitizeProps(props) {
    const out = {};
    if (!props || typeof props !== "object" || Array.isArray(props)) return out;
    Object.keys(props).slice(0, 24).forEach(function (k) {
      if (!/^[a-z][a-z0-9_]{0,39}$/.test(k)) return;
      const v = props[k];
      if (v === null || v === undefined) return;
      if (typeof v === "boolean" || (typeof v === "number" && isFinite(v))) {
        out[k] = v;
        return;
      }
      if (typeof v === "string") {
        const s = v.trim();
        if (s.length > 0 && s.length <= 120 && /^[A-Za-z0-9._:/@+-]+$/.test(s)) out[k] = s;
      }
    });
    return out;
  }

  function trustedBuildProps() {
    const props = {};
    const root = document.documentElement;
    const versionMeta = document.querySelector('meta[name="shipsite-site-version-id"]');
    let version = versionMeta && versionMeta.content;
    if (!version && root && root.dataset) version = root.dataset.siteVersionId;
    if (!version && typeof window.__SHIPSITE_SITE_VERSION_ID === "string") version = window.__SHIPSITE_SITE_VERSION_ID;
    if (!version && typeof window.__SITE_VERSION_ID === "string") version = window.__SITE_VERSION_ID;
    if (typeof version === "string" && /^[A-Za-z0-9._:-]{1,80}$/.test(version)) {
      props.site_version_id = version;
      return props;
    }
    const commitMeta = document.querySelector('meta[name="shipsite-site-commit-sha"]');
    let commit = commitMeta && commitMeta.content;
    if (!commit && root && root.dataset) commit = root.dataset.siteCommitSha;
    if (!commit && typeof window.__SHIPSITE_SITE_COMMIT_SHA === "string") commit = window.__SHIPSITE_SITE_COMMIT_SHA;
    if (!commit && typeof window.__SITE_COMMIT_SHA === "string") commit = window.__SITE_COMMIT_SHA;
    if (typeof commit === "string" && /^[0-9a-f]{40}$/.test(commit)) {
      props.site_commit_sha = commit;
    }
    return props;
  }

  function buildPageViewProps() {
    const props = {};
    let nav = null;
    try {
      nav = performance.getEntriesByType && performance.getEntriesByType("navigation")[0];
    } catch (e) {}
    const reloaded = !!(nav && nav.type === "reload");
    let refHost = "";
    if (document.referrer) {
      try {
        const ref = new URL(document.referrer);
        if (ref.hostname && ref.hostname !== location.hostname) refHost = ref.hostname;
      } catch (e) {}
    }
    const entrance = (!document.referrer || refHost) && !reloaded;
    if (entrance) props.entrance = true;
    if (refHost) props.referrer = refHost;
    try {
      if (typeof URLSearchParams === "function") {
        const source = new URLSearchParams(location.search).get("utm_source");
        if (source && /^[A-Za-z0-9._-]{1,60}$/.test(source)) props.utm_source = source;
      }
    } catch (e) {}
    return props;
  }

  function postEvent(payload) {
    const body = JSON.stringify(payload);
    const isProbe = payload.props && payload.props.probe === 1;
    try {
      if (!isProbe && navigator.sendBeacon) {
        const blob = new Blob([body], { type: "application/json" });
        if (navigator.sendBeacon("/api/_site/events", blob)) return;
      }
    } catch (e) {}
    try {
      const headers = { "content-type": "application/json" };
      if (isProbe) headers["x-shipsite-probe"] = "1";
      fetch("/api/_site/events", {
        method: "POST",
        headers: headers,
        body: body,
        keepalive: true,
        credentials: "same-origin"
      }).catch(function () {});
    } catch (e) {}
  }

  function forwardToVendors(name, props) {
    if (!isProduction) return;
    try {
      if (typeof window.gtag === "function") window.gtag("event", name, props);
    } catch (e) {}
    try {
      if (typeof window.plausible === "function") window.plausible(name, { props: props });
    } catch (e) {}
    try {
      if (typeof window.clarity === "function") {
        window.clarity("event", name);
        window.clarity("set", "funnel_step", name);
      }
    } catch (e) {}
  }

  function report(name, props) {
    if (typeof name !== "string" || !NAME_RE.test(name)) return false;
    if (SERVER_ONLY[name] === true) return false;
    if (!consentGranted) return false;

    const merged = sanitizeProps(props);
    const trusted = trustedBuildProps();
    Object.keys(trusted).forEach(function (k) { merged[k] = trusted[k]; });
    if (window.__shipsiteProbe === true) merged.probe = 1;

    const path = location.pathname;
    const payload = { name: name, path: path, props: merged, sid: "" };

    try {
      window.__shipsiteEvents = window.__shipsiteEvents || [];
      window.__shipsiteEvents.push({ name: name, path: path, at: new Date().toISOString() });
    } catch (e) {}

    forwardToVendors(name, merged);
    postEvent(payload);
    return true;
  }

  function maybePageView() {
    if (!consentGranted || pageViewSent) return;
    pageViewSent = true;
    report("page_view", buildPageViewProps());
  }

  function setConsent(granted) {
    consentGranted = !!granted;
    if (consentGranted) {
      loadVendors();
      maybePageView();
    }
  }

  const api = window.__siteEvents = window.__siteEvents || {};
  api.report = report;
  api.track = report;
  api.allowMeasurement = setConsent;
  api.setConsent = setConsent;
  api.analyticsTags = analyticsTags;
  window.allowMeasurement = setConsent;

  window.addEventListener("shipsite:analytics-consent", function (event) {
    if (event && event.detail) setConsent(event.detail === true);
  });

  // Production vendors load only here; preview can still use report() for QA.
  loadVendors();
  maybePageView();
})();
