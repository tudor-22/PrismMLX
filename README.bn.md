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
  <strong>উচ্চ-থ্রুপুট MLX ইনফারেন্স ইঞ্জিন।</strong><br>
  Apple silicon-এর জন্য যথার্থ-টিউন করা হয়েছে।
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>পরীক্ষা করা হয়েছে MacBook Neo · Apple A18 Pro · 8 GiB ইউনিফাইড মেমরি</strong><br>
  M5 Ultra ডেভেলপমেন্ট শীঘ্রই আসছে৷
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

> **নতুন:** PrismMLX-এ এখন পরিবেশন করা মডেলের সাথে সরাসরি চ্যাটের জন্য একটি অন্তর্নির্মিত WebUI রয়েছে। `prism-mlx serve` চালান, তারপর স্ট্রিম করা উত্তর, Thinking চালু/বন্ধ নিয়ন্ত্রণ এবং প্রতিটি উত্তরের নিচে প্রতি সেকেন্ডে টোকেনের পরিসংখ্যান দেখতে
> <http://127.0.0.1:9134> খুলুন।

সমর্থিত স্থানীয় পাঠ্য মডেলগুলির জন্য PrismMLX হল একটি MLX অনুমান ইঞ্জিন৷ এটি একত্রিত হয়
ওয়ার্কলোড-সচেতন লুকআপ অনুমান সহ সাধারণ লক্ষ্য ডিকোডিং, ঐচ্ছিক DFlash
অনুমান এবং সঠিক লক্ষ্য যাচাইকরণ। এটি একটি OpenAI-সামঞ্জস্যপূর্ণও প্রদান করে
একটি ফোকাস করা `prism-mlx serve` কমান্ড সহ চ্যাট এবং সমাপ্তি সার্ভার।

## হাইলাইট

### সর্বোচ্চ রেকর্ডকৃত ডিকোড থ্রুপুট

| ইঞ্জিন | সর্বোচ্চ রেকর্ড করা | PrismMLX গতি |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

রিয়েল-ওয়ার্ল্ড 10-টাস্ক চলাকালীন 12 ডিসেম্বর 2026-এ 23:34:23 থেকে পরিমাপ করা হয়েছে
8 GiB Apple A18 Pro-এ 23:42:46 GMT পর্যন্ত।

### রানটাইম

- সঠিক লক্ষ্য-টোকেন যাচাইকরণ যেখানেই অনুমান সক্ষম।
- চেকসাম, টেনসর লেআউট এবং উপনাম সহ সংস্করণযুক্ত MLX মডেল বান্ডেল।
- OpenAI-সামঞ্জস্যপূর্ণ চ্যাট, সমাপ্তি এবং মডেল-তালিকা শেষ পয়েন্ট।

<a id="install"></a>
## ইন্সটল করুন

### এক-লাইন ইনস্টলার

PrismMLX ইনফারেন্স ইঞ্জিন, Python 3.12 এবং এর রানটাইম ইনস্টল করুন
নির্ভরতা:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

ইনস্টলার `~/.prismmlx` তৈরি করে, `prism-mlx` কে `~/.local/bin`-এ লিঙ্ক করে এবং
আপনার শেল স্টার্টআপ ফাইলে সেই ডিরেক্টরি যোগ করে। একটি নতুন টার্মিনাল খুলুন এবং ব্যবহার করুন
`prism-mlx` কমান্ড।

### ম্যানুয়াল ডেভেলপমেন্ট ইনস্টল করুন

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX বর্তমানে Apple silicon এবং Python 3.12-এ macOS প্রয়োজন৷

### অপটিমাইজ করা মডেল

প্রস্তাবিত পরিবেশন কমান্ড দেখতে একটি মডেল নির্বাচন করুন।

<details>
<summary><b>Qwen3.5 0.8B — নেটিভ MTP ড্রাফটার</b></summary>

Apple A18 Pro-তে, PrismMLX ফিউজ করা Qwen MLP প্রজেকশন এবং শুধু লুকানো অবস্থা প্রক্রিয়া করা কোয়ান্টাইজড গ্রিডি রিডআউট ব্যবহার করে 4-বিট Qwen3.5-0.8B চেকপয়েন্ট পরিবেশন করে:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

mlx-community চেকপয়েন্টে MTP টেনসর নেই। A18 Pro-তে, PrismMLX `guru87/Qwen3.5-0.8B-MTP` থেকে পিন করা 39 MiB অফিসিয়াল হেড স্বয়ংক্রিয়ভাবে আনে এবং দুই-টোকেন যাচাই ব্লক (একটি প্রস্তাব ও একটি বোনাস টোকেন) সহ mlx-vlm-এর শেয়ার্ড-KV MTP লুপ ব্যবহার করে। বিভিন্ন উত্তরে দীর্ঘ ব্লক ড্রাফটারের অতিরিক্ত কাজ যোগ করে যা তা পুষিয়ে দিতে পারে না। স্থানীয় বা অন্য Hub হেডের জন্য `--qwen-mtp-model` দিন, অথবা শুধু লক্ষ্য ডিকোডিংয়ের জন্য `--no-qwen-mtp` ব্যবহার করুন।

