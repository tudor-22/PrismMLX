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
  <strong>Motore di inferenza MLX ad alto rendimento.</strong><br>
  Ottimizzato con precisione per Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Testato su MacBook Neo · Apple A18 Pro · 8 GiB di memoria unificata</strong><br>
  Lo sviluppo di M5 Ultra sarà disponibile a breve.
</p>

<p align="center">
  <a href="#install">Installare</a> ·
  <a href="#quick-start">Avvio rapido</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Opzioni di servizio</a> ·
  <a href="#models">Modelli</a> ·
  <a href="#performance">Prestazione</a> ·
  <a href="#design">Progetto</a> ·
  <a href="#documentation">Documentazione</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <b>Italiano</b> ·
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
  <a href="README.he.md">עברית</a>
</p>

PrismMLX è un motore di inferenza MLX per modelli di testo locali supportati. Combina
decodifica target ordinaria con speculazione di ricerca in base al carico di lavoro, DFlash opzionale
speculazione e verifica esatta del target. Fornisce inoltre un dispositivo compatibile con OpenAI
server di completamento con un comando `prism-mlx serve` focalizzato.

## In evidenza

### Velocità massima di decodifica registrata

| Motore | Massimo registrato | PrismMLX accelerazione |
|---|---:|---:|
| **PrismMLX** | **199.43tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4,12× |
| Ollama | 26.88tokens/s | 7,42× |

Misurato durante l'esecuzione di 10 attività nel mondo reale il 12 dicembre 2026 dalle 23:34:23
alle 23:42:46 GMT su un Apple A18 Pro da 8 GiB.

### Tempo di esecuzione

- Verifica esatta del token target ovunque sia abilitata la speculazione.
- Pacchetti di modelli MLX con checksum, layout tensore e alias.
- Endpoint `/v1/completions` e `/v1/models` compatibili con OpenAI.

<a id="install"></a>
## Installa

### Programma di installazione a una riga

Installa il motore di inferenza PrismMLX, Python 3.12 e il relativo runtime
dipendenze:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

Il programma di installazione crea `~/.prismmlx`, collega `prism-mlx` a `~/.local/bin` e
aggiunge quella directory al file di avvio della shell. Apri un nuovo terminale e usa il file
Comando `prism-mlx`.

### Installazione di sviluppo manuale

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX attualmente richiede macOS su Apple silicon e Python 3.12.

<a id="quick-start"></a>
## Avvio rapido

Servire qualsiasi checkpoint LFM3 MLX compatibile da Hugging Face o da un locale
directory. Questo esempio blocca il checkpoint pubblicato utilizzato durante il progetto
valutazione della qualità:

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

È possibile abilitare un drafter DFlash compatibile
`--draft-model /path/to/compatible-drafter`.

L'avvio segnala l'avanzamento al completamento di ciascuna fase:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

Il server corrente esegue un lavoratore e una sequenza alla volta:
`--max-num-seqs 1`. La sua interfaccia di servizio è intenzionalmente focalizzata ed esposta
solo opzioni implementate dal runtime PrismMLX.

<a id="use-the-api"></a>
## Utilizza l'API

Elenca il modello servito:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Crea un goloso completamento:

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

Lo stesso endpoint funziona con un client compatibile con OpenAI:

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

I controlli dello stato non richiedono l'autenticazione:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Opzioni di servizio

`prism-mlx serve` espone le seguenti opzioni:

| Bandiera | Scopo |
|---|---|
| `model` | Directory locale MLX o ID repository Hugging Face |
| `--revision` | Hugging Face ramo, tag o commit |
| `--host`, `--port` | Associa indirizzo e porta HTTP |
| `--api-key` | Autenticazione al portatore o `x-api-key` per percorsi `/v1` |
| `--served-model-name` | Identificatore del modello restituito da `/v1/models` |
| `--max-model-len` | Limite del contesto, limitato dalla configurazione del checkpoint |
| `--max-num-seqs` | Richiedere concorrenza; attualmente limitato a `1` |
| `--draft-model` | LFM3 DFlash elenco dei disegnatori |
| `--no-speculation` | Disabilita ricerca e speculazione DFlash |
| `--prefill-chunk` | Token di richiesta elaborati per blocco di precompilazione |
| `--pipeline` / `--no-pipeline` | Abilita o disabilita il pipelining host a token singolo |
| `--compile-conv` | Compila i blocchi di convoluzione LFM3 |
| `--optimized-attention` | Fuse ha supportato proiezioni di breve attenzione |
| `--upstream-long` | Utilizzare la generazione upstream per i prompt LFM3 lunghi |
| `--table-rope` / `--no-table-rope` | Cache comune LFM3 posizioni rotanti |
| `--wire-weights` / `--no-wire-weights` | Mantieni i pesi dei residenti collegati |
| `--stream-interval` | Token raggruppati in ciascun blocco trasmesso in streaming |

