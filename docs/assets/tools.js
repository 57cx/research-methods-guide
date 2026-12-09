(function () {
  var root = document.getElementById("tools-app");
  if (!root) return;
  var src = root.getAttribute("data-src") || "../tools.json";
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function uniq(arr) { return Array.from(new Set(arr)).filter(Boolean); }
  fetch(src).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }).then(function (data) {
    var tools = data.tools, stages = data.stages, cats = data.categories;
    var levels = ["高", "中", "无"];
    var diffs = ["入门", "中等", "较高"];
    var maint = uniq(tools.map(function (t) { return t.maintenance; }));
    function sel(id, label, opts) {
      return '<select id="' + id + '" aria-label="' + label + '"><option value="">' + label + '：全部</option>' +
        opts.map(function (o) { return '<option>' + esc(o) + '</option>'; }).join("") + "</select>";
    }
    root.innerHTML =
      '<div class="tl-bar">' +
      '<input type="search" id="tl-q" placeholder="搜索名称 / 用途 / 机器人用处…" aria-label="搜索">' +
      sel("tl-stage", "研究阶段", stages) + sel("tl-cat", "类别", cats) + sel("tl-diff", "难度", diffs) +
      sel("tl-lvl", "机器人相关度", levels) + sel("tl-mt", "维护状态", maint) +
      '<select id="tl-sort"><option value="stars">排序：Star 数</option><option value="pushed">排序：最近更新</option><option value="name">排序：名称</option></select>' +
      '<button id="tl-reset" type="button">重置筛选</button></div>' +
      '<div class="tl-meta" id="tl-meta"></div><div id="tl-list"></div>';
    var $ = function (id) { return document.getElementById(id); };
    function render() {
      var q = $("tl-q").value.trim().toLowerCase(), st = $("tl-stage").value, ct = $("tl-cat").value,
        df = $("tl-diff").value, lv = $("tl-lvl").value, mt = $("tl-mt").value, so = $("tl-sort").value;
      var out = tools.filter(function (t) {
        if (st && t.stages.indexOf(st) < 0) return false;
        if (ct && t.category !== ct) return false;
        if (df && t.difficulty !== df) return false;
        if (lv && t.robotics_level !== lv) return false;
        if (mt && t.maintenance !== mt) return false;
        if (q) {
          var hay = [t.name, t.purpose, t.robotics_note, t.category, t.full_name, t.gh_description, t.language].join(" ").toLowerCase();
          if (hay.indexOf(q) < 0) return false;
        }
        return true;
      });
      out.sort(function (a, b) {
        if (so === "name") return a.name.localeCompare(b.name);
        if (so === "pushed") return (b.pushed_at || "").localeCompare(a.pushed_at || "");
        return (b.stars || -1) - (a.stars || -1);
      });
      $("tl-meta").innerHTML = "共 <b>" + out.length + "</b> / " + tools.length + " 项 · GitHub 数据取自 API，检索时间：<b>" + esc(data.retrieved_at) + "</b>（Star 数和更新时间会变，请以仓库页面为准）";
      $("tl-list").innerHTML = out.map(function (t) {
        var tags = '<span>' + esc(t.category) + '</span>' + t.stages.map(function (s) { return '<span>' + esc(s) + '</span>'; }).join("") +
          '<span>难度：' + esc(t.difficulty) + '</span>' +
          '<span class="' + (t.robotics_level === "高" ? "hi" : "") + '">机器人相关：' + esc(t.robotics_level) + '</span>';
        if (t.young) tags += '<span class="warn">较新项目（&lt;270 天）</span>';
        if (t.archived) tags += '<span class="warn">已归档</span>';
        if (!t.verified) tags += '<span class="warn">待核实</span>';
        var stat = t.repo ?
          "★ " + (t.stars == null ? "?" : t.stars.toLocaleString()) + " · 最近 push：" + esc(t.pushed_at || "?") + " · " + esc(t.maintenance) +
          (t.license ? " · 许可：" + esc(t.license) : "") + (t.language ? " · " + esc(t.language) : "") :
          esc(t.maintenance);
        return '<div class="tl-card"><h3><a href="' + esc(t.url) + '" target="_blank" rel="noopener">' + esc(t.name) + "</a></h3>" +
          '<div class="tl-tags">' + tags + "</div><p>" + esc(t.purpose) + "</p>" +
          (t.robotics_note ? '<p class="tl-robot"><b>对机器人方向的特别用处：</b>' + esc(t.robotics_note) + "</p>" : "") +
          '<p class="tl-stat">' + stat + "</p></div>";
      }).join("") || "<p>没有符合条件的工具，试试放宽筛选。</p>";
    }
    ["tl-q", "tl-stage", "tl-cat", "tl-diff", "tl-lvl", "tl-mt", "tl-sort"].forEach(function (id) { $(id).addEventListener(id === "tl-q" ? "input" : "change", render); });
    $("tl-reset").addEventListener("click", function () { ["tl-q", "tl-stage", "tl-cat", "tl-diff", "tl-lvl", "tl-mt"].forEach(function (id) { $(id).value = ""; }); $("tl-sort").value = "stars"; render(); });
    render();
  }).catch(function (e) { root.innerHTML = "<p>工具数据加载失败：" + esc(e.message) + "。你也可以直接查看仓库根目录的 <a href='https://github.com/57cx/research-methods-guide/blob/main/tools.json'>tools.json</a>。</p>"; });
})();
