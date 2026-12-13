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
  <strong>محرك الاستدلال عالي الإنتاجية MLX.</strong><br>
  تم ضبطها بدقة لـ Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>تم الاختبار على MacBook Neo · Apple A18 Pro · ذاكرة موحدة سعة 8 جيجا بايت</strong><br>
  M5 Ultra التطوير قريبا.
</p>

<p align="center">
  <a href="#install">ثَبَّتَ</a> ·
  <a href="#quick-start">بداية سريعة</a> ·
  <a href="#use-the-api">واجهة برمجة التطبيقات</a> ·
  <a href="#serving-options">خيارات التقديم</a> ·
  <a href="#models">نماذج</a> ·
  <a href="#performance">أداء</a> ·
  <a href="#design">تصميم</a> ·
  <a href="#documentation">التوثيق</a>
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
  <b>العربية</b> ·
  <a href="README.hi.md">हिन्दी</a> ·
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

PrismMLX هو محرك استدلال MLX لنماذج النص المحلية المدعومة. فهو يجمع
فك تشفير الهدف العادي مع توقع البحث عن عبء العمل، اختياري DFlash
المضاربة والتحقق الدقيق من الهدف. كما أنه يوفر متوافق مع OpenAI
خادم الدردشة والإكمال باستخدام أمر `prism-mlx serve` المركز.

## أبرز

### الحد الأقصى لسرعة فك التشفير المسجلة

| المحرك | الحد الأقصى المسجل | PrismMLX تسريع |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

تم القياس أثناء تشغيل 10 مهام في العالم الحقيقي في 12 ديسمبر 2026 من الساعة 23:34:23
حتى الساعة 23:42:46 بتوقيت جرينتش على 8 جيجا بايت Apple A18 Pro.

### وقت التشغيل

- التحقق الدقيق من الرمز المميز للهدف حيثما يتم تمكين المضاربة.
- حزم النماذج ذات الإصدار MLX مع المجاميع الاختبارية وتخطيطات الموتر والأسماء المستعارة.
- OpenAI - نقاط نهاية الدردشة والإكمال وقائمة النماذج المتوافقة.

<a id="install"></a>
## التثبيت

### المثبت على سطر واحد

تثبيت محرك الاستدلال PrismMLX وPython 3.12 ووقت تشغيله
التبعيات:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

يقوم المثبت بإنشاء `~/.prismmlx`، ويربط `prism-mlx` إلى `~/.local/bin`، و
يضيف هذا الدليل إلى ملف بدء تشغيل Shell الخاص بك. افتح محطة جديدة واستخدم
الأمر `prism-mlx`.

### تثبيت التطوير اليدوي

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX يتطلب حاليًا macOS على Apple silicon وPython 3.12.

<a id="quick-start"></a>
## بداية سريعة

خدمة أي نقطة تفتيش متوافقة LFM3 MLX من Hugging Face أو نقطة تفتيش محلية
الدليل. يقوم هذا المثال بتثبيت نقطة التحقق المنشورة المستخدمة أثناء المشروع
تقييم الجودة:

```sh
prism-mlx serve tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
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

يمكن تمكين أداة صياغة DFlash المتوافقة مع
`--draft-model /path/to/compatible-drafter`.

تقدم تقارير بدء التشغيل مع اكتمال كل مرحلة:

```text
INFO 12-13 11:51:43 [api_server.py] PrismMLX API server version 0.1.0
INFO 12-13 11:51:43 [platform.py] Runtime: Python 3.12, MLX 0.32.5, mlx-vlm 0.8.4, arm64
INFO 12-13 11:51:43 [cli_args.py] Launch configuration: {"model": "tudor-iustin22/LFM3-1.7B-PrismMLX", "port": 8000, ...}
INFO 12-13 11:51:43 [hub.py] Resolved model: tudor-iustin22/LFM3-1.7B-PrismMLX@4ac130b...
INFO 12-13 11:51:43 [weight_utils.py] Using model weights format ['*.safetensors'] (13 shards, 928.0 MiB)
INFO 12-13 11:51:44 [config.py] Model configuration: type=lfm3, max_model_len=4096, layers=24, hidden_size=2048
INFO 12-13 11:51:44 [loader.py] Model loading and initialization took 1.86 seconds
INFO 12-13 11:51:44 [memory.py] Model memory: 932.0 MiB resident, 961.7 MiB MLX peak
INFO 12-13 11:51:44 [engine.py] Optimization: 24 layers use fused feed-forward projections
INFO 12-13 11:51:44 [router.py] Route: POST /v1/chat/completions
INFO 12-13 11:51:44 [router.py] Route: POST /v1/completions
INFO 12-13 11:51:44 [server.py] Application startup complete
INFO 12-13 11:51:44 [server.py] Running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

