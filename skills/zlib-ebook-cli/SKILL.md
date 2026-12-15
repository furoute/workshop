---
name: zlib-ebook-cli
description: Use when agent 要找电子书、下书、或查书中资料。zlib 命令行工具，零依赖，搜书不扣额度。
---

# zlib：命令行找书、下书

> 一个 Go 写的单文件工具，把 Z-Library 的搜索/下载变成命令。
> **核心价值：agent 不用浏览器、不用登录态托管，一条命令就能查书。**

## 零、什么时候用这个技能

```
✅ 想查某本书有没有、什么版本、什么格式
✅ 想按作者/年份/语言批量查
✅ 要下载电子书
✅ 要发 Kindle 或导微信读书
✅ 要下载历史、收藏、热门榜
```

**⇒ 不适合：**需要看书评、需要完整内容简介（工具没有这个字段）。

---

## 一、是什么

| 项 | 值 |
|---|---|
| 仓库 | `github.com/heartleo/zlib` |
| 语言/协议 | Go / MIT |
| 形态 | 单文件 CLI（19 MB），也有 TUI 和 MCP |
| 硬件要求 | 极低，跑一次几十 MB，执行完就退 |
| 唯一开销 | 网络（下载文件时） |

**⇒ 不常驻、不开端口、不装驱动、不依赖浏览器。**

---

## 二、安装

### Linux / macOS

```bash
# 官方脚本（需能访问 GitHub，受限时加 -x 代理）
curl -fsSL https://raw.githubusercontent.com/heartleo/zlib/main/install.sh | sh

# 手动（推荐，避开 GitHub API 限流）
curl -L -o zlib.tar.gz \
  https://github.com/heartleo/zlib/releases/download/v0.0.16/zlib_0.0.16_linux_x86_64.tar.gz
tar -xzf zlib.tar.gz
mkdir -p ~/.local/bin && cp zlib ~/.local/bin/ && chmod +x ~/.local/bin/zlib
zlib version
```

### Windows

```powershell
winget install --id heartleo.zlib --exact
# 装完必须重开终端，或用完整路径：
%LOCALAPPDATA%\Microsoft\WinGet\Links\zlib.exe version
```

---

## 三、首次使用（三步）

```bash
# 1. 找能通的域名
zlib doctor
zlib doctor --proxy http://127.0.0.1:7897    # 直连不通时

# 2. 从结果挑一个登录
zlib login --domain https://<可用域名>
# 交互输入邮箱和密码；登录后域名写进 ~/.config/zlib/.env

# 3. 验证
zlib profile     # 看账号、计划、今日额度
```

**⇒ 走代理的环境要设：**`export ZLIB_PROXY=http://127.0.0.1:7897`

---

## 四、常用命令

### 搜索（不扣额度）

```bash
zlib search "关键词"
zlib search "关键词" --language chinese --ext epub
zlib search "关键词" --from-year 2010 --to-year 2020
zlib search "关键词" --json --count 20      # 给程序用
```

**⇒ 排序：**`--order popular|bestmatch|date|title|year|filesize`

**⇒ 返回字段：**id、hash、name、authors、publisher、year、language、extension、size、isbn、rating、quality、cover、description（可能为空）。

### 下载（每天 10 本）

```bash
zlib download <id:hash> --dir <目录>
zlib download <id:hash> --dir <目录> --json    # 输出真实路径和大小
zlib download <id:hash> --send-to-kindle
zlib download <id:hash> --send-to-weread
```

**⇒ id 格式 `数字:hash`，**hash 是 6 位十六进制。

### 其他

```bash
zlib favorites / history / most-popular / recommended
zlib meta <文件>       # 查/改电子书元数据
zlib tui               # 终端界面
zlib mcp               # MCP 服务（stdio）
zlib config network domain   # 换域名
```

---

## 五、额度

| 操作 | 扣额度 |
|---|---|
| 搜索 / 查详情 / 收藏 / 历史 / 热门 / 元数据 | ❌ 不限 |
| **下载** | ✅ 每天 10 本（注册账号） |
| 未注册 | 每天 5 本 |

**⇒ `zlib profile` 随时查。**

---

## 六、七个坑（都踩过）

