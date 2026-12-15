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
  <strong>MLX Inferenz-Engine mit hohem Durchsatz.</strong><br>
  Präzise abgestimmt auf Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Getestet auf MacBook Neo · Apple A18 Pro · 8 GiB Unified Memory</strong><br>
  M5 Ultra Die Entwicklung erfolgt bald.
</p>

<p align="center">
  <a href="#install">Installieren</a> ·
  <a href="#quick-start">Schnellstart</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Serviermöglichkeiten</a> ·
  <a href="#models">Modelle</a> ·
  <a href="#performance">Leistung</a> ·
  <a href="#design">Design</a> ·
  <a href="#documentation">Dokumentation</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
  <b>Deutsch</b> ·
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
  <a href="README.he.md">עברית</a>
</p>

> **Neu:** PrismMLX enthält jetzt eine integrierte WebUI für direkte Chats mit dem bedienten Modell. Führen Sie `prism-mlx serve` aus und öffnen Sie dann
> <http://127.0.0.1:9134> für gestreamte Antworten, einen Schalter für Thinking ein/aus und Angaben zu Tokens pro Sekunde unter jeder Antwort.

PrismMLX ist eine MLX Inferenz-Engine für unterstützte lokale Textmodelle. Es verbindet
normale Zieldekodierung mit Workload-bewusster Lookup-Spekulation, optional DFlash
Spekulation und genaue Zielüberprüfung. Es bietet auch eine OpenAI-Kompatibilität
Chat- und Abschlussserver mit einem fokussierten `prism-mlx serve`-Befehl.

## Highlights

### Maximaler aufgezeichneter Decodierungsdurchsatz

| Motor | Maximal aufgezeichnet | PrismMLX Beschleunigung |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Gemessen während des realen 10-Aufgaben-Laufs am 12. Dezember 2026 ab 23:34:23 Uhr
bis 23:42:46 GMT auf einem 8 GiB Apple A18 Pro.

### Laufzeit

- Genaue Ziel-Token-Verifizierung, wo immer Spekulation möglich ist.
- Versionierte MLX-Modellpakete mit Prüfsummen, Tensor-Layouts und Aliasen.
- OpenAI-kompatible Chat-, Vervollständigungs- und Modelllisten-Endpunkte.

<a id="install"></a>
## Installieren

### Einzeiliges Installationsprogramm

Installieren Sie die Inferenz-Engine PrismMLX, Python 3.12 und ihre Laufzeit
Abhängigkeiten:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Das Installationsprogramm erstellt `~/.prismmlx`, verknüpft `prism-mlx` mit `~/.local/bin` und
Fügt dieses Verzeichnis zu Ihrer Shell-Startdatei hinzu. Öffnen Sie ein neues Terminal und verwenden Sie das
`prism-mlx` Befehl.

### Manuelle Entwicklungsinstallation

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX erfordert derzeit macOS auf Apple silicon und Python 3.12.

### Optimierte Modelle

Wählen Sie ein Modell aus, um den empfohlenen Serve-Befehl aufzuklappen.

<details>
<summary><b>Qwen3.5 0.8B — nativer MTP-Drafter</b></summary>

Auf Apple A18 Pro bedient PrismMLX den 4-Bit-Qwen3.5-0.8B-Checkpoint mit fusionierten Qwen-MLP-Projektionen und einer quantisierten Greedy-Auslese, die nur verborgene Zustände verarbeitet:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

Der mlx-community-Checkpoint enthält keine MTP-Tensoren. Auf A18 Pro ruft PrismMLX automatisch den angehefteten offiziellen 39-MiB-Kopf aus `guru87/Qwen3.5-0.8B-MTP` ab und verwendet die MTP-Schleife mit gemeinsamem KV aus mlx-vlm mit Verifikationsblöcken zu zwei Tokens (ein Vorschlag plus ein Bonustoken). Längere Blöcke verursachen mehr Drafter-Arbeit, als sie bei abwechslungsreichen Antworten einsparen. Geben Sie mit `--qwen-mtp-model` einen lokalen oder anderen Hub-Kopf an oder erzwingen Sie mit `--no-qwen-mtp` die reine Ziel-Decodierung.

