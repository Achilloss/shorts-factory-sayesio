"""Upload a Short to YouTube (Data API v3, resumable upload) using a refresh token.

Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
(refresh token must carry the scope https://www.googleapis.com/auth/youtube.upload)
"""
import os, datetime, requests

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"


def _access_token():
    r = requests.post(TOKEN_URL, data=dict(
        client_id=os.environ["YT_CLIENT_ID"].strip(),
        client_secret=os.environ["YT_CLIENT_SECRET"].strip(),
        refresh_token=os.environ["YT_REFRESH_TOKEN"].strip(),
        grant_type="refresh_token"), timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"token refresh failed: {r.status_code} {r.text}")
    return r.json()["access_token"]


def publish_short(video_path, title, description, tags=None, privacy="public", thumbnail=None):
    tok = _access_token()
    meta = dict(
        snippet=dict(title=title[:100], description=description[:5000],
                     tags=[t.lstrip("#") for t in (tags or [])][:15], categoryId="17"),  # 17 = Sports
        status=dict(privacyStatus=privacy, selfDeclaredMadeForKids=False))
    size = os.path.getsize(video_path)
    h = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
         "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)}
    r = requests.post(UPLOAD_URL, params=dict(uploadType="resumable", part="snippet,status"),
                      headers=h, json=meta, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"init failed: {r.status_code} {r.text}")
    with open(video_path, "rb") as f:
        up = requests.put(r.headers["Location"], data=f,
                          headers={"Content-Type": "video/mp4", "Content-Length": str(size)},
                          timeout=900)
    if up.status_code not in (200, 201):
        raise RuntimeError(f"upload failed: {up.status_code} {up.text}")
    vid = up.json()["id"]
    thumb = set_thumbnail(tok, vid, thumbnail) if thumbnail and os.path.exists(thumbnail) else "none"
    return dict(id=vid, thumbnail=thumb, url=f"https://youtube.com/shorts/{vid}", privacy=privacy,
                at=datetime.datetime.now(datetime.timezone.utc).isoformat())


def set_thumbnail(tok, video_id, path):
    """Best effort: a thumbnail problem must never fail an upload that already succeeded.
    Needs a verified channel; may need the broader youtube scope (re-run youtube_auth.py)."""
    try:
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
                          params=dict(videoId=video_id, uploadType="media"),
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"},
                          data=open(path, "rb").read(), timeout=120)
        return "ok" if r.status_code == 200 else f"failed {r.status_code}: {r.text[:200]}"
    except Exception as e:
        return f"failed: {e}"
