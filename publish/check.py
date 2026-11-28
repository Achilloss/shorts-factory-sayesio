#!/usr/bin/env python3
"""Verify platform credentials without posting anything."""
import os, sys
import requests

ok = True
tok = (os.environ.get("IG_ACCESS_TOKEN") or "").strip()
uid = (os.environ.get("IG_USER_ID") or "").strip()
if not (tok and uid):
    print("instagram: secrets missing (IG_ACCESS_TOKEN / IG_USER_ID)")
    ok = False
else:
    kind = "Instagram-login (IG...)" if tok.startswith("IG") else \
           "Unified/Facebook-login (EAA...)" if tok.startswith("EAA") else f"unknown kind (starts '{tok[:3]}')"
    print(f"instagram: token kind = {kind}, length {len(tok)}; user id is {len(uid)} digits")
    if tok.startswith("IG"):
        r = requests.get("https://graph.instagram.com/v23.0/me", timeout=30,
                         params=dict(fields="user_id,username,account_type", access_token=tok))
    else:
        r = requests.get(f"https://graph.facebook.com/v23.0/{uid}", timeout=30,
                         params=dict(fields="id,username,name", access_token=tok))
    if r.status_code != 200:
        print(f"instagram: rejected ({r.status_code}): {r.text[:300]}")
        ok = False
    else:
        me = r.json()
        print(f"instagram: OK -> @{me.get('username')} (id {me.get('user_id') or me.get('id')})")
        if tok.startswith("IG") and str(me.get("user_id")) != uid:
            print(f"instagram: IG_USER_ID secret should be {me.get('user_id')}")
            ok = False
sys.exit(0 if ok else 1)
