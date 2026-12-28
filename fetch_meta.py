"""向 YouTube oEmbed 查詢每支影片的標題與頻道，結果存到 meta.json。
用法：python3 fetch_meta.py   （只會查 meta.json 裡還沒有的影片）"""
import json, os, subprocess, urllib.parse, concurrent.futures as cf
here = os.path.dirname(os.path.abspath(__file__))
mp = os.path.join(here, "meta.json")
meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {}
ids = [l.split("\t")[0] for l in open(os.path.join(here, "videos.tsv"), encoding="utf-8") if l.strip() and not l.startswith("#")]
def get(i):
    # 用 curl（走系統憑證），最後一行是 HTTP 狀態碼
    u = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote("https://www.youtube.com/watch?v=" + i, safe="")
    r = subprocess.run(["curl", "-s", "-m", "20", "-w", "\n%{http_code}", u], capture_output=True, text=True)
    body, _, code = r.stdout.rpartition("\n")
    if code == "200":
        d = json.loads(body)
        return i, {"title": d["title"], "channel": d["author_name"], "ok": True}
    return i, {"ok": False if code in ("400", "401", "403", "404") else None, "err": code}
todo = [i for i in ids if not meta.get(i, {}).get("ok")]
with cf.ThreadPoolExecutor(8) as ex:
    for i, m in ex.map(get, todo):
        meta[i] = m
json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
bad = [(i, meta[i]) for i in ids if not meta[i].get("ok")]
print(len(ids), "支，其中", len(bad), "支有問題"); [print(b) for b in bad]
dup = {i for i in ids if ids.count(i) > 1}; print("重複：", dup)
