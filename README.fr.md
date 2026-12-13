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
  <strong>Moteur d'inférence MLX à haut débit.</strong><br>
  Adapté avec précision pour Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Testé sur MacBook Neo · Apple A18 Pro · 8 Go de mémoire unifiée</strong><br>
  Le développement M5 Ultra arrive bientôt.
</p>

<p align="center">
  <a href="#install">Installer</a> ·
  <a href="#quick-start">Démarrage rapide</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Options de service</a> ·
  <a href="#models">Modèles</a> ·
  <a href="#performance">Performance</a> ·
  <a href="#design">Conception</a> ·
  <a href="#documentation">Documentation</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <b>Français</b> ·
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
  <a href="README.he.md">עברית</a>
</p>

PrismMLX est un moteur d'inférence MLX pour les modèles de texte locaux pris en charge. Il combine
décodage de cible ordinaire avec spéculation de recherche tenant compte de la charge de travail, DFlash en option
spéculation et vérification exacte de la cible. Il fournit également un compatible OpenAI
serveur de complétion avec une commande `prism-mlx serve` ciblée.

## Faits saillants

### Débit de décodage maximum enregistré

| Moteur | Maximum enregistré | PrismMLX accélération |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4,12 × |
| Ollama | 26,88 tokens/s | 7,42 × |

Mesuré lors de l'exécution réelle de 10 tâches le 12 décembre 2026 à partir de 23:34:23
à 23:42:46 GMT sur un Apple A18 Pro de 8 Go.

### Durée d'exécution

- Vérification exacte du jeton cible partout où la spéculation est activée.
- Ensembles de modèles MLX versionnés avec sommes de contrôle, dispositions de tenseurs et alias.
-Points de terminaison `/v1/completions` et `/v1/models` compatibles OpenAI.

<a id="install"></a>
## Installer

### Installateur en une seule ligne

Installez le moteur d'inférence PrismMLX, Python 3.12 et son runtime
dépendances :

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

Le programme d'installation crée `~/.prismmlx`, lie `prism-mlx` à `~/.local/bin` et
ajoute ce répertoire à votre fichier de démarrage shell. Ouvrez un nouveau terminal et utilisez le
Commande `prism-mlx`.

### Installation de développement manuelle

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX nécessite actuellement macOS sur Apple silicon et Python 3.12.

<a id="quick-start"></a>
## Démarrage rapide

Servir n'importe quel point de contrôle LFM3 MLX compatible à partir de Hugging Face ou d'un local
répertoire. Cet exemple épingle le point de contrôle publié utilisé lors de l'exécution du projet.
évaluation de la qualité :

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

Un dessinateur DFlash compatible peut être activé avec
`--draft-model /path/to/compatible-drafter`.

Le démarrage rapporte la progression à mesure que chaque étape est terminée :

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

Le serveur actuel exécute un travailleur et une séquence à la fois :
`--max-num-seqs 1`. Son interface de service est intentionnellement ciblée et expose
uniquement les options implémentées par le runtime PrismMLX.

<a id="use-the-api"></a>
## Utiliser l'API

Répertoriez le modèle servi :

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Créez une complétion gourmande :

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

Le même point de terminaison fonctionne avec un client compatible OpenAI :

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

Les vérifications de l'état ne nécessitent pas d'authentification :

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Options de diffusion

`prism-mlx serve` expose les options suivantes :

