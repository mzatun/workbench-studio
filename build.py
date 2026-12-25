#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""workbench-studio 构建脚本。

读 manifest.json → 生成门户 index.html 与每个工作台的 works/<slug>/index.html。
新增一个工作台只需：建 works/<slug>/ 目录、放 html、在 manifest.json 加一条，然后跑一次本脚本。

用法：
    python build.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(ROOT, "manifest.json")

KIND_COLOR = {
    "EDU": "#0f766e",
    "ALG": "#1d4ed8",
    "OPS": "#b45309",
    "PROT": "#7c3aed",
    "CONSULT": "#b3243f",
    "GEN": "#475569",
    "DESIGN": "#0e7d99",
}

# 依赖外部 CDN 的页面（3D 视图走 cdnjs 的 three.js r128），如实标注
CDN_FILES = {
    "EDU_AI学习板v3.1-全四季17课.html",
    "EDU_ESP32创客实验工作台v2.0.html",
    "GEN_食品厂房SC布局设计工作台v3.1.html",
}

CSS = """
:root{
  --bg:#f4f7f6; --card:#ffffff; --ink:#0f1c1a; --ink2:#3b4b48; --ink3:#788a86;
  --line:#e0e8e6; --teal:#0f766e; --teal-soft:#eaf5f3; --teal-line:#b6dcd6;
  --shadow:0 1px 2px rgba(15,28,26,.05),0 10px 26px rgba(15,28,26,.07);
  --radius:14px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-size:15.5px;line-height:1.8;
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
  -webkit-font-smoothing:antialiased}
a{color:inherit}
.hero{background:linear-gradient(135deg,#08211e 0%,#0d4741 46%,#0f766e 100%);color:#fff;
  padding:58px 0 46px;margin-bottom:26px;position:relative;overflow:hidden}
.hero::after{content:"";position:absolute;right:-80px;top:-70px;width:400px;height:400px;border-radius:50%;
  background:radial-gradient(circle,rgba(255,255,255,.16),rgba(255,255,255,0) 66%)}
.wrap{max-width:1080px;margin:0 auto;padding:0 26px;position:relative}
.kicker{display:inline-block;font-size:12px;letter-spacing:1.2px;font-weight:600;background:rgba(255,255,255,.16);
  border:1px solid rgba(255,255,255,.3);padding:4px 12px;border-radius:99px;margin-bottom:16px}
.hero h1{font-size:32px;line-height:1.3;margin:0 0 12px;font-weight:800;letter-spacing:-.3px}
.hero p{margin:0;color:rgba(255,255,255,.93);font-size:14.6px;max-width:840px}
.hero-meta{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.hero-meta span{font-size:12.5px;background:rgba(255,255,255,.13);border:1px solid rgba(255,255,255,.24);
  padding:5px 12px;border-radius:8px}
section{margin-top:46px;scroll-margin-top:20px}
.sec-h{display:flex;align-items:flex-start;gap:14px;margin-bottom:18px}
.sec-num{flex:0 0 auto;width:44px;height:44px;border-radius:12px;display:flex;align-items:center;
  justify-content:center;font-size:19px;background:#08211e;color:#fff;font-weight:800}
.s2 .sec-num{background:var(--teal)} .s3 .sec-num{background:#0e7d99}
.s4 .sec-num{background:#b45309} .s5 .sec-num{background:#1d4ed8}
.sec-h h2{margin:0;font-size:22px;font-weight:800;letter-spacing:-.2px;line-height:1.34}
.sec-h .sub{margin:2px 0 0;font-size:13.5px;color:var(--ink3)}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);
  padding:22px 24px;box-shadow:var(--shadow)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.form-card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.form-card .row{display:flex;align-items:center;gap:10px;margin-bottom:6px}
.code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:11.5px;font-weight:700;
  color:#fff;padding:2px 7px;border-radius:6px;letter-spacing:.4px}
.form-card b{font-size:15px}
.form-card p{margin:0;font-size:13.4px;color:var(--ink2);line-height:1.72}
.topic{background:var(--card);border:1px solid var(--line);border-radius:var(--radius);
  padding:20px 22px;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:10px}
.topic h3{margin:0;font-size:18px;font-weight:800;letter-spacing:-.1px}
.topic h3 a{text-decoration:none}
.topic h3 a:hover{color:var(--teal)}
.topic .judge{margin:0;font-size:13.6px;color:var(--ink2);line-height:1.75}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin-top:2px}
.tag{font-size:11.5px;padding:2px 8px;border-radius:99px;background:var(--teal-soft);
  border:1px solid var(--teal-line);color:#0b5851;font-weight:600}
.topic .foot{margin-top:auto;display:flex;align-items:center;justify-content:space-between;
  gap:10px;padding-top:10px;border-top:1px dashed var(--line);font-size:12.6px;color:var(--ink3)}
.open{display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-weight:700;font-size:13px;
  color:#fff;background:var(--teal);padding:7px 14px;border-radius:8px}
.open:hover{background:#0b5f58}
.filters{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:18px}
.filters .lbl{font-size:12.5px;color:var(--ink3);margin-right:2px}
.chip{font-size:12.6px;padding:5px 12px;border-radius:99px;border:1px solid var(--line);
  background:#fff;color:var(--ink2);cursor:pointer;user-select:none}
.chip.on{background:#08211e;border-color:#08211e;color:#fff;font-weight:600}
.why{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px}
.why div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}
.why b{display:block;font-size:14.5px;margin-bottom:6px}
.why p{margin:0;font-size:13.4px;color:var(--ink2);line-height:1.75}
.steps{counter-reset:s;margin:0;padding:0;list-style:none}
.steps li{counter-increment:s;position:relative;padding-left:34px;margin-bottom:12px;font-size:14px;color:var(--ink2)}
.steps li::before{content:counter(s);position:absolute;left:0;top:3px;width:22px;height:22px;border-radius:7px;
  background:var(--teal-soft);border:1px solid var(--teal-line);color:#0b5851;font-size:12px;font-weight:700;
  display:flex;align-items:center;justify-content:center}
code.k{background:#eef3f2;border:1px solid var(--line);border-radius:5px;padding:1px 6px;
  font-family:ui-monospace,Menlo,monospace;font-size:12.8px}
footer{margin:52px 0 40px;font-size:13px;color:var(--ink3)}
footer .sister{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
footer .sister a{font-size:12.8px;text-decoration:none;background:#fff;border:1px solid var(--line);
  padding:6px 12px;border-radius:99px;color:var(--ink2)}
.crumb{font-size:13px;color:var(--ink3);margin:26px 0 10px}
.crumb a{text-decoration:none;color:var(--teal)}
.topic-head{background:linear-gradient(135deg,#08211e 0%,#0d4741 52%,#0f766e 100%);color:#fff;
  border-radius:16px;padding:30px 32px;box-shadow:var(--shadow)}
.topic-head h1{margin:0 0 10px;font-size:27px;font-weight:800;letter-spacing:-.2px}
.topic-head .judge{margin:0;font-size:14.2px;color:rgba(255,255,255,.93);max-width:900px}
.topic-head .meta{display:flex;flex-wrap:wrap;gap:9px;margin-top:18px}
.topic-head .meta span{font-size:12.3px;background:rgba(255,255,255,.14);
  border:1px solid rgba(255,255,255,.26);padding:4px 11px;border-radius:7px}
.group{margin-top:26px}
.group-h{display:flex;align-items:baseline;gap:10px;margin-bottom:10px}
.group-h b{font-size:16px}
.group-h span{font-size:12.8px;color:var(--ink3)}
.item{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;
  display:flex;gap:16px;align-items:flex-start;margin-bottom:12px;box-shadow:var(--shadow)}
.item .body{flex:1 1 auto;min-width:0}
.item h4{margin:0 0 4px;font-size:15.4px;font-weight:700}
.item h4 a{text-decoration:none}
.item h4 a:hover{color:var(--teal)}
.item p{margin:0 0 6px;font-size:13.4px;color:var(--ink2);line-height:1.74}
.item .fname{font-family:ui-monospace,Menlo,monospace;font-size:11.8px;color:var(--ink3);
  word-break:break-all}
.item .side{flex:0 0 auto;display:flex;flex-direction:column;align-items:flex-end;gap:8px}
.item .size{font-size:11.8px;color:var(--ink3)}
.item .cdn{font-size:11.4px;color:#b45309;border:1px solid #f0d9b8;background:#fdf6ec;
  padding:1px 7px;border-radius:99px}
.also{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.also a{font-size:13px;text-decoration:none;background:#fff;border:1px solid var(--line);
  padding:7px 14px;border-radius:8px;color:var(--ink2)}
.also a:hover{border-color:var(--teal-line);color:var(--teal)}
@media(max-width:820px){
  .grid2,.grid3,.why{grid-template-columns:1fr}
  .item{flex-direction:column}
  .item .side{align-items:flex-start;flex-direction:row}
  .hero h1{font-size:26px}
}
"""

