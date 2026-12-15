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
  <strong>Высокопроизводительный механизм вывода MLX.</strong><br>
  Точная настройка на Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Протестировано на MacBook Neo · Apple A18 Pro · унифицированной памяти 8 ГиБ.</strong><br>
  M5 Ultra скоро будет разработка.
</p>

<p align="center">
  <a href="#install">Установить</a> ·
  <a href="#quick-start">Быстрый старт</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Варианты обслуживания</a> ·
  <a href="#models">Модели</a> ·
  <a href="#performance">Производительность</a> ·
  <a href="#design">Дизайн</a> ·
  <a href="#documentation">Документация</a>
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
  <b>Русский</b> ·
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

> **Новое:** В PrismMLX теперь встроен веб-интерфейс для прямого чата с обслуживаемой моделью. Запустите `prism-mlx serve`, затем откройте
> <http://127.0.0.1:9134>, чтобы получать потоковые ответы, управлять Thinking и видеть число токенов в секунду под каждым ответом.

PrismMLX — это механизм вывода MLX для поддерживаемых локальных текстовых моделей. Он сочетает в себе
обычное целевое декодирование с поиском с учетом рабочей нагрузки, необязательно DFlash
спекуляции и точная проверка цели. Он также предоставляет OpenAI-совместимый
сервер чата и завершения с целевой командой `prism-mlx serve`.

## Основные моменты

### Максимальная записанная пропускная способность декодирования

| Двигатель | Максимум зафиксирован | PrismMLX ускорение |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12 × |
| Ollama | 26,88 tokens/s | 7,42 × |

Измерено во время реального выполнения 10 задач 12 декабря 2026 г. с 23:34:23.
до 23:42:46 GMT на 8 ГиБ Apple A18 Pro.

### Время выполнения

- Точная проверка целевого токена везде, где разрешены спекуляции.
- Пакеты моделей MLX с контрольными суммами, тензорными макетами и псевдонимами.
- OpenAI-совместимые конечные точки чата, завершения и списка моделей.

<a id="install"></a>
## Установить

### Однострочный установщик

Установите механизм вывода PrismMLX, Python 3.12 и его среду выполнения.
зависимости:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Установщик создает `~/.prismmlx`, связывает `prism-mlx` с `~/.local/bin` и
добавляет этот каталог в файл запуска оболочки. Откройте новый терминал и используйте команду
`prism-mlx` команда.

### Ручная установка разработки

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

Для PrismMLX в настоящее время требуется macOS на Apple silicon и Python 3.12.

### Оптимизированные модели

Выберите модель, чтобы раскрыть рекомендуемую команду запуска.

<details>
<summary><b>Qwen3.5 0.8B — встроенный MTP-драфтер</b></summary>

На Apple A18 Pro PrismMLX обслуживает 4-битный контрольный пункт Qwen3.5-0.8B с объединёнными проекциями Qwen MLP и квантованным жадным чтением, обрабатывающим только скрытые состояния:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

Контрольный пункт mlx-community не содержит тензоров MTP. На A18 Pro PrismMLX автоматически загружает закреплённую официальную голову размером 39 MiB из `guru87/Qwen3.5-0.8B-MTP` и использует цикл MTP с общим KV из mlx-vlm с двухтокенными блоками проверки (один предложенный токен и один бонусный токен). На разнообразных ответах более длинные блоки требуют больше работы драфтера, чем окупают. Укажите `--qwen-mtp-model` для локальной или другой головы Hub либо `--no-qwen-mtp`, чтобы включить декодирование только целевой моделью.

</details>

<details>
<summary><b>LFM3 1.7B — DFlash-драфтер и оптимизированный профиль A18</b></summary>

На Apple A18 Pro этот профиль включает скомпилированные свёртки, объединённое внимание, адаптивную спекуляцию поиском, выборочное черчение DFlash, кэширование поворотных позиций и закрепление весов в памяти. Закреплённый DFlash-драфтер загружается автоматически:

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
## Быстрый старт

Обслуживайте любую совместимую контрольно-пропускную точку LFM3 MLX с номера Hugging Face или местную
каталог. В этом примере закрепляется опубликованная контрольная точка, использованная во время разработки проекта.
оценка качества:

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

Это высокоскоростная конфигурация, использованная для измерений спекулятивного декодирования. Если `--draft-model` задан идентификатором репозитория Hugging Face, PrismMLX загружает драфтер при запуске и подключает его вместе с целевой моделью. При последующих запусках используется кэш Hugging Face. `--draft-model` также принимает локальный каталог, а `--draft-revision` независимо от целевого контрольного пункта закрепляет ветку, тег или коммит Hub.

