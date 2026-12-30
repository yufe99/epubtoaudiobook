#!/usr/bin/env python3
"""Create GitHub repo yufe99/epubtoaudiobook, push site files, create CF Pages
project 'epubtoaudiobook' and deploy. Surrogate credentials only, never printed."""
import base64, json, os, shutil, subprocess, sys, urllib.error, urllib.request
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, dynamic_credential_entry, read_json_response

ROOT = os.path.dirname(os.path.abspath(__file__))
ACCT = "c36fad76879a30493dbdc77c12c7428c"
REPO = "epubtoaudiobook"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): raise RuntimeError("redirect refused")

def call(conn, host, method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/json")
    req.add_header("User-Agent", "Muse-connector")
    if data is not None: req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, conn, allowed_hosts=[host])
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(req, timeout=180) as r: return r.status, read_json_response(r)
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace")[:500]}

def gh(method, path, payload=None):
    return call("custom.github", "api.github.com", method, "https://api.github.com" + path, payload)

def cf(method, path, payload=None):
    return call("custom.cloudflare", "api.cloudflare.com", method,
                "https://api.cloudflare.com/client/v4" + path, payload)

# --- GitHub repo ---
s, d = gh("GET", f"/repos/yufe99/{REPO}")
print("gh repo check", s)
if s == 404:
    s, d = gh("POST", "/user/repos", {"name": REPO, "private": False,
              "description": "Free EPUB/PDF/text to audiobook converter — runs 100% in your browser. https://epubtoaudiobook.online",
              "homepage": "https://epubtoaudiobook.online", "auto_init": False})
    print("gh repo create", s, d.get("full_name") or d.get("error"))

files = []
for dirpath, dirs, names in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in ("__pycache__", ".wrangler")]
    for n in names:
        if n.endswith((".pyc",)): continue
        full = os.path.join(dirpath, n)
        files.append(os.path.relpath(full, ROOT))
for rel in sorted(files):
    raw = open(os.path.join(ROOT, rel), "rb").read()
    s, d = gh("GET", f"/repos/yufe99/{REPO}/contents/{rel}?ref=main")
    sha = d.get("sha") if s == 200 else None
    payload = {"message": f"epubtoaudiobook: {rel}", "branch": "main",
               "content": base64.b64encode(raw).decode()}
    if sha: payload["sha"] = sha
    s, d = gh("PUT", f"/repos/yufe99/{REPO}/contents/{rel}", payload)
    print("gh put", rel, s)
    assert s in (200, 201), d

# --- Cloudflare Pages project ---
s, d = cf("GET", f"/accounts/{ACCT}/pages/projects/{REPO}")
print("cf project check", s, (d.get("result") or {}).get("subdomain"))
if s != 200:
    s, d = cf("POST", f"/accounts/{ACCT}/pages/projects",
              {"name": REPO, "production_branch": "main"})
    print("cf project create", s, (d.get("result") or {}).get("subdomain"), d.get("errors") or d.get("error") or "")
    assert s in (200, 201), d

# --- Deploy (staging without build scripts) ---
stage = "/tmp/epubtoaudiobook-dist"
shutil.rmtree(stage, ignore_errors=True)
shutil.copytree(ROOT, stage, ignore=shutil.ignore_patterns("*.py", "__pycache__", ".wrangler"))
entry = dynamic_credential_entry("custom.cloudflare")
surrogate = str(entry["surrogate"]).strip()
assert surrogate.startswith("hsurr:")
env = dict(os.environ, CLOUDFLARE_API_TOKEN=surrogate, CLOUDFLARE_ACCOUNT_ID=ACCT)
proc = subprocess.run(["npx", "-y", "wrangler@4", "pages", "deploy", stage,
                       "--project-name", REPO, "--branch", "main", "--commit-dirty=true"],
                      capture_output=True, text=True, timeout=600, env=env, cwd=stage)
print(proc.stdout[-2000:])
if proc.stderr: print("STDERR (tail):", proc.stderr[-1000:])
assert proc.returncode == 0, "wrangler deploy failed"
print("DEPLOY OK")
