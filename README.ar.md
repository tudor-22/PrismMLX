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
  <strong>محرك الاستدلال MLX عالي الإنتاجية.</strong><br>
  تم ضبطها بدقة لـ Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>تم الاختبار على MacBook Neo · Apple A18 Pro · ذاكرة موحدة بسعة 8 جيجا بايت</strong><br>
  سيتم تطوير M5 Ultra قريبًا.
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
المضاربة والتحقق الدقيق من الهدف. كما أنه يوفر أيضًا متوافقًا مع OpenAI
خادم الإكمال باستخدام أمر `prism-mlx serve` المركز.

## أبرز

### الحد الأقصى لسرعة فك التشفير المسجلة

| المحرك | الحد الأقصى المسجل | تسريع PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

تم القياس أثناء تشغيل 10 مهام في العالم الحقيقي في 12 ديسمبر 2026 من الساعة 23:34:23
حتى الساعة 23:42:46 بتوقيت جرينتش على 8 جيجا بايت Apple A18 Pro.

### وقت التشغيل

- التحقق الدقيق من الرمز المميز للهدف حيثما يتم تمكين المضاربة.
- حزم نماذج MLX ذات الإصدارات مع المجاميع الاختبارية وتخطيطات الموتر والأسماء المستعارة.
- نقاط النهاية OpenAI المتوافقة مع `/v1/completions` و`/v1/models`.

<a id="install"></a>
## التثبيت

### المثبت على سطر واحد

تثبيت محرك الاستدلال PrismMLX وPython 3.12 ووقت التشغيل الخاص به
التبعيات:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

يقوم المثبت بإنشاء `~/.prismmlx`، ويربط `prism-mlx` بـ `~/.local/bin`، و
يضيف هذا الدليل إلى ملف بدء تشغيل Shell الخاص بك. افتح محطة جديدة واستخدم
الأمر `prism-mlx`.

### تثبيت التطوير اليدوي

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

يتطلب PrismMLX حاليًا وجود macOS على Apple silicon وPython 3.12.

<a id="quick-start"></a>
## بداية سريعة

خدمة أي نقطة تفتيش LFM3 MLX متوافقة من Hugging Face أو نقطة تفتيش محلية
الدليل. يقوم هذا المثال بتثبيت نقطة التحقق المنشورة المستخدمة أثناء المشروع
تقييم الجودة:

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

يمكن تمكين أداة صياغة DFlash المتوافقة مع
`--draft-model /path/to/compatible-drafter`.

تقدم تقارير بدء التشغيل مع اكتمال كل مرحلة:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

يقوم الخادم الحالي بتشغيل عامل واحد وتسلسل واحد في كل مرة:
`--max-num-seqs 1`. واجهة التقديم الخاصة بها مركزة ومكشوفة عن قصد
الخيارات التي يتم تنفيذها فقط بواسطة وقت التشغيل PrismMLX.

<a id="use-the-api"></a>
## استخدم واجهة برمجة التطبيقات

قائمة النموذج المقدم:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

إنشاء إكمال الجشع:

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

تعمل نفس نقطة النهاية مع عميل متوافق مع OpenAI:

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

لا تتطلب عمليات التحقق من الصحة المصادقة:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## خيارات التقديم

يعرض `prism-mlx serve` الخيارات التالية:

| علم | الغرض |
|---|---|
| `model` | دليل MLX المحلي أو معرف مستودع Hugging Face |
| `--revision` | فرع Hugging Face أو علامة أو التزام |
| `--host`، `--port` | ربط العنوان ومنفذ HTTP |
| `--api-key` | مصادقة الحامل أو `x-api-key` لمسارات `/v1` |
| `--served-model-name` | معرف النموذج الذي تم إرجاعه بواسطة `/v1/models` |
| `--max-model-len` | حد السياق، متوج بتكوين نقطة التفتيش |
| `--max-num-seqs` | طلب التزامن. يقتصر حاليًا على `1` |
| `--draft-model` | LFM3 دليل الصياغة DFlash |
| `--no-speculation` | تعطيل البحث وتكهنات DFlash |
| `--prefill-chunk` | تتم معالجة الرموز المميزة لكل قطعة تعبئة مسبقة |
| `--pipeline` / `--no-pipeline` | تمكين أو تعطيل توجيه المضيف ذو الرمز المميز الواحد |
| `--compile-conv` | تجميع الكتل التلافيفية LFM3 |
| `--optimized-attention` | فيوز مدعم بإسقاطات الانتباه القصيرة |
| `--upstream-long` | استخدم الجيل الأولي لمطالبات LFM3 الطويلة |
| `--table-rope` / `--no-table-rope` | مخبأ مشترك LFM3 المواقف الدوارة |
| `--wire-weights` / `--no-wire-weights` | احتفظ بالأوزان المقيمة سلكية |
| `--stream-interval` | الرموز المجمعة في كل قطعة متدفقة |

مطلوب مفتاح API عند الارتباط بعنوان غير قابل للاسترجاع.

يكشف CLI أيضًا عن الجيل الأولي:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
##نماذج

| الأسرة النموذجية | توليد النص | بحث تكهنات | العصبية DFlash | التحقق المتخصص |
|---|---:|---:|---:|---:|
| LFM3 MLX نص | نعم | نعم | نعم | LFM3 مسارات الالتواء والدوار |
| LFM3 أومني | مسار النص | لم يتم قياسها | لا | مكونات النص المندمجة |
| Qwen3.5 نص كثيف | نعم | غير سلكي | لا | أداة التحقق من الخطة المتوسطة الأجل الدقيقة التكيفية |
| Qwen4 كثيف / نص MoE | نعم | لا | لا | فك تشفير الهدف العام |
| نص Gemma4 | نعم | لا | لا | مسار الجيل المنبع |

لا يزال دعم الطراز يعتمد على محولات `mlx-vlm` المثبتة و
تخطيط موتر نقطة التفتيش. تقوم PrismMLX بالتحقق من صحة الحزم ذات الإصدار الخاص بها من قبل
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

| المحرك | الحد الأقصى لمعدل فك التشفير المسجل | تسريع PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

يقيس المعيار معدل فك التشفير، وليس صحة الإجابة. PrismMLX وoMLX
استخدم نفس حزمة LFM3 MLX-Q4 بسعة 0.973 جيجابايت. يستخدم Ollama NVFP4 بسعة 1.68 جيجابايت LFM3
package، بحيث تكون هذه مقارنة بين عائلة النموذج نفسه وليست متطابقة مع البايت
التكميم. الطلبات والمخرجات الكاملة موجودة
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## التصميم

يقوم PrismMLX بتوجيه كل طلب بدلاً من تطبيق وضع فك تشفير واحد عالميًا:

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

- [الهندسة المعمارية](ARCHITECTURE.md)
- [منهجية الأداء](PERFORMANCE.md)
- [مجموعة المعايير والنتائج الأولية](benchmarks/README.md)
- [التكميم والتحقق من صحة الحزمة](quantization/README.md)
- [المساهمة](CONTRIBUTING.md)
- [سياسة الأمان](SECURITY.md)
- [ترخيص Apache-2.0](LICENSE)

## أصول العلامة التجارية

- [علامة نصية سوداء](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [علامة نصية بيضاء](assets/brand/PrismMLX-wordmark-white-transparent.png)
