import os, json, urllib.request, ssl, datetime, concurrent.futures
OUT = os.environ["CLOUD_RESULT_DIR"]
CTX = ssl._create_unverified_context()
UA = {"User-Agent": "OmniVirtualIntel/1.0 (cloud fleet)"}
def getj(u, t=18):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=t, context=CTX) as r:
        return json.loads(r.read(4*1024*1024).decode("utf-8", "replace"))
def gett(u, t=18):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=t, context=CTX) as r:
        return r.read(4*1024*1024).decode("utf-8", "replace")

subs = ["all", "technology", "MachineLearning", "programming", "Chinese", "worldnews"]
out = {"platform": "Reddit", "subs": {}}
for s in subs:
    try:
        d = getj("https://www.reddit.com/r/" + s + "/top.json?limit=25&t=day", 15)
        out["subs"][s] = [{"title": x["data"].get("title"), "score": x["data"].get("score"),
                           "url": x["data"].get("url"), "permalink": x["data"].get("permalink")}
                          for x in (d.get("data") or {}).get("children", [])]
    except Exception as e:
        out["subs"][s] = {"error": str(e)[:150]}
open(os.path.join(OUT, "_result.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))
print("reddit", {k: len(v) if isinstance(v, list) else v for k, v in out["subs"].items()})