SCRIPT = """<script>
(function(){
  var subj = '', kind = '';
  var cards = [].slice.call(document.querySelectorAll('#works .topic'));
  function apply(){
    cards.forEach(function(c){
      var okS = !subj || c.getAttribute('data-subject') === subj;
      var okK = !kind || (' ' + c.getAttribute('data-kinds') + ' ').indexOf(' ' + kind + ' ') > -1;
      c.style.display = (okS && okK) ? '' : 'none';
    });
  }
  document.querySelectorAll('.chip[data-subj]').forEach(function(el){
    el.addEventListener('click', function(){
      document.querySelectorAll('.chip[data-subj]').forEach(function(x){ x.classList.remove('on'); });
      el.classList.add('on'); subj = el.getAttribute('data-subj'); apply();
    });
  });
  document.querySelectorAll('.chip[data-kind]').forEach(function(el){
    el.addEventListener('click', function(){
      document.querySelectorAll('.chip[data-kind]').forEach(function(x){ x.classList.remove('on'); });
      el.classList.add('on'); kind = el.getAttribute('data-kind'); apply();
    });
  });
})();
</script>"""


def load():
    with open(MANIFEST, encoding="utf-8") as f:
        return json.load(f)


def human(n):
    if n >= 1024 * 1024:
        return "%.1f MB" % (n / 1024.0 / 1024.0)
    return "%d KB" % max(1, round(n / 1024.0))


