<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)"
            srcset="assets/brand/PrismMLX-wordmark-white-transparent.png">
    <img alt="PrismMLX"
         src="assets/brand/PrismMLX-wordmark-black-transparent.png"
         width="620">
  </picture>
</p>

<p align="center">
  <strong>高通量MLX推理引擎。</strong><br>
  精确调整为 Apple silicon。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>在 MacBook Neo · Apple A18 Pro · 8 GiB 统一内存上测试</strong><br>
  M5 Ultra开发即将到来。
</p>

<p align="center">
  <a href="#install">安装</a> ·
  <a href="#quick-start">快速启动</a> ·
  <a href="#use-the-api">应用程序编程接口</a> ·
  <a href="#serving-options">服务选项</a> ·
  <a href="#models">型号</a> ·
  <a href="#performance">表现</a> ·
  <a href="#design">设计</a> ·
  <a href="#documentation">文档</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <b>简体中文</b> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.pt-BR.md">Português (Brasil)</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.uk.md">Українська</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ar.md">العربية</a> ·
  <a href="README.hi.md">हिन्दी</a> ·
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

> **新增：** PrismMLX 现已内置 WebUI，可直接与所服务的模型聊天。运行 `prism-mlx serve`，然后打开
> <http://127.0.0.1:9134>，即可查看流式回复、Thinking 开关以及每条回复下方的每秒令牌数。

PrismMLX 是支持本地文本模型的 MLX 推理引擎。它结合了
具有工作负载感知查找推测的普通目标解码，可选 DFlash
猜测和精确目标验证。它还提供了 OpenAI 兼容
聊天和完成服务器，带有集中的 `prism-mlx serve` 命令。

## 亮点

### 最大记录解码吞吐量

|发动机|最大记录| PrismMLX 加速 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

在 2026 年 12 月 12 日 23:34:23 的实际 10 任务运行期间测量
8 GiB Apple A18 Pro 上的格林威治标准时间 23:42:46。

### 运行时

- 在任何启用推测的地方进行精确的目标令牌验证。
- 版本号为 MLX 的模型包，包含校验和、张量布局和别名。
- OpenAI 兼容的聊天、完成和模型列表端点。

<a id="install"></a>
## 安装

### 一行安装程序

安装PrismMLX推理引擎、Python 3.12及其运行时
依赖项：

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

安装程序创建 `~/.prismmlx`，将 `prism-mlx` 链接到 `~/.local/bin`，然后
将该目录添加到您的 shell 启动文件中。打开一个新终端并使用
`prism-mlx` 命令。

### 手动开发安装

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX 目前需要 Apple silicon 和 Python 3.12 上的 macOS。

### 优化模型

选择模型以展开其推荐的服务命令。

<details>
<summary><b>Qwen3.5 0.8B — 原生 MTP 起草器</b></summary>

在 Apple A18 Pro 上，PrismMLX 使用融合的 Qwen MLP 投影和仅处理隐藏状态的量化贪心读出，服务 4 位 Qwen3.5-0.8B 检查点：

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

mlx-community 检查点未嵌入 MTP 张量。在 A18 Pro 上，PrismMLX 会自动获取 `guru87/Qwen3.5-0.8B-MTP` 中固定版本的 39 MiB 官方预测头，并使用 mlx-vlm 的共享 KV MTP 循环，以双令牌验证块（一个提案令牌和一个奖励令牌）运行。在多样化回复中，更长的块增加的起草开销超过其带来的收益。可使用 `--qwen-mtp-model` 指定本地或其他 Hub 预测头，或使用 `--no-qwen-mtp` 强制仅使用目标模型解码。

</details>

<details>
<summary><b>LFM3 1.7B — DFlash 起草器与优化的 A18 配置</b></summary>

在 Apple A18 Pro 上，此配置启用编译卷积、融合注意力、自适应查找推测、选择性 DFlash 起草、旋转位置缓存和权重锁定。固定版本的 DFlash 起草器会自动下载：

```sh
prism-mlx serve tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  --draft-model Lottolabs/LFM3-1.7B-DFlash-Drafter \
  --draft-revision 12fd1c5b851d49b0b474ca60d52e79d8db912fff \
  --host 127.0.0.1 \
  --port 8000 \
  --served-model-name prismmlx/lfm3 \
  --max-model-len 4096 \
  --compile-conv \
  --optimized-attention \
  --table-rope \
  --upstream-long \
  --api-key local
```

</details>

<a id="quick-start"></a>
## 快速开始

从 Hugging Face 或本地服务任何兼容的 LFM3 MLX 检查点
目录。此示例固定项目期间使用的已发布检查点
质量评价：

```sh
prism-mlx serve tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  --draft-model Lottolabs/LFM3-1.7B-DFlash-Drafter \
  --draft-revision 12fd1c5b851d49b0b474ca60d52e79d8db912fff \
  --host 127.0.0.1 \
  --port 8000 \
  --served-model-name prismmlx/lfm3 \
  --max-model-len 4096 \
  --compile-conv \
  --optimized-attention \
  --table-rope \
  --upstream-long \
  --api-key local
```