</details>

<details>
<summary><b>LFM3 1.7B — DFlash ড্রাফটার ও অপটিমাইজড A18 প্রোফাইল</b></summary>

Apple A18 Pro-তে, এই প্রোফাইল কম্পাইল করা কনভোলিউশন, ফিউজড অ্যাটেনশন, অ্যাডাপ্টিভ লুকআপ অনুমান, নির্বাচিত DFlash ড্রাফটিং, ক্যাশ করা রোটারি অবস্থান এবং ওয়্যার্ড ওয়েট সক্রিয় করে। পিন করা DFlash ড্রাফটার স্বয়ংক্রিয়ভাবে ডাউনলোড হয়:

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
## দ্রুত শুরু

Hugging Face বা স্থানীয় থেকে যেকোনো সামঞ্জস্যপূর্ণ LFM3 MLX চেকপয়েন্ট পরিবেশন করুন
ডিরেক্টরি এই উদাহরণটি প্রকল্পের সময় ব্যবহৃত প্রকাশিত চেকপয়েন্টকে পিন করে
গুণমান মূল্যায়ন:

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

এটি স্পেকুলেটিভ ডিকোডিং পরিমাপের জন্য ব্যবহৃত উচ্চ-গতির কনফিগারেশন। যখন `--draft-model` একটি Hugging Face রিপোজিটরি ID, তখন PrismMLX স্টার্টআপের সময় ড্রাফটার ডাউনলোড করে এবং লক্ষ্য মডেলের সাথে লোড করে। পরবর্তী স্টার্টআপ Hugging Face ক্যাশ পুনর্ব্যবহার করে। `--draft-model` স্থানীয় ডিরেক্টরিও গ্রহণ করে এবং `--draft-revision` লক্ষ্য চেকপয়েন্ট থেকে স্বাধীনভাবে Hub শাখা, ট্যাগ বা কমিট পিন করে।

ইন্টারঅ্যাক্টিভ চ্যাটে সাধারণ কথোপকথন পাইপলাইন করা লক্ষ্য ডিকোডারে থাকে এবং শুধু পুনরাবৃত্ত ধারাবাহিকতা দেখা গেলে লুকআপ যাচাইয়ে রূপান্তরিত হয়। বাস্তবায়ন, গণিত/যুক্তি, ডেটা তুলনা এবং পূর্বানুমেয় কাঠামোবদ্ধ আউটপুট প্রম্পট DFlash ড্রাফটার ব্যবহার করতে পারে। এর প্রসঙ্গ ও অ্যাটেনশন ওয়েট লোডের সময় 8-বিট affine স্টোরেজে রূপান্তরিত হয়, MLP প্রজেকশন 4-বিট স্টোরেজ ব্যবহার করে এবং লক্ষ্য মডেল স্পেকুলেটিভ যাচাইয়ের সময় ফিউজড গ্রিডি ভোকাবুলারি রিডআউট ব্যবহার করে। এই পরিবর্তনগুলো ইন্টারঅ্যাক্টিভ বিলম্বকে অগ্রাধিকার দেয় এবং প্রকাশিত বেঞ্চমার্ক কনফিগারেশনকে পেছন থেকে বদলায় না।

বহু-পর্যায়ের চ্যাট মেমরিতে একটি সক্রিয় লক্ষ্য-ক্যাশ স্লটও রাখে। যখন পরবর্তী রেন্ডার করা কথোপকথন ক্যাশ করা টোকেন অনুক্রম দিয়ে শুরু হয়, তখন PrismMLX শুধু নতুন সাফিক্স প্রিফিল করে এবং `cached_tokens` ও `new_prefill_tokens`-এর মাধ্যমে পুনর্ব্যবহার জানায়। এটি ইতিমধ্যে শুরু হওয়া কথোপকথনে প্রথম টোকেন পর্যন্ত সময় কমায়; ক্যাশ সার্ভার পুনরায় চালুর পরেও থাকে না।