</details>

<details>
<summary><b>LFM3 1.7B — DFlash-Drafter und optimiertes A18-Profil</b></summary>

Auf Apple A18 Pro aktiviert dieses Profil kompilierte Faltungen, fusionierte Attention, adaptive Lookup-Spekulation, selektives DFlash-Drafting, zwischengespeicherte Rotationspositionen und festgehaltene Gewichte. Der angeheftete DFlash-Drafter wird automatisch heruntergeladen:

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
## Schnellstart

Bedienen Sie jeden kompatiblen LFM3 MLX Kontrollpunkt von Hugging Face oder einem lokalen
Verzeichnis. In diesem Beispiel wird der veröffentlichte Prüfpunkt angeheftet, der während des Projekts verwendet wurde
Qualitätsbewertung:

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

Dies ist die Hochgeschwindigkeitskonfiguration für die Messungen der spekulativen Decodierung. Wenn `--draft-model` eine Hugging-Face-Repository-ID ist, lädt PrismMLX den Drafter beim Start herunter und zusammen mit dem Zielmodell. Bei späteren Starts wird der Hugging-Face-Cache wiederverwendet. `--draft-model` akzeptiert auch ein lokales Verzeichnis, und `--draft-revision` fixiert unabhängig vom Ziel-Checkpoint einen Hub-Branch, Tag oder Commit.

Im interaktiven Chat bleibt gewöhnliche Konversation beim pipelinisierten Ziel-Decoder und wechselt erst zur Lookup-Verifikation, nachdem eine wiederholte Fortsetzung erkannt wurde. Implementierungs-, Arithmetik-/Denk-, Datenvergleichs- und vorhersagbare strukturierte Ausgabeaufforderungen können den DFlash-Drafter verwenden. Seine Kontext- und Attention-Gewichte werden beim Laden in 8-Bit-Affine-Speicher umgewandelt, die MLP-Projektionen verwenden 4-Bit-Speicher und das Zielmodell nutzt während der spekulativen Verifikation eine fusionierte Greedy-Vokabelauslese. Diese Änderungen bevorzugen interaktive Latenz und verändern die veröffentlichte Benchmark-Konfiguration nicht rückwirkend.

Mehrrunden-Chats behalten außerdem einen aktiven Ziel-Cache-Slot im Speicher. Wenn die nächste gerenderte Konversation mit der zwischengespeicherten Tokenfolge beginnt, füllt PrismMLX nur das neue Suffix vor und meldet die Wiederverwendung über `cached_tokens` und `new_prefill_tokens`. Dies verkürzt die Zeit bis zum ersten Token in bestehenden Konversationen; der Cache bleibt nicht über Serverneustarts hinweg erhalten.

Beim Bedienen wird außerdem PrismMLX Chat unter <http://127.0.0.1:9134> gestartet. Die integrierte Oberfläche verwendet automatisch das bediente Modell, streamt Antworten, enthält für Checkpoints mit `enable_thinking`-Unterstützung im Chat-Template einen Schalter für Thinking ein/aus und zeigt unter jeder Assistentenantwort die Dekodiergeschwindigkeit an. Die Oberfläche bindet nur an den lokalen Rechner und leitet über den API-Schlüssel des Modellservers weiter. Mit `--no-webui` lässt sie sich deaktivieren.

Der Start meldet den Fortschritt, wenn jede Phase abgeschlossen ist:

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

Das Laden des Modells umfasst einen Fortschrittsbalken im Terminal:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Während der Bereitstellung meldet PrismMLX den aktiven Anforderungsstatus und die gemessene Engine
Durchsatz alle 10 Sekunden:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Stellen Sie `PRISMMLX_LOG_INTERVAL` ein, um das Intervall in Sekunden zu ändern.

