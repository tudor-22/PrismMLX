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
  <strong>উচ্চ-থ্রুপুট MLX অনুমান ইঞ্জিন।</strong><br>
  Apple silicon-এর জন্য যথার্থ-টিউন করা হয়েছে।
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>MacBook Neo · Apple A18 Pro · 8 GiB ইউনিফাইড মেমরিতে পরীক্ষা করা হয়েছে</strong><br>
  M5 Ultra ডেভেলপমেন্ট শীঘ্রই আসছে।
</p>

<p align="center">
  <a href="#install">ইনস্টল করুন</a> ·
  <a href="#quick-start">দ্রুত শুরু</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">পরিবেশন বিকল্প</a> ·
  <a href="#models">মডেল</a> ·
  <a href="#performance">কর্মক্ষমতা</a> ·
  <a href="#design">ডিজাইন</a> ·
  <a href="#documentation">ডকুমেন্টেশন</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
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
  <b>বাংলা</b> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

PrismMLX সমর্থিত স্থানীয় পাঠ্য মডেলের জন্য একটি MLX অনুমান ইঞ্জিন। এটি একত্রিত হয়
ওয়ার্কলোড-সচেতন লুকআপ স্পেকুলেশন সহ সাধারণ লক্ষ্য ডিকোডিং, ঐচ্ছিক DFlash
অনুমান এবং সঠিক লক্ষ্য যাচাইকরণ। এটি একটি OpenAI- সামঞ্জস্যপূর্ণও প্রদান করে
একটি নিবদ্ধ `prism-mlx serve` কমান্ড সহ সমাপ্তি সার্ভার।

## হাইলাইট

### সর্বোচ্চ রেকর্ডকৃত ডিকোড থ্রুপুট

| ইঞ্জিন | সর্বোচ্চ রেকর্ড করা | PrismMLX স্পিডআপ |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

রিয়েল-ওয়ার্ল্ড 10-টাস্ক চলাকালীন 12 ডিসেম্বর 2026-এ 23:34:23 থেকে পরিমাপ করা হয়েছে
8 GiB Apple A18 Pro-এ 23:42:46 GMT পর্যন্ত।

### রানটাইম

- সঠিক লক্ষ্য-টোকেন যাচাইকরণ যেখানেই অনুমান সক্ষম।
- চেকসাম, টেনসর লেআউট এবং উপনাম সহ সংস্করণযুক্ত MLX মডেল বান্ডেল।
- OpenAI-সামঞ্জস্যপূর্ণ `/v1/completions` এবং `/v1/models` শেষ পয়েন্ট।

<a id="install"></a>
## ইন্সটল করুন

### এক-লাইন ইনস্টলার

PrismMLX ইনফারেন্স ইঞ্জিন, Python 3.12 এবং এর রানটাইম ইনস্টল করুন
নির্ভরতা:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

ইনস্টলার `~/.prismmlx` তৈরি করে, `prism-mlx` এর সাথে `~/.local/bin` লিঙ্ক করে এবং
আপনার শেল স্টার্টআপ ফাইলে সেই ডিরেক্টরি যোগ করে। একটি নতুন টার্মিনাল খুলুন এবং ব্যবহার করুন
`prism-mlx` কমান্ড।

### ম্যানুয়াল ডেভেলপমেন্ট ইনস্টল করুন

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX-এর বর্তমানে Apple silicon এবং Python 3.12-এ macOS প্রয়োজন৷

<a id="quick-start"></a>
## দ্রুত শুরু

Hugging Face বা স্থানীয় থেকে যেকোনো সামঞ্জস্যপূর্ণ LFM3 MLX চেকপয়েন্ট পরিবেশন করুন
ডিরেক্টরি এই উদাহরণটি প্রকল্পের সময় ব্যবহৃত প্রকাশিত চেকপয়েন্টকে পিন করে
গুণমান মূল্যায়ন:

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

একটি সামঞ্জস্যপূর্ণ DFlash ড্রাফটার এর সাথে সক্ষম করা যেতে পারে৷
`--draft-model /path/to/compatible-drafter`।

প্রতিটি পর্যায় সম্পূর্ণ হওয়ার সাথে সাথে স্টার্টআপ অগ্রগতির প্রতিবেদন করে:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