পরিবেশন চালু হলে <http://127.0.0.1:9134>-এ PrismMLX Chat-ও চালু হয়। অন্তর্নির্মিত ইন্টারফেস স্বয়ংক্রিয়ভাবে পরিবেশিত মডেল ব্যবহার করে, উত্তর স্ট্রিম করে, যেসব চেকপয়েন্টের চ্যাট টেমপ্লেট `enable_thinking` সমর্থন করে সেগুলোর জন্য Thinking চালু/বন্ধ নিয়ন্ত্রণ রাখে এবং প্রতিটি সহকারীর উত্তরের নিচে ডিকোড গতি দেখায়। ইন্টারফেসটি শুধু স্থানীয় মেশিনে বাঁধা এবং মডেল সার্ভারের API কী দিয়ে প্রক্সি করে। এটি নিষ্ক্রিয় করতে `--no-webui` ব্যবহার করুন।

প্রতিটি পর্যায় সম্পূর্ণ হওয়ার সাথে সাথে স্টার্টআপ অগ্রগতির প্রতিবেদন করে:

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

মডেল লোডিংয়ে একটি ইন-টার্মিনাল অগ্রগতি বার অন্তর্ভুক্ত রয়েছে:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

পরিবেশন করার সময়, PrismMLX সক্রিয় অনুরোধের অবস্থা এবং পরিমাপ করা ইঞ্জিন রিপোর্ট করে
প্রতি 10 সেকেন্ডে থ্রুপুট:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

সেকেন্ডের মধ্যে ব্যবধান পরিবর্তন করতে `PRISMMLX_LOG_INTERVAL` সেট করুন।

বর্তমান সার্ভারটি একবারে একজন কর্মী এবং একটি ক্রম চালায়:
`--max-num-seqs 1`। এর পরিবেশন ইন্টারফেস ইচ্ছাকৃতভাবে ফোকাস করা হয় এবং প্রকাশ করে
শুধুমাত্র PrismMLX রানটাইম দ্বারা প্রয়োগ করা বিকল্পগুলি৷

<a id="use-the-api"></a>
## API ব্যবহার করুন
অনুরোধের `model` মানটি অবশ্যই সার্ভারের `--served-model-name` এর সাথে মিলবে। উপরের কুইকস্টার্টের সাথে, `model`2 ব্যবহার করুন। সার্ভারটি `unknown model` প্রদান করলে, প্রথমে এই দুটি স্ট্রিং তুলনা করুন।


পরিবেশিত মডেল তালিকাভুক্ত করুন:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

একটি নির্দেশ-নিম্নলিখিত চ্যাট সমাপ্তি তৈরি করুন:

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

স্ট্রিমিংয়ের জন্য, `"stream": true` সেট করুন এবং সার্ভার-প্রেরিত ইভেন্টগুলি ব্যবহার করুন৷ দ
স্ট্রীম `data: [DONE]` দিয়ে শেষ হয় এবং সংযোগ বন্ধ করে:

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

একই চ্যাট এন্ডপয়েন্ট একটি OpenAI-সামঞ্জস্যপূর্ণ ক্লায়েন্টের সাথে কাজ করে:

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

`/v1/completions` অপরিশোধিত পাঠ্য অব্যাহত রাখার জন্য উপলব্ধ থাকে। ব্যবহার করুন
`/v1/chat/completions` প্রশ্ন এবং নির্দেশনা-পরবর্তী কাজের জন্য।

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
| `--api-key` | `/v1` রুটের জন্য বাহক বা `x-api-key` প্রমাণীকরণ |
| `--served-model-name` | মডেল শনাক্তকারী `/v1/models` | দ্বারা ফিরে এসেছে
| `--max-model-len` | প্রসঙ্গ সীমা, চেকপয়েন্ট কনফিগারেশন দ্বারা সীমাবদ্ধ |
| `--max-num-seqs` | সঙ্গতি অনুরোধ; বর্তমানে সীমাবদ্ধ `1` |
| `--draft-model` | LFM3 DFlash ড্রাফটার: স্থানীয় ডিরেক্টরি বা Hugging Face রিপোজিটরি ID |
| `--draft-revision` | `--draft-model`-এর জন্য Hugging Face শাখা, ট্যাগ বা কমিট |
| `--no-speculation` | লুকআপ এবং DFlash অনুমান অক্ষম করুন |
| `--prefill-chunk` | প্রম্পট টোকেন প্রতি প্রিফিল খণ্ডে প্রক্রিয়া করা হয় |
| `--pipeline` / `--no-pipeline` | এক-টোকেন হোস্ট পাইপলাইনিং সক্ষম বা অক্ষম করুন |
| `--compile-conv` | কম্পাইল LFM3 কনভোলিউশন ব্লক |
| `--optimized-attention` | ফিউজ সমর্থিত সংক্ষিপ্ত মনোযোগ অনুমান |
| `--upstream-long` | দীর্ঘ LFM3 প্রম্পটের জন্য আপস্ট্রিম জেনারেশন ব্যবহার করুন |
| `--qwen-mtp` / `--no-qwen-mtp` | নেটিভ Qwen3.5 MTP সক্রিয় বা নিষ্ক্রিয় করুন (A18 Pro-তে স্বয়ংক্রিয়) |
| `--qwen-mtp-model` | স্থানীয় MTP হেড ডিরেক্টরি বা Hugging Face রিপোজিটরি ID |
| `--table-rope` / `--no-table-rope` | ক্যাশে সাধারণ LFM3 রোটারি অবস্থান |
| `--wire-weights` / `--no-wire-weights` | আবাসিক ওজন তারযুক্ত রাখুন |
| `--stream-interval` | টোকেনগুলি প্রতিটি প্রবাহিত অংশে গোষ্ঠীবদ্ধ |
| `--no-webui` | স্থানীয় চ্যাট ইন্টারফেস চালু করবেন না |