**⇒ ① 域名和账号可能不通用**
某个域名浏览器能登，工具报 `Incorrect email or password`，说明该域名的账号体系是分开的。
→ 在 `doctor` 列出、且工具内置支持的域名上注册账号。

**⇒ ② 自建镜像验证必失败**
`zlib mirrors add` 会去访问域名做验证，被 Cloudflare 拦就 403，`--yes` 也绕不过。
→ 只用官方域名。

**⇒ ③ 从浏览器导 cookie 走不通**
Chrome 127+ 的登录 cookie 用 App-Bound Encryption，密钥绑浏览器进程：
关浏览器→密钥失效→解出乱码；不关→数据库被锁→读不了。
→ 别走这条路，直接用账号密码登录。

**⇒ ④ Cloudflare 整页挑战，无头浏览器过不去**
只有一句「正在进行安全验证」，无勾选框、无图片验证，检测浏览器指纹。
→ 需要人操作的场景让人做；能走 CLI 的别碰浏览器。

**⇒ ⑤ GitHub API 限流导致安装失败**
安装脚本调 `releases/latest`，被限流返回 403。
→ 直接写死版本号下 Releases 包。

**⇒ ⑥ Windows 装完命令找不到**
PATH 要重开会话才生效。
→ 用完整路径。

**⇒ ⑦ 简介字段不可靠**
`description` 要么空，要么是扫描目录。
→ 需要真正简介就自己读正文写，或查外部源。

---

## 七、给 agent 的四种用法

```bash
# ① 只查不下（完全免费）
zlib search "书名 作者" --json --count 5

# ② 查→下
zlib search "书名" --json | # 取 id
zlib download <id> --dir ./books --json

# ③ 批量查（不下载，不扣额度）
for q in "书1" "书2"; do zlib search "$q" --json --count 3; done

# ④ MCP 接入
zlib mcp
```

**⇒ 给 agent 挂 MCP 时，**建议只暴露 `search`，**`download` 由人点头。**

---

## 八、和其他工具的分工

| 场景 | 用什么 |
|---|---|
| 查书有没有、什么版本 | zlib search（免费） |
| 下书 | zlib download（每天 10 本） |
| 看封面、目录 | search 的 JSON 里有 cover/description |
| 真正的书评简介 | 外部源（豆瓣、出版社页） |
| 需要登录态的网页 | 人做，或 Playwright 有头 |

**⇒ 一句话：**能在 CLI 干的别开浏览器，**能走 API 的别开无头浏览器。**

---

## 九、速查

```
doctor   → 找可用域名
login    → 登录（--domain 必给）
profile  → 查额度和账号
search   → 搜（不扣额度，--json 给程序）
download → 下（扣额度，id:hash 格式）
mcp      → 给 agent 当工具
```

**⇒ 三条铁律：**

```
① 域名只用 doctor 列出的那批
② 账号密码登录，别折腾 cookie
③ 搜索免费、下载收费，看清楚再用
```

---

## 十、EPUB → PDF（含深色版）

> 下了 EPUB 但手机上没有阅读器？转 PDF 最省事。**直接出深色版，不用阅读器滤镜。**

### 为什么不用「整页反色」

```
整页反色 → 图片会变成底片（水墨画变负片）
生成时改色 → 图片保持原样，只有文字和底色变
```

**⇒ 用后者。**

### 现成脚本

技能里带了一个 `scripts/epub2pdf.py`：

```bash
# 依赖（一次装好）
pip install ebooklib pymupdf

# 浅色版（默认）
python3 scripts/epub2pdf.py book.epub

# 深色版（黑底白字）
python3 scripts/epub2pdf.py book.epub --dark

# 指定输出和尺寸
python3 scripts/epub2pdf.py book.epub --dark -o out.pdf --size 420x640
```

**⇒ 实测：**19 万字的小说 → 366 页 / 8.89 MB，几秒完成。

### 配色

| 版本 | 底色 | 字色 |
|---|---|---|
| 浅色 | `#fdfcf8`（米白） | `#222` |
| 深色 | `#121212`（近黑） | `#d8d8d8`（浅灰白） |

**⇒ 深色不用纯黑纯白：**`#000`/`#fff` 对比过强反而刺眼，**深灰配浅灰刚刚好。**

### 关键实现点（踩过的坑）

**⇒ ① `fitz.Story` 不吃 `body` 的 background**