def kind_map(man):
    return {k["code"]: k for k in man["kinds"]}


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def item_path(slug, fname):
    return os.path.join(ROOT, "works", slug, fname)


def build_work(man, work, km):
    slug = work["slug"]
    total = 0
    codes = []
    groups = []
    for code, k in km.items():
        items = [it for it in work["items"] if it["code"] == code]
        if not items:
            continue
        codes.append(code)
        rows = []
        for it in items:
            p = item_path(slug, it["file"])
            size = os.path.getsize(p) if os.path.exists(p) else 0
            total += size
            cdn = ('<span class="cdn">3D 走 CDN，需联网</span>'
                   if it["file"] in CDN_FILES else "")
            rows.append("""
      <div class="item">
        <div class="body">
          <h4><a href="{file}" target="_blank" rel="noopener">{title}</a></h4>
          <p>{use}</p>
          <div class="fname">{file}</div>
        </div>
        <div class="side">
          <span class="size">{size}</span>{cdn}
          <a class="open" href="{file}" target="_blank" rel="noopener">打开 →</a>
        </div>
      </div>""".format(file=it["file"], title=esc(it["title"]), use=esc(it["use"]),
                       size=human(size), cdn=cdn))
        groups.append("""
  <div class="group">
    <div class="group-h">
      <span class="code" style="background:{color}">{code}</span>
      <b>{name}</b>
      <span>{use}</span>
    </div>{rows}
  </div>""".format(color=KIND_COLOR.get(code, "#475569"), code=code, name=km[code]["name"],
                   use=esc(km[code]["use"]), rows="".join(rows)))

    others = [w for w in man["works"] if w["slug"] != slug]
    also = "".join('<a href="../{s}/">← {t}</a>'.format(s=o["slug"], t=esc(o["title"])) for o in others)

    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="{title}：{n} 个自包含单文件工作台（{codes}），嘉应学院工作台专题库。">
<title>{title} · 工作台专题库</title>
<style>{css}</style>
</head>
<body>
<div class="wrap">
  <div class="crumb"><a href="../../index.html">工作台专题库</a> / {subject} / {title}</div>
  <div class="topic-head">
    <h1>{title}</h1>
    <p class="judge">{judge}</p>
    <div class="meta">
      <span>{subject}</span>
      <span>{n} 个页面 · {nc} 类工作台</span>
      <span>合计 {total}</span>
      <span>纯静态，无需后端</span>
    </div>
  </div>
{groups}
  <div class="also">
    <a href="../../index.html">↑ 返回专题库</a>{also}
  </div>
  <footer>
    <div>嘉应学院 · 工作台专题库 · 同一套页面既是演示也是干活的地方。文件体积由构建脚本实测；标「3D 走 CDN」的页面需联网加载 three.js，其余离线可开。</div>
  </footer>
