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
  <strong>高スループット MLX 推論エンジン。</strong><br>
  Apple silicon用に精密調整。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>MacBook Neo · Apple A18 Pro · 8 GiB ユニファイド メモリでテスト済み</strong><br>
  M5 Ultra の開発は近日中に開始されます。
</p>

<p align="center">
  <a href="#install">インストール</a> ·
  <a href="#quick-start">クイックスタート</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">提供オプション</a> ·
  <a href="#models">モデル</a> ·
  <a href="#performance">パフォーマンス</a> ·
  <a href="#design">デザイン</a> ·
  <a href="#documentation">ドキュメント</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <b>日本語</b> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.fr.md">Français</a> ·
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

PrismMLX は、サポートされているローカル テキスト モデル用の MLX 推論エンジンです。組み合わせます
ワークロードを認識したルックアップ推測を使用した通常のターゲット デコード、オプションの DFlash
推測と正確なターゲットの検証。また、OpenAI 互換の機能も提供します。
`prism-mlx serve` コマンドに焦点を当てた完了サーバー。

## ハイライト

### 記録された最大デコード スループット

|エンジン |記録された最大値 | PrismMLX の高速化 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

2026 年 12 月 12 日の 23:34:23 からの実際の 10 タスクの実行中に測定されました。
8 GiB Apple A18 Pro で 23:42:46 GMT まで。

### ランタイム

- 投機が有効な場合は、正確なターゲット トークンを検証します。
- バージョン管理された MLX モデルには、チェックサム、テンソル レイアウト、エイリアスがバンドルされています。
- OpenAI 互換の `/v1/completions` および `/v1/models` エンドポイント。

<a id="install"></a>
## インストール

### 一行インストーラー

PrismMLX 推論エンジン、Python 3.12 とそのランタイムをインストールする
依存関係:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

インストーラーは `~/.prismmlx` を作成し、`prism-mlx` を `~/.local/bin` にリンクします。
そのディレクトリをシェル起動ファイルに追加します。新しいターミナルを開いて、
`prism-mlx` コマンド。

### 手動開発インストール

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX には現在、Apple silicon および Python 3.12 で macOS が必要です。

<a id="quick-start"></a>
## クイックスタート

Hugging Face またはローカルから互換性のある LFM3 MLX チェックポイントを提供します
ディレクトリ。この例では、プロジェクトの実行中に使用される公開されたチェックポイントを固定します。
品質評価:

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

互換性のある DFlash ドラフターは、次のコマンドで有効にすることができます。
`--draft-model /path/to/compatible-drafter`。

各ステージが完了すると、スタートアップ レポートの進行状況が表示されます。

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

現在のサーバーは、一度に 1 つのワーカーと 1 つのシーケンスを実行します。
`--max-num-seqs 1`。その提供インターフェースは意図的に焦点を当てており、
PrismMLX ランタイムによって実装されるオプションのみ。

<a id="use-the-api"></a>
## API を使用する

提供されているモデルをリストします。

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

貪欲な補完を作成します。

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

同じエンドポイントは OpenAI 互換クライアントでも動作します。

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

ヘルスチェックには認証は必要ありません。

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## 提供オプション

`prism-mlx serve` は次のオプションを公開します。

|旗 |目的 |
|---|---|
| `model` |ローカル MLX ディレクトリまたは Hugging Face リポジトリ ID |
| `--revision` | Hugging Face ブランチ、タグ、またはコミット |
| `--host`、`--port` |アドレスと HTTP ポートをバインドする |
| `--api-key` | `/v1` ルートのベアラーまたは `x-api-key` 認証 |
| `--served-model-name` | `/v1/models` | によって返されるモデル識別子
| `--max-model-len` |コンテキスト制限、チェックポイント設定によって制限される |
| `--max-num-seqs` |同時実行性を要求します。現在は `1` に限定されています |
| `--draft-model` | LFM3 DFlash ドラフター ディレクトリ |
| `--no-speculation` |ルックアップと DFlash 推測を無効にする |
| `--prefill-chunk` |プレフィル チャンクごとに処理されるプロンプト トークン |
| `--pipeline` / `--no-pipeline` |ワントークンホストパイプラインを有効または無効にする |
| `--compile-conv` | LFM3 畳み込みブロックをコンパイルする |
| `--optimized-attention` | Fuse は短い注意力の投影をサポートしました |
| `--upstream-long` |長い LFM3 プロンプトにはアップストリーム生成を使用します。
| `--table-rope` / `--no-table-rope` |共通の LFM3 回転位置をキャッシュする |
| `--wire-weights` / `--no-wire-weights` |常駐ウェイトを配線しておきます |
| `--stream-interval` |ストリーミングされた各チャンクにグループ化されたトークン |

