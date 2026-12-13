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
  <strong>Високопродуктивний механізм логічного висновку MLX.</strong><br>
  Точна настройка для Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Перевірено на MacBook Neo · Apple A18 Pro · Об’єднана пам’ять 8 ГБ</strong><br>
  Розробка M5 Ultra незабаром.
</p>

<p align="center">
  <a href="#install">встановити</a> ·
  <a href="#quick-start">Швидкий старт</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Варіанти подачі</a> ·
  <a href="#models">Моделі</a> ·
  <a href="#performance">Продуктивність</a> ·
  <a href="#design">Дизайн</a> ·
  <a href="#documentation">Документація</a>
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
  <b>Українська</b> ·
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

PrismMLX — це механізм висновку MLX для підтримуваних локальних текстових моделей. Це поєднує
звичайне цільове декодування з спекуляцією пошуку з урахуванням робочого навантаження, необов’язково DFlash
спекуляція і точна цільова перевірка. Він також забезпечує сумісність з OpenAI
сервер чату та завершення з фокусованою командою `prism-mlx serve`.

## Основні моменти

### Максимальна записана пропускна здатність декодування

| Двигун | Максимальна зареєстрована | PrismMLX прискорення |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Виміряно під час виконання 10 завдань у реальному світі 12 грудня 2026 р. з 23:34:23
до 23:42:46 GMT на 8 GiB Apple A18 Pro.

### Час виконання

- Точна перевірка цільового токена, де ввімкнено спекуляції.
— Версії MLX пакетів моделей із контрольними сумами, тензорними макетами та псевдонімами.
- OpenAI-сумісні кінцеві точки чату, завершення та списку моделей.

<a id="install"></a>
## Встановити

### Однорядковий інсталятор

Встановіть механізм висновку PrismMLX, Python 3.12 і його середовище виконання
залежності:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Інсталятор створює `~/.prismmlx`, зв’язує `prism-mlx` у `~/.local/bin` і
додає цей каталог до файлу запуску оболонки. Відкрийте новий термінал і використовуйте
Команда `prism-mlx`.

### Встановлення розробки вручну

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX наразі вимагає macOS на Apple silicon і Python 3.12.

<a id="quick-start"></a>
## Швидкий старт

Обслуговувати будь-який сумісний контрольно-пропускний пункт LFM3 MLX від Hugging Face або місцевого
каталог. У цьому прикладі закріплюється опублікована контрольна точка, яка використовується під час проекту
оцінка якості:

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

Можна ввімкнути сумісний DFlash редактор
`--draft-model /path/to/compatible-drafter`.

Запуск звітує про хід виконання кожного етапу:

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

Завантаження моделі містить індикатор прогресу в терміналі:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Під час обслуговування PrismMLX повідомляє про активний стан запиту та виміряний механізм
пропускна здатність кожні 10 секунд:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Встановіть `PRISMMLX_LOG_INTERVAL`, щоб змінити інтервал у секундах.

Поточний сервер одночасно запускає один робочий процес і одну послідовність:
`--max-num-seqs 1`. Його інтерфейс обслуговування навмисно зосереджений і відкриває
лише параметри, реалізовані середою виконання PrismMLX.

<a id="use-the-api"></a>
## Використовуйте API
Значення запиту `model` має точно відповідати серверному `--served-model-name`. Зі швидким запуском вище використовуйте `prismmlx/lfm3`. Якщо сервер повертає `unknown model`, спочатку порівняйте ці два рядки.


Перелічіть модель, що обслуговується:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Створіть завершення чату за інструкцією:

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

Для потокового передавання встановіть `"stream": true` і споживайте події, надіслані сервером. The
потік закінчується на `data: [DONE]` і закриває з'єднання:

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

Та сама кінцева точка чату працює з клієнтом, сумісним з OpenAI:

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

`/v1/completions` залишається доступним для продовження необробленого тексту. використання
`/v1/chat/completions` для питань та інструктажів.

Перевірки працездатності не вимагають автентифікації:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Варіанти подачі

`prism-mlx serve` надає такі параметри:

