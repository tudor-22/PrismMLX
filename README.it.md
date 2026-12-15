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
  Ottimizzato per Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Testato su MacBook Neo · Apple A18 Pro · 8 GiB di memoria unificata</strong><br>
  Lo sviluppo M5 Ultra arriverà presto.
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

> **Novità:** PrismMLX include ora una WebUI integrata per chattare direttamente con il modello servito. Eseguite `prism-mlx serve`, quindi aprite
> <http://127.0.0.1:9134> per risposte in streaming, un controllo Thinking attivo/disattivo e le statistiche di token al secondo sotto ogni risposta.

PrismMLX è un motore di inferenza MLX per modelli di testo locali supportati. Combina
decodifica del target ordinaria con speculazione di ricerca in base al carico di lavoro, opzionale DFlash
speculazione e verifica esatta del target. Fornisce inoltre un'interfaccia compatibile con OpenAI
server di chat e completamento con un comando mirato `prism-mlx serve`.

## In evidenza

### Velocità massima di decodifica registrata

| Motore | Massimo registrato | PrismMLX accelerazione |
|---|---:|---:|
| **PrismMLX** | **199,43tokens/s** | **1.00×** |
| oMLX | 48.36tokens/s| 4,12× |
| Ollama | 26.88tokens/s| 7,42× |

Misurato durante l'esecuzione di 10 attività nel mondo reale il 12 dicembre 2026 dalle 23:34:23
alle 23:42:46 GMT su un Apple A18 Pro da 8 GiB.

### Tempo di esecuzione

- Verifica esatta del token target ovunque sia abilitata la speculazione.
- Pacchetti di modelli MLX con checksum, layout tensore e alias.
- Endpoint di chat, completamento ed elenco modelli compatibili con OpenAI.

<a id="install"></a>
## Installa

### Programma di installazione a una riga

Installa il motore di inferenza PrismMLX, Python 3.12 e il relativo runtime
dipendenze:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Il programma di installazione crea `~/.prismmlx`, collega `prism-mlx` in `~/.local/bin` e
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

### Modelli ottimizzati

Selezionate un modello per espandere il comando di servizio consigliato.

<details>
<summary><b>Qwen3.5 0.8B — drafter MTP nativo</b></summary>

Su Apple A18 Pro, PrismMLX serve il checkpoint Qwen3.5-0.8B a 4 bit con proiezioni Qwen MLP fuse e una lettura greedy quantizzata che elabora solo gli stati nascosti:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

Il checkpoint mlx-community non incorpora tensori MTP. Su A18 Pro, PrismMLX recupera automaticamente la testa ufficiale fissata da 39 MiB di `guru87/Qwen3.5-0.8B-MTP` e usa il ciclo MTP con KV condivisa di mlx-vlm con blocchi di verifica da due token (una proposta più un token bonus). Blocchi più lunghi aggiungono più lavoro del drafter di quanto recuperino su risposte varie. Usate `--qwen-mtp-model` per una testa locale o di un altro Hub, oppure `--no-qwen-mtp` per forzare la decodifica solo con il modello target.

</details>

<details>
<summary><b>LFM3 1.7B — drafter DFlash e profilo A18 ottimizzato</b></summary>

Su Apple A18 Pro, questo profilo abilita convoluzioni compilate, attenzione fusa, speculazione adattiva tramite ricerca, drafting DFlash selettivo, posizioni rotative in cache e pesi residenti. Il drafter DFlash fissato viene scaricato automaticamente:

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
## Avvio rapido

Servire qualsiasi checkpoint LFM3 MLX compatibile da Hugging Face o un locale
directory. Questo esempio blocca il checkpoint pubblicato utilizzato durante il progetto
valutazione della qualità:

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

Questa è la configurazione ad alta velocità usata per le misurazioni della decodifica speculativa. Quando `--draft-model` è un ID di repository Hugging Face, PrismMLX scarica il drafter durante l’avvio e lo carica insieme al modello target. Gli avvii successivi riutilizzano la cache Hugging Face. `--draft-model` accetta anche una directory locale e `--draft-revision` fissa un branch, tag o commit del Hub indipendentemente dal checkpoint target.

