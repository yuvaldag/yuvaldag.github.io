#!/usr/bin/env python3
"""Read the food site's "Add with AI" inbox from Firestore.

The owner saves notes, Google Maps links and photos from the site's
"✨ Add with AI" button. Each item is a doc in `inbox` ({text, list, photoCount,
created_at}); its photos are docs `inboxPhotos/<id>-<n>` ({img: data URL}).
list is "want" (?), "been" (!), "dice" (🎲) or "" (not sure).

Usage:
  FOOD_OWNER_EMAIL=... FOOD_OWNER_PASSWORD=... python3 scripts/read_inbox.py [outdir]
      prints every item and saves its photos to outdir (default ./inbox-photos)
  ... python3 scripts/read_inbox.py --delete <id> [<id> ...]
      removes items (and their photos) once they were added as places

To add a place: write it to `places/<id>` (see food/places.json for the fields),
copy photos to food/photos/<id>/ as WebP, add it to food/places.json too, then
delete the inbox item. Never invent a description the owner didn't write.
"""
import base64, json, os, sys, urllib.request, urllib.error

KEY = "AIzaSyAxtCYRQ-5V4K7QjIDs8NGSwcvei_pXHwY"
BASE = "https://firestore.googleapis.com/v1/projects/food-recommendations-45bee/databases/(default)/documents"

def req(url, data=None, method=None, tok=None):
    h = {"Content-Type": "application/json"}
    if tok: h["Authorization"] = "Bearer " + tok
    r = urllib.request.Request(url, json.dumps(data).encode() if data is not None else None, h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=30) as f: return f.status, json.loads(f.read() or b"{}")
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}")

def val(v):
    k, x = next(iter(v.items()))
    if k == "integerValue": return int(x)
    if k == "arrayValue": return [val(i) for i in x.get("values", [])]
    if k == "mapValue": return {a: val(b) for a, b in x.get("fields", {}).items()}
    return x

def main():
    email, pw = os.environ.get("FOOD_OWNER_EMAIL"), os.environ.get("FOOD_OWNER_PASSWORD")
    if not email or not pw: sys.exit("Set FOOD_OWNER_EMAIL and FOOD_OWNER_PASSWORD.")
    st, j = req(f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={KEY}",
                {"email": email, "password": pw, "returnSecureToken": True})
    if st != 200: sys.exit(f"Sign-in failed: {j.get('error', {}).get('message')}")
    tok = j["idToken"]
    if sys.argv[1:2] == ["--delete"]:
        for iid in sys.argv[2:]:
            st, j = req(f"{BASE}/inbox/{iid}", tok=tok)
            n = val(j["fields"].get("photoCount", {"integerValue": "0"})) if st == 200 else 10
            for i in range(n): req(f"{BASE}/inboxPhotos/{iid}-{i}", method="DELETE", tok=tok)
            print(iid, req(f"{BASE}/inbox/{iid}", method="DELETE", tok=tok)[0])
        return
    out = sys.argv[1] if len(sys.argv) > 1 else "inbox-photos"
    st, j = req(f"{BASE}/inbox?pageSize=300", tok=tok)
    if st != 200: sys.exit(f"Couldn't read the inbox: {st} {j}")
    docs = j.get("documents", [])
    if not docs: print("The inbox is empty."); return
    for d in docs:
        iid = d["name"].rsplit("/", 1)[1]; f = {k: val(v) for k, v in d.get("fields", {}).items()}
        print(f"== {iid}  list={f.get('list') or '?unsure'}  created={f.get('created_at')}\n{f.get('text', '')}")
        for i in range(int(f.get("photoCount", 0))):
            st, p = req(f"{BASE}/inboxPhotos/{iid}-{i}", tok=tok)
            if st != 200: continue
            head, b64 = val(p["fields"]["img"]).split(",", 1)
            ext = "webp" if "webp" in head else "jpg"
            os.makedirs(out, exist_ok=True); path = os.path.join(out, f"{iid}-{i}.{ext}")
            open(path, "wb").write(base64.b64decode(b64)); print("  photo:", path)
        print()

if __name__ == "__main__": main()
