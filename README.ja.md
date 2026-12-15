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
  Apple siliconに向けて精密に調整されています。
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>MacBook Neo · Apple A18 Pro · 8 GiB ユニファイド メモリでテスト済み</strong><br>
  M5 Ultra の開発が近々行われます。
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

> **新機能：** PrismMLX に、提供中のモデルと直接チャットできる WebUI が組み込まれました。`prism-mlx serve` を実行し、
> <http://127.0.0.1:9134> を開くと、ストリーミング応答、Thinking のオン/オフ切り替え、各応答の下に毎秒トークン数が表示されます。

PrismMLX は、サポートされているローカル テキスト モデル用の MLX 推論エンジンです。組み合わせます
ワークロードを認識したルックアップ推測を使用した通常のターゲット デコード、オプション DFlash
推測と正確なターゲットの検証。 OpenAI 互換の機能も提供します。
`prism-mlx serve` コマンドを中心としたチャットおよび完了サーバー。

## ハイライト

### 記録された最大デコード スループット

|エンジン |記録された最大値 | PrismMLX 高速化 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

2026 年 12 月 12 日の 23:34:23 からの実際の 10 タスクの実行中に測定されました。
8 GiB Apple A18 Pro で 23:42:46 GMT まで。

### ランタイム

- 投機が有効な場合は、正確なターゲット トークンを検証します。
- バージョン管理された MLX モデルには、チェックサム、テンソル レイアウト、エイリアスがバンドルされています。
- OpenAI 互換のチャット、補完、およびモデルリストのエンドポイント。

<a id="install"></a>
## インストール

### 一行インストーラー

PrismMLX 推論エンジン、Python 3.12 とそのランタイムをインストールします。
依存関係:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

インストーラは `~/.prismmlx` を作成し、`prism-mlx` を `~/.local/bin` にリンクします。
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

### 最適化モデル

モデルを選択すると、推奨される提供コマンドが展開されます。

<details>
<summary><b>Qwen3.5 0.8B — ネイティブ MTP ドラフター</b></summary>

Apple A18 Pro では、PrismMLX は融合 Qwen MLP プロジェクションと隠れ状態のみを扱う量子化済み貪欲読み出しを使って、4 ビットの Qwen3.5-0.8B チェックポイントを提供します。

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

mlx-community のチェックポイントには MTP テンソルが埋め込まれていません。A18 Pro では、PrismMLX が `guru87/Qwen3.5-0.8B-MTP` の固定バージョンである 39 MiB の公式ヘッドを自動取得し、mlx-vlm の共有 KV MTP ループを 2 トークン検証ブロック（1 つの提案トークンと 1 つのボーナストークン）で使用します。多様な応答では、より長いブロックはドラフターの作業増加を回収できません。`--qwen-mtp-model` でローカルまたは別の Hub ヘッドを指定でき、`--no-qwen-mtp` でターゲットのみのデコードにできます。

</details>

<details>
<summary><b>LFM3 1.7B — DFlash ドラフターと最適化された A18 プロファイル</b></summary>

Apple A18 Pro では、このプロファイルによりコンパイル済み畳み込み、融合アテンション、適応ルックアップ推測、選択的 DFlash ドラフト、回転位置キャッシュ、重みの常駐化が有効になります。固定された DFlash ドラフターは自動的にダウンロードされます。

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
## クイックスタート

Hugging Face またはローカルから互換性のある LFM3 MLX チェックポイントを提供します
ディレクトリ。この例では、プロジェクトの実行中に使用される公開されたチェックポイントを固定します。
品質評価:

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

これは投機的デコード測定に使用される高速構成です。`--draft-model` が Hugging Face リポジトリ ID の場合、PrismMLX は起動中にドラフターをダウンロードし、ターゲットモデルと一緒に読み込みます。次回以降の起動では Hugging Face キャッシュを再利用します。`--draft-model` にはローカルディレクトリも指定でき、`--draft-revision` でターゲットチェックポイントとは独立に Hub のブランチ、タグ、コミットを固定できます。

対話チャットでは、通常の会話はパイプライン化されたターゲットデコーダーを使い続け、同じ続きが繰り返された場合にのみルックアップ検証へ適応します。実装、算術・推論、データ比較、予測可能な構造化出力のプロンプトは DFlash ドラフターを使用できます。コンテキストとアテンションの重みは読み込み時に 8 ビット affine として保存され、MLP プロジェクションは 4 ビットで保存され、ターゲットモデルは投機検証中の語彙読み出しに融合された貪欲読み出しを使用します。これらの変更は対話レイテンシーを優先し、公開済みベンチマーク構成を遡って変更しません。

複数ターンのチャットでは、メモリ内に 1 つの有効なターゲットキャッシュスロットも保持します。次にレンダリングされた会話がキャッシュ済みトークン列で始まる場合、PrismMLX は新しい接尾辞のみをプリフィルし、`cached_tokens` と `new_prefill_tokens` で再利用を報告します。これにより既存の会話で最初のトークンまでの時間を短縮しますが、サーバー再起動をまたいでは保持されません。