È necessaria una chiave API quando si effettua l'associazione a un indirizzo non di loopback.

La CLI espone anche la generazione grezza:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
##Modelli

| Famiglia di modelli | Generazione del testo | Ricerca speculativa | Neurale DFlash | Verifica specializzata |
|---|---:|---:|---:|---:|
| LFM3 MLX testo | Sì | Sì | Sì | LFM3 Convoluzione e percorsi rotanti |
| LFM3 Omni | Percorso del testo | Non confrontato | No | Componenti di testo fusi |
| Qwen3.5 testo denso | Sì | Non cablato | No | Verificatore MTP esatto adattivo |
| Qwen4 testo denso / MoE | Sì | No | No | Decodifica target generico |
| Testo Gemma4 | Sì | No | No | Percorso di generazione a monte |

Il supporto del modello dipende ancora dagli adattatori `mlx-vlm` installati e da
il layout tensoriale del checkpoint. PrismMLX convalida prima i propri bundle con versione
caricandoli:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Prestazioni

Tutti i risultati seguenti utilizzano una memoria unificata **Apple A18 Pro, 8 GiB**, 96 token
generazioni massime e cinque coppie di ordini motore ruotati. Questi sono i massimi
velocità di decodifica osservate da 50 richieste misurate per motore. La corsa mantenuta
è iniziato il 12 dicembre 2026 alle 23:34:23 GMT e si è concluso alle 23:42:46 GMT.

### Decodifica il throughput

| Motore | Velocità di decodifica massima registrata | PrismMLX accelerazione |
|---|---:|---:|
| **PrismMLX** | **199.43tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4,12× |
| Ollama | 26.88tokens/s | 7,42× |

Il benchmark misura la velocità di decodifica, non la correttezza della risposta. PrismMLX e oMLX
utilizzare lo stesso bundle LFM3 MLX-Q4 da 0,973 GB. Ollama utilizza un NVFP4 da 1,68 GB LFM3
bundle, quindi si tratta di un confronto tra la stessa famiglia di modelli piuttosto che di byte identici
quantizzazione. Sono presenti richieste e risultati completi
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
##Progettazione

PrismMLX instrada ciascuna richiesta anziché applicare una modalità di decodifica a livello globale:

1. Caricare e convalidare il bundle del modello locale.
2. Applicare i passaggi di fusione e compilazione supportati.
3. Precompilare il prompt e scegliere solo destinazione, ricerca o decodifica DFlash.
4. Verificare i token speculativi con il modello target.
5. Trasmettere i token impegnati tramite l'interfaccia compatibile con OpenAI.

Il tempo di esecuzione attuale è deliberatamente a richiesta singola: batch continuo,
la pianificazione multi-client e il riutilizzo persistente della cache dei prefissi non sono implementati.
Tali carichi di lavoro dovrebbero essere confrontati separatamente anziché dedotti dal
risultati a flusso singolo sopra.

<a id="documentation"></a>
## Documentazione

- [Architettura](ARCHITECTURE.md)
- [Metodologia prestazionale](PERFORMANCE.md)
- [Suite benchmark e risultati grezzi](benchmarks/README.md)
- [Quantizzazione e convalida del bundle](quantization/README.md)
- [Contribuire](CONTRIBUTING.md)
- [Politica di sicurezza](SECURITY.md)
- [Licenza Apache-2.0](LICENSE)

## Risorse del marchio

- [Marchio denominativo nero](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Marchio denominativo bianco](assets/brand/PrismMLX-wordmark-white-transparent.png)
