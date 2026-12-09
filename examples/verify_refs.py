#!/usr/bin/env python3
"""批量核验参考文献：用 DOI 去 Crossref 取真实元数据，和你(或 AI)给出的题名对比。

用法：
    python verify_refs.py refs.csv
refs.csv 至少两列：doi,title（可有表头）；title 是“待核验的题名”。
输出：每行一个结论 OK / TITLE_MISMATCH / NOT_FOUND，并打印 Crossref 返回的真实题名、期刊、年份。

注意：
- 只能核验“有 DOI 的条目”。没有 DOI 的（很多会议论文、arXiv 预印本）要另查 arXiv/DBLP/出版社页面；
- 题名相似度只是辅助：OK 不代表“作者、年份、结论都对”，仍要打开原文核对；
- Crossref 礼貌用法：在 User-Agent 里写上你的邮箱（见 mailto 变量）。
"""
import csv, difflib, json, re, sys, time, urllib.parse, urllib.request

MAILTO = "your_email@example.com"   # 换成你自己的邮箱（Crossref 的 polite pool 建议）


def norm(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s or "")            # 去掉 Crossref 题名里可能的 HTML 标签
    s = re.sub(r"[^0-9a-zA-Z\u4e00-\u9fff]+", " ", s).lower()
    return re.sub(r"\s+", " ", s).strip()


def crossref(doi: str):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi.strip())
    req = urllib.request.Request(url, headers={"User-Agent": f"refcheck/0.1 (mailto:{MAILTO})"})
    for attempt in range(5):                       # 429（限流）时指数退避重试
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["message"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 503) and attempt < 4:
                time.sleep(2 ** attempt)
                continue
            raise


def main(path: str):
    rows = list(csv.reader(open(path, encoding="utf-8")))
    if rows and rows[0] and rows[0][0].lower() == "doi":
        rows = rows[1:]
    bad = 0
    for row in rows:
        if len(row) < 2:
            continue
        doi, claimed = row[0].strip(), row[1].strip()
        m = crossref(doi)
        if m is None:
            print(f"NOT_FOUND       {doi}  | 你给的题名: {claimed}")
            bad += 1
        else:
            real = (m.get("title") or [""])[0]
            ratio = difflib.SequenceMatcher(None, norm(claimed), norm(real)).ratio()
            year = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
            venue = (m.get("container-title") or [""])[0]
            tag = "OK            " if ratio >= 0.85 else "TITLE_MISMATCH"
            if tag != "OK            ":
                bad += 1
            print(f"{tag}  {doi}  sim={ratio:.2f}\n    真实: {real} | {venue} | {year}\n    你给: {claimed}")
        time.sleep(0.2)
    print(f"\n共 {len(rows)} 条，需要人工复查 {bad} 条")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