非ループバック アドレスにバインドする場合は API キーが必要です。

CLI は raw 生成も公開します。

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## モデル

|モデルファミリー |テキスト生成 |推測の検索 |ニューラル DFlash |特化した検証 |
|---|---:|---:|---:|---:|
| LFM3 MLX テキスト |はい |はい |はい | LFM3 畳み込みパスと回転パス |
| LFM3 オムニ |テキストパス |ベンチマークされていません |いいえ |融合テキストコンポーネント |
| Qwen3.5 密なテキスト |はい |有線ではない |いいえ |適応型正確 MTP 検証器 |
| Qwen4 濃厚 / MoE テキスト |はい |いいえ |いいえ |一般的なターゲットのデコード |
| Gemma4 テキスト |はい |いいえ |いいえ |上流の生成パス |

モデルのサポートは、インストールされている `mlx-vlm` アダプターと
チェックポイントのテンソル レイアウト。 PrismMLX は、事前に独自のバージョン管理されたバンドルを検証します。
それらをロードします:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## パフォーマンス

以下のすべての結果では、**Apple A18 Pro、8 GiB ユニファイド メモリ**、96 トークンを使用しています。
最大世代と 5 つの回転エンジン次数ペア。これらは最大値です
エンジンあたり 50 の測定されたリクエストから観測されたデコード レート。保持されたラン
2026 年 12 月 12 日の 23:34:23 GMT に開始され、23:42:46 GMT に終了しました。

### デコード スループット

|エンジン |記録された最大デコード レート | PrismMLX の高速化 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

ベンチマークは、回答の正しさではなく、デコード率を測定します。 PrismMLX および oMLX
同じ 0.973 GB LFM3 MLX-Q4 バンドルを使用します。 Ollama は 1.68 GB NVFP4 を使用 LFM3
バンドルなので、バイト同一ではなく、同じモデル ファミリの比較になります。
量子化。完全なリクエストと出力は次のとおりです。
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl)。

<a id="design"></a>
## デザイン

PrismMLX は、1 つのデコード モードをグローバルに適用するのではなく、各リクエストをルーティングします。

1. ローカル モデル バンドルをロードして検証します。
2. サポートされているフュージョン パスとコンパイル パスを適用します。
3. プロンプトに事前入力し、ターゲットのみ、ルックアップ、または DFlash デコードを選択します。
4. 投機的トークンをターゲット モデルで検証します。
5. OpenAI 互換インターフェイスを介して、コミットされたトークンをストリーミングします。

現在のランタイムは意図的に単一リクエストです: 継続的なバッチ処理、
マルチクライアント スケジューリングと永続的なプレフィックス キャッシュの再利用は実装されていません。
これらのワークロードは、
上記の単一ストリームの結果。

<a id="documentation"></a>
## ドキュメント

- [建築](ARCHITECTURE.md)
- [パフォーマンス方法論](PERFORMANCE.md)
- [ベンチマークスイートと生の結果](benchmarks/README.md)
- [量子化とバンドル検証](quantization/README.md)
- [寄稿](CONTRIBUTING.md)
- [セキュリティポリシー](SECURITY.md)
- [Apache-2.0ライセンス](LICENSE)

## ブランド資産

- [黒いワードマーク](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [白いワードマーク](assets/brand/PrismMLX-wordmark-white-transparent.png)
