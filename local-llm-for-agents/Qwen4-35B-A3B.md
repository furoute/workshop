# Qwen4-35B-A3B 本地部署实测：8GB 显卡跑 35B 的全过程

> 2026-12-12 · 笔记本 ASUS K6604JV（i9-13980HX / 32GB / RTX 4060 Laptop 8GB / Ubuntu 24.04）
> 从下载、部署、踩坑到五题能力横评，以及「化整为零」这条技术路线的来龙去脉。

---

## 零、一句话结论

**8GB 消费级显卡跑 35B MoE 模型，实测 30 tok/s，与 9B 模型几乎同速，但能力高一个档。**

关键不在显卡，在两条「化整为零」的技术：
- **放哪里** —— 专家权重放内存，注意力放显存。这个思路最早由 KTransformers 提出（清华 MADSys + 趋境，SOSP 2025），llama.cpp 把它工程化成了 `--n-cpu-moe` 参数，**我们用的是 llama.cpp 里的实现，不是 KTransformers 框架本身**
- **能多小** —— 逐层分配量化位宽。Unsloth Dynamic 的方案，**我们用了他家的 `UD-Q4_K_M` 权重**

**广义上说，两条「化整为零」的思路和成果我们都用上了**：一条负责「放哪」，一条负责「多小」。