サービスを起動すると、<http://127.0.0.1:9134> で PrismMLX Chat も起動します。組み込みインターフェースは提供中のモデルを自動使用し、応答をストリームし、チャットテンプレートが `enable_thinking` に対応するチェックポイントには Thinking のオン/オフ切り替えを備え、各アシスタント応答の下にデコード速度を表示します。インターフェースはローカルマシンにのみバインドされ、モデルサーバーの API キーを使用してプロキシします。`--no-webui` で無効にできます。

各ステージが完了すると、スタートアップ レポートの進行状況が表示されます。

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

モデルの読み込みには、端末内の進行状況バーが含まれます。

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

サービス中、PrismMLX はアクティブなリクエスト状態と測定されたエンジンを報告します
10秒ごとのスループット:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

間隔を秒単位で変更するには、`PRISMMLX_LOG_INTERVAL` を設定します。

現在のサーバーは、一度に 1 つのワーカーと 1 つのシーケンスを実行します。
`--max-num-seqs 1`. その提供インターフェイスは意図的に焦点を当てており、
PrismMLX ランタイムによって実装されるオプションのみ。

<a id="use-the-api"></a>
## API を使用する
リクエストの `model` の値は、サーバーの `--served-model-name` と正確に一致する必要があります。上記のクイックスタートでは、`prismmlx/lfm3` を使用します。サーバーが `unknown model` を返した場合は、最初にこれら 2 つの文字列を比較します。


提供されているモデルをリストします。

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

指示に従うチャット補完を作成します。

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

ストリーミングの場合は、`"stream": true` を設定し、サーバーから送信されたイベントを消費します。の
ストリームは `data: [DONE]` で終了し、接続を閉じます。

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

同じチャット エンドポイントは、OpenAI 互換クライアントでも動作します。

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

`/v1/completions` は、生のテキストの継続に引き続き使用できます。使用する
質問や指示に従うタスクについては、`/v1/chat/completions`。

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
| `--max-num-seqs` |同時実行性を要求します。現在は `1` に制限されています |
| `--draft-model` | LFM3 DFlash ドラフター：ローカルディレクトリまたは Hugging Face リポジトリ ID |
| `--draft-revision` | `--draft-model` 用の Hugging Face ブランチ、タグ、またはコミット |
| `--no-speculation` |ルックアップと DFlash の推測を無効にする |
| `--prefill-chunk` |プレフィル チャンクごとに処理されるプロンプト トークン |
| `--pipeline` / `--no-pipeline` |ワントークンホストパイプラインを有効または無効にする |
| `--compile-conv` | LFM3 畳み込みブロックをコンパイルする |
| `--optimized-attention` | Fuse は短い注意力の投影をサポートしました |
| `--upstream-long` |長い LFM3 プロンプトにはアップストリーム生成を使用する |
| `--qwen-mtp` / `--no-qwen-mtp` | ネイティブ Qwen3.5 MTP を有効または無効にする（A18 Pro では自動） |
| `--qwen-mtp-model` | ローカル MTP ヘッドディレクトリまたは Hugging Face リポジトリ ID |
| `--table-rope` / `--no-table-rope` |共通 LFM3 回転位置をキャッシュ |
| `--wire-weights` / `--no-wire-weights` |常駐ウェイトを配線しておきます |
| `--stream-interval` |ストリーミングされた各チャンクにグループ化されたトークン |
| `--no-webui` | ローカルチャットインターフェースを起動しない |

非ループバック アドレスにバインドする場合は API キーが必要です。

Apple A18 Pro では `--compile-conv` と `--optimized-attention` が既定で有効です。対応する `--no-...` 形式でハードウェアプロファイルを上書きできます。

`9134` が使用中の場合は、`PRISMMLX_WEB_PORT` を設定して Web インターフェースの既定ポートを変更できます。

CLI は raw 生成も公開します。

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## モデル

|モデルファミリー |テキスト生成 |推測の検索 |ニューラルDFlash |特化した検証 |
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

|エンジン |記録された最大デコード レート | PrismMLX 高速化 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

ベンチマークは、回答の正しさではなく、デコード率を測定します。 PrismMLX および oMLX
同じ 0.973 GB LFM3 MLX-Q4 バンドルを使用します。 Ollama は 1.68 GB NVFP4 を使用します。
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
- [量子化とバンドルの検証](quantization/README.md)
- [寄稿](CONTRIBUTING.md)
- [セキュリティポリシー](SECURITY.md)
- [Apache-2.0ライセンス](LICENSE)

## ブランド資産

- [黒いワードマーク](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [白いワードマーク](assets/brand/PrismMLX-wordmark-white-transparent.png)
