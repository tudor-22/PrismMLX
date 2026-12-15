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
  <strong>מנוע הסקה MLX בעל תפוקה גבוהה.</strong><br>
  מכוון בדיוק עבור Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>נבדק על MacBook Neo · Apple A18 Pro · זיכרון מאוחד של 8 GiB</strong><br>
  בקרוב הפיתוח של M5 Ultra.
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

> **חדש:** PrismMLX כולל כעת WebUI מובנה לשיחה ישירה עם המודל שאתם מגישים. הריצו `prism-mlx serve`, ואז פתחו את
> <http://127.0.0.1:9134> כדי לראות תשובות בסטרימינג, בקרת הפעלה/כיבוי של Thinking וסטטיסטיקת טוקנים לשנייה מתחת לכל תשובה.

PrismMLX הוא MLX מנוע הסקה עבור דגמי טקסט מקומיים נתמכים. זה משלב
פענוח יעד רגיל עם ספקולציות חיפוש מודעות לעומס עבודה, אופציונלי DFlash
ספקולציות ואימות יעד מדויק. הוא מספק גם תואם OpenAI
שרת צ'אט והשלמה עם פקודת `prism-mlx serve` ממוקדת.

## דגשים

### תפוקת פענוח מקסימלית מוקלטת

| מנוע | מקסימום נרשם | PrismMLX האצה |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

נמדד במהלך ריצת 10 המשימות בעולם האמיתי ב-12 בדצמבר 2026 משעה 23:34:23
עד 23:42:46 GMT ב-8 GiB Apple A18 Pro.

### זמן ריצה

- אימות אסימון יעד מדויק בכל מקום שבו ספקולציות מופעלות.
- חבילות מודל MLX בגרסה עם סכומי ביקורת, פריסות טנזורים וכינויים.
- OpenAI- נקודות קצה תואמות לצ'אט, השלמה ורשימת דגמים.

<a id="install"></a>
## התקן

### מתקין בשורה אחת

התקן את מנוע ההסקה PrismMLX, Python 3.12 וזמן הריצה שלו
תלות:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

המתקין יוצר את `~/.prismmlx`, מקשר `prism-mlx` אל `~/.local/bin` ו
מוסיף את הספרייה הזו לקובץ ההפעלה של המעטפת שלך. פתח מסוף חדש והשתמש ב-
הפקודה `prism-mlx`.

### התקנת פיתוח ידני

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX כרגע דורש macOS ב-Apple silicon ו-Python 3.12.

### מודלים מותאמים

בחרו מודל כדי לפתוח את פקודת ההגשה המומלצת שלו.

<details>
<summary><b>Qwen3.5 0.8B — מנסח MTP מקורי</b></summary>

ב-Apple A18 Pro, PrismMLX מגיש את נקודת הביקורת Qwen3.5-0.8B בת 4 ביט עם היטלי Qwen MLP מאוחדים וקריאה חמדנית מכומתת שמעבדת רק מצבים חבויים:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

נקודת הביקורת של mlx-community אינה מכילה טנסורי MTP. ב-A18 Pro, PrismMLX מוריד אוטומטית את הראש הרשמי המוצמד בגודל 39 MiB מ-`guru87/Qwen3.5-0.8B-MTP` ומשתמש בלולאת MTP עם KV משותף של mlx-vlm בבלוקי אימות של שני טוקנים (הצעה אחת וטוקן בונוס אחד). בביטויים מגוונים, בלוקים ארוכים יותר מוסיפים יותר עבודת מנסח ממה שהם מחזירים. השתמשו ב-`--qwen-mtp-model` עבור ראש מקומי או מ-Hub אחר, או ב-`--no-qwen-mtp` כדי לכפות פענוח במודל היעד בלבד.

</details>

<details>
<summary><b>LFM3 1.7B — מנסח DFlash ופרופיל A18 מותאם</b></summary>

ב-Apple A18 Pro, פרופיל זה מפעיל קונבולוציות מהודרות, קשב מאוחד, ספקולציית חיפוש מסתגלת, שרטוט DFlash סלקטיבי, מיקומי סיבוב במטמון ומשקלים מוצמדים לזיכרון. מנסח ה-DFlash המוצמד מורד אוטומטית:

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
## התחלה מהירה

שרת כל מחסום LFM3 MLX תואם מ-Hugging Face או מקומי
ספרייה. דוגמה זו מצמידה את המחסום שפורסם בשימוש במהלך הפרויקט
הערכת איכות:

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

