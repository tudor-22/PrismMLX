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
  <strong>מנוע מסקנות MLX בעל תפוקה גבוהה.</strong><br>
  מכוון בדיוק עבור Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>נבדק על MacBook Neo · Apple A18 Pro · 8 GiB זיכרון מאוחד</strong><br>
  פיתוח M5 Ultra מגיע בקרוב.
</p>

<p align="center">
  <a href="#install">לְהַתְקִין</a> ·
  <a href="#quick-start">התחלה מהירה</a> ·
  <a href="#use-the-api">ממשק API</a> ·
  <a href="#serving-options">אפשרויות הגשה</a> ·
  <a href="#models">דגמים</a> ·
  <a href="#performance">ביצועים</a> ·
  <a href="#design">לְעַצֵב</a> ·
  <a href="#documentation">תיעוד</a>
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
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <b>עברית</b>
</p>

PrismMLX הוא מנוע מסקנות MLX עבור דגמי טקסט מקומיים נתמכים. זה משלב
פענוח יעד רגיל עם ספקולציות חיפוש מודעות לעומס עבודה, אופציונלי DFlash
ספקולציות ואימות יעד מדויק. זה גם מספק OpenAI תואם
שרת השלמה עם פקודת `prism-mlx serve` ממוקדת.

## דגשים

### תפוקת פענוח מקסימלית מוקלטת

| מנוע | מקסימום נרשם | זירוז PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

נמדד במהלך ריצת 10 המשימות בעולם האמיתי ב-12 בדצמבר 2026 משעה 23:34:23
עד 23:42:46 GMT על 8 GiB Apple A18 Pro.

### זמן ריצה

- אימות אסימון יעד מדויק בכל מקום שבו ספקולציות מופעלות.
- חבילות דגמי MLX בגרסה עם סכומי ביקורת, פריסות טנזור וכינויים.
- נקודות קצה תואמות OpenAI `/v1/completions` ו-`/v1/models`.

<a id="install"></a>
## התקן

### מתקין בשורה אחת

התקן את מנוע ההסקה PrismMLX, Python 3.12 וזמן הריצה שלו
תלות:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

המתקין יוצר `~/.prismmlx`, מקשר את `prism-mlx` לתוך `~/.local/bin`, ו
מוסיף את הספרייה הזו לקובץ ההפעלה של המעטפת שלך. פתח מסוף חדש והשתמש ב-
פקודת `prism-mlx`.

### התקנת פיתוח ידני

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX דורש כעת macOS ב-Apple silicon ו-Python 3.12.

<a id="quick-start"></a>
## התחלה מהירה

שרת כל מחסום LFM3 MLX תואם מ-Hugging Face או מקומי
ספרייה. דוגמה זו מצמידה את המחסום שפורסם בשימוש במהלך הפרויקט
הערכת איכות:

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

ניתן להפעיל מנסח DFlash תואם
`--draft-model /path/to/compatible-drafter`.

ההפעלה מדווחת על התקדמות עם השלמת כל שלב:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

השרת הנוכחי מריץ עובד אחד ורצף אחד בכל פעם:
`--max-num-seqs 1`. ממשק ההגשה שלו ממוקד וחושף בכוונה
רק אפשרויות מיושמות על ידי זמן הריצה PrismMLX.

<a id="use-the-api"></a>
## השתמש ב-API

רשום את הדגם המוגש:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

צור השלמה חמדנית:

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

אותה נקודת קצה עובדת עם לקוח תואם OpenAI:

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

בדיקות תקינות אינן דורשות אימות:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## אפשרויות הגשה

`prism-mlx serve` חושף את האפשרויות הבאות:

| דגל | מטרה |
|---|---|
| `model` | ספריית MLX מקומית או מזהה מאגר Hugging Face |
| `--revision` | Hugging Face סניף, תג או התחייבות |
| `--host`, `--port` | קישור כתובת ויציאת HTTP |
| `--api-key` | אימות נושא או `x-api-key` עבור מסלולי `/v1` |
| `--served-model-name` | מזהה דגם שהוחזר על ידי `/v1/models` |
| `--max-model-len` | מגבלת הקשר, מוגבלת על ידי תצורת נקודת הבידוק |
| `--max-num-seqs` | בקש במקביל; מוגבל כרגע ל-`1` |
| `--draft-model` | ספריית המנסחים LFM3 DFlash |
| `--no-speculation` | השבת חיפוש והשערות DFlash |
| `--prefill-chunk` | אסימוני הנחיה מעובדים לכל נתח מילוי מראש |
| `--pipeline` / `--no-pipeline` | הפעל או השבת צינור מארח עם אסימון אחד |
| `--compile-conv` | הידור בלוקים של קונבולוציית LFM3 |
| `--optimized-attention` | הקרנות קשב קצרות נתמכות בפתיל |
| `--upstream-long` | השתמש בדור במעלה הזרם עבור הנחיות ארוכות של LFM3 |
| `--table-rope` / `--no-table-rope` | מטמון פוזיציות סיבוביות נפוצות LFM3 |
| `--wire-weights` / `--no-wire-weights` | שמור על משקולות תושב מחווט |
| `--stream-interval` | אסימונים מקובצים לכל נתח מוזרם |