В интерактивном чате обычный разговор продолжает использовать конвейерный целевой декодер и переходит к проверке поиском только после появления повторяющегося продолжения. Для запросов на реализацию, арифметику и рассуждения, сравнение данных и предсказуемый структурированный вывод может использоваться DFlash-драфтер. Его веса контекста и внимания при загрузке преобразуются в 8-битное affine-хранилище, проекции MLP используют 4-битное хранилище, а целевая модель во время спекулятивной проверки использует объединённое жадное чтение словаря. Эти изменения ориентированы на интерактивную задержку и не меняют опубликованную конфигурацию тестов задним числом.

Многоходовой чат также хранит в памяти один активный слот кэша целевой модели. Если следующая отрисованная беседа начинается с кэшированной последовательности токенов, PrismMLX предварительно заполняет только новый суффикс и сообщает о повторном использовании через `cached_tokens` и `new_prefill_tokens`. Это сокращает время до первого токена в уже начатых беседах; кэш не сохраняется после перезапуска сервера.

При запуске сервера также запускается PrismMLX Chat по адресу <http://127.0.0.1:9134>. Встроенный интерфейс автоматически использует обслуживаемую модель, передаёт ответы потоком, включает переключатель Thinking для контрольных пунктов, чей шаблон чата поддерживает `enable_thinking`, и показывает скорость декодирования под каждым ответом ассистента. Интерфейс привязан только к локальному компьютеру и проксирует запросы с API-ключом сервера модели. Используйте `--no-webui`, чтобы отключить его.

Запуск сообщает о ходе выполнения каждого этапа:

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

Загрузка модели включает в себя индикатор выполнения в терминале:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Во время обслуживания PrismMLX сообщает о состоянии активного запроса и измеренном двигателе.
пропускная способность каждые 10 секунд:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Установите `PRISMMLX_LOG_INTERVAL`, чтобы изменить интервал в секундах.

Текущий сервер одновременно запускает одного рабочего и одну последовательность:
`--max-num-seqs 1`. Его обслуживающий интерфейс намеренно сфокусирован и раскрывает
только параметры, реализованные средой выполнения PrismMLX.

<a id="use-the-api"></a>
## Используйте API
Значение запроса `model` должно точно совпадать со значением `--served-model-name` сервера. В приведенном выше кратком руководстве используйте `prismmlx/lfm3`. Если сервер возвращает `unknown model`, сначала сравните эти две строки.


Перечислите обслуживаемую модель:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Создайте инструкцию после завершения чата:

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

Для потоковой передачи установите `"stream": true` и используйте события, отправленные сервером.
поток заканчивается на `data: [DONE]` и закрывает соединение:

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

Та же конечная точка чата работает с клиентом, совместимым с OpenAI:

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

`/v1/completions` остается доступным для продолжения необработанного текста. Использование
`/v1/chat/completions` для вопросов и заданий по выполнению инструкций.

Проверка работоспособности не требует аутентификации:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Варианты подачи

`prism-mlx serve` предоставляет следующие параметры:

| Флаг | Цель |
|---|---|
| `model` | Локальный каталог MLX или идентификатор репозитория Hugging Face |
| `--revision` | Hugging Face ветка, тег или фиксация |
| `--host`, `--port` | Привязка адреса и HTTP-порта |
| `--api-key` | Аутентификация на предъявителя или `x-api-key` для маршрутов `/v1` |
| `--served-model-name` | Идентификатор модели, возвращаемый `/v1/models` |
| `--max-model-len` | Ограничение контекста, ограниченное конфигурацией контрольной точки |
| `--max-num-seqs` | Запросить параллелизм; в настоящее время ограничено `1` |
| `--draft-model` | DFlash-драфтер LFM3: локальный каталог или идентификатор репозитория Hugging Face |
| `--draft-revision` | Ветка, тег или коммит Hugging Face для `--draft-model` |
| `--no-speculation` | Отключить поиск и DFlash спекуляции |
| `--prefill-chunk` | Токены подсказки, обработанные для каждого фрагмента предварительного заполнения |
| `--pipeline` / `--no-pipeline` | Включить или отключить конвейерную обработку хоста с одним токеном |
| `--compile-conv` | Скомпилировать LFM3 блоков свертки |
| `--optimized-attention` | Fuse поддержал короткие прогнозы внимания |
| `--upstream-long` | Используйте генерацию восходящего потока для длинных запросов LFM3 |
| `--qwen-mtp` / `--no-qwen-mtp` | Включить или отключить встроенный MTP Qwen3.5 (автоматически на A18 Pro) |
| `--qwen-mtp-model` | Локальный каталог головы MTP или идентификатор репозитория Hugging Face |
| `--table-rope` / `--no-table-rope` | Кэш общий LFM3 поворотных позиций |
| `--wire-weights` / `--no-wire-weights` | Держите резидентные веса подключенными |
| `--stream-interval` | Токены сгруппированы в каждый потоковый фрагмент |
| `--no-webui` | Не запускать локальный интерфейс чата |