বর্তমান সার্ভারটি একবারে একজন কর্মী এবং একটি ক্রম চালায়:
`--max-num-seqs 1`। এর পরিবেশন ইন্টারফেস ইচ্ছাকৃতভাবে ফোকাস করা হয় এবং প্রকাশ করে
শুধুমাত্র PrismMLX রানটাইম দ্বারা বাস্তবায়িত বিকল্পগুলি৷

<a id="use-the-api"></a>
## API ব্যবহার করুন

পরিবেশিত মডেল তালিকাভুক্ত করুন:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

একটি লোভী সমাপ্তি তৈরি করুন:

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

একই শেষ পয়েন্ট একটি OpenAI- সামঞ্জস্যপূর্ণ ক্লায়েন্টের সাথে কাজ করে:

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

স্বাস্থ্য পরীক্ষার জন্য প্রমাণীকরণের প্রয়োজন নেই:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## পরিবেশন বিকল্প

`prism-mlx serve` নিম্নলিখিত বিকল্পগুলি প্রকাশ করে:

| পতাকা | উদ্দেশ্য |
|---|---|
| `model` | স্থানীয় MLX ডিরেক্টরি বা Hugging Face সংগ্রহস্থল আইডি |
| `--revision` | Hugging Face শাখা, ট্যাগ বা কমিট |
| `--host`, `--port` | ঠিকানা এবং HTTP পোর্ট বাঁধা |
| `--api-key` | বাহক বা `/v1` রুটের জন্য `x-api-key` প্রমাণীকরণ |
| `--served-model-name` | মডেল শনাক্তকারী `/v1/models` |
| `--max-model-len` | প্রসঙ্গ সীমা, চেকপয়েন্ট কনফিগারেশন দ্বারা সীমাবদ্ধ |
| `--max-num-seqs` | সঙ্গতি অনুরোধ; বর্তমানে `1` |
| `--draft-model` | LFM3 DFlash ড্রাফটার ডিরেক্টরি |
| `--no-speculation` | লুকআপ এবং DFlash অনুমান অক্ষম করুন |
| `--prefill-chunk` | প্রম্পট টোকেন প্রতি প্রিফিল খণ্ডে প্রক্রিয়া করা হয় |
| `--pipeline` / `--no-pipeline` | এক-টোকেন হোস্ট পাইপলাইনিং সক্ষম বা অক্ষম করুন |
| `--compile-conv` | কম্পাইল LFM3 কনভোলিউশন ব্লক |
| `--optimized-attention` | ফিউজ সমর্থিত সংক্ষিপ্ত মনোযোগ অনুমান |
| `--upstream-long` | দীর্ঘ LFM3 প্রম্পটের জন্য আপস্ট্রিম জেনারেশন ব্যবহার করুন |
| `--table-rope` / `--no-table-rope` | ক্যাশে সাধারণ LFM3 ঘূর্ণমান অবস্থান |
| `--wire-weights` / `--no-wire-weights` | আবাসিক ওজন তারযুক্ত রাখুন |
| `--stream-interval` | টোকেনগুলি প্রতিটি প্রবাহিত অংশে গোষ্ঠীবদ্ধ |

একটি নন-লুপব্যাক ঠিকানায় বাঁধাই করার সময় একটি API কী প্রয়োজন।

CLI কাঁচা প্রজন্মকেও প্রকাশ করে:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## মডেল

| মডেল পরিবার | পাঠ্য প্রজন্ম | অনুমান দেখুন | নিউরাল DFlash | বিশেষ যাচাইকরণ |
|---|---:|---:|---:|---:|
| LFM3 MLX পাঠ্য | হ্যাঁ | হ্যাঁ | হ্যাঁ | LFM3 কনভোলিউশন এবং ঘূর্ণমান পথ |
| LFM3 Omni | পাঠ্য পথ | বেঞ্চমার্ক নয় | না | ফিউজড টেক্সট উপাদান |
| Qwen3.5 ঘন পাঠ | হ্যাঁ | তারযুক্ত নয় | না | অভিযোজিত সঠিক MTP যাচাইকারী |
| Qwen4 ঘন / MoE পাঠ্য | হ্যাঁ | না | না | জেনেরিক টার্গেট ডিকোডিং |
| Gemma4 পাঠ্য | হ্যাঁ | না | না | উজানে প্রজন্মের পথ |

