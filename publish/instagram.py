"""Publish a Reel with the Instagram API using a resumable upload.

Needs env IG_ACCESS_TOKEN and IG_USER_ID. Works with both token kinds: Instagram-login tokens
(IGAA..., 60 days) and Unified/Facebook-login system-user tokens (EAA..., never expire), where
IG_USER_ID is the Instagram business account id. No public video hosting needed: the file is pushed to rupload.facebook.com.
"""
import os, time
import requests

GRAPH = "https://graph.instagram.com/v23.0"      # tokens from "Instagram login" (start with IG)
FB_GRAPH = "https://graph.facebook.com/v23.0"    # tokens from "Unified / Facebook login" (start with EAA)


def base(token):
    return GRAPH if token.startswith("IG") else FB_GRAPH


def _check(r):
    if r.status_code >= 400:
        raise RuntimeError(f"Instagram API {r.status_code}: {r.text[:500]}")
    return r.json()


def publish_reel(video_path, caption, token=None, user_id=None, share_to_feed=True):
    token = token or os.environ["IG_ACCESS_TOKEN"]
    user_id = user_id or os.environ["IG_USER_ID"]

    G = base(token)
    # 1) create a resumable REELS container
    c = _check(requests.post(f"{G}/{user_id}/media", timeout=60, data=dict(
        media_type="REELS", upload_type="resumable", caption=caption,
        share_to_feed="true" if share_to_feed else "false", access_token=token)))
    cid, upload_uri = c["id"], c["uri"]

    # 2) push the bytes
    size = os.path.getsize(video_path)
    with open(video_path, "rb") as f:
        r = requests.post(upload_uri, data=f, timeout=600, headers={
            "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    _check(r)

    # 3) wait for Instagram to process the video
    for _ in range(60):
        st = _check(requests.get(f"{G}/{cid}", timeout=30,
                                 params=dict(fields="status_code,status", access_token=token)))
        code = st.get("status_code")
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram processing failed: {st}")
        time.sleep(10)
    else:
        raise RuntimeError("Instagram processing timed out")

    # 4) publish
    pub = _check(requests.post(f"{G}/{user_id}/media_publish", timeout=60,
                               data=dict(creation_id=cid, access_token=token)))
    media_id = pub["id"]
    info = _check(requests.get(f"{G}/{media_id}", timeout=30,
                               params=dict(fields="permalink", access_token=token)))
    return dict(platform="instagram", id=media_id, url=info.get("permalink"))


def refresh_token(token):
    """Long-lived tokens last 60 days; refreshing returns a fresh 60-day token."""
    r = _check(requests.get(f"{GRAPH.rsplit('/', 1)[0]}/refresh_access_token", timeout=30,
                            params=dict(grant_type="ig_refresh_token", access_token=token)))
    return r["access_token"], r.get("expires_in")