这是用于推测解码测量的高速配置。当 `--draft-model` 是 Hugging Face 仓库 ID 时，PrismMLX 会在启动期间下载起草器，并将其与目标模型一起加载。后续启动会复用 Hugging Face 缓存。`--draft-model` 也接受本地起草器目录，`--draft-revision` 可独立于目标检查点固定 Hub 分支、标签或提交。

在交互式聊天中，普通对话继续使用流水线化的目标解码器，仅在检测到重复续写后才自适应启用查找验证。实现、算术/推理、数据比较和可预测的结构化输出提示可以使用 DFlash 起草器。其上下文和注意力权重在加载时转换为 8 位仿射存储，MLP 投影使用 4 位存储，目标模型在推测验证期间使用融合的贪心词表读出。这些更改有利于交互延迟，不会追溯改变已发布的基准配置。

多轮聊天还会在内存中保留一个实时目标缓存槽。当下一次渲染的对话以缓存的令牌序列开头时，PrismMLX 只预填充新后缀，并通过 `cached_tokens` 和 `new_prefill_tokens` 报告复用情况。这可减少已有对话的首令牌时间；缓存不会跨服务器重启保留。

服务启动时还会在 <http://127.0.0.1:9134> 启动 PrismMLX Chat。内置界面会自动使用所服务的模型、流式显示回复，为聊天模板支持 `enable_thinking` 的检查点提供 Thinking 开关，并在每条助手回复下方显示解码速度。该界面仅绑定到本机，并通过模型服务器的 API 密钥代理请求。使用 `--no-webui` 可将其禁用。

Startup 在每个阶段完成时报告进度：

```text
INFO 12-13 11:51:43 [api_server.py] PrismMLX API server version 0.1.0
INFO 12-13 11:51:43 [platform.py] Runtime: Python 3.12, MLX 0.32.5, mlx-vlm 0.8.4, arm64
INFO 12-13 11:51:43 [cli_args.py] Launch configuration: {"model": "tudor-iustin22/LFM3-1.7B-PrismMLX", "port": 8000, ...}
INFO 12-13 11:51:43 [hub.py] Resolved model: tudor-iustin22/LFM3-1.7B-PrismMLX@4ac130b...
INFO 12-13 11:51:43 [hub.py] Resolved drafter: Lottolabs/LFM3-1.7B-DFlash-Drafter@12fd1c5...
INFO 12-13 11:51:43 [weight_utils.py] Using model weights format ['*.safetensors'] (13 shards, 928.0 MiB)
INFO 12-13 11:51:44 [config.py] Model configuration: type=lfm3, max_model_len=4096, layers=24, hidden_size=2048
INFO 12-13 11:51:44 [loader.py] Model loading and initialization took 1.86 seconds
INFO 12-13 11:51:44 [memory.py] Model memory: 932.0 MiB resident, 961.7 MiB MLX peak
INFO 12-13 11:51:44 [engine.py] Optimization: 24 layers use fused feed-forward projections
INFO 12-13 11:51:44 [engine.py] Optimization: exact speculative lookup and DFlash enabled
INFO 12-13 11:51:44 [webui.py] Web interface: http://127.0.0.1:9134 (model: prismmlx/lfm3)
INFO 12-13 11:51:44 [router.py] Route: POST /v1/chat/completions
INFO 12-13 11:51:44 [router.py] Route: POST /v1/completions
INFO 12-13 11:51:44 [server.py] Application startup complete
INFO 12-13 11:51:44 [server.py] Running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

模型加载包括终端内进度条：

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

服务时，PrismMLX 报告活动请求状态和测量的引擎
每 10 秒的吞吐量：

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

设置 `PRISMMLX_LOG_INTERVAL` 以更改间隔（以秒为单位）。

当前服务器一次运行一个工作进程和一个序列：
`--max-num-seqs 1`。其服务界面有意集中并公开
仅由 PrismMLX 运行时实现的选项。

<a id="use-the-api"></a>
## 使用API
请求 `model` 值必须与服务器的 `--served-model-name` 完全匹配。根据上面的快速入门，使用 `prismmlx/lfm3`。如果服务器返回 `unknown model`，请首先比较这两个字符串。


列出所服务的模型：

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

创建一个遵循指令的聊天完成：

```sh
curl http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer local" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "prismmlx/lfm3",
    "messages": [
      {
        "role": "user",
        "content": "Write a short product update."
      }
    ],
    "max_tokens": 128,
    "temperature": 0,
    "stream": false
  }'
```

对于流式传输，设置 `"stream": true` 并使用服务器发送的事件。的
流以 `data: [DONE]` 结束并关闭连接：

```sh
curl -N http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer local" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "prismmlx/lfm3",
    "messages": [{"role": "user", "content": "Explain Python decorators."}],
    "max_tokens": 128,
    "temperature": 0,
    "stream": true
  }'
```

相同的聊天端点可与 OpenAI 兼容的客户端配合使用：

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key="local",
)

result = client.chat.completions.create(
    model="prismmlx/lfm3",
    messages=[
        {
            "role": "user",
            "content": "Summarize these meeting notes into decisions and action items.",
        }
    ],
    max_tokens=128,
    temperature=0,
)
print(result.choices[0].message.content)
```