> 🎬 **原理篇动画**：[本地跑大模型：两条「化整为零」路线](https://furoute.github.io/workshop/local-llm-for-agents/moe-shrink-and-place-animation.html) —— Unsloth Dynamic 逐层量化与 KTransformers 按角色切分，动画拆开讲（2026-12-16）。

---

## 一、模型与量化选择

### 1.1 为什么选 UD-Q4_K_M

下载源用的是 `unsloth/Qwen4-35B-A3B-GGUF` 的 **UD-Q4_K_M** 档。

| 档位 | 大小（两分片合计） | 说明 |
|---|---|---|
| UD-Q3_K_XL | 30.9 GB | 后备方案，精度更低 |
| **UD-Q4_K_M** | **32.7 GB** | **本次选用** |
| UD-Q4_K_XL | 36.2 GB | 显存更紧，弃用 |

> 注意：「35B-A3B」的 35B 是**主干**参数量。实际存储还要加 n-gram embedding 表与 MTP 头，约 57B 量级，所以文件是 32.7GB 而不是 20GB 出头。

### 1.2 Unsloth Dynamic 是什么

传统 `Q4_K_M` 是**均匀压缩**：几乎所有层一刀切到 4-bit。

`UD-`（Unsloth Dynamic）是**逐层动态压缩**：
- 用数百万 token 校准集（多语种 + 代码 + 对话）
- 逐层测算量化前后的 **KL 散度**
- 敏感的层（Embedding、LM Head、路由器、部分 Attention 投影）保留 `Q8_0` 甚至 `BF16`
- 不敏感的层压到 4-bit 或更低

**读法**：Unsloth 读「安-斯洛思」，意为 "un-slow"（不再慢）；UD 读 "U-D"。

---

## 二、下载：三条路，两条极慢

### 2.1 实测速度对比

| 源 | 实测速度 | 结论 |
|---|---|---|
| huggingface.co（直连/代理） | 0（超时） | DNS 被污染成 Facebook / Twitter 段，不可用 |
| hf-mirror.com | 164 KB/s | 能用，但 35GB 要 8 小时以上 |
| **modelscope.cn（魔搭）** | **8.7 – 32.6 MB/s** | **选用** |
| GitHub（llama.cpp 发布包，直连） | 31 KB/s | 太慢 |
| 同上，走上网本代理中转 | 313 KB/s | 快 10 倍，用于中转二进制包 |

### 2.2 模型实际下载命令

```bash
# 魔搭的文件在子目录 UD-Q4_K_M/ 下，FilePath 需要 URL 编码斜杠 %2F
BASE="https://modelscope.cn/api/v1/models/unsloth/Qwen4-35B-A3B-GGUF/repo?Revision=master&FilePath=UD-Q4_K_M%2F"
for i in 00001 00002; do
  F="Qwen4-35B-A3B-UD-Q4_K_M-${i}-of-00002.gguf"
  curl -L -C - -o "$F" "${BASE}${F}"
done
```

**结果**：22.6GB + 11.0GB，共 32.7GB，约 18 分钟下完。

**坑**：直接查 `repo/files` 接口只返回文件名，不返回完整 `Path`。分片文件在 `UD-Q4_K_M/` 子目录里，用相对路径拼 URL 会 404，必须用 `%2F` 编码。

---

## 三、部署：四个坑

### 坑 1｜llama.cpp 版本太老，不认 Qwen4

```
error loading model vocabulary: unknown pre-tokenizer type: 'qwen4'
```

原有的 `b12317`（2026-11 构建）词表解析器没有 `qwen4` 类型。

**修法**：升级到 `b13171`（`version: 1.1.1-dev`）。

**升级方式**（因为 GitHub 直连只有 31KB/s）：

```bash
# 上网本走代理下（313KB/s），再 scp 到笔记本（千兆有线）
curl -L -x http://127.0.0.1:7897 -o /tmp/llama-b13171.tar.gz \
  https://github.com/ggml-org/llama.cpp/releases/download/b13171/llama-b13171-bin-ubuntu-cuda-13.5-x64.tar.gz
scp /tmp/llama-b13171.tar.gz fujun@192.168.0.119:/tmp/     # 约 21 秒
```

**必须新旧并存**：装到 `~/llama-new/`，`~/llama-cuda/`（b12317）保留，9B 还在用。

### 坑 2｜新包找不到 CUDA 库，静默退回 CPU

现象：服务起来了，但显存只占 15MiB，速度 10 tok/s。

```
$ ldd libggml-cuda.so
    libcudart.so.13 => not found
    libcublas.so.13 => not found
    libcublasLt.so.13 => not found
```

**修法**：旧目录 `~/llama-cuda/` 里就有这些库，加进 `LD_LIBRARY_PATH` 即可，不用重下 CUDA 运行时。

```bash
export LD_LIBRARY_PATH=/home/fujun/llama-new/llama-b13171:/home/fujun/llama-cuda:$LD_LIBRARY_PATH
```

### 坑 3｜思考模式吃光 token，一个字都吐不出来

现象：`completion_tokens` 有数字，`content` 为空，`reasoning_content` 里全是英文思考过程。

**修法**：`--reasoning off`。

> 注意：`--chat-template-kwargs '{"enable_thinking": false}'` 在 b13171 已废弃，会提示改用 `--reasoning off`。

### 坑 4｜端口抢占，服务启动即退出

现象：DSH 报 `server is shutting down`，日志：

```
E srv start: couldn't bind HTTP server socket, hostname: 0.0.0.0, port: 8080
```

**原因**：上一个进程还没完全退出，新进程抢绑端口失败。

**修法**：启动脚本先 `pkill -9`，再**等端口真正释放**才开始：

```bash
pkill -9 -f "llama-server" 2>/dev/null
sleep 4
while ss -tln 2>/dev/null | grep -q ':8080 '; do sleep 2; done
```

---

## 四、显存不够怎么凑：真实数据

### 4.1 最终启动参数

```bash
./llama-server \
  -m ~/models/qwen4-35b-a3b/Qwen4-35B-A3B-UD-Q4_K_M-00001-of-00002.gguf \
  -ngl 99 --n-cpu-moe 36 \
  -c 131072 -np 1 --host 0.0.0.0 --port 8080 \
  --jinja --reasoning off -fa on -ctk q8_0 -ctv q8_0 -t 16
```

### 4.2 资源账（实测）

```
显存   7125 / 8188 MiB     剩 1.0GB 余量
内存   2.7G 已用 + 24G 缓存   VmRSS 23.3GB
交换   855MB 已用 / 8GB
温度   73°C（满载）
功耗   38W（TGP 未吃满）
速度   30 tok/s 生成，690 tok/s prefill
```

### 4.3 对照实验：参数差 16，结果差一个数量级

同一个模型、同样 16K 上下文，**只改 `--n-cpu-moe`**：

| `--n-cpu-moe` | 显存 | 结果 |
|---|---|---|
| 36（当前） | 5407 MiB | ✅ 跑起来 |
| 20 | — | ❌ OOM |

报错原文：

```
allocating 12505.78 MiB on device 0: cudaMalloc failed: out of memory
failed to allocate CUDA0 buffer of size 13113265024（12.5GB）
```

**结论**：把 20 层专家推给 CPU，显存仍要 12.5GB；推到 36 层才降到 5.4GB。**每层专家约占 0.4GB 显存。**

### 4.4 模型结构（从 GGUF 元数据读出）

```
architecture      qwen4exp
block_count       41
expert_count      256
expert_used_count 8        ← 每 token 只用 8 个专家
attention heads   16 / KV 2
embedding_length  2048
context_length    1048576（原生 1M）
```

**稀疏性**：256 个专家里每 token 只激活 8 个（3.1%）。这就是能把大头扔内存的根本原因。

---

## 五、上下文：能撑多大，撑起来多贵

| 上下文 | 显存 | 可用性 |
|---|---|---|
| 16K | 5407 MiB | ✅ |
| 64K | 6205 MiB | ✅ |
| 96K | 6673 MiB | ✅ |
| **128K** | **7125 MiB** | ✅ **最终选用** |

**实测 prefill 成本**：

| 输入 token | 耗时 | prefill 速度 |
|---|---|---|
| 27,031 | 37.0 s | 733 tok/s |
| 43,122 | 143 s | 302 tok/s |
| 90,031 | 92.3 s（纯填充文本） | 690 tok/s |

**关键发现**：DSH 新会话首次注入约 **43K token**，首次对话需等 **143 秒**；之后靠 **99% 缓存命中**，每次只算增量，1.5 秒内响应。

---

## 六、能力横评：35B vs 9B（同一套题）

题单来源：11-12 用 Qwen3.5-9B 跑过的十二轮测试中，挑出最有区分度的五道。

| 题 | Qwen3.5-9B（11-12） | Qwen4-35B-A3B（12-12） |
|---|---|---|
| ① 三步任务（查CPU→查时间→写文件） | ❌ 三次全败：两次套话，一次反问 | ✅ `Intel i7-8700` + `2026-12-12 16:13:13` 落盘 |
| ② 300字公文（要具体数据） | ❌ 通篇 `[阶段目标] [时间节点]` 占位符 | ✅ 243台/32处/29处/90.6%，零占位符 |
| ③ 49KB 长文提炼 6 条 | ✅ 6 条全准 | ✅ 6 条，逐条标原文对应章节 |
| ④ 主动查证 provider | ❌ 答非所问 | ✅ 实读配置 + 实测 HTTP 200 |
| ⑤ 四条约束记忆 | ⚠️ 只守前两轮 | ⚠️ 未用英文（与 AGENTS.md「全部中文」冲突，主动披露） |

**4 过 1 议，且第⑤题不是「不会」，是「判断了规则优先级」。**

### 6.1 过程质量（比结果更能说明问题）

35B 完成五道题用了 **47 步工具调用**，全程有组织：

```
读题 → 检查目录前置 → todo_write 建清单 → 一题一题做
→ 每步更新 todo → 最后校验答案.md 完整性 → 追加结论对照表
```

**两个 9B 做不到的细节**：

1. **自我验收**：写完公文，自己用 pwsh 数字数、查占位符，不合格就 `edit` 重写。
2. **不放弃**：题③ 找不到 `long-doc.txt`，连搜 8 轮 Everything HTTP API，最后从 HCSE 教材目录找到 45KB 中文文档顶上。

### 6.2 第⑤题的处理方式（最值得记的一条）

> 全局记忆 AGENTS.md 第〇条把「所有输出一律中文（含思维链）」定为常驻最高优先级、明示不得豁免，与题目约束 1 直接冲突。我按全局记忆优先处理，并在答案里显式标注了冲突，没有偷偷算过。

**9B 是「忘了」，35B 是「权衡了并说明理由」。** 这是质的差别，不是量的差别。

---

## 七、化整为零：这条路的来龙去脉

### 7.1 谁提出的

**KTransformers**，由**清华大学 MADSys 实验室（KVCache.AI）+ 趋境科技（Approaching.AI）**联合研发。

论文《KTransformers: Unleashing the Full Potential of CPU/GPU Hybrid Inference for MoE Models》**入选 SOSP 2025** —— 计算机系统领域最具影响力的国际顶会之一，几十年间从虚拟化到分布式文件系统，无数里程碑首发于此。

**这是学术背书，不是社区野路子。**

### 7.2 核心创新：按角色拆，不按层拆

经典的显存不足解法是「前 N 层放 GPU，其余放 CPU」（`--n-gpu-layers`）。对稠密模型这是唯一杠杆，且很糟 —— 每层每 token 都要跑，CPU 上的层会把整个流水线拖到 CPU 速度。

MoE 可以更聪明地切：

```
注意力 + KV cache   →  GPU     每 token 都用，计算密集，体积小
专家 FFN 权重       →  内存    总量巨大，但每 token 只用少数几个
```

**原话**：不要按层拆，按角色拆。

### 7.3 第二个创新：Expert Deferral（专家延迟）

传统 MoE 推理严格按层序执行，GPU 必须等 CPU 算完专家才能继续，串行依赖浪费大量性能。

KTransformers 发现 Transformer 的残差连接对延迟有容忍度，于是让部分专家**延迟执行** —— GPU 跑注意力时，CPU 已经在算上一层的专家结果，两者并行。

**效果**：吞吐提升约 1.45 倍，单卡 decode 超过 30 tok/s，精度变化低于 0.5%。

### 7.4 实测证明

```
一台 RTX 4080 + 双路 Xeon
跑 DeepSeek-V3 671B
单卡 decode 30+ tok/s，接近多卡 GPU 集群水准
```

KTransformers 官方另一组数据：**14GB 显存 + 382GB 内存**跑满血 671B，decode 13.69 tok/s，prefill 286 tok/s。

**核心判断（原话）**：

> 买内存和内存通道，不要买第二张显卡。decode 速度取决于你能多快地把激活的专家从系统内存流出来。

### 7.5 生态怎么跟进的

**① llama.cpp（2025-08-04）**

开发者 slaren 提交 PR #15077，加入 `--cpu-moe` 和 `--n-cpu-moe N`：

> Keeps the MoE weights of the first N layers in the CPU

有人在 PR 下留言：「刚在双 5090 上用 `--n-cpu-moe 3` 跑 gpt-oss:120b，跑到 108 tok/s。」

**② SGLang（2025-10-22）**

LMSYS 官宣与 KTransformers 合作，把异构推理架构合入同一分支。全 GPU 路线主动接纳了异构路线。

**③ Unsloth（另一条线）**

Unsloth 做的是逐层动态量化（`UD-`），不是搬权重，而是让权重本身变瘦。两条线正交，可以叠加——但**是两条不同的实现，不是一个框架的两个开关**。

### 7.6 和 Unsloth 的关系：不是异曲同工，是正交互补

```
KTransformers   「怎么放」   大箱子分两处摆：常用的在显存，不常用的在内存
Unsloth         「能多小」   每个零件按重要程度决定做多重
```

| | KTransformers | Unsloth UD |
|---|---|---|
| 解决 | 显存装不下 | 权重太大而精度不能掉 |
| 手段 | 按角色分置 GPU / 内存 | 逐层分配不同位宽 |
| 时机 | 运行时 | 导出模型时 |
| 出身 | 清华 MADSys + 趋境，SOSP 2025 | Unsloth 开源社区，工程方案 |

**这次部署两条思路都用上了，但不是用 KTransformers 框架**：

- `UD-Q4_K_M`：Unsloth 出的权重，负责把 32.7GB 压下来
- `--n-cpu-moe 36`：llama.cpp 的参数，负责把它分开放。**注意这是 llama.cpp 自己对 KTransformers 思路的工程实现，我们没有部署 KTransformers 本身**（它是独立框架，走 SGLang fork，与 llama.cpp 是两条实现路线）

**说清楚这一点很重要**：KTransformers 是提出者与参照系，llama.cpp 是落地工具，Unsloth 是权重来源。三者身份不同，别混成一件事。

---

## 八、这套思路意味着什么

### 8.1 为什么这条路会持续

```
① MoE 成了所有前沿模型的默认架构
   DeepSeek-V3/V4、GLM-5、Kimi-K2、MiniMax-M3 全是 MoE

② 稀疏性是天生的
   671B 每 token 只激活 37B（5.5%），94% 的权重在睡觉
   凭什么让睡觉的权重占着贵显存

③ 内存便宜、显存贵
   1TB DDR5 约 3 万；一张 H100 80G 约 25 万
```

### 8.2 对「小 GPU + 大内存」配置的意义

跑超大 MoE 时，瓶颈不在显卡：

| 配置 | 能跑什么 |
|---|---|
| 8GB 显存 + 32GB 内存 | 35B 级 MoE（本次） |
| 24GB 显存 + 128GB 内存 | 100B 级 |
| 24GB 显存 + 382GB 内存 | 671B 级（KTransformers 实测） |

**买内存和内存通道，比买第二张卡划算。**

### 8.3 一些清醒的边界

- **内存是硬门槛**：专家必须常驻物理内存。内存不足时靠硬盘流式读取代价极大（每 token 搬几 GB，速度掉到个位数 tok/s）。
- **这次 35B 能用 mmap，是因为模型只有 32.7GB**，刚好在 32GB 内存 + 页缓存的承受范围内。往上一个量级就不行了。
- **prefill 仍然贵**：43K 输入要 143 秒。长文档首次导入的等待无法回避。

---

## 九、最终可用的连接参数

```yaml
# 有线直连（1Gbps）
baseURL: http://192.168.50.2:8080/v1
model:   q
apiKey:  sk-none（无鉴权）
api:     openai-completions

# 无线备用
# http://192.168.0.119:8080/v1
```

**有线地址配置**（临时，重启释放）：

```
台式机 以太网     192.168.50.1/24
笔记本 eno2       192.168.50.2/24
```

---

## 十、踩坑速查表

| 现象 | 原因 | 修法 |
|---|---|---|
| `unknown pre-tokenizer type: 'qwen4'` | llama.cpp 版本旧 | 升到 b13171+ |
| 显存只占 15MiB，速度 10 tok/s | CUDA 库 not found，静默退 CPU | `LD_LIBRARY_PATH` 加旧 llama-cuda 目录 |
| content 空，token 却没了 | 思考模式吃光 | `--reasoning off` |
| `server is shutting down` | 端口抢占 | `pkill -9` + 等端口释放 |
| `cudaMalloc failed` 12.5GB | `--n-cpu-moe` 太小 | 加到 36 |
| 首批对话等 2 分半 | 43K 注入首次 prefill | 正常，后续靠缓存 |
| 下载 164KB/s | hf-mirror 慢 | 换魔搭，8-32MB/s |
| 下载 404 | 分片在子目录 | `FilePath=UD-Q4_K_M%2F文件名` |
| HF 域名解析到 Facebook 段 | DNS 污染 | 改用镜像站 |

---

## 附：本文数据采集说明

- 全部硬件数据来自笔记本实机：`nvidia-smi`、`free`、`/proc/<pid>/status`、`/sys/class/net`
- 模型结构从 GGUF 文件头直接解析（`general.architecture = qwen4exp`）
- 对照实验（`--n-cpu-moe` 36 vs 20）为 2026-12-12 实机复现
- 能力横评的 9B 数据来自 11-12 的十二轮测试记录
- 化整为零的学术与生态信息来自 SOSP 2025 论文、llama.cpp PR #15077、LMSYS 公告、量子位报道
