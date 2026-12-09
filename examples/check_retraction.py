"""查一组 DOI 是否有撤稿、更正、关注声明等“更新通知”（Crossref REST API，含 Retraction Watch 数据）。
原理：Crossref 中撤稿/更正通知本身是一条记录，它的 update-to 字段指向被更新的原文；
用 filter=updates:<DOI> 可以反查“有哪些通知更新了这篇原文”。
用法: python examples/check_retraction.py 10.xxxx/yyy [10.xxxx/zzz ...]
注意：查不到通知 ≠ 一定没有问题（出版方可能未登记）；查到“correction”也不等于论文不可信，要读通知原文。
"""
import json, sys, time, urllib.parse, urllib.request

UA = "research-methods-guide/0.1 (mailto:example@example.com)"  # 请换成你自己的邮箱

def updates_for(doi):
    url = "https://api.crossref.org/works?rows=20&filter=updates:" + urllib.parse.quote(doi, safe="")
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["message"]["items"]
        except Exception as e:  # 网络偶发错误时重试
            err = e; time.sleep(2)
    raise err

for doi in sys.argv[1:] or ["10.1016/S0140-6736(97)11096-0", "10.1371/journal.pbio.1001745"]:
    items = updates_for(doi)
    print(f"== {doi}")
    if not items:
        print("   未查到更新通知")
    for it in items:
        for u in it.get("update-to", []):
            if u.get("DOI", "").lower() != doi.lower():
                continue
            date = "-".join(str(x) for x in u.get("updated", {}).get("date-parts", [[""]])[0])
            title = (it.get("title") or [""])[0]
            print(f"   [{u.get('type')}] {date} 来源={u.get('source', '?')} 通知={it['DOI']} 「{title}」")
    time.sleep(1)