Der aktuelle Server führt jeweils einen Worker und eine Sequenz aus:
`--max-num-seqs 1`. Die Bedienoberfläche ist bewusst fokussiert und freigelegt
Nur Optionen, die von der Laufzeit PrismMLX implementiert werden.

<a id="use-the-api"></a>
## Verwenden Sie die API
Der Anforderungswert `model` muss genau mit dem Wert `--served-model-name` des Servers übereinstimmen. Verwenden Sie für die obige Schnellstartanleitung `prismmlx/lfm3`. Wenn der Server `unknown model` zurückgibt, vergleichen Sie zuerst diese beiden Zeichenfolgen.


Listen Sie das bereitgestellte Modell auf:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Erstellen Sie einen Chat-Abschluss gemäß den Anweisungen:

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

Legen Sie für Streaming `"stream": true` fest und nutzen Sie die vom Server gesendeten Ereignisse. Die
Stream endet mit `data: [DONE]` und schließt die Verbindung:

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

Derselbe Chat-Endpunkt funktioniert mit einem OpenAI-kompatiblen Client:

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

`/v1/completions` bleibt für die Fortsetzung im Rohtext verfügbar. Benutzen
`/v1/chat/completions` für Fragen und Aufgaben zur Befolgung von Anweisungen.

Für Gesundheitsprüfungen ist keine Authentifizierung erforderlich:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Servieroptionen

`prism-mlx serve` macht die folgenden Optionen verfügbar:

| Flagge | Zweck |
|---|---|
| `model` | Lokales Verzeichnis MLX oder Hugging Face Repository-ID |
| `--revision` | Hugging Face verzweigen, taggen oder festschreiben |
| `--host`, `--port` | Bind-Adresse und HTTP-Port |
| `--api-key` | Bearer- oder `x-api-key`-Authentifizierung für `/v1` Routen |
| `--served-model-name` | Von `/v1/models` | zurückgegebene Modellkennung
| `--max-model-len` | Kontextlimit, begrenzt durch die Checkpoint-Konfiguration |
| `--max-num-seqs` | Parallelität anfordern; derzeit begrenzt auf `1` |
| `--draft-model` | LFM3-Drafter DFlash: lokales Verzeichnis oder Hugging-Face-Repository-ID |
| `--draft-revision` | Hugging-Face-Branch, -Tag oder -Commit für `--draft-model` |
| `--no-speculation` | Suche und DFlash Spekulation deaktivieren |
| `--prefill-chunk` | Prompt-Tokens, die pro Prefill-Block verarbeitet werden |
| `--pipeline` / `--no-pipeline` | Ein-Token-Host-Pipelining aktivieren oder deaktivieren |
| `--compile-conv` | Kompilieren Sie LFM3 Faltungsblöcke |
| `--optimized-attention` | Fuse unterstützte kurze Aufmerksamkeitsprojektionen |
| `--upstream-long` | Verwenden Sie die Upstream-Generierung für lange LFM3 Eingabeaufforderungen |
| `--qwen-mtp` / `--no-qwen-mtp` | Nativen Qwen3.5-MTP aktivieren oder deaktivieren (auf A18 Pro automatisch) |
| `--qwen-mtp-model` | Lokales Verzeichnis des MTP-Kopfs oder Hugging-Face-Repository-ID |
| `--table-rope` / `--no-table-rope` | Cache gemeinsam LFM3 Drehpositionen |
| `--wire-weights` / `--no-wire-weights` | Halten Sie die Gewichte der Bewohner verkabelt |
| `--stream-interval` | In jedem gestreamten Block gruppierte Token |
| `--no-webui` | Die lokale Chatoberfläche nicht starten |

Bei der Bindung an eine Nicht-Loopback-Adresse ist ein API-Schlüssel erforderlich.

Auf einem Apple A18 Pro sind `--compile-conv` und `--optimized-attention` standardmäßig aktiviert. Verwenden Sie die jeweiligen `--no-...`-Formen, um das Hardwareprofil zu überschreiben.