একটি নন-লুপব্যাক ঠিকানায় বাঁধাই করার সময় একটি API কী প্রয়োজন।

Apple A18 Pro-তে `--compile-conv` ও `--optimized-attention` ডিফল্টভাবে সক্রিয়। হার্ডওয়্যার প্রোফাইল ওভাররাইড করতে এগুলোর `--no-...` রূপ ব্যবহার করুন।

`9134` ইতিমধ্যে ব্যবহৃত হলে ওয়েব ইন্টারফেসের ডিফল্ট পোর্ট পরিবর্তন করতে `PRISMMLX_WEB_PORT` সেট করুন।

CLI কাঁচা প্রজন্মকেও প্রকাশ করে:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## মডেল

| মডেল পরিবার | পাঠ্য প্রজন্ম | অনুমান দেখুন | নিউরাল DFlash | বিশেষ যাচাইকরণ |
|---|---:|---:|---:|---:|
| LFM3 MLX পাঠ্য | হ্যাঁ | হ্যাঁ | হ্যাঁ | LFM3 কনভোলিউশন এবং রোটারি পাথ |
| LFM3 ওমনি | পাঠ্য পথ | বেঞ্চমার্ক নয় | না | ফিউজড টেক্সট উপাদান |
| Qwen3.5 ঘন পাঠ | হ্যাঁ | তারযুক্ত নয় | না | অভিযোজিত সঠিক MTP যাচাইকারী |
| Qwen4 ঘন / MoE পাঠ্য | হ্যাঁ | না | না | জেনেরিক টার্গেট ডিকোডিং |
| Gemma4 পাঠ্য | হ্যাঁ | না | না | উজানে প্রজন্মের পথ |

মডেল সমর্থন এখনও ইনস্টল করা `mlx-vlm` অ্যাডাপ্টারের উপর নির্ভর করে এবং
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

| ইঞ্জিন | সর্বোচ্চ রেকর্ডকৃত ডিকোড রেট | PrismMLX গতি |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

বেঞ্চমার্ক ডিকোড রেট পরিমাপ করে, উত্তরের সঠিকতা নয়। PrismMLX এবং oMLX
একই 0.973 GB LFM3 MLX-Q4 বান্ডেল ব্যবহার করুন৷ Ollama একটি 1.68 GB NVFP4 ব্যবহার করে LFM3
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
5. প্রতিশ্রুতিবদ্ধ টোকেনগুলি OpenAI-সামঞ্জস্যপূর্ণ ইন্টারফেসের মাধ্যমে স্ট্রিম করুন।

বর্তমান রানটাইম ইচ্ছাকৃতভাবে একক অনুরোধ: ক্রমাগত ব্যাচিং,
বহু-ক্লায়েন্ট সময়সূচী এবং স্থায়ী উপসর্গ-ক্যাশে পুনঃব্যবহার প্রয়োগ করা হয় না।
সেই কাজের চাপগুলি থেকে অনুমান করার পরিবর্তে আলাদাভাবে বেঞ্চমার্ক করা উচিত
উপরে একক-স্ট্রিম ফলাফল।

<a id="documentation"></a>
## ডকুমেন্টেশন

- [স্থাপত্য](ARCHITECTURE.md)
- [কর্মক্ষমতা পদ্ধতি](PERFORMANCE.md)
- [বেঞ্চমার্ক স্যুট এবং কাঁচা ফলাফল](benchmarks/README.md)
- [পরিমাণকরণ এবং বান্ডিল যাচাইকরণ](quantization/README.md)
- [অবদান করছেন](CONTRIBUTING.md)
- [নিরাপত্তা নীতি](SECURITY.md)
- [Apache-2.0 লাইসেন্স](LICENSE)

## ব্র্যান্ড সম্পদ

- [কালো শব্দচিহ্ন](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [সাদা শব্দচিহ্ন](assets/brand/PrismMLX-wordmark-white-transparent.png)