Ключ API требуется при привязке к адресу без обратной связи.

На Apple A18 Pro параметры `--compile-conv` и `--optimized-attention` включены по умолчанию. Используйте их формы `--no-...`, чтобы переопределить профиль оборудования.

Задайте `PRISMMLX_WEB_PORT`, чтобы изменить порт веб-интерфейса по умолчанию, если `9134` уже используется.

CLI также предоставляет необработанную генерацию:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Модели

| Модельная семья | Генерация текста | Поиск спекуляций | Нейронный DFlash | Специализированная проверка |
|---|---:|---:|---:|---:|
| LFM3 MLX текст | Да | Да | Да | LFM3 свертки и поворотные пути |
| LFM3 Омни | Текстовый путь | Не оценивается | Нет | Компоненты слитого текста |
| Qwen3.5 плотный текст | Да | Не проводной | Нет | Адаптивный точный верификатор MTP |
| Qwen4 плотный / текст МО | Да | Нет | Нет | Общее целевое декодирование |
| Джемма4 текст | Да | Нет | Нет | Путь восходящего поколения |

Поддержка модели по-прежнему зависит от установленных адаптеров `mlx-vlm` и
Тензорный макет контрольно-пропускного пункта. PrismMLX проверяет свои собственные версии пакетов перед
загружаем их:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Производительность

Во всех результатах ниже используется **Apple A18 Pro, унифицированная память 8 ГиБ**, 96 токенов.
максимальные поколения и пять сменных пар двигателей. Это максимум
наблюдаемые скорости декодирования 50 измеренных запросов на механизм. Сохраненный пробег
начался 12 декабря 2026 года в 23:34:23 по Гринвичу и закончился в 23:42:46 по Гринвичу.

### Пропускная способность декодирования

| Двигатель | Максимальная записанная скорость декодирования | PrismMLX ускорение |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12 × |
| Ollama | 26,88 tokens/s | 7,42 × |

Тест измеряет скорость декодирования, а не правильность ответа. PrismMLX и oMLX
используйте тот же пакет 0,973 ГБ LFM3 MLX-Q4. Ollama использует NVFP4 объемом 1,68 ГБ LFM3
Bundle, так что это сравнение семейства одной и той же модели, а не байтовое сравнение
квантование. Полные запросы и результаты находятся в
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Дизайн

PrismMLX маршрутизирует каждый запрос, а не применяет один глобальный режим декодирования:

1. Загрузите и проверьте пакет локальной модели.
2. Примените поддерживаемые проходы слияния и компиляции.
3. Предварительно заполните подсказку и выберите «Только целевой объект», «Поиск» или «Декодирование DFlash».
4. Сверьте спекулятивные токены с целевой моделью.
5. Передавайте зафиксированные токены через интерфейс, совместимый с OpenAI.

Текущая среда выполнения намеренно ориентирована на один запрос: непрерывная пакетная обработка,
многоклиентное планирование и повторное использование постоянного кэша префиксов не реализованы.
Эти рабочие нагрузки следует оценивать отдельно, а не выводить из результатов
результаты для одного потока выше.

<a id="documentation"></a>
## Документация

- [Архитектура](ARCHITECTURE.md)
- [Методология производительности](PERFORMANCE.md)
- [Набор тестов и необработанные результаты] (benchmarks/README.md)
- [Квантование и проверка пакета] (quantization/README.md)
- [Содействие](CONTRIBUTING.md)
- [Политика безопасности](SECURITY.md)
- [Лицензия Apache-2.0](LICENSE)

## Активы бренда

- [Черная надпись](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Белая надпись](assets/brand/PrismMLX-wordmark-white-transparent.png)
