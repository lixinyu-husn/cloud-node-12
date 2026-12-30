# Cloud Result: v52-13

- status: **failed**
- finished: 2026-12-30T03:35:11+00:00
- duration: 0.05s
- files: 1

## Files
- `job.py` (10982 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-node-12/cloud-node-12/results/v52-13/job.py", line 199, in <module>
    SPEC = {"domain": "news_google_en", "category": "text", "base": "https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en", "kind": "xml_item", "path": "", "regex": "", "fields": {}, "queries": ["artificial intelligence", "machine learning", "open source", "climate", "quantum", "robotics", "biotech", "cybersecurity", "space", "medicine"], "pages": 1, "cloud": true, "bot": false, "prefix": "", "opts": {}, "note": ""}
                                                                                                                                                                                                                                                                                                                                                                                        ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```