يتضمن تحميل النموذج شريط تقدم داخل المحطة:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

أثناء الخدمة، يبلغ PrismMLX عن حالة الطلب النشطة والمحرك المُقاس
الإنتاجية كل 10 ثانية:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

اضبط `PRISMMLX_LOG_INTERVAL` لتغيير الفاصل الزمني بالثواني.

يقوم الخادم الحالي بتشغيل عامل واحد وتسلسل واحد في كل مرة:
`--max-num-seqs 1`. واجهة التقديم الخاصة بها مركزة ومكشوفة عن عمد
الخيارات التي يتم تنفيذها فقط بواسطة وقت التشغيل PrismMLX.

<a id="use-the-api"></a>
## استخدم واجهة برمجة التطبيقات
يجب أن تتطابق قيمة الطلب `model` تمامًا مع `--served-model-name` للخادم. باستخدام البدء السريع أعلاه، استخدم `prismmlx/lfm3`. إذا قام الخادم بإرجاع `unknown model`، قارن هاتين السلسلتين أولاً.


قائمة النموذج المقدم:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

قم بإنشاء إكمال الدردشة بعد التعليمات:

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

للبث، قم بتعيين `"stream": true` واستهلك الأحداث المرسلة من الخادم. ال
ينتهي الدفق بـ `data: [DONE]` ويغلق الاتصال:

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

تعمل نقطة نهاية الدردشة نفسها مع عميل متوافق مع OpenAI:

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

يظل الرقم `/v1/completions` متاحًا لاستمرار النص الأولي. استخدم
`/v1/chat/completions` للأسئلة ومهام متابعة التعليمات.

لا تتطلب عمليات التحقق من الصحة المصادقة:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## خيارات التقديم

`prism-mlx serve` يعرض الخيارات التالية:

| علم | الغرض |
|---|---|
| `model` | الدليل المحلي MLX أو معرف المستودع Hugging Face |
| `--revision` | Hugging Face فرع أو علامة أو التزام |
| `--host`, `--port` | ربط العنوان ومنفذ HTTP |
| `--api-key` | مصادقة الحامل أو `x-api-key` لطرق `/v1` |
| `--served-model-name` | تم إرجاع معرف النموذج بواسطة `/v1/models` |
| `--max-model-len` | حد السياق، متوج بتكوين نقطة التفتيش |
| `--max-num-seqs` | طلب التزامن. يقتصر حاليا على `1` |
| `--draft-model` | LFM3 DFlash دليل الصياغة |
| `--no-speculation` | تعطيل البحث والمضاربة DFlash |
| `--prefill-chunk` | تتم معالجة الرموز المميزة لكل قطعة تعبئة مسبقة |
| `--pipeline` / `--no-pipeline` | تمكين أو تعطيل توجيه المضيف ذو الرمز المميز الواحد |
| `--compile-conv` | تجميع LFM3 كتل الالتواء |
| `--optimized-attention` | فيوز مدعم بإسقاطات الانتباه القصيرة |
| `--upstream-long` | استخدم الجيل الأولي للمطالبات الطويلة LFM3 |
| `--table-rope` / `--no-table-rope` | مخبأ مشترك LFM3 مواقف دوارة |
| `--wire-weights` / `--no-wire-weights` | احتفظ بالأوزان المقيمة سلكية |
| `--stream-interval` | الرموز المجمعة في كل قطعة متدفقة |