| Drapeau | Objectif |
|---|---|
| `model` | Répertoire local MLX ou ID de référentiel Hugging Face |
| `--revision` | Hugging Face branche, balise ou commit |
| `--host`, `--port` | Lier l'adresse et le port HTTP |
| `--api-key` | Authentification du porteur ou `x-api-key` pour les routes `/v1` |
| `--served-model-name` | Identifiant du modèle renvoyé par `/v1/models` |
| `--max-model-len` | Limite de contexte, plafonnée par la configuration du point de contrôle |
| `--max-num-seqs` | Demander la simultanéité ; actuellement limité à `1` |
| `--draft-model` | LFM3 DFlash répertoire des dessinateurs |
| `--no-speculation` | Désactiver la recherche et la spéculation DFlash |
| `--prefill-chunk` | Jetons d'invite traités par bloc de pré-remplissage |
| `--pipeline` / `--no-pipeline` | Activer ou désactiver le pipeline d'hôte à jeton unique |
| `--compile-conv` | Compiler les blocs de convolution LFM3 |
| `--optimized-attention` | Fuse a pris en charge les projections d'attention courtes |
| `--upstream-long` | Utiliser la génération en amont pour les invites longues LFM3 |
| `--table-rope` / `--no-table-rope` | Cacher les positions rotatives LFM3 communes |
| `--wire-weights` / `--no-wire-weights` | Gardez les poids des résidents câblés |
| `--stream-interval` | Jetons regroupés dans chaque morceau diffusé |

Une clé API est requise lors de la liaison à une adresse sans bouclage.

La CLI expose également la génération brute :

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Modèles

| Famille modèle | Génération de texte | Spéculation de recherche | Neuronal DFlash | Vérification spécialisée |
|---|---:|---:|---:|---:|
| LFM3 MLX texte | Oui | Oui | Oui | LFM3 convolution et chemins rotatifs |
| LFM3 Omni | Chemin du texte | Non comparé | Non | Composants de texte fusionnés |
| Texte dense Qwen3.5 | Oui | Non câblé | Non | Vérificateur MTP exact adaptatif |
| Qwen4 dense / texte MoE | Oui | Non | Non | Décodage cible générique |
| Texte Gemma4 | Oui | Non | Non | Chemin de génération en amont |

La prise en charge du modèle dépend toujours des adaptateurs `mlx-vlm` installés et du
disposition tensorielle du point de contrôle. PrismMLX valide ses propres bundles versionnés avant
en les chargeant :

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Performances

Tous les résultats ci-dessous utilisent un **Apple A18 Pro, mémoire unifiée de 8 Go**, 96 jetons
générations maximales et cinq paires de moteurs-ordres en rotation. Ce sont des maximums
taux de décodage observés à partir de 50 requêtes mesurées par moteur. La course retenue
a commencé le 12 décembre 2026 à 23:34:23 GMT et s'est terminé à 23:42:46 GMT.

### Débit de décodage

| Moteur | Taux de décodage maximum enregistré | PrismMLX accélération |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4,12 × |
| Ollama | 26,88 tokens/s | 7,42 × |

Le benchmark mesure le taux de décodage et non l'exactitude des réponses. PrismMLX et oMLX
utilisez le même bundle LFM3 MLX-Q4 de 0,973 Go. Ollama utilise un NVFP4 LFM3 de 1,68 Go
bundle, il s'agit donc d'une comparaison de même famille de modèles plutôt que d'octets identiques
quantification. Les demandes et les résultats complets sont disponibles
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Conception

PrismMLX achemine chaque requête plutôt que d'appliquer un seul mode de décodage globalement :

1. Chargez et validez le bundle de modèles local.
2. Appliquez les passes de fusion et de compilation prises en charge.
3. Pré-remplissez l'invite et choisissez le décodage cible uniquement, recherche ou DFlash.
4. Vérifiez les jetons spéculatifs avec le modèle cible.
5. Diffusez les jetons validés via l'interface compatible OpenAI.

Le runtime actuel est délibérément à requête unique : traitement par lots continu,
la planification multi-client et la réutilisation persistante du cache de préfixes ne sont pas implémentées.
Ces charges de travail devraient être évaluées séparément plutôt que déduites des
résultats à flux unique ci-dessus.

<a id="documentation"></a>
##Documents

- [Architecture](ARCHITECTURE.md)
- [Méthodologie des performances](PERFORMANCE.md)
- [Suite de benchmarks et résultats bruts](benchmarks/README.md)
- [Quantisation et validation du bundle](quantization/README.md)
- [Contribuer](CONTRIBUTING.md)
- [Politique de sécurité](SECURITY.md)
- [Licence Apache-2.0](LICENSE)

## Actifs de marque

- [Mot-symbole noir](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Mot-symbole blanc](assets/brand/PrismMLX-wordmark-white-transparent.png)
