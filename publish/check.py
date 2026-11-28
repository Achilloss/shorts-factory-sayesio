#!/usr/bin/env python3
"""Verify platform credentials without posting anything."""
import os, sys
import requests

ok = True
tok, uid = os.environ.get("IG_ACCESS_TOKEN"), os.environ.get("IG_USER_ID")
if not (tok and uid):
    print("instagram: secrets missing (IG_ACCESS_TOKEN / IG_USER_ID)")
    ok = False
else:
    r = requests.get("https://graph.instagram.com/v23.0/me", timeout=30,
                     params=dict(fields="user_id,username,account_type", access_token=tok))
    if r.status_code != 200:
        print(f"instagram: token rejected ({r.status_code}): {r.text[:300]}")
        ok = False
    else:
        me = r.json()
        same = str(me.get("user_id")) == uid.strip() or str(me.get("id")) == uid.strip()
        print(f"instagram: OK @{me.get('username')} type={me.get('account_type')} "
              f"user_id_matches_secret={same}")
        if not same:
            print(f"instagram: IG_USER_ID secret should be {me.get('user_id')}")
            ok = False
sys.exit(0 if ok else 1)