مطلوب مفتاح API عند الارتباط بعنوان غير قابل للاسترجاع.

يكشف CLI أيضًا عن الجيل الأولي:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
##نماذج

| الأسرة النموذجية | توليد النص | بحث تكهنات | العصبية DFlash | التحقق المتخصص |
|---|---:|---:|---:|---:|
| LFM3 MLX نص | نعم | نعم | نعم | LFM3 مسارات الالتواء والدوران |
| LFM3 أومني | مسار النص | لم يتم قياسها | لا | مكونات النص المندمجة |
| Qwen3.5 نص كثيف | نعم | غير سلكي | لا | أداة التحقق من الخطة المتوسطة الأجل الدقيقة التكيفية |
| Qwen4 كثيف / نص MoE | نعم | لا | لا | فك تشفير الهدف العام |
| نص Gemma4 | نعم | لا | لا | مسار الجيل المنبع |

لا يزال دعم الطراز يعتمد على المحولات `mlx-vlm` المثبتة و
تخطيط موتر نقطة التفتيش. PrismMLX يتحقق من صحة الحزم ذات الإصدار الخاص به من قبل
تحميلهم:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## الأداء

تستخدم جميع النتائج أدناه **Apple A18 Pro، ذاكرة موحدة بسعة 8 جيجا بايت**، و96 رمزًا مميزًا
الحد الأقصى للأجيال وخمسة أزواج من ترتيب المحرك. هذه هي الحد الأقصى
معدلات فك التشفير الملحوظة من 50 طلبًا مُقاسًا لكل محرك. المدى المحتفظ به
بدأت في 12 ديسمبر 2026 الساعة 23:34:23 بتوقيت جرينتش وانتهت الساعة 23:42:46 بتوقيت جرينتش.

### فك تشفير الإنتاجية

| المحرك | الحد الأقصى لمعدل فك التشفير المسجل | PrismMLX تسريع |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

يقيس المعيار معدل فك التشفير، وليس صحة الإجابة. PrismMLX و oMLX
استخدم نفس الحزمة 0.973 جيجابايت LFM3 MLX-Q4. Ollama يستخدم 1.68 جيجابايت NVFP4 LFM3
package، بحيث تكون هذه مقارنة بين عائلة النموذج نفسه وليست متطابقة مع البايت
التكميم. الطلبات والمخرجات الكاملة موجودة
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## التصميم

PrismMLX يوجه كل طلب بدلاً من تطبيق وضع فك تشفير واحد عالميًا:

1. قم بتحميل حزمة النموذج المحلي والتحقق من صحتها.
2. قم بتطبيق تصاريح الدمج والتجميع المدعومة.
3. املأ المطالبة مسبقًا واختر الهدف فقط أو البحث أو فك تشفير DFlash.
4. التحقق من الرموز المميزة للمضاربة باستخدام النموذج المستهدف.
5. قم ببث الرموز المميزة من خلال الواجهة المتوافقة مع OpenAI.

وقت التشغيل الحالي هو طلب واحد عمدًا: التجميع المستمر،
لم يتم تنفيذ الجدولة متعددة العملاء وإعادة استخدام ذاكرة التخزين المؤقت للبادئة المستمرة.
وينبغي قياس أعباء العمل هذه بشكل منفصل بدلاً من الاستدلال عليها من
نتائج تيار واحد أعلاه.

<a id="documentation"></a>
## التوثيق

- [العمارة](ARCHITECTURE.md)
- [منهجية الأداء](PERFORMANCE.md)
- [مجموعة المعايير والنتائج الأولية](benchmarks/README.md)
- [التكميم والتحقق من صحة الحزمة](quantization/README.md)
- [مساهمة](CONTRIBUTING.md)
- [السياسة الأمنية](SECURITY.md)
- [ترخيص أباتشي-2.0](LICENSE)

## أصول العلامة التجارية

- [علامة نصية سوداء](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [علامة نصية بيضاء](assets/brand/PrismMLX-wordmark-white-transparent.png)