מפתח API נדרש בעת קשירה לכתובת שאינה חוזרת.

ה-CLI גם חושף את הדור הגולמי:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## דגמים

| משפחת דוגמניות | יצירת טקסט | ספקולציות חיפוש | עצבי DFlash | אימות מיוחד |
|---|---:|---:|---:|---:|
| LFM3 MLX טקסט | כן | כן | כן | LFM3 קונבולציה ונתיבים סיבוביים |
| LFM3 Omni | נתיב טקסט | לא בנצ'מרק | לא | רכיבי טקסט מוזכים |
| טקסט צפוף Qwen3.5 | כן | לא חוטי | לא | מאמת MTP מדויק מסתגל |
| Qwen4 צפוף / MoE text | כן | לא | לא | פענוח יעד גנרי |
| טקסט Gemma4 | כן | לא | לא | נתיב ייצור במעלה הזרם |

תמיכת הדגם עדיין תלויה במתאמי `mlx-vlm` המותקנים וב-
פריסת הטנזור של המחסום. PrismMLX מאמת חבילות עם גרסאות משלה לפני כן
טוען אותם:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## ביצועים

כל התוצאות למטה משתמשות ב-**Apple A18 Pro, זיכרון מאוחד של 8 GiB**, 96 אסימון
מקסימום דורות וחמישה זוגות מנוע-סדר מסובבים. אלה מקסימום
קצבי פענוח שנצפו מ-50 בקשות מדודות לכל מנוע. הריצה שנשמרה
התחיל ב-12 בדצמבר 2026 בשעה 23:34:23 GMT והסתיים ב-23:42:46 GMT.

### פענוח תפוקה

| מנוע | קצב פענוח מרבי מוקלט | זירוז PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

המדד מודד קצב פענוח, לא נכונות התשובה. PrismMLX ו-oMLX
השתמש באותו חבילת LFM3 MLX-Q4 של 0.973 GB. Ollama משתמש ב-1.68 GB NVFP4 LFM3
חבילה, כך שזו השוואה של אותו דגם-משפחה ולא זהה בתים
קוונטיזציה. בקשות ותפוקות מלאות נמצאות
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## עיצוב

PrismMLX מנתב כל בקשה במקום להחיל מצב פענוח אחד ברחבי העולם:

1. טען ואמת את חבילת הדגמים המקומית.
2. החל אישורי היתוך וקומפילציה נתמכים.
3. מלא את ההנחיה מראש ובחר במיקוד בלבד, חיפוש או פענוח DFlash.
4. אמת אסימונים ספקולטיביים עם מודל היעד.
5. הזרם אסימונים מחויבים דרך הממשק התואם OpenAI.

זמן הריצה הנוכחי הוא בקשה יחידה בכוונה: אצווה רציפה,
תזמון ריבוי לקוחות ושימוש חוזר מתמשך בקידומת מטמון אינם מיושמים.
יש למדוד את עומסי העבודה הללו בנפרד ולא להסיק מה-
תוצאות זרם יחיד למעלה.

<a id="documentation"></a>
## תיעוד

- [ארכיטקטורה](ARCHITECTURE.md)
- [מתודולוגיית ביצועים](PERFORMANCE.md)
- [חבילת Benchmark ותוצאות גולמיות](benchmarks/README.md)
- [קוונטיזציה ואימות חבילה](quantization/README.md)
- [תורם](CONTRIBUTING.md)
- [מדיניות אבטחה](SECURITY.md)
- [רישיון Apache-2.0](LICENSE)

## נכסי מותג

- [סימן מילים שחור](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [סימן מילים לבן](assets/brand/PrismMLX-wordmark-white-transparent.png)