</div>
</body>
</html>
""".format(title=esc(work["title"]), n=len(work["items"]), codes=" / ".join(codes),
           subject=esc(work["subject"]), judge=esc(work["judgement"]), css=CSS,
           total=human(total), nc=len(codes), groups="".join(groups), also=also)

    os.makedirs(os.path.join(ROOT, "works", slug), exist_ok=True)
    with open(os.path.join(ROOT, "works", slug, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    return len(work["items"]), total


def build_portal(man, km):
    works = man["works"]
    n_items = sum(len(w["items"]) for w in works)
    used = []
    for w in works:
        for it in w["items"]:
            if it["code"] not in used:
                used.append(it["code"])
    used = [c for c in km if c in used]
    subjects = []
    for w in works:
        if w["subject"] not in subjects:
            subjects.append(w["subject"])
    n_cdn = sum(1 for w in works for it in w["items"] if it["file"] in CDN_FILES)

    kind_cards = "".join("""
    <div class="form-card">
      <div class="row"><span class="code" style="background:{c}">{code}</span><b>{name}</b></div>
      <p>{use}</p>
    </div>""".format(c=KIND_COLOR.get(k["code"], "#475569"), code=k["code"], name=esc(k["name"]),
                     use=esc(k["use"])) for k in man["kinds"])

    subj_chips = "".join('<span class="chip" data-subj="{s}">{s}</span>'.format(s=esc(s)) for s in subjects)
    kind_chips = "".join('<span class="chip" data-kind="{c}">{code} {name}</span>'.format(
        c=c, code=c, name=esc(km[c]["name"])) for c in used)

    work_cards = []
    for w in works:
        size = 0
        for it in w["items"]:
            p = item_path(w["slug"], it["file"])
            if os.path.exists(p):
                size += os.path.getsize(p)
        codes = []
        for it in w["items"]:
            if it["code"] not in codes:
                codes.append(it["code"])
        tags = "".join('<span class="tag">{c} {n}</span>'.format(c=c, n=esc(km[c]["name"])) for c in codes)
        work_cards.append("""
    <div class="topic" data-kinds="{kl}" data-subject="{s}">
      <h3><a href="works/{slug}/">{title}</a></h3>
      <p class="judge">{judge}</p>
      <div class="tags">{tags}</div>
      <div class="foot">
        <span>{subject} · {n} 个页面 · {size}</span>
        <a class="open" href="works/{slug}/">进入专题 →</a>
      </div>
    </div>""".format(kl=" ".join(codes), s=esc(w["subject"]), slug=w["slug"], title=esc(w["title"]),
                     judge=esc(w["judgement"]), tags=tags, subject=esc(w["subject"]),
                     n=len(w["items"]), size=human(size)))

    html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="工作台专题库：{nw} 个工作台、{ni} 个自包含单文件页面（课堂实验／算法演示／运营策划／3D 原型／诊断咨询／图纸生成／设计工作流），按工作台归档，纯静态托管。">
<title>{title} · {owner}</title>
<style>{css}</style>
</head>
<body>
<div class="hero">
  <div class="wrap">
    <div class="kicker">嘉应学院 · 工作台专题库</div>
    <h1>{title}</h1>
    <p>{subtitle}</p>
    <div class="hero-meta">
      <span>{nw} 个工作台</span>
      <span>{ni} 个自包含页面</span>
      <span>{nf} 类用途</span>
      <span>纯静态 · 无需后端</span>
    </div>
  </div>
</div>
<div class="wrap">

<section class="s2">
  <div class="sec-h">
    <div class="sec-num">1</div>
    <div><h2>七类用途，各管一段</h2>
    <p class="sub">共 {nf_all} 类，当前 {nw} 个工作台用到其中 {nf} 类。用途是横向标签，跨行业通用，所以它不占目录，只作筛选</p></div>
  </div>
  <div class="grid3">{kind_cards}</div>
</section>

<section class="s3">
  <div class="sec-h">
    <div class="sec-num">2</div>
    <div><h2>按工作台归档的专题</h2>
    <p class="sub">一件事一页：填什么、出什么、替不替代旧版，都在这一页说清</p></div>
  </div>
  <div class="filters">
    <span class="lbl">场景</span><span class="chip on" data-subj="">全部</span>{subj_chips}
  </div>
  <div class="filters">
    <span class="lbl">用途</span><span class="chip on" data-kind="">全部</span>{kind_chips}
  </div>
  <div class="grid2" id="works">{work_cards}
  </div>
</section>

<section class="s4">
  <div class="sec-h">
    <div class="sec-num">3</div>
    <div><h2>为什么按工作台归档，不按用途归档</h2>
    <p class="sub">三条取舍依据，通用到下一个工作台</p></div>
  </div>
  <div class="why">
    <div><b>同一个工作台会跨好几类用途</b><p>创客编程工作台里同时有课堂实验台和算法演示台，食品车间那套里既有布局设计又有 CAD 生成。按用途分目录，一个工作台就要被拆到两三个目录里；按工作台分，用途只是页面上的标签。</p></div>
    <div><b>版本迭代是常态，目录必须跟着产品走</b><p>这批目录里，单个产品最多攒到 4 个版本（PosterCraft v0.2／v0.2.1／v0.3／v0.22，咨询工作台 v0／v1／v2／正式版）。入库只留最新一版，旧版交给 git 历史——目录跟着产品走，替换才不会留下一堆 _v2 副本。</p></div>
    <div><b>看的人要的是「能直接打开干活」</b><p>工作台不是拿来讲的，是拿来做事的。一页一个工作台，进去就是可点的界面；把五六个工作台塞进一页，手机上第一屏什么都点不到。</p></div>
  </div>
</section>

<section class="s5">
  <div class="sec-h">
    <div class="sec-num">4</div>
    <div><h2>加一个新工作台怎么做</h2>
    <p class="sub">全站数据只在一个 manifest.json 里，加工作台不动页面代码</p></div>
  </div>
  <div class="card">
    <ol class="steps">
      <li>建目录 <code class="k">works/&lt;slug&gt;/</code>，把该工作台的 html 放进去，文件名前置用途码，例如 <code class="k">GEN_食品厂房SC布局设计工作台v3.1.html</code>。</li>
      <li>在 <code class="k">manifest.json</code> 的 works 里加一条：slug、标题、场景、一句判断、items 列表（用途码 + 标题 + 文件名 + 这个页面解决什么）。</li>
      <li>在仓库根目录跑 <code class="k">python build.py</code>，门户与工作台页自动重生成，文件体积按实际字节数写入页面。</li>
      <li>提交推送。GitHub Pages 静态托管，不需要数据库，不需要后端；涉及版本的只留最新一版，旧版靠 git 历史。</li>
    </ol>
  </div>
</section>

<footer>
  <div>内容：{owner} · 更新 {updated}。{ni} 个页面中 {ncdn} 个的 3D 视图走 cdnjs 的 three.js r128，需联网；其余页面离线即可打开。体积与数量由构建脚本实测，不含估算。</div>
  <div class="sister">
    <a href="https://mzatun.github.io/">个人主页</a>
    <a href="https://mzatun.github.io/kv-studio/">知识可视化专题库</a>
    <a href="https://mzatun.github.io/jyedu-gis-tutorial/">GIS 基础软件教程</a>
    <a href="https://mzatun.github.io/gee-tutorial/">GEE 遥感智能计算</a>
    <a href="https://mzatun.github.io/oge-tutorial/">OGE 开放地球引擎</a>
  </div>
</footer>
</div>
{script}
</body>
</html>
""".format(nw=len(works), ni=n_items, nf=len(used), title=esc(man["site"]["title"]),
           owner=esc(man["site"]["owner"]), subtitle=esc(man["site"]["subtitle"]), css=CSS,
           kind_cards=kind_cards, subj_chips=subj_chips, kind_chips=kind_chips,
           work_cards="".join(work_cards), updated=esc(man["site"]["updated"]), script=SCRIPT,
           nf_all=len(man["kinds"]), ncdn=n_cdn)

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    return len(works), n_items, len(used)


def main():
    if not os.path.exists(MANIFEST):
        sys.exit("找不到 manifest.json")
    man = load()
    km = kind_map(man)
    missing = []
    for w in man["works"]:
        for it in w["items"]:
            if not os.path.exists(item_path(w["slug"], it["file"])):
                missing.append(os.path.join("works", w["slug"], it["file"]))
    if missing:
        print("缺失文件，未生成：")
        for m in missing:
            print("  " + m)
        sys.exit(1)
    for w in man["works"]:
        n, total = build_work(man, w, km)
        print("工作台 %-22s %2d 个页面  %s" % (w["slug"], n, human(total)))
    nw, ni, nf = build_portal(man, km)
    print("门户：%d 个工作台 / %d 个页面 / %d 类用途" % (nw, ni, nf))


if __name__ == "__main__":
    main()
