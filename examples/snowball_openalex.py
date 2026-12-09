"""用 OpenAlex 做“滚雪球”检索：给定一篇种子论文的 DOI，取出
(1) 它引用的论文（后向）和 (2) 引用它的论文（前向），按被引数排序。
用法: python snowball_openalex.py 10.48550/arXiv.2409.09491 [你的邮箱或 api_key]
"""
import sys, time, requests

BASE = "https://api.openalex.org"

def get(path, params, key=None):
    params = dict(params)
    if key:
        params["api_key" if "@" not in key else "mailto"] = key
    for _ in range(4):
        r = requests.get(f"{BASE}{path}", params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(3); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("OpenAlex 限流，请稍后重试或申请免费 key")

def short(w):
    return f"{w.get('publication_year')} | {w.get('cited_by_count'):>5} | {w.get('title')}"

def main(doi, key=None):
    seed = get(f"/works/https://doi.org/{doi}", {"select": "id,title,publication_year,referenced_works"}, key)
    print("种子:", seed["title"], seed["publication_year"])
    refs = seed["referenced_works"]
    print(f"\n后向：它引用了 {len(refs)} 篇（取被引数最高的 10 篇）")
    if refs:
        ids = "|".join(r.rsplit("/", 1)[-1] for r in refs[:50])
        out = get("/works", {"filter": f"openalex_id:{ids}", "sort": "cited_by_count:desc",
                             "per-page": 10, "select": "title,publication_year,cited_by_count"}, key)
        for w in out["results"]:
            print(" ", short(w))
    sid = seed["id"].rsplit("/", 1)[-1]
    out = get("/works", {"filter": f"cites:{sid}", "sort": "cited_by_count:desc", "per-page": 10,
                         "select": "title,publication_year,cited_by_count"}, key)
    print(f"\n前向：引用它的论文共 {out['meta']['count']} 篇（取被引数最高的 10 篇）")
    for w in out["results"]:
        print(" ", short(w))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
