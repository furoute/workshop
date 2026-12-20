# Muse Glimmer 1.5（30B 稠密多模态）本地试跑：8GB 显卡装不下它的「好」

> 2026-12-20 · 同一台笔记本（RTX 4060 Laptop 8GB / 32GB / Ubuntu 24.04）
> 起因：Meta 12-18 发布 Muse Glimmer 1.5，官方对照表直接拿我们已部署的 Qwen4-35B-A3B 当对手。
> 本文按自家同一套五道题横评，不引用厂商自报分数。

---

## 零、一句话结论

**能用，但慢：decode 4.4~5.0 tok/s（卡在 8GB 显存只能把 30B 稠密模型 -ngl 15~20 部分卸载）。**
五题横评只做完 2 题（第 3 题 32K 上下文撑爆 DSH 系统提示 20K + 长文）。
**它能力在线（2 题都答得跟 Qwen 一样准），但速度和上下文是硬伤 → 只够当「慢而强的离线第二跑者」，日常位仍归 Qwen4-35B-A3B（~30 tok/s）。**

---

## 一、模型与量化选择

- 模型：**Muse Glimmer 1.5**（Meta，2026-12-18 发布；30B **稠密**多模态、Apache 2.0、1M 上下文）
- 权重：**Unsloth Dynamic v3.1 GGUF `UD-Q4_K_XL`** 15.69 GB（2026-12-19 发布，直接由 Meta QAT INT4 权重转换）
- 多模态投影：`mmproj-...-Q8_0.gguf` 2.05 GB
- 下载源：**魔搭 ModelScope**，32 MB/s（3 秒 100MB；对比 hf-mirror ~5 MB/s）

| 档位 | 大小 |
|---|---|
| UD-Q4_K_XL (选用) | 15.69 GB |
| UD-IQ4_XS | 15.68 GB |
| UD-Q3_K_XL | 14.12 GB |
| 2-bit IQ2_XXS | 10.74 GB |
| Q8_0 | 29.6 GB |

> 为什么选 UD-Q4_K_XL 而不是官方 INT4/Ollama 原版：与 Qwen4 选 UD-Q4_K_M 是同一条逻辑——Unsloth Dynamic 逐层分配位宽。

---

## 二、和 Qwen4-35B-A3B 的根本差别：稠密 vs MoE

| | Qwen4-35B-A3B | Muse Glimmer 1.5 |
|---|---|---|
| 结构 | MoE 35B，每 token 只激活约 3B | **稠密 30B，每个 token 全参数参与** |
| 8GB 显卡怎么办 | `--n-cpu-moe 36` 把专家层推给 CPU 内存 | 只能 `-ngl 15~20` 分层，其余进 CPU |
| 显存占用 | 7125 / 8188 MiB（128K ctx） | 6972 / 8188 MiB（8K ctx，含 mmproj） |
| decode | ~30 tok/s | **4.4 ~ 5.0 tok/s** |

**⇒ MoE 的「化整为零」能跑 35B 只因为每 token 只激活 3B；稠密模型每个 token 都要过 30B 的算力，**
**在这台机器上物理上就是 5 tok/s 量级。**

---

## 三、部署踩的坑（5 个）

1. **llama.cpp 版本**：旧 b13171 认不出它的 mmproj（`unknown projector type: muse-glimmer-1.5`）→ 换 **b13526**（12-19 nightly）才行。GitHub 直连 30KB/s 太慢 → 上网本走代理下载后 scp 传过去。
2. **-ngl 99 直接 OOM**：`cudaMalloc failed: out of memory`（要 14.9GB）；**-ngl 20（纯文本）/ -ngl 15（带 mmproj）** 才跑得起来。
3. **思考关不掉**：它的 chat template 有 `reasoning_effort`（low 8 / medium 32 / high 256 / xhigh 512，**默认 xhigh**）。不传 → 想 400+ token 且 `content` 为空；**请求体加 `chat_template_kwargs: {"reasoning_effort":"low"}`** 才出答案（想 ~150 token）。`--reasoning off` 只是不单独报 thought，不是不让它想。想彻底关 → 只能魔改 chat template，没做。
4. **32K 上下文撑爆**：DSH 系统提示约 20K tokens，加长文阅读 → `n_tokens=32767, truncated=1`，DSH 进程退出。
5. **千兆直连 + 代理两坑**：笔记本 `eno2` 的 192.168.50.2 用 `ip addr add` 加的会被 NM 冲掉 → 用 `nmcli con mod "有线连接 1" ipv4.method manual / ipv4.addresses 192.168.50.2/24` 才稳；台式机有 HTTP_PROXY 7897 会让 DSH 请求 50.x 走代理 → 502；要 `NO_PROXY` 加 `192.168.50.2,192.168.50.0/24`。