```python
# 错：正文区域仍是白底
story.place(fitz.Rect(22, 22, W-22, H-22))

# 对：给整个页面矩形，body 背景才铺满
story.place(fitz.Rect(0, 0, W, H))
```

**⇒ ② 页面尺寸**

```python
W, H = 420, 640      # A5 竖版，手机屏友好
```

**⇒ ③ 图片要转 base64 内联**

EPUB 里的 `<img src="images/00001.jpeg">` 换成 `data:image/jpeg;base64,...`，否则转出来没图。

**⇒ ④ 只保留 spine 顺序**

EPUB 里的 HTML 文件顺序 ≠ 阅读顺序，**必须按 `book.spine` 走。**

### 结果对比

| | 原始 PDF（扫描） | 转出的 PDF |
|---|---|---|
| 大小 | 37.62 MB | 8.89 MB |
| 文字 | 图片，不能搜 | **真文字，能搜能复制** |
| 深色 | 不支持 | **支持** |
| 手机阅读 | 需缩放 | **A5 直接看** |

### 一句话总结

**⇒ 有 EPUB 就别下 PDF。**

**⇒ 必须 PDF 时，**自己从 EPUB 转，**顺带出深色版。**

---

## 十一、现成 PDF 转深色版（没有 EPUB 时）

> 别人的 PDF（白皮书、教材、报告）想黑底白字看，又没源文件。**改内容流，不重排、不丢文字层。**

### 两条路，选后者

```
整页 rasterize + 反色    文字变图片，不能搜，体积涨 5-20 倍
改 content stream 颜色   文字层保留，图不动，体积几乎不变   ← 用这个
```

### 三个关键动作

**⇒ ① 文字层：改颜色操作符**

```python
# 每页 content stream 里替换 rg/RG：
#   黑(0,0,0)      → 纯白 1.0
#   白底(1,1,1)    → 0.04 深底
# 再在每页开头注入一个背景矩形
bg = f"q 0.04 0.04 0.04 rg 0 0 {W} {H} re f Q\n"
d.update_stream(xref, bg.encode() + new_stream, compress=True)
```

**⇒ ② 插图：不改色，外面盖白底块**

```python
pg.delete_image(xref)          # 先删原图（否则白框盖在图上）
sh.draw_rect(box); sh.finish(color=(1,1,1), fill=(1,1,1)); sh.commit()
pg.insert_image(rect, stream=jpg)
```

**⇒ ③ 带 /SMask 的透明图：必须自己合成白底**

```python
m = re.search(r"/SMask\s+(\d+)\s+0\s+R", d.xref_object(xref))
if m:
    alpha = fitz.Pixmap(d, int(m.group(1))).samples   # 灰度当 alpha
    rgb = rgb*alpha + 255*(1-alpha)                   # 合成到白底
```

**⇒ 不处理 SMask 的后果：**透明区变黑，**黑字黑底，整张图的文字消失**（只剩彩色格子）。

### 六个坑（全踩过）

| # | 坑 | 修法 |
|---|---|---|
| 1 | `update_stream` 改了没生效 | 必须 `compress=True`，否则保存被旧数据盖回去 |
| 2 | 黑色像素算出来还是黑 | 色相归一化 `c/m` 对黑像素得 0；灰度分支要单独处理 |
| 3 | 白框把图盖住了 | `shape.commit()` 追加到内容流末尾，在图上。先 delete_image 再画再插 |
| 4 | 透明图变黑吞字 | SMask 合成到白底（见上） |
| 5 | 白框盖住图题 | 上边只扩 2pt，左右下扩 6pt |
| 6 | 0.96 还是嫌暗 | 文字直接给 1.0 纯白，底色 0.04 |

### 脚本

`acp-shared/scripts/pdf-dark/`：

```
light_step0.py   文字层改色（纯白 + 深底 + 背景矩形）
light_v1.py      插图处理（SMask 合成 + 白底块 + JPEG 压体积）
```

### 实测

```
昇腾950NPU架构白皮书.pdf   40 页 / 26 张图 / 5.9 MB
        ↓
深色版                      40 页 / 26 张图 / 3.31 MB（文字层可搜）
```

**⇒ 图一律保留原样配白底，**不做深色反相**——技术框图依赖白底配色，反相会毁掉可读性。**
