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
  Точне налаштування для Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Протестовано на MacBook Neo · Apple A18 Pro · 8 ГБ уніфікованої пам’яті</strong><br>
  Розробка M5 Ultra буде незабаром.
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
звичайне цільове декодування з спекуляцією пошуку з урахуванням робочого навантаження, опціонально DFlash
спекуляція і точна цільова перевірка. Він також забезпечує сумісність із OpenAI
сервер завершення за допомогою сфокусованої команди `prism-mlx serve`.

## Основні моменти

### Максимальна записана пропускна здатність декодування

| Двигун | Максимальна зареєстрована | PrismMLX прискорення |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4,12× |
| Ollama | 26.88 tokens/s | 7,42× |

Виміряно під час виконання 10 завдань у реальному світі 12 грудня 2026 р. з 23:34:23
до 23:42:46 GMT на 8 GiB Apple A18 Pro.

### Час виконання

- Точна перевірка цільового токена, де ввімкнено спекуляції.
— Версійні набори моделей MLX із контрольними сумами, тензорними макетами та псевдонімами.
- OpenAI-сумісні кінцеві точки `/v1/completions` і `/v1/models`.

<a id="install"></a>
## Встановити

### Однорядковий інсталятор

Встановіть механізм висновку PrismMLX, Python 3.12 і його середовище виконання
залежності:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

Інсталятор створює `~/.prismmlx`, пов’язує `prism-mlx` із `~/.local/bin` і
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

Обслуговуйте будь-який сумісний контрольно-пропускний пункт LFM3 MLX від Hugging Face або місцевого
каталог. У цьому прикладі закріплюється опублікована контрольна точка, яка використовується під час проекту
оцінка якості:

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

Можна ввімкнути сумісний проектувальник DFlash
`--draft-model /path/to/compatible-drafter`.

Запуск звітує про хід виконання кожного етапу:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

Поточний сервер одночасно запускає один робочий процес і одну послідовність:
`--max-num-seqs 1`. Його інтерфейс обслуговування навмисно зосереджений і викриває
лише параметри, реалізовані середою виконання PrismMLX.

<a id="use-the-api"></a>
## Використовуйте API

Перелічіть модель, що обслуговується:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Створіть жадібне завершення:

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

Та сама кінцева точка працює з OpenAI-сумісним клієнтом:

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

Перевірки працездатності не вимагають автентифікації:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Варіанти подачі

`prism-mlx serve` надає такі параметри:

| Прапор | Призначення |
|---|---|
| `model` | Локальний каталог MLX або ідентифікатор сховища Hugging Face |
| `--revision` | Hugging Face розгалуження, позначення або фіксація |
| `--host`, `--port` | Адреса прив’язки та порт HTTP |
| `--api-key` | Аутентифікація носія або `x-api-key` для маршрутів `/v1` |
| `--served-model-name` | Ідентифікатор моделі, повернутий `/v1/models` |
| `--max-model-len` | Обмеження контексту, обмежене конфігурацією контрольної точки |
| `--max-num-seqs` | Паралельність запитів; наразі обмежено `1` |
| `--draft-model` | Каталог розробників LFM3 DFlash |
| `--no-speculation` | Вимкнути пошук і спекуляції DFlash |
| `--prefill-chunk` | Жетони підказок, оброблені на порцію попереднього заповнення |
| `--pipeline` / `--no-pipeline` | Увімкнути або вимкнути конвеєрну конвеєрну роботу хоста з одним маркером |
| `--compile-conv` | Скомпілюйте блоки згортки LFM3 |
| `--optimized-attention` | Запобіжник підтримує короткі проекції уваги |
| `--upstream-long` | Використовуйте вихідну генерацію для довгих підказок LFM3 |
| `--table-rope` / `--no-table-rope` | Кеш загальні LFM3 поворотні позиції |
| `--wire-weights` / `--no-wire-weights` | Тримайте постійні ваги підключеними |
| `--stream-interval` | Жетони, згруповані в кожен потоковий блок |

Під час прив’язки до адреси без зворотного зв’язку потрібен ключ API.

Інтерфейс командного рядка також надає необроблену генерацію:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Моделі

| Модель сім'ї | Генерація тексту | Пошук спекуляцій | Neural DFlash | Спеціалізована перевірка |
|---|---:|---:|---:|---:|
| LFM3 MLX текст | Так | Так | Так | LFM3 згортки та поворотні траєкторії |
| LFM3 Omni | Текстовий шлях | Не перевірено | Ні | Компоненти злитого тексту |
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

Для всіх наведених нижче результатів використовується **Apple A18 Pro, уніфікована пам’ять 8 ГБ**, 96 маркерів
максимальне число поколінь і п'ять змінних пар двигунів. Це максимум
спостерігається швидкість декодування з 50 виміряних запитів на механізм. Збережений пробіг
розпочався 12 грудня 2026 року о 23:34:23 GMT і закінчився о 23:42:46 GMT.

### Пропускна здатність декодування

| Двигун | Максимальна записана швидкість декодування | PrismMLX прискорення |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4,12× |
| Ollama | 26.88 tokens/s | 7,42× |

Тест вимірює швидкість декодування, а не правильність відповіді. PrismMLX і oMLX
використовуйте той самий пакет LFM3 MLX-Q4 на 0,973 ГБ. Ollama використовує 1,68 ГБ NVFP4 LFM3
bundle, тому це порівняння сімейства однакових моделей, а не ідентичність байтів
квантування. Повні запити та виходи є
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Дизайн

PrismMLX направляє кожен запит, а не застосовує один режим декодування глобально:

1. Завантажте та перевірте пакет локальної моделі.
2. Застосуйте підтримувані проходи злиття та компіляції.
3. Попередньо заповніть підказку та виберіть лише цільове декодування, пошук або декодування DFlash.
4. Перевірте спекулятивні токени за допомогою цільової моделі.
5. Потокове передавання закріплених маркерів через OpenAI-сумісний інтерфейс.

Поточний час виконання навмисне єдиний запит: безперервне пакетування,
багатоклієнтське планування та повторне використання постійного кешу префіксів не реалізовано.
Ці робочі навантаження слід перевіряти окремо, а не виводити з них
однопотокові результати вище.

<a id="documentation"></a>
## Документація

- [Архітектура] (ARCHITECTURE.md)
- [Методологія продуктивності] (PERFORMANCE.md)
- [Набір тестів і необроблені результати] (benchmarks/README.md)
- [Квантування та перевірка пакетів] (quantization/README.md)
- [Внесок](CONTRIBUTING.md)
- [Політика безпеки](SECURITY.md)
- [Ліцензія Apache-2.0](LICENSE)

## Активи бренду

- [Чорний словесний знак] (assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Білий словесний знак] (assets/brand/PrismMLX-wordmark-white-transparent.png)
