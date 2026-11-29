#!/usr/bin/env python3
"""Read-only YouTube report: every upload with title, privacy, upload/processing status,
made-for-kids flags, rejection/failure reasons, views and publish time. Changes nothing.

Needs a refresh token with a read scope (youtube.readonly or youtube); the upload-only
scope cannot list videos and the script says so.
"""
import requests
from publish.youtube import _access_token

API = "https://www.googleapis.com/youtube/v3"


def get(tok, path, **params):
    r = requests.get(f"{API}/{path}", params=params, timeout=60,
                     headers={"Authorization": f"Bearer {tok}"})
    if r.status_code != 200:
        raise SystemExit(f"YouTube API {path} -> {r.status_code}: {r.text[:400]}")
    return r.json()


def main():
    tok = _access_token()
    ch = get(tok, "channels", part="contentDetails,snippet,statistics", mine="true")["items"][0]
    print(f"CHANNEL: {ch['snippet']['title']}  subs={ch['statistics'].get('subscriberCount')}  "
          f"videos={ch['statistics'].get('videoCount')}")
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        r = get(tok, "playlistItems", part="contentDetails", playlistId=uploads, maxResults=50,
                **({"pageToken": page} if page else {}))
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        page = r.get("nextPageToken")
        if not page:
            break
    for k in range(0, len(ids), 50):
        r = get(tok, "videos", part="snippet,status,statistics,contentDetails",
                id=",".join(ids[k:k + 50]))
        for v in r["items"]:
            st, sn = v["status"], v["snippet"]
            print("|".join([
                v["id"], sn["publishedAt"], st.get("privacyStatus", ""), st.get("uploadStatus", ""),
                f"kids={st.get('madeForKids')}/{st.get('selfDeclaredMadeForKids')}",
                f"reject={st.get('rejectionReason', '')}", f"fail={st.get('failureReason', '')}",
                f"views={v['statistics'].get('viewCount')}", f"dur={v['contentDetails'].get('duration')}",
                sn["title"][:70]]))


if __name__ == "__main__":
    main()
