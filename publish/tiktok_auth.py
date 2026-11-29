#!/usr/bin/env python3
"""One-time helper (run on YOUR computer): prints a TikTok refresh token.

    pip install requests
    $env:TT_CLIENT_KEY="..."; $env:TT_CLIENT_SECRET="..."      (PowerShell)
    python publish/tiktok_auth.py

Needs http://localhost:8765/callback registered as the Desktop Redirect URI in the TikTok app.
Desktop login uses PKCE: the challenge is the HEX-encoded SHA-256 of the verifier.
"""
import hashlib, http.server, os, secrets, string, urllib.parse, webbrowser, requests

KEY, SEC = os.environ["TT_CLIENT_KEY"].strip(), os.environ["TT_CLIENT_SECRET"].strip()
PORT = 8765
REDIRECT = f"http://localhost:{PORT}/callback"
SCOPE = "user.info.basic,video.upload"
got = {}

alphabet = string.ascii_letters + string.digits + "-._~"
verifier = "".join(secrets.choice(alphabet) for _ in range(64))
challenge = hashlib.sha256(verifier.encode()).hexdigest()
state = secrets.token_urlsafe(16)


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        got["code"], got["state"], got["error"] = (q.get(k, [None])[0] for k in ("code", "state", "error"))
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Done. You can close this tab.")

    def log_message(self, *a): pass


url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode(dict(
    client_key=KEY, scope=SCOPE, response_type="code", redirect_uri=REDIRECT, state=state,
    code_challenge=challenge, code_challenge_method="S256"))
print("Open this URL if the browser does not start:\n", url)
webbrowser.open(url)
http.server.HTTPServer(("localhost", PORT), H).handle_request()
if got.get("error") or got.get("state") != state or not got.get("code"):
    raise SystemExit(f"authorization failed: {got}")
r = requests.post("https://open.tiktokapis.com/v2/oauth/token/", data=dict(
    client_key=KEY, client_secret=SEC, code=got["code"], grant_type="authorization_code",
    redirect_uri=REDIRECT, code_verifier=verifier))
d = r.json()
print(d.get("refresh_token") or r.text)
