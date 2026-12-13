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
  <strong>Wysokoprzepustowy silnik wnioskowania MLX.</strong><br>
  Precyzyjnie dostrojony do Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Testowane na MacBook Neo · Apple A18 Pro · 8 GiB zunifikowanej pamięci</strong><br>
  Rozwój M5 Ultra już wkrótce.
</p>

<p align="center">
  <a href="#install">Zainstalować</a> ·
  <a href="#quick-start">Szybki start</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Opcje serwowania</a> ·
  <a href="#models">Modele</a> ·
  <a href="#performance">Wydajność</a> ·
  <a href="#design">Projekt</a> ·
  <a href="#documentation">Dokumentacja</a>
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
  <b>Polski</b> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ar.md">العربية</a> ·
  <a href="README.hi.md">हिन्दी</a> ·
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

PrismMLX to silnik wnioskowania MLX dla obsługiwanych lokalnych modeli tekstowych. To łączy
zwykłe dekodowanie celu ze spekulacjami wyszukiwania uwzględniającymi obciążenie, opcjonalnie DFlash
spekulacje i dokładna weryfikacja celu. Zapewnia również kompatybilność z OpenAI
serwer czatu i uzupełniania za pomocą skupionego polecenia `prism-mlx serve`.

## Najważniejsze informacje

### Maksymalna zarejestrowana przepustowość dekodowania

| Silnik | Maksymalna zarejestrowana | PrismMLX przyspieszenie |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Zmierzono podczas wykonywania 10 zadań w świecie rzeczywistym w dniu 12 grudnia 2026 r. o godzinie 23:34:23
do 23:42:46 GMT na 8 GiB Apple A18 Pro.

### Czas działania

- Dokładna weryfikacja tokena docelowego wszędzie tam, gdzie włączona jest spekulacja.
- Wersjonowane pakiety modeli MLX z sumami kontrolnymi, układami tensorów i aliasami.
- Punkty końcowe czatu, uzupełniania i listy modeli zgodne z OpenAI.

<a id="install"></a>
## Zainstaluj

### Instalator jednowierszowy

Zainstaluj silnik wnioskowania PrismMLX, Python 3.12 i jego środowisko wykonawcze
zależności:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Instalator tworzy `~/.prismmlx`, łączy `prism-mlx` z `~/.local/bin` i
dodaje ten katalog do pliku startowego powłoki. Otwórz nowy terminal i użyj
Polecenie `prism-mlx`.

### Ręczna instalacja programistyczna

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX wymaga obecnie macOS na Apple silicon i Python 3.12.

<a id="quick-start"></a>
## Szybki start

Obsługuj dowolny zgodny punkt kontrolny LFM3 MLX z Hugging Face lub lokalny
katalog. Ten przykład przypina opublikowany punkt kontrolny używany podczas projektu
ocena jakości:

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

Można włączyć kompatybilny kreślarz DFlash
`--draft-model /path/to/compatible-drafter`.

Uruchamianie raportuje postęp po zakończeniu każdego etapu:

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

Ładowanie modelu obejmuje pasek postępu w terminalu:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Podczas serwowania PrismMLX zgłasza stan aktywnego żądania i zmierzony silnik
przepustowość co 10 sekund:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Ustaw `PRISMMLX_LOG_INTERVAL`, aby zmienić interwał w sekundach.

Bieżący serwer uruchamia jednego procesu roboczego i jedną sekwencję na raz:
`--max-num-seqs 1`. Interfejs obsługujący jest celowo skupiony i eksponowany
tylko opcje zaimplementowane przez środowisko wykonawcze PrismMLX.

<a id="use-the-api"></a>
## Użyj interfejsu API
Wartość żądania `model` musi dokładnie odpowiadać wartości `--served-model-name` serwera. W powyższym przewodniku Szybki start użyj wartości `prismmlx/lfm3`. Jeśli serwer zwróci wartość `unknown model`, porównaj najpierw te dwa ciągi.


Lista obsługiwanego modelu:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Utwórz zakończenie czatu zgodnie z instrukcją:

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

W przypadku przesyłania strumieniowego ustaw `"stream": true` i wykorzystaj zdarzenia wysyłane przez serwer. The
strumień kończy się na `data: [DONE]` i zamyka połączenie:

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

Ten sam punkt końcowy czatu działa z klientem zgodnym z OpenAI:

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

`/v1/completions` pozostaje dostępny dla kontynuacji tekstu surowego. Użyj
`/v1/chat/completions` w przypadku pytań i zadań zgodnych z instrukcją.

Kontrole stanu nie wymagają uwierzytelniania:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Opcje serwowania

`prism-mlx serve` udostępnia następujące opcje:

| Flaga | Cel |
|---|---|
| `model` | Lokalny katalog MLX lub identyfikator repozytorium Hugging Face |
| `--revision` | Hugging Face rozgałęzienie, znacznik lub zatwierdzenie |
| `--host`, `--port` | Powiąż adres i port HTTP |
| `--api-key` | Uwierzytelnianie na okaziciela lub `x-api-key` dla tras `/v1` |
| `--served-model-name` | Identyfikator modelu zwrócony przez `/v1/models` |
| `--max-model-len` | Limit kontekstu, ograniczony przez konfigurację punktu kontrolnego |
| `--max-num-seqs` | Poproś o współbieżność; obecnie ograniczone do `1` |
| `--draft-model` | LFM3 DFlash katalog kreślarzy |
| `--no-speculation` | Wyłącz wyszukiwanie i spekulacje DFlash |
| `--prefill-chunk` | Tokeny podpowiedzi przetworzone na porcję wstępnego wypełnienia |
| `--pipeline` / `--no-pipeline` | Włącz lub wyłącz potokowanie hosta z jednym tokenem |
| `--compile-conv` | Skompiluj LFM3 bloków splotu |
| `--optimized-attention` | Bezpiecznik wspierał projekcje krótkiej uwagi |
| `--upstream-long` | Użyj generacji nadrzędnej dla długich monitów LFM3 |
| `--table-rope` / `--no-table-rope` | Wspólna pamięć podręczna LFM3 pozycji obrotowych |
| `--wire-weights` / `--no-wire-weights` | Trzymaj ciężary stałe podłączone |
| `--stream-interval` | Tokeny pogrupowane w każdą przesyłaną strumieniowo porcję |

W przypadku wiązania z adresem innym niż sprzężenie zwrotne wymagany jest klucz API.

CLI udostępnia również generowanie surowe:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Modele

| Rodzina modeli | Generacja tekstu | Wyszukaj spekulacje | Neuronowy DFlash | Weryfikacja specjalistyczna |
|---|---:|---:|---:|---:|
| LFM3 MLX tekst | Tak | Tak | Tak | LFM3 ścieżki splotowe i obrotowe |
| LFM3 Omni | Ścieżka tekstowa | Nie porównano | Nie | Połączone komponenty tekstowe |
| Gęsty tekst Qwen3.5 | Tak | Nieokablowany | Nie | Adaptacyjny dokładny weryfikator MTP |
| Qwen4 gęsty / tekst MoE | Tak | Nie | Nie | Ogólne dekodowanie celu |
| Tekst Gemmy4 | Tak | Nie | Nie | Ścieżka generacji upstream |

Obsługa modelu nadal zależy od zainstalowanych adapterów `mlx-vlm` i
układ tensora punktu kontrolnego. PrismMLX sprawdza wcześniej swoje własne pakiety wersjonowane
ładowanie ich:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Wydajność

Wszystkie poniższe wyniki wykorzystują zunifikowaną pamięć **Apple A18 Pro, 8 GiB** i 96 tokenów
maksymalne generacje i pięć obróconych par silników. Są to maksymalne
zaobserwowano współczynniki dekodowania z 50 zmierzonych żądań na silnik. Zachowany bieg
rozpoczęło się 12 grudnia 2026 r. o godzinie 23:34:23 GMT i zakończyło o 23:42:46 GMT.

### Przepustowość dekodowania

| Silnik | Maksymalna zarejestrowana szybkość dekodowania | PrismMLX przyspieszenie |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Test porównawczy mierzy szybkość dekodowania, a nie poprawność odpowiedzi. PrismMLX i oMLX
użyj tego samego pakietu 0,973 GB LFM3 MLX-Q4. Ollama wykorzystuje 1,68 GB NVFP4 LFM3
pakiet, więc jest to porównanie tej samej rodziny modeli, a nie identyczne bajty
kwantyzacja. Pełne żądania i wyniki są już dostępne
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Projekt

PrismMLX kieruje każde żądanie zamiast stosować jeden tryb dekodowania globalnie:

1. Załaduj i zatwierdź pakiet modelu lokalnego.
2. Zastosuj obsługiwane przejścia fuzji i kompilacji.
3. Wypełnij wstępnie monit i wybierz opcję tylko docelową, wyszukiwania lub dekodowania DFlash.
4. Zweryfikuj tokeny spekulacyjne z modelem docelowym.
5. Przesyłaj strumieniowo zatwierdzone tokeny przez interfejs zgodny z OpenAI.

Bieżący czas działania jest celowo pojedynczym żądaniem: ciągłe przetwarzanie wsadowe,
planowanie wielu klientów i ponowne wykorzystanie utrwalonej pamięci podręcznej prefiksów nie są zaimplementowane.
Obciążenia te należy porównywać oddzielnie, a nie wyciągać z nich wnioski
wyniki pojedynczego strumienia powyżej.

<a id="documentation"></a>
## Dokumentacja

- [Architektura](ARCHITECTURE.md)
- [Metodologia wydajności](PERFORMANCE.md)
- [Zestaw testów porównawczych i surowe wyniki](benchmarks/README.md)
- [Kwantyzacja i weryfikacja pakietu](quantization/README.md)
- [Wkład](CONTRIBUTING.md)
- [Polityka bezpieczeństwa](SECURITY.md)
- [Licencja Apache-2.0](LICENSE)

## Zasoby marki

- [Czarny napis](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Biały napis] (assets/brand/PrismMLX-wordmark-white-transparent.png)
