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

out = {"platform": "World Bank / Coingecko / GDELT"}
try:
    d = getj("https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?format=json&per_page=50", 20)
    out["worldbank"] = d[1] if isinstance(d, list) and len(d) > 1 else d
except Exception as e:
    out["worldbank_error"] = str(e)[:180]
try:
    d = getj("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=50&page=1", 20)
    out["coingecko"] = [{"id": x.get("id"), "symbol": x.get("symbol"), "current_price": x.get("current_price")} for x in d]
except Exception as e:
    out["coingecko_error"] = str(e)[:180]
try:
    d = gett("https://api.gdeltproject.org/api/v2/doc/doc?query=AI&mode=artlist&maxrecords=30&format=json", 20)
    out["gdelt"] = json.loads(d).get("articles")
except Exception as e:
    out["gdelt_error"] = str(e)[:180]
open(os.path.join(OUT, "_result.json"), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))
print("worlddata", len(out.get("worldbank") or []), len(out.get("coingecko") or []), len(out.get("gdelt") or []))
