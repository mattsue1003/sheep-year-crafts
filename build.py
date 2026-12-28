"""把 videos.tsv + meta.json 合併進 template.html，產生 index.html。
新增影片：在 videos.tsv 加一行 → python3 fetch_meta.py → python3 build.py"""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(here, n)
meta = json.load(open(P("meta.json"), encoding="utf-8"))
AUD = {"幼": "幼兒園", "小": "國小", "親": "親子", "長": "長輩與社區", "成": "青少年與成人"}
rows = []
for line in open(P("videos.tsv"), encoding="utf-8"):
    if not line.strip() or line.startswith("#"):
        continue
    f = line.rstrip("\n").split("\t") + [""] * 9
    vid, kind, length, cat, mats, aud, diff, lang, note = f[:9]
    m = meta.get(vid, {})
    if not m.get("ok"):
        print("略過（查不到或不可嵌入）：", vid); continue
    secs = 45 if kind == "s" else sum(int(x) * 60 ** k for k, x in enumerate(reversed(length.split(":"))))
    rows.append({"id": vid, "short": kind == "s", "len": length, "secs": secs, "cat": cat,
                 "mats": [x for x in mats.split(",") if x and x != "無"],
                 "aud": [AUD[a] for a in aud.split(",") if a in AUD],
                 "diff": diff, "lang": lang, "note": note,
                 "title": m["title"].strip(), "channel": m["channel"].strip()})
html = open(P("template.html"), encoding="utf-8").read()
html = html.replace("/*__DATA__*/[]", json.dumps(rows, ensure_ascii=False).replace("</", "<\\/"))
open(P("index.html"), "w", encoding="utf-8").write(html)
print("完成：", len(rows), "支影片 → index.html")
