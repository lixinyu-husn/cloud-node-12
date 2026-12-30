# Cloud Result: v52-43

- status: **failed**
- finished: 2026-12-30T04:15:06+00:00
- duration: 0.07s
- files: 1

## Files
- `job.py` (10970 bytes)

## Log tail

```

[stderr]
Traceback (most recent call last):
  File "/home/runner/work/cloud-node-12/cloud-node-12/results/v52-43/job.py", line 199, in <module>
    SPEC = {"domain": "software_jetbrains", "category": "software", "base": "https://plugins.jetbrains.com/api/searchPlugins?query={q}&max=100", "kind": "json_list", "path": {"id": "id", "title": "name", "summary": "description", "url": "pluginUrl"}, "regex": "", "fields": {}, "queries": ["ai", "ml", "python", "code"], "pages": 1, "cloud": true, "bot": false, "prefix": "", "opts": {}, "note": "v51 400，云端重试"}
                                                                                                                                                                                                                                                                                                                                                      ^^^^
NameError: name 'true' is not defined. Did you mean: 'True'?

```