זוהי תצורת המהירות הגבוהה ששימשה למדידות הפענוח הספקולטיבי. כאשר `--draft-model` הוא מזהה מאגר Hugging Face, PrismMLX מוריד את המנסח במהלך האתחול וטוען אותו יחד עם מודל היעד. הפעלות מאוחרות יותר משתמשות מחדש במטמון Hugging Face. `--draft-model` מקבל גם תיקייה מקומית, ו-`--draft-revision` מצמיד ענף, תג או קומיט של Hub בנפרד מנקודת הביקורת של היעד.

בצ'אט אינטראקטיבי, שיחה רגילה נשארת במפענח היעד בצינור ועוברת לאימות חיפוש רק לאחר שמופיעה המשך חוזר. הנחיות מימוש, חשבון/היסק, השוואת נתונים ופלט מובנה צפוי יכולות להשתמש במנסח DFlash. משקלי ההקשר והקשב שלו מומרים לאחסון affine של 8 ביט בעת הטעינה, היטלי MLP משתמשים באחסון של 4 ביט, ומודל היעד משתמש בקריאת אוצר מילים חמדנית מאוחדת במהלך האימות הספקולטיבי. שינויים אלה מעדיפים השהיה אינטראקטיבית ואינם משנים בדיעבד את תצורת המדידה שפורסמה.

צ'אט מרובה-תורות שומר גם חריץ אחד פעיל של מטמון היעד בזיכרון. כאשר השיחה המעובדת הבאה מתחילה ברצף הטוקנים שבמטמון, PrismMLX ממלא מראש רק את הסיומת החדשה ומדווח על השימוש החוזר דרך `cached_tokens` ו-`new_prefill_tokens`. זה מקצר את הזמן עד הטוקן הראשון בשיחות שכבר החלו; המטמון אינו נשמר בין הפעלות מחדש של השרת.

ההגשה מפעילה גם את PrismMLX Chat בכתובת <http://127.0.0.1:9134>. הממשק המובנה משתמש אוטומטית במודל המוגש, מזרים תשובות, כולל בקרת הפעלה/כיבוי של Thinking עבור נקודות ביקורת שתבנית הצ'אט שלהן תומכת ב-`enable_thinking`, ומציג את מהירות הפענוח מתחת לכל תשובת עוזר. הממשק מאזין فقط למכונה המקומית ומעביר בקשות באמצעות מפתח ה-API של שרת המודל. השתמשו ב-`--no-webui` כדי להשבית אותו.

ההפעלה מדווחת על התקדמות עם השלמת כל שלב:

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

טעינת הדגם כוללת סרגל התקדמות במסוף:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

בזמן ההגשה, PrismMLX מדווח על מצב בקשה פעיל ומנוע נמדד
תפוקה כל 10 שניות:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

הגדר את `PRISMMLX_LOG_INTERVAL` כדי לשנות את המרווח בשניות.

השרת הנוכחי מריץ עובד אחד ורצף אחד בכל פעם:
`--max-num-seqs 1`. ממשק ההגשה שלו ממוקד וחושף בכוונה
רק אפשרויות מיושמות על ידי זמן הריצה PrismMLX.

<a id="use-the-api"></a>
## השתמש ב-API
ערך הבקשה `model` חייב להתאים בדיוק ל-`--served-model-name` של השרת. עם ההתחלה המהירה למעלה, השתמש ב-`prismmlx/lfm3`. אם השרת מחזיר `unknown model`, השווה תחילה את שתי המחרוזות הללו.


רשום את הדגם המוגש:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

צור השלמת צ'אט לפי הוראות:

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

לסטרימינג, הגדר את `"stream": true` וצרוך את האירועים שנשלחו מהשרת. ה
הזרם מסתיים ב-`data: [DONE]` וסוגר את החיבור:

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

אותה נקודת קצה של צ'אט עובדת עם לקוח תואם OpenAI:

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

`/v1/completions` נשאר זמין להמשך טקסט גולמי. השתמש
`/v1/chat/completions` לשאלות ומשימות בעקבות הוראות.

בדיקות תקינות אינן דורשות אימות:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## אפשרויות הגשה

`prism-mlx serve` חושף את האפשרויות הבאות:

| דגל | מטרה |
|---|---|
| `model` | ספרייה מקומית MLX או מזהה מאגר Hugging Face |
| `--revision` | Hugging Face סניף, תג או התחייבות |
| `--host`, `--port` | קישור כתובת ויציאת HTTP |
| `--api-key` | אימות נושא או `x-api-key` עבור `/v1` מסלולים |
| `--served-model-name` | מזהה דגם שהוחזר על ידי `/v1/models` |
| `--max-model-len` | מגבלת הקשר, מוגבלת על ידי תצורת נקודת הבידוק |
| `--max-num-seqs` | בקש במקביל; מוגבל כרגע ל-`1` |
| `--draft-model` | מנסח DFlash של LFM3: תיקייה מקומית או מזהה מאגר Hugging Face |
| `--draft-revision` | ענף, תג או קומיט של Hugging Face עבור `--draft-model` |
| `--no-speculation` | השבת חיפוש וDFlash ספקולציות |
| `--prefill-chunk` | אסימוני הנחיה מעובדים לכל נתח מילוי מראש |
| `--pipeline` / `--no-pipeline` | הפעל או השבת צינור מארח עם אסימון אחד |
| `--compile-conv` | קומפלור LFM3 בלוקים של קונבולציה |
| `--optimized-attention` | הקרנות קשב קצרות נתמכות בפתיל |
| `--upstream-long` | השתמש ביצירת במעלה הזרם עבור הנחיות ארוכות LFM3 |
| `--qwen-mtp` / `--no-qwen-mtp` | הפעילו או השביתו MTP מקורי של Qwen3.5 (אוטומטי ב-A18 Pro) |
| `--qwen-mtp-model` | תיקיית ראש MTP מקומית או מזהה מאגר Hugging Face |
| `--table-rope` / `--no-table-rope` | מטמון מיקומים סיבוביים נפוצים LFM3 |
| `--wire-weights` / `--no-wire-weights` | שמור על משקולות תושב מחווט |
| `--stream-interval` | אסימונים מקובצים לכל נתח מוזרם |
| `--no-webui` | אל תפעילו את ממשק הצ'אט המקומי |

מפתח API נדרש בעת קשירה לכתובת שאינה חוזרת.

ב-Apple A18 Pro, `--compile-conv` ו-`--optimized-attention` מופעלים כברירת מחדל. השתמשו בצורות `--no-...` שלהם כדי לעקוף את פרופיל החומרה.

הגדירו את `PRISMMLX_WEB_PORT` כדי לעקוף את פורט ברירת המחדל של ממשק האינטרנט כאשר `9134` כבר בשימוש.

ה-CLI גם חושף את הדור הגולמי:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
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
| LFM3 אומני | נתיב טקסט | לא בנצ'מרק | לא | רכיבי טקסט מוזכים |
| טקסט צפוף Qwen3.5 | כן | לא חוטי | לא | מאמת MTP מדויק מסתגל |
| Qwen4 צפוף / MoE text | כן | לא | לא | פענוח יעד גנרי |
| טקסט Gemma4 | כן | לא | לא | נתיב ייצור במעלה הזרם |

תמיכת הדגמים עדיין תלויה במתאמי `mlx-vlm` המותקנים וב-
פריסת הטנזור של המחסום. PrismMLX מאמת חבילות עם גרסאות משלו לפני כן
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

| מנוע | קצב פענוח מרבי מוקלט | PrismMLX האצה |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

המדד מודד קצב פענוח, לא נכונות התשובה. PrismMLX ו-oMLX
השתמש באותה חבילה של 0.973 GB LFM3 MLX-Q4. Ollama משתמש ב-NVFP4 בנפח 1.68 GB LFM3
חבילה, כך שזו השוואה של אותו דגם-משפחה ולא זהה בתים
קוונטיזציה. בקשות ותפוקות מלאות נמצאות
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## עיצוב

PrismMLX מנתב כל בקשה במקום להחיל מצב פענוח אחד באופן גלובלי:

1. טען ואמת את חבילת הדגמים המקומית.
2. החל אישורי היתוך וקומפילציה נתמכים.
3. מלא מראש את ההודעה ובחר במיקוד בלבד, חיפוש או פענוח DFlash.
4. אמת אסימונים ספקולטיביים עם מודל היעד.
5. הזרם אסימונים מחויבים דרך הממשק התואם ל-OpenAI.

זמן הריצה הנוכחי הוא בקשה יחידה בכוונה: אצווה רציפה,
תזמון ריבוי לקוחות ושימוש חוזר מתמשך בקידומת מטמון אינם מיושמים.
יש למדוד את עומסי העבודה הללו בנפרד ולא להסיק מה-
תוצאות זרם יחיד למעלה.

<a id="documentation"></a>
## תיעוד

- [ארכיטקטורה](ARCHITECTURE.md)
- [מתודולוגיית ביצועים](PERFORMANCE.md)
- [חבילת בנצ'מרק ותוצאות גולמיות](benchmarks/README.md)
- [קוונטיזציה ואימות חבילה](quantization/README.md)
- [תורם](CONTRIBUTING.md)
- [מדיניות אבטחה](SECURITY.md)
- [רישיון Apache-2.0](LICENSE)

## נכסי מותג

- [סימן מילים שחור](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [סימן מילים לבן](assets/brand/PrismMLX-wordmark-white-transparent.png)
