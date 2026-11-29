#!/usr/bin/env python3
"""One-time helper (run on YOUR computer): prints a YouTube refresh token.

    pip install requests
    YT_CLIENT_ID=... YT_CLIENT_SECRET=... python publish/youtube_auth.py

Opens a browser, you approve, the token is printed. Store it as the GitHub secret YT_REFRESH_TOKEN.
"""
import os, sys, webbrowser, urllib.parse, http.server, requests

CID, SEC = os.environ["YT_CLIENT_ID"], os.environ["YT_CLIENT_SECRET"]
PORT = 8765
REDIRECT = f"http://localhost:{PORT}"
SCOPE = "https://www.googleapis.com/auth/youtube.upload"
code = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        code["v"] = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("code", [None])[0]
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Done. You can close this tab.")

    def log_message(self, *a): pass


url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(dict(
    client_id=CID, redirect_uri=REDIRECT, response_type="code", scope=SCOPE,
    access_type="offline", prompt="consent"))
print("Open this URL if the browser does not start:\n", url)
webbrowser.open(url)
http.server.HTTPServer(("localhost", PORT), H).handle_request()
r = requests.post("https://oauth2.googleapis.com/token", data=dict(
    code=code["v"], client_id=CID, client_secret=SEC, redirect_uri=REDIRECT,
    grant_type="authorization_code"))
print(r.json().get("refresh_token") or r.text)
