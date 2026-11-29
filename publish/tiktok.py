"""Upload a video to the owner's TikTok DRAFTS (Content Posting API, inbox upload, scope video.upload).

The video lands in the TikTok app as a notification; the owner adds caption/cover and taps Post.
Secrets: TT_CLIENT_KEY, TT_CLIENT_SECRET, TT_REFRESH_TOKEN
"""
import math, os, time, datetime, requests

API = "https://open.tiktokapis.com"
CHUNK = 10 * 1024 * 1024


def _access_token():
    r = requests.post(f"{API}/v2/oauth/token/", data=dict(
        client_key=os.environ["TT_CLIENT_KEY"].strip(), client_secret=os.environ["TT_CLIENT_SECRET"].strip(),
        grant_type="refresh_token", refresh_token=os.environ["TT_REFRESH_TOKEN"].strip()), timeout=60)
    d = r.json()
    if "access_token" not in d:
        raise RuntimeError(f"token refresh failed: {r.status_code} {r.text}")
    if d.get("refresh_token") and d["refresh_token"] != os.environ["TT_REFRESH_TOKEN"].strip():
        print("tiktok: NOTE the refresh token rotated; the old one still works until it expires")
    return d["access_token"]


def upload_draft(video_path):
    tok = _access_token()
    size = os.path.getsize(video_path)
    chunk = size if size <= CHUNK else CHUNK
    total = max(1, size // chunk)               # last chunk absorbs the remainder
    r = requests.post(f"{API}/v2/post/publish/inbox/video/init/",
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"},
                      json=dict(source_info=dict(source="FILE_UPLOAD", video_size=size,
                                                 chunk_size=chunk, total_chunk_count=total)), timeout=60)
    d = r.json()
    if r.status_code != 200 or d.get("error", {}).get("code") not in (None, "ok"):
        raise RuntimeError(f"init failed: {r.status_code} {r.text}")
    pid, url = d["data"]["publish_id"], d["data"]["upload_url"]
    with open(video_path, "rb") as f:
        for i in range(total):
            start = i * chunk
            end = size - 1 if i == total - 1 else start + chunk - 1
            f.seek(start)
            body = f.read(end - start + 1)
            up = requests.put(url, data=body, timeout=600, headers={
                "Content-Type": "video/mp4", "Content-Length": str(len(body)),
                "Content-Range": f"bytes {start}-{end}/{size}"})
            if up.status_code not in (200, 201, 206):
                raise RuntimeError(f"upload chunk {i + 1}/{total} failed: {up.status_code} {up.text}")
    status = "UNKNOWN"
    for _ in range(12):                          # up to ~1 minute
        s = requests.post(f"{API}/v2/post/publish/status/fetch/",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8"},
                          json=dict(publish_id=pid), timeout=60).json()
        status = s.get("data", {}).get("status", "UNKNOWN")
        if status in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE", "FAILED"):
            break
        time.sleep(5)
    if status == "FAILED":
        raise RuntimeError(f"tiktok processing failed: {s}")
    return dict(publish_id=pid, status=status, url="(TikTok app > Inbox: open the notification and tap Post)",
                at=datetime.datetime.now(datetime.timezone.utc).isoformat())