In chat interattiva, la conversazione ordinaria resta sul decoder target con pipeline e passa alla verifica tramite ricerca solo quando compare una continuazione ripetuta. Prompt di implementazione, aritmetica/ragionamento, confronto dati e output strutturato prevedibile possono usare il drafter DFlash. I suoi pesi di contesto e attenzione vengono convertiti in archiviazione affine a 8 bit al caricamento, le proiezioni MLP usano archiviazione a 4 bit e il modello target usa una lettura greedy fusa del vocabolario durante la verifica speculativa. Queste modifiche privilegiano la latenza interattiva e non cambiano retroattivamente la configurazione di benchmark pubblicata.

La chat a più turni conserva inoltre uno slot attivo della cache target in memoria. Quando la conversazione successiva renderizzata inizia con la sequenza di token memorizzata, PrismMLX precompila solo il nuovo suffisso e segnala il riutilizzo tramite `cached_tokens` e `new_prefill_tokens`. Questo riduce il tempo al primo token nelle conversazioni già avviate; la cache non viene mantenuta tra riavvii del server.

Il servizio avvia anche PrismMLX Chat su <http://127.0.0.1:9134>. L’interfaccia integrata usa automaticamente il modello servito, trasmette in streaming le risposte, include un controllo Thinking attivo/disattivo per i checkpoint il cui modello di chat supporta `enable_thinking` e mostra la velocità di decodifica sotto ogni risposta dell’assistente. L’interfaccia si associa solo alla macchina locale e inoltra tramite la chiave API del server dei modelli. Usate `--no-webui` per disattivarla.

L'avvio segnala l'avanzamento al completamento di ciascuna fase:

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

Il caricamento del modello include una barra di avanzamento nel terminale:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Durante l'erogazione, PrismMLX segnala lo stato della richiesta attiva e il motore misurato
throughput ogni 10 secondi:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Impostare `PRISMMLX_LOG_INTERVAL` per modificare l'intervallo in secondi.

Il server corrente esegue un lavoratore e una sequenza alla volta:
`--max-num-seqs 1`. La sua interfaccia di servizio è intenzionalmente mirata ed espone
solo opzioni implementate dal runtime PrismMLX.

<a id="use-the-api"></a>
## Utilizza l'API
Il valore della richiesta `model` deve corrispondere esattamente al valore `--served-model-name` del server. Con l'avvio rapido sopra, utilizza `prismmlx/lfm3`. Se il server restituisce `unknown model`, confronta prima queste due stringhe.


Elenca il modello servito:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Crea un completamento della chat seguendo le istruzioni:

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

Per lo streaming, imposta `"stream": true` e consuma gli eventi inviati dal server. Il
lo stream termina con `data: [DONE]` e chiude la connessione:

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

Lo stesso endpoint di chat funziona con un client compatibile con OpenAI:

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

`/v1/completions` rimane disponibile per la continuazione del testo grezzo. Utilizzare
`/v1/chat/completions` per domande e attività che seguono le istruzioni.

I controlli dello stato non richiedono l'autenticazione:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Opzioni di servizio

`prism-mlx serve` espone le seguenti opzioni:

| Bandiera | Scopo |
|---|---|
| `model`| Directory locale MLX o ID repository Hugging Face |
| `--revision`| Hugging Face ramo, tag o commit |
| `--host`, `--port` | Associa indirizzo e porta HTTP |
| `--api-key` | Autenticazione al portatore o `x-api-key` per le rotte `/v1` |
| `--served-model-name`| Identificatore del modello restituito da `/v1/models` |
| `--max-model-len` | Limite del contesto, limitato dalla configurazione del checkpoint |
| `--max-num-seqs`| Richiedere concorrenza; attualmente limitato a `1` |
| `--draft-model` | Drafter DFlash LFM3: directory locale o ID di repository Hugging Face |
| `--draft-revision` | Branch, tag o commit Hugging Face per `--draft-model` |
| `--no-speculation`| Disabilita ricerca e speculazione DFlash |
| `--prefill-chunk`| Token di richiesta elaborati per blocco di precompilazione |
| `--pipeline` / `--no-pipeline` | Abilita o disabilita il pipelining host a token singolo |
| `--compile-conv`| Compila LFM3 blocchi di convoluzione |
| `--optimized-attention`| Fuse ha supportato proiezioni di breve attenzione |
| `--upstream-long`| Utilizza la generazione upstream per i prompt lunghi LFM3 |
| `--qwen-mtp` / `--no-qwen-mtp` | Abilita o disabilita il MTP nativo di Qwen3.5 (automatico su A18 Pro) |
| `--qwen-mtp-model` | Directory locale della testa MTP o ID di repository Hugging Face |
| `--table-rope` / `--no-table-rope` | Cache comune LFM3 posizioni rotanti |
| `--wire-weights` / `--no-wire-weights` | Mantieni i pesi dei residenti collegati |
| `--stream-interval`| Token raggruppati in ciascun blocco trasmesso in streaming |
| `--no-webui` | Non avviare l’interfaccia di chat locale |

È necessaria una chiave API quando si effettua l'associazione a un indirizzo non di loopback.

Su Apple A18 Pro, `--compile-conv` e `--optimized-attention` sono attivi per impostazione predefinita. Usate le rispettive forme `--no-...` per sostituire il profilo hardware.

Impostate `PRISMMLX_WEB_PORT` per sostituire la porta predefinita dell’interfaccia web quando `9134` è già in uso.

La CLI espone anche la generazione grezza:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
##Modelli

| Famiglia di modelli | Generazione del testo | Ricerca speculativa | Neurale DFlash | Verifica specializzata |
|---|---:|---:|---:|---:|
| LFM3 MLX testo | Sì | Sì | Sì | LFM3 convoluzione e percorsi rotanti |
| LFM3Omni | Percorso del testo | Non confrontato | No | Componenti di testo fusi |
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

Tutti i risultati seguenti utilizzano una **memoria unificata Apple A18 Pro, 8 GiB**, 96 token
generazioni massime e cinque coppie di ordini motore ruotati. Questi sono i massimi
velocità di decodifica osservate da 50 richieste misurate per motore. La corsa mantenuta
è iniziato il 12 dicembre 2026 alle 23:34:23 GMT e si è concluso alle 23:42:46 GMT.

### Decodifica il throughput

| Motore | Velocità di decodifica massima registrata | PrismMLX accelerazione |
|---|---:|---:|
| **PrismMLX** | **199,43tokens/s** | **1.00×** |
| oMLX | 48.36tokens/s| 4,12× |
| Ollama | 26.88tokens/s| 7,42× |

Il benchmark misura la velocità di decodifica, non la correttezza della risposta. PrismMLX e oMLX
utilizzare lo stesso bundle da 0,973 GB LFM3 MLX-Q4. Ollama utilizza un NVFP4 da 1,68 GB LFM3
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
5. Trasmetti i token impegnati tramite l'interfaccia compatibile con OpenAI.

Il tempo di esecuzione attuale è deliberatamente a richiesta singola: batch continuo,
la pianificazione multi-client e il riutilizzo persistente della cache dei prefissi non sono implementati.
Tali carichi di lavoro dovrebbero essere confrontati separatamente anziché dedotti dal
risultati a flusso singolo sopra.

<a id="documentation"></a>
## Documentazione

- [Architettura](ARCHITECTURE.md)
- [Metodologia delle prestazioni](PERFORMANCE.md)
- [Suite benchmark e risultati grezzi](benchmarks/README.md)
- [Quantizzazione e convalida del bundle](quantization/README.md)
- [Contribuendo](CONTRIBUTING.md)
- [Politica di sicurezza](SECURITY.md)
- [Licenza Apache-2.0](LICENSE)

## Risorse del marchio

- [Marchio denominativo nero](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Marchio denominativo bianco](assets/brand/PrismMLX-wordmark-white-transparent.png)
