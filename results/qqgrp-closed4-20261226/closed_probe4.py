#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mobile-page link discovery + static-only triage for closed-source samples."""
import hashlib, json, os, re, ssl, struct, time, urllib.parse, urllib.request
from pathlib import Path

CTX = ssl._create_unverified_context()
UA = "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 Chrome/126.0 Mobile Safari/537.36"
PAGES = [
    ("千鱼QQ群搜索与批量加群专家", "https://m.crsky.com/soft/24506.html"),
    ("天缘QQ批量加群软件", "https://m.crsky.com/soft/69518.html"),
    ("小烤包2014QQ批量自动加群", "https://m.crsky.com/soft/70869.html"),
]

def fetch(url, ref=None, maxb=42_000_000, timeout=25):
    h = {"User-Agent": UA}
    if ref:
        h["Referer"] = ref
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout, context=CTX) as r:
        return r.status, dict(r.headers), r.read(maxb)

def triage(title, name, b):
    rec = {"tool": title, "sample": name, "size": len(b),
           "sha256": hashlib.sha256(b).hexdigest(), "md5": hashlib.md5(b).hexdigest(),
           "magic": b[:16].hex()}
    if b[:2] == b'MZ' and len(b) > 0x40:
        off = struct.unpack_from('<I', b, 0x3C)[0]
        rec["pe"] = (off + 4 < len(b) and b[off:off+4] == b'PE\x00\x00')
    strs = [s.decode('ascii', 'ignore') for s in re.findall(rb'[\x20-\x7e]{5,}', b)]
    strs += [s.decode('utf-16le', 'ignore') for s in re.findall(rb'(?:[\x20-\x7e]\x00){4,}', b)]
    blob = '\n'.join(strs)
    rec["urls"] = sorted(set(re.findall(r'https?://[^\s\x00-\x1f"<>]{4,160}', blob)))[:20]
    rec["packer_hints"] = sorted(set(k for k in ("UPX", "Themida", "VMProtect", "ASPack", "MPRESS")
                                      if k.lower() in b.lower()))
    rec["danger_hits"] = sorted(set(s[:120] for s in strs if any(
        k in s.lower() for k in ("password", "login.qq", "cmd.exe", "powershell", "regedit",
                                 "createremotethread", "inject", "加群", "验证码", "打码"))))[:25]
    try:
        import shutil, subprocess
        fp = Path("/tmp/qqgrp_closed2") / (re.sub(r'[^A-Za-z0-9_.-]', '_', title)[:30] + "_" + rec["sha256"][:8] + ".bin")
        fp.write_bytes(b)
        rec["clamav"] = subprocess.run(["clamscan", "--no-summary", str(fp)], capture_output=True,
                                       text=True, timeout=60).stdout[-400:] if shutil.which("clamscan") else "not_installed"
    except Exception as e:
        rec["clamav"] = "err:" + type(e).__name__
    return rec

def main():
    res = []
    for title, url in PAGES:
        r = {"tool": title, "page": url}
        try:
            st, h, b = fetch(url)
            txt = b.decode('utf-8', 'replace')
            if 'charset=gb' in txt[:2000].lower():
                txt = b.decode('gb18030', 'replace')
            r["http"] = st
            links = []
            for m in re.finditer(r'''(?:href|src|data-url)\s*=\s*["']([^"']+)["']''', txt, re.I):
                u = urllib.parse.urljoin(url, m.group(1).strip())
                if re.search(r'\.(exe|zip|rar|7z)|/down/|down\.php|down\.asp|dl\.', u, re.I) and u not in links:
                    links.append(u)
            r["links"] = links[:15]
            r["down_hits"] = [ln.strip()[:220] for ln in txt.splitlines()
                              if re.search(r'down|rar|zip|exe|下载', ln, re.I)][:15]
            for lu in links[:6]:
                if lu.endswith(('.html', '.htm')):
                    continue
                try:
                    s2, h2, b2 = fetch(lu, ref=url)
                    if s2 == 200 and len(b2) > 4096:
                        r["sample_url"] = lu
                        r["triage"] = triage(title, lu.rsplit("/", 1)[-1], b2)
                        break
                except Exception as e:
                    r.setdefault("dl_err", []).append(f"{lu}: {type(e).__name__}")
        except Exception as e:
            r["error"] = f"{type(e).__name__}: {str(e)[:200]}"
        res.append(r)
        print("PAGE", title, r.get("http"), "links", len(r.get("links", [])), "sample", bool(r.get("triage")), flush=True)
    out = Path(os.environ.get("CLOUD_RESULT_DIR", ".")) / "closed_probe4.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print("DONE ->", out, flush=True)

if __name__ == "__main__":
    main()
