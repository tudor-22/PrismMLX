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
  <strong>MLX-Inferenz-Engine mit hohem Durchsatz.</strong><br>
  Präzise abgestimmt auf Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Getestet auf MacBook Neo · Apple A18 Pro · 8 GiB Unified Memory</strong><br>
  M5 Ultra-Entwicklung kommt bald.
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

PrismMLX ist eine MLX Inferenz-Engine für unterstützte lokale Textmodelle. Es verbindet
normale Zieldekodierung mit Workload-bewusster Lookup-Spekulation, optional DFlash
Spekulation und genaue Zielüberprüfung. Es bietet auch einen OpenAI-kompatiblen
Abschlussserver mit einem fokussierten `prism-mlx serve`-Befehl.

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
- Versionierte MLX-Modellpakete mit Prüfsummen, Tensor-Layouts und Aliasnamen.
- OpenAI-kompatible `/v1/completions`- und `/v1/models`-Endpunkte.

<a id="install"></a>
## Installieren

### Einzeiliges Installationsprogramm

Installieren Sie die Inferenz-Engine PrismMLX, Python 3.12 und ihre Laufzeit
Abhängigkeiten:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

Das Installationsprogramm erstellt `~/.prismmlx`, verknüpft `prism-mlx` mit `~/.local/bin` und
Fügt dieses Verzeichnis zu Ihrer Shell-Startdatei hinzu. Öffnen Sie ein neues Terminal und verwenden Sie das
`prism-mlx`-Befehl.

### Manuelle Entwicklungsinstallation

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX erfordert derzeit macOS auf Apple silicon und Python 3.12.

<a id="quick-start"></a>
## Schnellstart

Bedienen Sie jeden kompatiblen LFM3 MLX-Prüfpunkt von Hugging Face oder einem lokalen Standort aus
Verzeichnis. In diesem Beispiel wird der veröffentlichte Prüfpunkt angeheftet, der während des Projekts verwendet wurde
Qualitätsbewertung:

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

Ein kompatibler DFlash Drafter kann mit aktiviert werden
`--draft-model /path/to/compatible-drafter`.

Der Start meldet den Fortschritt, wenn jede Phase abgeschlossen ist:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

Der aktuelle Server führt jeweils einen Worker und eine Sequenz aus:
`--max-num-seqs 1`. Die Bedienoberfläche ist bewusst fokussiert und offengelegt
Nur Optionen, die von der PrismMLX-Laufzeitumgebung implementiert werden.

<a id="use-the-api"></a>
## Verwenden Sie die API

Listen Sie das bereitgestellte Modell auf:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Erstellen Sie eine gierige Vervollständigung:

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

Derselbe Endpunkt funktioniert mit einem OpenAI-kompatiblen Client:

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

Für Gesundheitsprüfungen ist keine Authentifizierung erforderlich:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Servieroptionen

`prism-mlx serve` stellt die folgenden Optionen bereit:

| Flagge | Zweck |
|---|---|
| `model` | Lokales MLX-Verzeichnis oder Hugging Face-Repository-ID |
| `--revision` | Hugging Face verzweigen, markieren oder festschreiben |
| `--host`, `--port` | Bind-Adresse und HTTP-Port |
| `--api-key` | Bearer- oder `x-api-key`-Authentifizierung für `/v1`-Routen |
| `--served-model-name` | Von `/v1/models` | zurückgegebene Modellkennung
| `--max-model-len` | Kontextlimit, begrenzt durch die Checkpoint-Konfiguration |
| `--max-num-seqs` | Parallelität anfordern; derzeit beschränkt auf `1` |
| `--draft-model` | LFM3 DFlash Verfasserverzeichnis |
| `--no-speculation` | Deaktivieren Sie die Suche und Spekulation DFlash |
| `--prefill-chunk` | Prompt-Tokens, die pro Prefill-Block verarbeitet werden |
| `--pipeline` / `--no-pipeline` | Ein-Token-Host-Pipelining aktivieren oder deaktivieren |
| `--compile-conv` | Kompilieren Sie LFM3-Faltungsblöcke |
| `--optimized-attention` | Fuse unterstützte kurze Aufmerksamkeitsprojektionen |
| `--upstream-long` | Verwenden Sie die Upstream-Generierung für lange LFM3-Eingabeaufforderungen |
| `--table-rope` / `--no-table-rope` | Cache gemeinsame LFM3 Drehpositionen |
| `--wire-weights` / `--no-wire-weights` | Halten Sie die Gewichte der Bewohner verkabelt |
| `--stream-interval` | In jedem gestreamten Block gruppierte Token |

Bei der Bindung an eine Nicht-Loopback-Adresse ist ein API-Schlüssel erforderlich.

Die CLI macht auch die Rohgenerierung verfügbar:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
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
Verwenden Sie dasselbe 0,973 GB große LFM3 MLX-Q4-Paket. Ollama verwendet einen 1,68 GB NVFP4 LFM3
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