মডেল সমর্থন এখনও ইনস্টল করা `mlx-vlm` অ্যাডাপ্টার এবং উপর নির্ভর করে
চেকপয়েন্টের টেনসর লেআউট। PrismMLX আগে তার নিজস্ব সংস্করণের বান্ডিল যাচাই করে
তাদের লোড করা হচ্ছে:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## পারফরম্যান্স

নীচের সমস্ত ফলাফল একটি **Apple A18 Pro, 8 GiB ইউনিফাইড মেমরি**, 96-টোকেন ব্যবহার করে
সর্বাধিক প্রজন্ম এবং পাঁচটি ঘোরানো ইঞ্জিন-অর্ডার জোড়া। এগুলো সর্বোচ্চ
প্রতি ইঞ্জিনে 50টি পরিমাপ করা অনুরোধ থেকে ডিকোড হার পর্যবেক্ষণ করা হয়েছে। ধরে রাখা রান
12 ডিসেম্বর 2026-এ 23:34:23 GMT-এ শুরু হয়েছিল এবং 23:42:46 GMT-এ শেষ হয়েছিল৷

### ডিকোড থ্রুপুট

| ইঞ্জিন | সর্বোচ্চ রেকর্ডকৃত ডিকোড রেট | PrismMLX স্পিডআপ |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

বেঞ্চমার্ক ডিকোড রেট পরিমাপ করে, উত্তরের সঠিকতা নয়। PrismMLX এবং oMLX
একই 0.973 GB LFM3 MLX-Q4 বান্ডেল ব্যবহার করুন। Ollama একটি 1.68 GB NVFP4 LFM3 ব্যবহার করে
বান্ডিল, যাতে এটি বাইট-অভিন্ন না হয়ে একই-মডেল-পরিবারের তুলনা
পরিমাপ সম্পূর্ণ অনুরোধ এবং আউটপুট আছে
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl)।

<a id="design"></a>
## ডিজাইন

PrismMLX বিশ্বব্যাপী একটি ডিকোডিং মোড প্রয়োগ করার পরিবর্তে প্রতিটি অনুরোধকে রুট করে:

1. স্থানীয় মডেল বান্ডিল লোড করুন এবং যাচাই করুন।
2. সমর্থিত ফিউশন এবং কম্পাইলেশন পাস প্রয়োগ করুন।
3. প্রম্পটটি প্রিফিল করুন এবং শুধুমাত্র-টার্গেট, লুকআপ বা DFlash ডিকোডিং বেছে নিন।
4. লক্ষ্য মডেলের সাথে অনুমানমূলক টোকেন যাচাই করুন।
5. OpenAI-সামঞ্জস্যপূর্ণ ইন্টারফেসের মাধ্যমে প্রতিশ্রুতিবদ্ধ টোকেন স্ট্রিম করুন।

বর্তমান রানটাইম ইচ্ছাকৃতভাবে একক অনুরোধ: ক্রমাগত ব্যাচিং,
বহু-ক্লায়েন্ট সময়সূচী এবং স্থায়ী উপসর্গ-ক্যাশে পুনঃব্যবহার প্রয়োগ করা হয় না।
সেই কাজের চাপগুলি থেকে অনুমান করার পরিবর্তে আলাদাভাবে বেঞ্চমার্ক করা উচিত
উপরে একক-স্ট্রিম ফলাফল।

<a id="documentation"></a>
## ডকুমেন্টেশন

- [স্থাপত্য](ARCHITECTURE.md)
- [কর্মক্ষমতা পদ্ধতি](PERFORMANCE.md)
- [বেঞ্চমার্ক স্যুট এবং কাঁচা ফলাফল](benchmarks/README.md)
- [কোয়ান্টাইজেশন এবং বান্ডেল বৈধতা](quantization/README.md)
- [অবদান দিচ্ছেন](CONTRIBUTING.md)
- [নিরাপত্তা নীতি](SECURITY.md)
- [Apache-2.0 লাইসেন্স](LICENSE)

## ব্র্যান্ড সম্পদ

- [কালো শব্দচিহ্ন](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [সাদা শব্দচিহ্ন](assets/brand/PrismMLX-wordmark-white-transparent.png)