Setzen Sie `PRISMMLX_WEB_PORT`, um den Standardport der Weboberfläche zu ändern, wenn `9134` bereits verwendet wird.

Die CLI macht auch die Rohgenerierung verfügbar:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Modelle

| Modellfamilie | Textgenerierung | Nachschlagespekulation | Neuronale DFlash | Spezialisierte Verifizierung |
|---|---:|---:|---:|---:|
| LFM3 MLX Text | Ja | Ja | Ja | LFM3 Faltungs- und Rotationspfade |
| LFM3 Omni | Textpfad | Kein Benchmarking | Nein | Zusammengeführte Textbestandteile |
| Qwen3.5 dichter Text | Ja | Nicht verkabelt | Nein | Adaptiver exakter MTP-Verifizierer |
| Qwen4 dichter / MoE-Text | Ja | Nein | Nein | Generische Zieldekodierung |
| Gemma4-Text | Ja | Nein | Nein | Upstream-Generierungspfad |

Die Modellunterstützung hängt weiterhin von den installierten `mlx-vlm`-Adaptern und dem ab
Tensor-Layout des Checkpoints. PrismMLX validiert zuvor seine eigenen versionierten Bundles
Laden Sie sie:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Leistung

Alle folgenden Ergebnisse verwenden einen **Apple A18 Pro, 8 GiB Unified Memory**, 96-Token
maximale Generationen und fünf rotierte Engine-Reihenfolge-Paare. Diese sind maximal
beobachtete Dekodierraten von 50 gemessenen Anfragen pro Engine. Der beibehaltene Lauf
begann am 12. Dezember 2026 um 23:34:23 GMT und endete um 23:42:46 GMT.

### Durchsatz dekodieren

| Motor | Maximale aufgezeichnete Dekodierungsrate | PrismMLX Beschleunigung |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Der Benchmark misst die Dekodierungsrate, nicht die Antwortkorrektheit. PrismMLX und oMLX
Verwenden Sie das gleiche 0,973-GB-Paket LFM3 MLX-Q4. Ollama verwendet einen 1,68 GB NVFP4 LFM3
Bundle, es handelt sich also um einen Vergleich mit der gleichen Modellfamilie und nicht um einen byteidentischen Vergleich
Quantisierung. Vollständige Anfragen und Ausgaben liegen vor
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Design

PrismMLX leitet jede Anfrage weiter, anstatt global einen Decodierungsmodus anzuwenden:

1. Laden und validieren Sie das lokale Modellpaket.
2. Wenden Sie unterstützte Fusions- und Kompilierungsdurchläufe an.
3. Füllen Sie die Eingabeaufforderung aus und wählen Sie „Nur Ziel“, „Suche“ oder „DFlash-Dekodierung“.
4. Verifizieren Sie spekulative Token mit dem Zielmodell.
5. Streamen Sie festgeschriebene Token über die OpenAI-kompatible Schnittstelle.

Die aktuelle Laufzeit ist bewusst auf Einzelanforderung ausgelegt: kontinuierliche Stapelverarbeitung,
Multi-Client-Planung und dauerhafte Wiederverwendung des Präfix-Cache sind nicht implementiert.
Diese Arbeitslasten sollten separat bewertet und nicht daraus abgeleitet werden
Single-Stream-Ergebnisse oben.

<a id="documentation"></a>
## Dokumentation

- [Architektur](ARCHITECTURE.md)
- [Leistungsmethodik](PERFORMANCE.md)
- [Benchmark-Suite und Rohergebnisse](benchmarks/README.md)
- [Quantisierung und Bündelvalidierung](quantization/README.md)
- [Beitrag](CONTRIBUTING.md)
- [Sicherheitsrichtlinie](SECURITY.md)
- [Apache-2.0-Lizenz](LICENSE)

## Markenwerte

- [Schwarze Wortmarke](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Weiße Wortmarke](assets/brand/PrismMLX-wordmark-white-transparent.png)