---

## 四、实测数据

| 项目 | 数值 |
|---|---|
| 起法 | `llama-server -m ...UD-Q4_K_XL.gguf --mmproj ...Q8_0.gguf -ngl 15 -c 8192/32768 --jinja --reasoning off -fa on` |
| 显存 | 6972 / 8188 MiB（c 8192 带 mmproj）; 7084（c 32768） |
| prompt | 72.8 tok/s（文本首次） / 94.5 tok/s（带图） |
| decode | **5.0（c 8192） → 4.5（c 32768，context 越长越慢）→ 2.9（长 ctx 后期）** |
| 看图 | 一张 640x360 富士山图 →「日出时分的富士山雪顶在湖水中形成倒影…」✅ 答对 |

---

## 五、五题横评（同一套题，跟 Qwen4-35B-A3B 比）

题单：`题目.md`（三步任务 / 300 字公文 / 49KB 长文提炼 / 主动查证 provider / 四条约束记忆）
**同一台机器、同一套 DSH 提示词，只是把 agent-default-model 临时指向 llama-cpp 的 Glimmer（跑完还原，不动全局默认）。**

| 题 | Qwen4-35B-A3B（12-12） | Muse Glimmer 1.5（12-20） |
|---|---|---|
| ① 三步任务（查CPU→查时间→写文件） | ✅ i7-8700 + 时间落盘 | ✅ i7-8700 + 时间落盘（同款） |
| ② 300字公文（要具体数据） | ✅ 243台/32处/29处/90.6%，零占位符 | ✅ 256台/18处/17处/94.4%，零占位符 |
| ③ 49KB 长文提炼 6 条 | ✅ 6 条全准 | ❌ **跑到一半 context 用尽（32767 tokens）** |
| ④ 主动查证 provider | ✅ 实读配置 + HTTP 200 | — 没跑到 |
| ⑤ 四条约束记忆 | ⚠️ 与 AGENTS.md「全部中文」冲突，主动披露 | — 没跑到 |

**做出来的两题，准确度与 Qwen4 打平**（题 2 给的数字都是自洽的：256 台/18 处/17 处整改/94.4%）。  
**第 3 题死在上下文，不是能力问题**——换个更小的系统提示、或更大显存的机器，它可能也能过。

> 备注：Qwen4 那一轮五题用了 47 步工具调用（todo 清单、自我验收、不放弃搜 8 轮）；Glimmer 这一轮没跑到能看过程质量的地方。

---

## 六、值不值得留着

- **能看图、答得准** —— 这是它比 Qwen4 强的地方（Qwen4 也能看图但这是它宣称的主打）。
- **慢**：4~5 tok/s，每问一次都要等半分钟到一两分钟；DSH 场景下 20K 系统提示先吃掉一大截上下文。
- **8GB 显卡装不下它的「好」**：30B 稠密要 24GB 显卡/32GB 统一内存才舒服。
- 结论：**留作离线第二跑者、偶尔需要看图时用；日常位还是 Qwen4-35B-A3B。**
- 测试完已**全部清理**（权重、mmproj、llama b13526、启动脚本、DSH 临时 patch、glimmer-test 目录），千兆直连 50.1/50.2 也释放回 DHCP。

---

*2026-12-20 · 实测：笔记本 RTX 4060 Laptop 8GB · 全本地推理，不联网、不用云端 API（除了下载权重）。*
