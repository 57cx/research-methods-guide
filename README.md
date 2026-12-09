# 科研方法与 AI 工具链

一本写给工科研究生的**中文**科研指南：科研思想 → 从选题到答辩的全流程方法 → 每个阶段怎么用 AI（含风险与规范）→ 工具链与路线图，外加一份**可搜索、可筛选**的科研与 AI 工具清单（`tools.json`）。

- 在线阅读：<https://57cx.github.io/research-methods-guide/>
- 工具情报页：<https://57cx.github.io/research-methods-guide/tools/>
- 仓库：<https://github.com/57cx/research-methods-guide>

> 作者是一名研二的工科硕士生（方向：四足机器人 + 机械臂的精细抓取），所以示例常来自移动操作与抓取；但方法适用于多数做实验的工科方向。书中凡编造的数字，正文都标为“假设/示范/合成”，不可当作文献结论引用。

## 内容结构

| 部分 | 章节 |
|---|---|
| 第一部分　科研思想 | 第 1–5 章 |
| 第二部分　方法全流程 | 第 6–18 章（选题、文献、问题与假设、实验设计、执行与可复现、统计、画图、写作、故事线与闭环、投稿与回复、开题、答辩、时间与导师） |
| 第三部分　AI 辅助科研 | 第 19–24 章（总论与绿/黄/红分级；选题、文献与引用核验、实验与代码与分析、写作与绘图、投稿答辩与治理） |
| 第四部分　工具链实战 | 第 25–27 章（底座、真机与仿真工作流、26 周路线图） |
| 附录 | A 术语表；B 模板/清单/脚本索引；C 参考文献汇总（自动生成）；D 待核实清单（自动生成）；E 开题与答辩问题库；F 统计方法速查 |
| 工具情报 | 248 项工具（219 项 GitHub、29 项非 GitHub），含 Star、最近推送、维护状态、难度、对机器人方向的用处 |
| 案例研究 | `docs/case-study/`：由另一位协作者提供的一篇初稿的诊断与重写（与本指南第 14 章对应） |

## 写作原则

1. **不编造**：每个引用的法规、论文、书籍、工具都给出我打开过或用 Crossref / arXiv / GitHub API 核对过的链接；没能核对的写“待核实”（汇总见附录 D）。
2. **区分事实、示例、建议**：见站内“阅读指南”。
3. **讲为什么**：每个方法说明它防的是哪种错误。

## 本地构建

```bash
pip install -r requirements.txt
mkdir -p docs/assets && curl -fsSL -o docs/assets/mermaid.min.js https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js
pip install matplotlib numpy
mkdir -p docs/assets/img && python examples/make_figures_demo.py docs/assets/img && python examples/robot_figures_demo.py docs/assets/img
cp tools.json docs/tools.json
mkdocs build --strict
```

`mkdocs serve` 可本地预览。站点由 GitHub Actions（`.github/workflows/pages.yml`）构建并发布到 GitHub Pages；工作流每周一刷新 `tools.json` 的 Star 与最近推送（用 GitHub API）。

## 脚本

| 路径 | 作用 |
|---|---|
| `scripts/refresh_tools.py` | 用 GitHub API 刷新 `tools.json` 的 Star、最近推送、维护状态 |
| `scripts/gen_nav.py` | 根据章节/附录文件重新生成 `mkdocs.yml` 的导航 |
| `scripts/gen_appendix.py` | 从各章汇总参考文献（附录 C）与“待核实”条目（附录 D） |
| `scripts/gen_site_json.py` | 生成根目录 `site.json` 与 `feed.json`（供 han-learning-hub 收录） |
| `examples/*.py` | 各章配套的可运行示例（统计、画图、记录器、引用核验、改写报警、项目脚手架、手眼标定合成实验等；索引见附录 B） |

`examples/rs_capture.py`（RealSense 采集）**没有在真机上运行过**，仅做了语法检查，文件头已注明。

## 机器可读文件

- `tools.json`：工具清单（含检索时间，按东京时间标注）。
- `site.json`、`feed.json`：站点清单与文章清单（每章一篇带日期的文章）。

## 许可证

尚未指定。在作者选定之前，请把本仓库当作“保留所有权利”处理；如需引用或转载请先联系作者。
