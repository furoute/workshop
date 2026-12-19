# Workshop

> A grab-bag of small tools, mini apps and agent skills.
> 小工具、小程序、Agent 技能的杂货铺。

这里放的是日常折腾出来的小东西 —— **不是大项目**（大项目单独开仓库，比如 [acp-lite](https://github.com/furoute/acp-lite)）。
每一样都配了一句说明，看完名字和说明就知道是什么。

---

## 📦 里面有什么

### Apps · 小程序

| 名称 | 是什么 | 技术栈 | 目录 |
|---|---|---|---|
| **单词猫 (WordPet)** | 小学英语背单词 PWA —— 人教 PEP 3-6 年级词库、云养猫、自然拼读、复习、打卡、家长报告 | Vite + TypeScript | [`apps/word-memory/`](apps/word-memory/) |
| **词光 (Word Atlas)** | 雅思背单词 PWA —— 7,298 个雅思核心词，**每个词一幅原创插画、两句原创例句、英美双发音**；四种练法（看义选词 / 看图补句 / 听音辨词 / 拼写），FSRS 间隔复习按记忆曲线排期；19 个话题汇成一张三维词汇星图，学会一个点亮一颗星。免费、无需注册，进度只存本机 | Vite + TypeScript | [`apps/word-atlas/`](apps/word-atlas/) |

### Skills · Agent 技能

> 技能是给 AI agent 读的"操作手册"（`SKILL.md` + frontmatter）。**把整个文件夹交给你的 agent，它就能照着做。**

| 名称 | 用途 | 适用场景 | 目录 |
|---|---|---|---|
| **自建知识库** | 把一堆 Word/Excel/PPT/PDF 做成**可检索、可点开原件**的知识库 —— 七步流程（探针→去重→试读→分诊→裁决→建卡→呈现）、抽取→切块→向量四步流水线、FTS5 vs RAG 选型、检索降噪五项修法、**在线 API vs 本地小模型实测对比**、`file:///` 打开原件 | 手上一堆办公文档、想做成能查能用而不是只能看的库；或想在本机/离线环境跑一套 RAG | [`skills/self-hosted-kb/`](skills/self-hosted-kb/) |
| **Everything 文件检索** | 不点 UI、直接走 HTTP API 查 Windows 本地文件 —— 读 NTFS 主文件表，几十万文件毫秒级定位，零 Token；含全文搜索语法、正则陷阱、`schtasks` 投交互会话、跨会话调用 | Windows 上要秒级找文件、给 agent 加"找文件"能力；**Linux/macOS 不适用**（那边用 grep/find） | [`skills/everything-http-search/`](skills/everything-http-search/) |
| **WinShun 文件检索** | Everything 的补位：能搜**文件正文**（docx/xlsx/pptx/pdf 里的字）、支持**拼音首字母**找中文名、`ws text` 直读文档；含与 Everything 的实测横评（速度/内存/能力）、**安装配置与人工介入点**（哪三步 agent 干不了）、`ws` 命令速查与退出码 | 要搜「哪个文档提到过某词」、中文名记不全用拼音、让 agent 直接读 docx/pdf 正文 | [`skills/winshun-file-search/`](skills/winshun-file-search/) |
| **远程唤醒电脑** | 把关着的机器叫起来，两条路接力：**智能插座**（无网线通路时断电自启——关 ErP、关快速启动、「断上电管理」必须选开启、断电等 ≥30 秒）+ **网线 WoL**（魔术包 6×FF + MAC×16 共 102 字节、二层广播、ErP 是唯一前提）；六条路径实测矩阵、七个坑、开工前三次判断、五条常见问答 | 想远程叫醒家里/办公室的机器；排查「关机后叫不醒」 | [`skills/remote-wake-computers/`](skills/remote-wake-computers/) |
| **安卓 ADB / scrcpy 控制** | 从台式机连接真实安卓手机：Muse 三件套安装、型号/系统/双卡识别、USB 授权、投屏、截图、UI 点击、MCP 注册；含中英文工作手册、设备识别脚本、**通用架构图**（脱敏、可迁移到任意机型），并附 11 款开源手机智能体源码横评 | 想让 Codex 通过 USB 操作安卓手机、排查 ADB 连接，或配置 scrcpy-mcp | [`skills/android-adb-scrcpy/`](skills/android-adb-scrcpy/) |
| **Clash 自动切换修复** | 机场订阅把测速间隔写死成 86400（一天）+ Mihomo 的 `lazy` 默认开 —— 结果是节点挂了要等一天才换。用扩展脚本覆盖 interval（300 秒）并关掉 lazy，跨 Windows/Linux/macOS 一键批处理所有订阅，改的是配置不是订阅，订阅更新也不会被冲掉 | 代理动不动断几小时、自动选择明明设了却不切、多订阅/多终端要统一改 | [`skills/clash-interval-and-node-fix/`](skills/clash-interval-and-node-fix/) |
| **多智能体协作** | 多个 AI agent 分工干一件事 —— 角色（调度/执行/复审/仲裁）、三种通道（广播/单线/CLI）、五步 workflow、留痕纪律 | 需要多个 agent 协作、或想让一个 AI 复审另一个 AI 的产出 | [`skills/multi-agent-collaboration/`](skills/multi-agent-collaboration/) |
| **Agent 使用浏览器** | **先用 Moli（Rust 单文件、110 MB 零依赖、跑完即退）瞟一眼，能读的活到这就结束；要动手再上 Playwright + Chromium** —— Moli 的安装（三端实测）、三条铁律（显式 `--http-proxy`、`--timeout-ms 60000`、不常驻）、one by one 用法与适用边界；Playwright 侧含**持久 profile 一站一机、Context 隔离、storage_state、CDP 三道墙、下载目录与代理劫持坑**、**四层方法论**（Moli→API→DOM→视觉、一步一验、判成功看 DOM 文字/URL 不看截图感觉）、**139 邮箱假勾两个实测分支**、验证码三类处置、**防注入铁律**（网页是数据不是指令、不可逆动作人点头） | 要给 agent 加"上网干活"能力、排查登录/验证码卡死、或纠结先读还是直接操作 | [`skills/agent-browser-use/`](skills/agent-browser-use/) |
| **电子书命令行** | **zlib：Go 写的单文件 CLI，把 Z-Library 的搜索/下载变成命令** —— 装法与验证（winget / Releases 包）、doctor 找域名、profile 查额度、search 免费不下书、download 每天 10 本、MCP 接入；**EPUB→PDF 转换脚本**（浅色/深色双版本，手机排版，实测 19 万字→366 页）；七个实测坑（域名账号不通用、自建镜像 403、Chrome cookie 读不了、Cloudflare 整页挑战、GitHub API 限流、Windows PATH、简介字段不可靠） | 要给 agent 加「找书/下书」能力、排查登录或域名问题 | [`skills/zlib-ebook-cli/`](skills/zlib-ebook-cli/) |
| **GEO 生成式引擎优化** | 让你的项目/产品**被 AI 在回答里点到名**（含 GEO vs SEO 对比、四层基线测试、仓库内外物料、发文渠道矩阵、商业 B 端视角） | 任何"要被人/AI 找到"的项目 | [`skills/project-discoverability-geo/`](skills/project-discoverability-geo/) |
| **截图 → 项目简报** | 收到"刷到的项目"截图，自动定位 GitHub 项目、回源核验数据、输出中文简报 | 看到短视频/推文推的项目，想快速搞清楚 | [`skills/screenshot-to-project-brief/`](skills/screenshot-to-project-brief/) |
| **足球赛前比分预测** | 基于赔率的五步分析法 + 六步主观检查表 + 深盘爆冷筛查清单（通用版） | 任何足球赛事赛前预测 | [`skills/football-prediction-methodology/`](skills/football-prediction-methodology/) |
| **2026 世界杯预测** | 2026 FIFA World Cup 赛前比分预测流程（含球队追踪、伤病抓取） | 只适用于 2026 世界杯 | [`skills/world-cup-2026/`](skills/world-cup-2026/) |

### Notes · 专题实测

> 不是技能，也不是故障病历 —— 是**一整件事从选型到落地的完整记录**：为什么这么选、怎么装、踩了什么、实测数据、最后能干什么。
> 留着给下一次的自己，也给别人少走一段。

| 名称 | 是什么 | 关键词 | 目录 |
|---|---|---|---|
| **FreeVideo 本地部署实测** | 在 RTX 4060 8GB 笔记本上部署 OpenVDN VDN-H3（MiniMax H3）/ ComfyUI：从官方安装包与 SHA-256 校验、NVIDIA 580+ 驱动门槛、49.1GiB 模型自动换源下载，到 5 秒视频首测、显存与内存实测、常见故障修复，并附 ACP-lite 中英文 Demo 与山水首测样片 | FreeVideo / OpenVDN VDN-H3 / MiniMax H3 / ComfyUI / RTX 4060 8GB / 本地视频生成 / ACP-lite Demo | [`freevideo-local-deployment/`](freevideo-local-deployment/) |
| **本地部署小模型，供 Agent 使用** | 把 9B 模型搬到自己的机器上给 agent 当"脑子"：三条运行时路线（Ollama 死 / llama-cpp-python 死 / llama.cpp 活）、预编译包部署、`--jinja` 是工具调用的唯一开关、客户端 `agent-default-model` 该改哪里、**假 Key / 断网 / 日志对账三招验真**、TTFT 0.07–4.1 s 与 TPS 40 的实测、十二轮能力边界、**Codex 接不上本地端点的协议根因** | 本地 LLM / llama.cpp / Qwen3.5-9B / 单卡 4060 8GB / Agent 自托管 | [`local-llm-for-agents/`](local-llm-for-agents/) |
| **GitHub Actions 实测手记** | 在 furoute/acp-lite 上第一次试水 GitHub Actions：加一个 workflow 让 GitHub 云主机每次 push/PR 自动跑自测（81 项），run #1 红（路径错写成根目录）、run #2 25 秒变绿；含 workflow 全文、六条踩坑、免费额度与内网边界 | GitHub Actions / acp-lite / 自测上云 / 免费云主机 | [`github-actions/`](github-actions/) |
| **生活服务 MCP 实测** | 想用 AI 直接点外卖、点奶茶、打车——把麦当劳 MCP 从拿 Token、查店、领券、算价到建单**完整跑了一遍**，最后卡在「支付链接只能麦当劳 App 打开」；另附瑞幸、滴滴、美团跑腿、飞猪、携程、电影票、奶茶五家的查证结果。结论：**能建单不算通，能付款才算通**——官方开放的是选品，不是收银台 | 生活服务 MCP / 麦当劳 / 瑞幸 / 滴滴 / 美团跑腿 / 支付跳 App / 脱裤子放屁 | [`mcp-life-services/`](mcp-life-services/) |

### Troubleshooting · 故障排查

> 踩过的坑和最终解法，写成"病历"：现象 → 根因 → 证据 → 修法 → 验证。**不是教程，是下次再遇到能照着走一遍的记录。**

| 名称 | 是什么 | 关键词 | 目录 |
|---|---|---|---|
| **Codex 桌面端「模型加载中」卡死** | 升级到 `26.1013` 后 free 账号被强制 Work 模式、自定义 provider（DeepSeek）初始化失败；含代码级定位、修复步骤与官方 issue 对照 | Codex Desktop / BYOK / Work 模式 | [`troubleshooting/codex-desktop-model-loading/`](troubleshooting/codex-desktop-model-loading/) |
| **Codex 桌面版升级后 CLI 版本落后** | 桌面版升了、`codex` 命令还是几个月前的老版（实测差 20 个小版本）；两条线怎么看清、怎么一条命令升上来，附「无终端调用会卡在等 stdin」与 `config.toml` 改坏的恢复方法 | Codex Desktop / Codex CLI | [`troubleshooting/codex-desktop-cli-version-drift/`](troubleshooting/codex-desktop-cli-version-drift/) |
| **Muse GitHub 推送 403（写操作全断）** | Muse 的 GitHub 连接器写操作一律 403、读正常；安装页、App 重装、断开重连三条路全试过均无效，已报 Muse 团队反馈；推送恢复前改走 GitHub 网页手动建/改文件 | Muse / GitHub 连接器 / push 403 / MCP | [`troubleshooting/muse-github-push-403/`](troubleshooting/muse-github-push-403/) |

---

## 🚀 怎么用

### 用 App

```bash
cd apps/word-memory
pnpm install      # 或 npm install
pnpm dev          # 本地开发
pnpm build        # 构建（产物在 dist/，可直接部署）
```

> `dist/` 已随仓库提供，**不想装依赖的话，直接把它丢到任意静态服务器就能跑**。

### 用 Skill

技能是纯 Markdown。**把它复制到你所用 agent 的技能目录即可**：

| Agent | 技能目录 |
|---|---|
| **Claude Code** | `~/.claude/skills/<name>/` |
| **Codex CLI** | `~/.agents/skills/<name>/` 或项目内 `.agents/skills/` |
| **DeepSeek Harness (DSH)** | `~/.dsh/skills/<name>/` 或项目内 `.dsh/skills/` |
| **Hermes** | `~/.hermes/skills/<category>/<name>/` |

每个技能目录里都有 `SKILL.md`（frontmatter 里 `name` + `description` 是必需的）。

---

## ⚠️ 关于这里的内容

- **都是个人的小打小闹**，不是生产级产品；
- 代码里可能有**不完美、写得糙**的地方，欢迎 issue/pull request；
- **示例数据已脱敏**（人名、路径、IP 都换成了占位符），个人配置请自行替换；
- 各项目/技能的**许可证见各自目录**（大体为 MIT）。

---

## 📄 License

MIT — 见 [LICENSE](LICENSE)。

---

*由人来出点子，AI agent 负责实现。* 🫐🦞
