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
  针对 Apple silicon 进行精确调整。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>在 MacBook Neo · Apple A18 Pro · 8 GiB 统一内存上测试</strong><br>
  M5 Ultra开发即将推出。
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

PrismMLX 是用于受支持的本地文本模型的 MLX 推理引擎。它结合了
具有工作负载感知查找推测的普通目标解码，可选 DFlash
猜测和精确目标验证。它还提供了 OpenAI 兼容
具有集中 `prism-mlx serve` 命令的完成服务器。

## 亮点

### 最大记录解码吞吐量

|发动机|最大记录| PrismMLX 加速 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

在 2026 年 12 月 12 日 23:34:23 的实际 10 任务运行期间测量
到 8 GiB Apple A18 Pro 上的 23:42:46 GMT。

### 运行时

- 在任何启用推测的地方进行精确的目标令牌验证。
- 版本化的 MLX 模型包，带有校验和、张量布局和别名。
- OpenAI 兼容的 `/v1/completions` 和 `/v1/models` 端点。

<a id="install"></a>
## 安装

### 一行安装程序

安装PrismMLX推理引擎、Python 3.12及其运行时
依赖项：

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

安装程序创建 `~/.prismmlx`，将 `prism-mlx` 链接到 `~/.local/bin`，并且
将该目录添加到您的 shell 启动文件中。打开一个新终端并使用
`prism-mlx` 命令。

### 手动开发安装

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX 目前在 Apple silicon 和 Python 3.12 上需要 macOS。

<a id="quick-start"></a>
## 快速开始

从 Hugging Face 或本地服务任何兼容的 LFM3 MLX 检查点
目录。此示例固定项目期间使用的已发布检查点
质量评价：

```sh
prism-mlx serve mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  --host 127.0.0.1 \
  --port 8000 \
  --served-model-name prism-mlx/lfm3 \
  --max-model-len 4096 \
  --compile-conv \
  --optimized-attention \
  --table-rope \
  --upstream-long \
  --api-key local
```

兼容的 DFlash 绘图仪可以通过以下方式启用
`--draft-model /path/to/compatible-drafter`。

Startup 在每个阶段完成时报告进度：

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

当前服务器一次运行一个工作进程和一个序列：
`--max-num-seqs 1`。它的服务接口是有意集中并公开的
仅由 PrismMLX 运行时实现的选项。

<a id="use-the-api"></a>
## 使用API

列出所服务的模型：

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

创建一个贪心完成：

```sh
curl http://127.0.0.1:8000/v1/completions \
  -H "Authorization: Bearer local" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "prism-mlx/lfm3",
    "prompt": "Write a concise release note for a security fix.",
    "max_tokens": 128,
    "temperature": 0,
    "stream": true
  }'
```

同一端点可与 OpenAI 兼容的客户端配合使用：

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key="local",
)

result = client.completions.create(
    model="prism-mlx/lfm3",
    prompt="Summarize these meeting notes into decisions and action items.",
    max_tokens=128,
    temperature=0,
)
print(result.choices[0].text)
```

健康检查不需要身份验证：

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## 服务选项

`prism-mlx serve` 公开以下选项：

|旗帜|目的|
|---|---|
| `model` |本地 MLX 目录或 Hugging Face 存储库 ID |
| `--revision` | Hugging Face 分支、标记或提交 |
| `--host`、`--port` |绑定地址和HTTP端口|
| `--api-key` | `/v1` 路由的承载或 `x-api-key` 身份验证 |
| `--served-model-name` | `/v1/models` 返回的型号标识符 |
| `--max-model-len` |上下文限制，由检查点配置限制 |
| `--max-num-seqs` |请求并发；目前仅限`1` |
| `--draft-model` | LFM3 DFlash 起草者目录 |
| `--no-speculation` |禁用查找和 DFlash 推测 |
| `--prefill-chunk` |每个预填充块处理的提示令牌 |
| `--pipeline` / `--no-pipeline` |启用或禁用单令牌主机流水线 |
| `--compile-conv` |编译LFM3卷积块|
| `--optimized-attention` | Fuse 支持短期注意力预测 |
| `--upstream-long` |使用上行生成进行长 LFM3 提示 |
| `--table-rope` / `--no-table-rope` |缓存常见LFM3旋转位置|
| `--wire-weights` / `--no-wire-weights` |保持居民体重有线 |
| `--stream-interval` |令牌分组到每个流块中 |

绑定到非环回地址时需要 API 密钥。

CLI 还公开了原始生成：

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## 型号

|模范家庭|文本生成|查找推测|神经 DFlash |专业验证|
|---|---:|---:|---:|---:|
| LFM3 MLX 文字 |是的 |是的 |是的 | LFM3 卷积和旋转路径 |
| LFM3 全向 |文本路径 |未进行基准测试 |没有 |融合文本组件 |
| Qwen3.5密文|是的 |不有线|没有 |自适应精确 MTP 验证器 |
| Qwen4密/萌文|是的 |没有 |没有 |通用目标解码 |
| Gemma4 文本 |是的 |没有 |没有 |上游发电路径|

型号支持仍然取决于安装的 `mlx-vlm` 适配器和
检查点的张量布局。 PrismMLX 之前验证其自己的版本化捆绑包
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
3. 预填写提示并选择仅目标、查找或 DFlash 解码。
4. 使用目标模型验证推测令牌。
5. 通过 OpenAI 兼容接口传输提交的令牌。

当前的运行时故意是单请求：连续批处理，
未实现多客户端调度和持久前缀缓存重用。
这些工作负载应该单独进行基准测试，而不是从
上面的单流结果。

<a id="documentation"></a>
## 文档

- [架构](ARCHITECTURE.md)
- [性能方法论](PERFORMANCE.md)
- [基准套件和原始结果](benchmarks/README.md)
- [量化和捆绑验证](quantization/README.md)
- [贡献](CONTRIBUTING.md)
- [安全策略](SECURITY.md)
- [Apache-2.0 许可证](LICENSE)

## 品牌资产

- [黑色字标](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [白色字标](assets/brand/PrismMLX-wordmark-white-transparent.png)
