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
  Ajusté avec précision pour Apple silicon.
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
décodage de cible ordinaire avec spéculation de recherche tenant compte de la charge de travail, facultatif DFlash
spéculation et vérification exacte de la cible. Il fournit également un compatible OpenAI
serveur de discussion et de complétion avec une commande `prism-mlx serve` ciblée.

## Faits saillants

### Débit de décodage maximum enregistré

| Moteur | Maximum enregistré | PrismMLX accélération |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4,12 × |
| Ollama | 26,88 tokens/s | 7,42 × |

Mesuré lors de l'exécution réelle de 10 tâches le 12 décembre 2026 à partir de 23:34:23
à 23:42:46 GMT sur un Apple A18 Pro de 8 Gio.

### Durée d'exécution

- Vérification exacte du jeton cible partout où la spéculation est activée.
- Ensembles de modèles versionnés MLX avec sommes de contrôle, dispositions de tenseurs et alias.
- Points de terminaison de discussion, d'achèvement et de liste de modèles compatibles OpenAI.

<a id="install"></a>
## Installer

### Installateur en une seule ligne

Installer le moteur d'inférence PrismMLX, Python 3.12 et son runtime
dépendances :

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Le programme d'installation crée `~/.prismmlx`, relie `prism-mlx` à `~/.local/bin` et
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

Servir n'importe quel point de contrôle compatible LFM3 MLX à partir de Hugging Face ou d'un local
répertoire. Cet exemple épingle le point de contrôle publié utilisé lors de l'exécution du projet.
évaluation de la qualité :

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

Un dessinateur DFlash compatible peut être activé avec
`--draft-model /path/to/compatible-drafter`.

Le démarrage rapporte la progression à mesure que chaque étape est terminée :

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

Le chargement du modèle inclut une barre de progression dans le terminal :

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Pendant le service, PrismMLX signale l'état de la demande active et le moteur mesuré
débit toutes les 10 secondes :

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Définissez `PRISMMLX_LOG_INTERVAL` pour modifier l’intervalle en secondes.

Le serveur actuel exécute un travailleur et une séquence à la fois :
`--max-num-seqs 1`. Son interface de service est intentionnellement ciblée et expose
uniquement les options implémentées par le runtime PrismMLX.

<a id="use-the-api"></a>
## Utiliser l'API
La valeur `model` de la requête doit correspondre exactement à la valeur `--served-model-name` du serveur. Avec le démarrage rapide ci-dessus, utilisez `prismmlx/lfm3`. Si le serveur renvoie `unknown model`, comparez d'abord ces deux chaînes.


Répertoriez le modèle servi :

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Créez une complétion de chat suivant les instructions :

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

Pour le streaming, définissez `"stream": true` et consommez les événements envoyés par le serveur. Le
le flux se termine par `data: [DONE]` et ferme la connexion :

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

Le même point de terminaison de chat fonctionne avec un client compatible OpenAI :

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

`/v1/completions` reste disponible pour la suite du texte brut. Utiliser
`/v1/chat/completions` pour les questions et les tâches de suivi des instructions.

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
| `--api-key` | Authentification au porteur ou `x-api-key` pour les routes `/v1` |
| `--served-model-name` | Identifiant du modèle renvoyé par `/v1/models` |
| `--max-model-len` | Limite de contexte, plafonnée par la configuration du point de contrôle |
| `--max-num-seqs` | Demander la simultanéité ; actuellement limité à `1` |
| `--draft-model` | LFM3 DFlash Répertoire des rédacteurs |
| `--no-speculation` | Désactiver la recherche et la spéculation DFlash |
| `--prefill-chunk` | Jetons d'invite traités par bloc de pré-remplissage |
| `--pipeline` / `--no-pipeline` | Activer ou désactiver le pipeline d'hôte à jeton unique |
| `--compile-conv` | Compiler LFM3 blocs de convolution |
| `--optimized-attention` | Fuse a pris en charge les projections d'attention courtes |
| `--upstream-long` | Utiliser la génération en amont pour les longues invites LFM3 |
| `--table-rope` / `--no-table-rope` | Cache commun LFM3 positions rotatives |
| `--wire-weights` / `--no-wire-weights` | Gardez les poids des résidents câblés |
| `--stream-interval` | Jetons regroupés dans chaque morceau diffusé |

Une clé API est requise lors de la liaison à une adresse sans bouclage.

La CLI expose également la génération brute :

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Modèles

| Famille modèle | Génération de texte | Spéculation de recherche | Neuronal DFlash | Vérification spécialisée |
|---|---:|---:|---:|---:|
| LFM3 MLX texte | Oui | Oui | Oui | LFM3 trajets de convolution et de rotation |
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

Tous les résultats ci-dessous utilisent une mémoire unifiée **Apple A18 Pro, 8 Gio**, 96 jetons.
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
utilisez le même pack de 0,973 Go LFM3 MLX-Q4. Ollama utilise un NVFP4 de 1,68 Go LFM3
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
- [Méthodologie de performance](PERFORMANCE.md)
- [Suite de benchmarks et résultats bruts](benchmarks/README.md)
- [Quantisation et validation du bundle](quantization/README.md)
- [Contribuer](CONTRIBUTING.md)
- [Politique de sécurité](SECURITY.md)
- [Licence Apache-2.0](LICENSE)

## Actifs de marque

- [Mot-symbole noir](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Mot-symbole blanc](assets/brand/PrismMLX-wordmark-white-transparent.png)