| Прапор | Призначення |
|---|---|
| `model` | Локальний каталог MLX або сховище Hugging Face ID |
| `--revision` | Hugging Face розгалуження, тег або фіксація |
| `--host`, `--port` | Адреса прив’язки та порт HTTP |
| `--api-key` | Носій або автентифікація `x-api-key` для маршрутів `/v1` |
| `--served-model-name` | Ідентифікатор моделі повернуто `/v1/models` |
| `--max-model-len` | Обмеження контексту, обмежене конфігурацією контрольної точки |
| `--max-num-seqs` | Паралельність запитів; наразі обмежено `1` |
| `--draft-model` | LFM3 DFlash каталог редакторів |
| `--no-speculation` | Вимкнути пошук і DFlash спекуляції |
| `--prefill-chunk` | Жетони підказок, оброблені на порцію попереднього заповнення |
| `--pipeline` / `--no-pipeline` | Увімкнути або вимкнути конвеєрну конвеєрну роботу хоста з одним маркером |
| `--compile-conv` | Скомпілюйте LFM3 блоків згортки |
| `--optimized-attention` | Запобіжник підтримує короткі проекції уваги |
| `--upstream-long` | Використовуйте вихідну генерацію для довгих запитів LFM3 |
| `--table-rope` / `--no-table-rope` | Кеш загальний LFM3 поворотні позиції |
| `--wire-weights` / `--no-wire-weights` | Тримайте постійні ваги підключеними |
| `--stream-interval` | Жетони, згруповані в кожен потоковий блок |

Під час прив’язки до адреси без зворотного зв’язку потрібен ключ API.

Інтерфейс командного рядка також надає необроблену генерацію:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Моделі

| Модель сім'ї | Генерація тексту | Пошук спекуляцій | Нейрон DFlash | Спеціалізована перевірка |
|---|---:|---:|---:|---:|
| LFM3 MLX текст | Так | Так | Так | LFM3 згорткові та поворотні |
| LFM3 Омні | Текстовий шлях | Не перевірено | Ні | Компоненти злитого тексту |
| Qwen3.5 густий текст | Так | Не дротовий | Ні | Адаптивний точний верифікатор MTP |
| Qwen4 dense / текст MoE | Так | Ні | Ні | Універсальне цільове декодування |
| Текст Gemma4 | Так | Ні | Ні | Вихідний шлях генерації |

Підтримка моделі все ще залежить від встановлених адаптерів `mlx-vlm` і
тензорний макет контрольної точки. PrismMLX перевіряє свої пакети версій раніше
завантаження їх:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Продуктивність

Усі результати нижче використовують уніфіковану пам’ять **Apple A18 Pro, 8 ГБ**, 96 маркерів
максимальне число поколінь і п'ять змінних пар двигунів. Це максимум
спостерігається швидкість декодування з 50 виміряних запитів на механізм. Збережений пробіг
розпочався 12 грудня 2026 року о 23:34:23 GMT і закінчився о 23:42:46 GMT.

### Пропускна здатність декодування

| Двигун | Максимальна записана швидкість декодування | PrismMLX прискорення |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Тест вимірює швидкість декодування, а не правильність відповіді. PrismMLX та oMLX
використовуйте той самий пакет 0,973 ГБ LFM3 MLX-Q4. Ollama використовує 1,68 ГБ NVFP4 LFM3
bundle, тому це порівняння сімейства однакових моделей, а не ідентичність байтів
квантування. Повні запити та виходи є
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Дизайн

PrismMLX маршрутизує кожен запит, а не застосовує один режим декодування глобально:

1. Завантажте та перевірте пакет локальної моделі.
2. Застосуйте підтримувані проходи злиття та компіляції.
3. Попередньо заповніть запит і виберіть декодування лише цільового призначення, пошуку або DFlash.
4. Перевірте спекулятивні токени за допомогою цільової моделі.
5. Потокова передача закріплених маркерів через OpenAI-сумісний інтерфейс.

Поточний час виконання навмисне єдиний запит: безперервне пакетування,
багатоклієнтське планування та повторне використання постійного кешу префіксів не реалізовано.
Ці робочі навантаження слід перевіряти окремо, а не виводити з них
однопотокові результати вище.

<a id="documentation"></a>
## Документація

- [Архітектура](ARCHITECTURE.md)
- [Методологія ефективності](PERFORMANCE.md)
- [Набір тестів і необроблені результати] (benchmarks/README.md)
- [Квантування та перевірка пакетів] (quantization/README.md)
- [Внесок](CONTRIBUTING.md)
- [Політика безпеки](SECURITY.md)
- [ліцензія Apache-2.0](LICENSE)

## Активи бренду

- [Чорний словесний знак](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Білий словесний знак](assets/brand/PrismMLX-wordmark-white-transparent.png)