`/v1/completions` 仍可用于原始文本延续。使用
`/v1/chat/completions` 用于问题和遵循指令的任务。

健康检查不需要身份验证：

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## 服务选项

`prism-mlx serve` 公开了以下选项：

|旗帜|目的|
|---|---|
| `model` |本地 MLX 目录或 Hugging Face 存储库 ID |
| `--revision` | Hugging Face 分支、标记或提交 |
| `--host`, `--port` |绑定地址和HTTP端口|
| `--api-key` | `/v1` 条路由的承载或 `x-api-key` 身份验证 |
| `--served-model-name` | `/v1/models` 返回的型号标识符 |
| `--max-model-len` |上下文限制，由检查点配置限制 |
| `--max-num-seqs` |请求并发；目前仅限于 `1` |
| `--draft-model` | LFM3 DFlash 起草器：本地目录或 Hugging Face 仓库 ID |
| `--draft-revision` | `--draft-model` 使用的 Hugging Face 分支、标签或提交 |
| `--no-speculation` |禁用查找和 DFlash 推测 |
| `--prefill-chunk` |每个预填充块处理的提示令牌 |
| `--pipeline` / `--no-pipeline` |启用或禁用单令牌主机流水线 |
| `--compile-conv` |编译LFM3个卷积块|
| `--optimized-attention` | Fuse 支持短期注意力预测 |
| `--upstream-long` |使用上游生成长LFM3提示|
| `--qwen-mtp` / `--no-qwen-mtp` | 启用或禁用原生 Qwen3.5 MTP（在 A18 Pro 上自动启用） |
| `--qwen-mtp-model` | 本地 MTP 预测头目录或 Hugging Face 仓库 ID |
| `--table-rope` / `--no-table-rope` |缓存常见LFM3个旋转位置|
| `--wire-weights` / `--no-wire-weights` |保持居民体重有线 |
| `--stream-interval` |令牌分组到每个流块中 |
| `--no-webui` | 不启动本地聊天界面 |

绑定到非环回地址时需要 API 密钥。

在 Apple A18 Pro 上，`--compile-conv` 和 `--optimized-attention` 默认启用。可使用对应的 `--no-...` 形式覆盖硬件配置。

当 `9134` 已被占用时，可设置 `PRISMMLX_WEB_PORT` 覆盖 Web 界面的默认端口。

CLI 还公开了原始生成：

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## 型号

|模范家庭|文本生成|查找推测|神经DFlash |专业验证|
|---|---:|---:|---:|---:|
| LFM3 MLX 文字 |是的 |是的 |是的 | LFM3 卷积和旋转路径 |
| LFM3 全能 |文本路径 |未进行基准测试 |没有 |融合文本组件 |
| Qwen3.5密文|是的 |不有线|没有 |自适应精确 MTP 验证器 |
| Qwen4密/萌文|是的 |没有 |没有 |通用目标解码 |
| Gemma4 文本 |是的 |没有 |没有 |上游发电路径|

型号支持仍然取决于安装的 `mlx-vlm` 适配器和
检查点的张量布局。 PrismMLX 之前验证了自己的版本捆绑包
加载它们：

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## 性能

以下所有结果均使用 **Apple A18 Pro、8 GiB 统一内存**、96 个令牌
最大代数和五个轮换的发动机订单对。这些是最大的
从每个引擎 50 个测量请求中观察到的解码率。保留运行
于 2026 年 12 月 12 日格林威治标准时间 23:34:23 开始，于格林威治标准时间 23:42:46 结束。

### 解码吞吐量

|发动机|最大记录解码率| PrismMLX 加速 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

该基准测试衡量解码率，而不是答案正确性。 PrismMLX 和 oMLX
使用相同的 0.973 GB LFM3 MLX-Q4 捆绑包。 Ollama 使用 1.68 GB NVFP4 LFM3
捆绑包，因此这是相同型号系列的比较而不是字节相同的比较
量化。完整的请求和输出位于
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl)。

<a id="design"></a>
## 设计

PrismMLX 路由每个请求，而不是全局应用一种解码模式：

1. 加载并验证本地模型包。
2. 应用支持的融合和编译通道。
3. 预填提示并选择仅目标、查找或 DFlash 解码。
4. 使用目标模型验证推测令牌。
5. 通过 OpenAI 兼容接口传输提交的代币。

当前的运行时故意是单请求：连续批处理，
未实现多客户端调度和持久前缀缓存重用。
这些工作负载应该单独进行基准测试，而不是从
上面的单流结果。

<a id="documentation"></a>
## 文档

- [建筑](ARCHITECTURE.md)
- [绩效方法论](PERFORMANCE.md)
- [基准套件和原始结果](benchmarks/README.md)
- [量化和捆绑验证](quantization/README.md)
- [贡献](CONTRIBUTING.md)
- [安全政策](SECURITY.md)
- [Apache-2.0 许可证](LICENSE)

## 品牌资产

- [黑色字标](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [白色字标](assets/brand/PrismMLX-wordmark-white-transparent.png)
