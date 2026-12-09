#!/usr/bin/env python3
"""读取 data/tools_seed.json，实时调用 GitHub API 取 Star 数 / 最近 push / 归档状态，
并检查非 GitHub 链接是否可访问，输出 tools.json（仓库根目录 + docs/tools.json）。
时间一律记为 Asia/Tokyo。无法核实的条目会标 「待核实」，不会编造数字。"""
import json, os, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor

JST = timezone(timedelta(hours=9))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = os.environ.get("GITHUB_TOKEN", "")
NOW = datetime.now(JST)


def http(url, headers=None, method="GET", timeout=25):
    req = urllib.request.Request(url, headers=headers or {}, method=method)
    req.add_header("User-Agent", "research-methods-guide-refresh")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read() if method == "GET" else b""
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:  # noqa
        return 0, str(e).encode()


def gh(repo):
    h = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    for _ in range(3):
        st, body = http(f"https://api.github.com/repos/{repo}", h)
        if st == 200:
            return json.loads(body)
        if st in (404, 451):
            return {"_error": st}
        time.sleep(2)
    return {"_error": st}


def maint(pushed, archived):
    if archived:
        return "已归档（只读）"
    if not pushed:
        return "待核实"
    d = (NOW - datetime.fromisoformat(pushed.replace("Z", "+00:00"))).days
    if d <= 90:
        return "活跃（90 天内有更新）"
    if d <= 365:
        return "维护较慢（1 年内有更新）"
    return "低活跃（超过 1 年无 push）"


def enrich(e):
    e = dict(e)
    if e.get("repo"):
        d = gh(e["repo"])
        if "_error" in d:
            e.update(verified=False, stars=None, pushed_at=None, maintenance="待核实",
                     check=f"GitHub API 返回 {d['_error']}，未能核实")
        else:
            pushed = d.get("pushed_at")
            pj = None
            if pushed:
                pj = datetime.fromisoformat(pushed.replace("Z", "+00:00")).astimezone(JST).strftime("%Y-%m-%d")
            e.update(verified=True, stars=d.get("stargazers_count"), pushed_at=pj,
                     archived=bool(d.get("archived")), maintenance=maint(pushed, d.get("archived")),
                     license=(d.get("license") or {}).get("spdx_id"),
                     gh_description=d.get("description"), full_name=d.get("full_name"),
                     url=d.get("html_url") or e.get("url"), language=d.get("language"),
                     created_at=(d.get("created_at") or "")[:10],
                     young=bool(d.get("created_at")) and (NOW - datetime.fromisoformat(d["created_at"].replace("Z", "+00:00"))).days < 270)
    else:
        st, _ = http(e["url"], {"Accept": "text/html"})
        if st == 405 or st == 0:
            st, _ = http(e["url"], {"Accept": "text/html"}, "GET")
        ok = 200 <= st < 400
        e.update(verified=ok, stars=None, pushed_at=None, maintenance="非 GitHub 项目（无 Star）",
                 check=f"HTTP {st}")
        if not ok and st in (401, 403, 429, 503, 999):
            e["check"] = f"HTTP {st}（站点拦截自动访问，浏览器可打开，待人工核实）"
    return e


def main():
    seed = json.load(open(os.path.join(ROOT, "data", "tools_seed.json"), encoding="utf-8"))
    with ThreadPoolExecutor(8) as ex:
        out = list(ex.map(enrich, seed["tools"]))
    stamp = NOW.strftime("%Y-%m-%d %H:%M")
    res = {"retrieved_at": stamp + " (Asia/Tokyo, UTC+9)", "source": "GitHub REST API /repos/{owner}/{repo}",
           "stages": seed.get("stages", []), "categories": seed.get("categories", []),
           "count": len(out), "tools": out}
    for p in (os.path.join(ROOT, "tools.json"), os.path.join(ROOT, "docs", "tools.json")):
        with open(p, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    bad = [t["name"] for t in out if not t.get("verified")]
    print(f"{len(out)} tools, unverified: {bad}")


if __name__ == "__main__":
    main()
