
import os, gzip, json, datetime
OUT = os.environ["CLOUD_RESULT_DIR"]
SHARDS = os.path.join(OUT, "shards")
os.makedirs(SHARDS, exist_ok=True)
def gz(text, name, meta):
    raw = text.encode("utf-8")
    comp = gzip.compress(raw, compresslevel=6)
    with open(os.path.join(SHARDS, name), "wb") as f:
        f.write(comp)
    d = {"shard": name, "raw": len(raw), "gz": len(comp)}
    d.update(meta or {})
    return d
def save(name, obj):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    return p

import urllib.request, urllib.parse, ssl, json
CTX = ssl._create_unverified_context()
LANG, MAX_PAGES = "en", 300
titles, errors, cont = [], [], {}
for _ in range(MAX_PAGES):
    q = {"action": "query", "list": "allpages", "aplimit": "500",
         "apnamespace": "0", "format": "json"}
    q.update(cont)
    u = "https://" + LANG + ".wikipedia.org/w/api.php?" + urllib.parse.urlencode(q)
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "OmniVirtualIntel/1.0"})
        with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
            d = json.loads(r.read().decode("utf-8"))
        pages = (d.get("query") or {}).get("allpages") or []
        if isinstance(pages, list):
            titles.extend(p["title"] for p in pages
                          if isinstance(p, dict) and isinstance(p.get("title"), str))
        else:
            errors.append(str(pages)[:150])
            break
        if "continue" not in d:
            break
        cont = d["continue"]
    except Exception as e:
        errors.append(str(e)[:150])
        break
shard = gz("\n".join(titles), "wiki_titles_%s.txt.gz" % LANG,
           {"lang": LANG, "count": len(titles), "errors": errors[:3]})
out = {"source": "Wikipedia allpages", "lang": LANG, "total_titles": len(titles),
       "shards": [shard], "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
save("_result.json", out)
print("wiki", LANG, len(titles), "errors", len(errors))
