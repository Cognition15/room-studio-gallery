#!/usr/bin/env python3
"""Room Studio community gallery: checks submissions and keeps gallery/index.json.

    gallery.py check    validate the share code of the issue in $GITHUB_EVENT_PATH (exit 1 if it does not work)
    gallery.py add      add or replace that issue's design in gallery/index.json
    gallery.py remove   take that issue's design out of gallery/index.json
    gallery.py stats    count downloads and likes of every design into gallery/stats.json

Prints a short Markdown message for the issue. The issue text is only ever read as data.
"""
import base64, datetime, json, os, re, sys, urllib.error, urllib.request, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "..", "gallery", "index.json")
STATS = os.path.join(HERE, "..", "gallery", "stats.json")
LABELS = {"Design name": "name", "Author": "author", "Room type": "room", "Description": "description", "Share code": "code", "Remix of": "remix"}
LIMITS = {"name": 60, "author": 40, "room": 40, "description": 400}
MAX_CODE = 120_000

def event():
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        return json.load(f)

def fields(body):
    """Issue forms write each answer under a '### Label' heading."""
    out, cur = {}, None
    for line in (body or "").splitlines():
        m = re.match(r"^###\s+(.*?)\s*$", line)
        if m:
            cur = LABELS.get(m.group(1))
            if cur: out[cur] = []
            continue
        if cur: out[cur].append(line)
    res = {}
    for k, v in out.items():
        t = "\n".join(v).strip()
        t = re.sub(r"^```\w*\s*|\s*```$", "", t).strip()
        res[k] = "" if t == "_No response_" else t
    return res

def clean(text, limit):
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text or "").replace("\r", "").strip()
    text = re.sub(r"<[^>]*>", "", text).replace("<", "").replace(">", "")   # the game shows rich text: no tags
    text = re.sub(r"\s+", " ", text) if limit <= 60 else text
    return text[:limit].strip()

def decode(code):
    m = re.search(r"ONIBP1:\s*([A-Za-z0-9_\-\s]+)", code or "")
    if not m:
        raise ValueError("no ONIBP1: share code found")
    raw = re.sub(r"\s", "", m.group(1))
    if len(raw) > MAX_CODE:
        raise ValueError("the design is too big for the gallery (%d characters)" % len(raw))
    data = zlib.decompress(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)), -15)
    bp = json.loads(data.decode("utf-8"))
    if bp.get("format") != "oni-blueprint":
        raise ValueError("this is not an Oxygen Not Included blueprint")
    return "ONIBP1:" + raw, bp

def pieces(bp):
    n = len(bp.get("buildings") or []) + len(bp.get("plants") or []) + len(bp.get("entities") or [])
    n += sum(len(t.get("cells") or []) for t in bp.get("terrain") or [])
    for u in bp.get("utilities") or []:
        for p in u.get("paths") or []:
            n += max(1, sum(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(p, p[1:])) + 1)
    return n

def load_index():
    try:
        with open(INDEX, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"format": "room-studio-gallery", "version": 1, "designs": []}

def save_index(idx):
    idx["designs"].sort(key=lambda d: d.get("added", ""), reverse=True)
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(idx, f, indent=1, ensure_ascii=False)
        f.write("\n")

def api(path):
    """GitHub REST API, all pages."""
    out, url = [], "https://api.github.com/repos/%s/%s" % (os.environ["GITHUB_REPOSITORY"], path)
    while url:
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                                                   "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req) as r:
            data = json.load(r)
            m = re.search(r'<([^>]+)>;\s*rel="next"', r.headers.get("Link") or "")
        if not isinstance(data, list):
            return data
        out += data
        url = m.group(1) if m else None
    return out

def stats():
    ids = {d["id"] for d in load_index()["designs"]}
    res = {i: {"downloads": 0, "likes": 0} for i in ids}
    try:
        rel = api("releases/tags/designs")
        for a in api("releases/%s/assets?per_page=100" % rel["id"]):
            i = a["name"].rsplit(".", 1)[0]
            if i in res: res[i]["downloads"] = a.get("download_count", 0)
    except urllib.error.HTTPError as e:
        if e.code != 404: raise
    for issue in api("issues?labels=approved&state=all&per_page=100"):
        i = str(issue["number"])
        if i in res: res[i]["likes"] = (issue.get("reactions") or {}).get("+1", 0)
    with open(STATS, "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "designs": res}, f, indent=1, sort_keys=True)
        f.write("\n")
    print("%d designs counted" % len(res))
    return 0

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "stats":
        return stats()
    ev = event(); issue = ev["issue"]; number = str(issue["number"])
    if cmd == "remove":
        idx = load_index(); before = len(idx["designs"])
        idx["designs"] = [d for d in idx["designs"] if d.get("id") != number]
        save_index(idx)
        print("Taken out of the gallery." if len(idx["designs"]) < before else "This design was not in the gallery.")
        return 0
    f = fields(issue.get("body"))
    try:
        code, bp = decode(f.get("code"))
    except Exception as e:
        print("**The share code does not work:** %s.\n\nCopy it again with *Share* in Room Studio (or *Copy share code* in Smart Blueprints) and edit this issue." % e)
        return 1
    entry = {
        "id": number,
        "name": clean(f.get("name") or bp.get("name") or "Untitled", LIMITS["name"]) or "Untitled",
        "author": clean(f.get("author") or issue["user"]["login"], LIMITS["author"]),
        "room": clean(f.get("room"), LIMITS["room"]),
        "description": clean(f.get("description"), LIMITS["description"]),
        "pieces": pieces(bp),
        "added": datetime.date.today().isoformat(),
        "code": code,
    }
    remix = re.search(r"\d+", f.get("remix") or "")
    if remix and remix.group(0) != number:
        entry["remixOf"] = remix.group(0)
    if cmd == "check":
        print("Share code works: **%s** by %s, %d pieces. A moderator will look at it soon." % (entry["name"], entry["author"], entry["pieces"]))
        return 0
    if cmd == "add":
        idx = load_index()
        idx["designs"] = [d for d in idx["designs"] if d.get("id") != number] + [entry]
        save_index(idx)
        with open("design-%s.txt" % number, "w", encoding="utf-8") as out:
            out.write(code)
        print("Published! **%s** is in the in-game Community gallery (it can take a few minutes to show up)." % entry["name"])
        return 0
    print("unknown command"); return 2

if __name__ == "__main__":
    sys.exit(main())
