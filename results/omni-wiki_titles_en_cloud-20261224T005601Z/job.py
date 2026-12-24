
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

import urllib.request, urllib.parse, ssl, json, time
CTX = ssl._create_unverified_context()
LANG, MAX_PAGES = "en", 120
titles, errors, cont = [], [], {}
for _ in range(MAX_PAGES):
    q = {"action": "query", "list": "allpages", "aplimit": "500",
         "apnamespace": "0", "format": "json"}
    q.update(cont)
    u = "https://" + LANG + ".wikipedia.org/w/api.php?" + urllib.parse.urlencode(q)
    d = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "OmniVirtualIntel/1.0 (research; contact: local-user)"})
            with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
                d = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(2.0 * (attempt + 1))
                continue
            errors.append(str(e)[:150])
            d = None
            break
        except Exception as e:
            errors.append(str(e)[:150])
            d = None
            break
    if not isinstance(d, dict):
        break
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
    time.sleep(0.6)
shard = gz("\n".join(titles), "wiki_titles_%s_v2.txt.gz" % LANG,
           {"lang": LANG, "count": len(titles), "errors": errors[:3]})
out = {"source": "Wikipedia allpages", "lang": LANG, "total_titles": len(titles),
       "shards": [shard], "at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
save("_result.json", out)
print("wiki", LANG, len(titles), "errors", len(errors))
