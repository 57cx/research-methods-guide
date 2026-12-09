#!/usr/bin/env python3
"""生成仓库根目录的 site.json 与 feed.json，供 han-learning-hub 自动收录。
- feed.json：{"articles":[{title,url,date,summary,tags}]}（hub 首选的文章清单格式）
- site.json：站点清单（name/description/url/sections/counts/articles），不声明 data.daily_index
每次增删章节后运行： python scripts/gen_site_json.py
"""
import glob, json, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://57cx.github.io/research-methods-guide/"


def fm(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    d = {}
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            d[k.strip()] = v.strip()
    body = t[m.end():] if m else t
    return d, body


def cjk(s):
    return len(re.findall(r"[\u4e00-\u9fff]", s))


def parse_tags(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip() for x in v[1:-1].split(",") if x.strip()]
    return []


articles, chars = [], 0
def add(path, url_path):
    global chars
    d, body = fm(path)
    chars += cjk(body)
    articles.append({
        "title": d.get("title", os.path.basename(path)).strip('"'),
        "url": BASE + url_path,
        "date": d.get("date", "2026-12-09"),
        "summary": d.get("summary", ""),
        "tags": parse_tags(d.get("tags", "")),
    })

n_ch = 0
for p in sorted(glob.glob(os.path.join(ROOT, "docs/chapters/ch*.md"))):
    add(p, "chapters/" + os.path.basename(p)[:-3] + "/"); n_ch += 1
n_app = 0
for p in sorted(glob.glob(os.path.join(ROOT, "docs/appendix/app*.md"))):
    add(p, "appendix/" + os.path.basename(p)[:-3] + "/"); n_app += 1

tools = json.load(open(os.path.join(ROOT, "tools.json"), encoding="utf-8"))
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d")
articles.append({
    "title": "工具情报：可搜索、可筛选的科研与 AI 工具清单",
    "url": BASE + "tools/",
    "date": today,
    "summary": f"{len(tools['tools'])} 个工具，含用途、阶段、难度、Star 数与最近维护情况，并标注对机器人方向的特别用处。",
    "tags": ["工具情报"],
})
articles.sort(key=lambda a: a["title"])  # 稳定顺序；hub 会按 date 排序

site = {
    "name": "科研方法与 AI 工具链",
    "title": "科研方法与 AI 工具链",
    "description": "写给工科研究生的中文科研指南：科研思想、从选题到答辩的全流程方法、每个阶段怎么用 AI（含风险与规范）、绑定四足+机械臂硬件的工具链，以及一份可搜索的工具清单。",
    "简介": "写给工科研究生的中文科研指南（含 AI 辅助科研与工具情报）。",
    "language": "zh-CN",
    "repo": "57cx/research-methods-guide",
    "url": BASE,
    "base_path": "/research-methods-guide/",
    "updated": today,
    "sections": [
        {"id": "guide", "title": "阅读指南", "path": "guide/"},
        {"id": "chapters", "title": "章节（第 1–27 章）", "path": "chapters/"},
        {"id": "appendix", "title": "附录", "path": "appendix/"},
        {"id": "tools", "title": "工具情报", "path": "tools/"},
        {"id": "case-study", "title": "案例研究：把论文讲成闭环", "path": "case-study/"},
    ],
    "counts": {"chapters": n_ch, "appendices": n_app, "tools": len(tools["tools"]), "cjk_characters": chars},
    "tools_retrieved_at": tools.get("retrieved_at"),
    "articles": articles,
}
json.dump(site, open(os.path.join(ROOT, "site.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump({"articles": articles}, open(os.path.join(ROOT, "feed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("articles:", len(articles), "chapters:", n_ch, "chars:", chars, "tools:", len(tools["tools"]))
