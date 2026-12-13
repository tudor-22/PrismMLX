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
  <strong>Mesin inferensi MLX throughput tinggi.</strong><br>
  Disetel secara presisi untuk Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Diuji pada MacBook Neo · Apple A18 Pro · 8 GiB memori terpadu</strong><br>
  M5 Ultra pengembangan akan segera hadir.
</p>

<p align="center">
  <a href="#install">Memasang</a> ·
  <a href="#quick-start">Mulai cepat</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Opsi penyajian</a> ·
  <a href="#models">Model</a> ·
  <a href="#performance">Pertunjukan</a> ·
  <a href="#design">Desain</a> ·
  <a href="#documentation">Dokumentasi</a>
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
  <a href="README.pl.md">Polski</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ar.md">العربية</a> ·
  <a href="README.hi.md">हिन्दी</a> ·
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <b>Bahasa Indonesia</b> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

PrismMLX adalah mesin inferensi MLX untuk model teks lokal yang didukung. Ini menggabungkan
decoding target biasa dengan spekulasi pencarian sadar beban kerja, opsional DFlash
spekulasi dan verifikasi target yang tepat. Ini juga menyediakan yang kompatibel dengan OpenAI
server obrolan dan penyelesaian dengan perintah `prism-mlx serve` terfokus.

## Sorotan

### Throughput dekode maksimum yang direkam

| Mesin | Maksimum yang tercatat | PrismMLX percepatan |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Diukur selama menjalankan 10 tugas di dunia nyata pada 12 Desember 2026 mulai pukul 23:34:23
hingga 23:42:46 GMT pada 8 GiB Apple A18 Pro.

### Waktu proses

- Verifikasi token target yang tepat di mana pun spekulasi diaktifkan.
- Paket model MLX berversi dengan checksum, tata letak tensor, dan alias.
- OpenAI titik akhir obrolan, penyelesaian, dan daftar model yang kompatibel.

<a id="install"></a>
## Instal

### Pemasang satu baris

Instal PrismMLX mesin inferensi, Python 3.12 dan waktu prosesnya
ketergantungan:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Pemasang membuat `~/.prismmlx`, menautkan `prism-mlx` ke `~/.local/bin`, dan
menambahkan direktori itu ke file startup shell Anda. Buka terminal baru dan gunakan
`prism-mlx` perintah.

### Penginstalan pengembangan manual

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX saat ini memerlukan macOS pada Apple silicon dan Python 3.12.

<a id="quick-start"></a>
## Mulai cepat

Melayani pos pemeriksaan LFM3 MLX yang kompatibel dari Hugging Face atau lokal
direktori. Contoh ini menyematkan pos pemeriksaan yang diterbitkan yang digunakan selama proyek berlangsung
evaluasi kualitas:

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

DFlash drafter yang kompatibel dapat diaktifkan dengan
`--draft-model /path/to/compatible-drafter`.

Startup melaporkan kemajuan saat setiap tahap selesai:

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

Pemuatan model mencakup bilah kemajuan antar terminal:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Saat menayangkan, PrismMLX melaporkan status permintaan aktif dan mesin terukur
throughput setiap 10 detik:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Setel `PRISMMLX_LOG_INTERVAL` untuk mengubah interval dalam hitungan detik.

Server saat ini menjalankan satu pekerja dan satu urutan dalam satu waktu:
`--max-num-seqs 1`. Antarmuka penyajiannya sengaja difokuskan dan diekspos
hanya opsi yang diterapkan oleh runtime PrismMLX.

<a id="use-the-api"></a>
## Gunakan APInya
Nilai permintaan `model` harus sama persis dengan `--served-model-name` server. Dengan mulai cepat di atas, gunakan `model`2. Jika server mengembalikan `unknown model`, bandingkan kedua string ini terlebih dahulu.


Daftar model yang disajikan:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Buat penyelesaian obrolan mengikuti instruksi:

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

Untuk streaming, setel `"stream": true` dan gunakan peristiwa yang dikirim server. Itu
streaming diakhiri dengan `data: [DONE]` dan menutup koneksi:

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

Endpoint chat yang sama berfungsi dengan klien yang kompatibel dengan OpenAI:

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

`/v1/completions` tetap tersedia untuk kelanjutan teks mentah. Gunakan
`/v1/chat/completions` untuk pertanyaan dan tugas mengikuti instruksi.

Pemeriksaan kondisi tidak memerlukan autentikasi:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Opsi penyajian

`prism-mlx serve` memperlihatkan opsi berikut:

| Bendera | Tujuan |
|---|---|
| `model` | Direktori MLX lokal atau Hugging Face ID repositori |
| `--revision` | Hugging Face cabang, tag, atau penerapan |
| `--host`, `--port` | Ikat alamat dan port HTTP |
| `--api-key` | Autentikasi pembawa atau `x-api-key` untuk rute `/v1` |
| `--served-model-name` | Pengidentifikasi model dikembalikan oleh `/v1/models` |
| `--max-model-len` | Batas konteks, dibatasi oleh konfigurasi pos pemeriksaan |
| `--max-num-seqs` | Minta konkurensi; saat ini terbatas pada `1` |
| `--draft-model` | LFM3 DFlash direktori perancang |
| `--no-speculation` | Nonaktifkan pencarian dan DFlash spekulasi |
| `--prefill-chunk` | Token cepat diproses per potongan pra-pengisian |
| `--pipeline` / `--no-pipeline` | Mengaktifkan atau menonaktifkan pipeline host satu token |
| `--compile-conv` | Kompilasi LFM3 blok konvolusi |
| `--optimized-attention` | Fuse mendukung proyeksi perhatian pendek |
| `--upstream-long` | Gunakan generasi upstream untuk perintah LFM3 yang panjang |
| `--table-rope` / `--no-table-rope` | Cache umum LFM3 posisi putar |
| `--wire-weights` / `--no-wire-weights` | Pertahankan beban penduduk tetap terhubung |
| `--stream-interval` | Token dikelompokkan ke dalam setiap potongan yang dialirkan |

Kunci API diperlukan saat mengikat ke alamat non-loopback.

CLI juga memperlihatkan generasi mentah:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Model

| Keluarga teladan | Pembuatan teks | Spekulasi pencarian | Saraf DFlash | Verifikasi khusus |
|---|---:|---:|---:|---:|
| LFM3 MLX teks | Ya | Ya | Ya | LFM3 konvolusi dan jalur putar |
| LFM3 Omni | Jalur teks | Tidak dijadikan patokan | Tidak | Komponen teks menyatu |
| Qwen3.5 teks padat | Ya | Tidak berkabel | Tidak | Pemverifikasi MTP tepat adaptif |
| Teks Qwen4 padat / MoE | Ya | Tidak | Tidak | Penguraian kode target umum |
| Teks Gemma4 | Ya | Tidak | Tidak | Jalur pembangkitan hulu |

Dukungan model masih bergantung pada adaptor `mlx-vlm` yang diinstal dan
tata letak tensor pos pemeriksaan. PrismMLX memvalidasi paket berversinya sendiri sebelumnya
memuatnya:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Kinerja

Semua hasil di bawah menggunakan **Apple A18 Pro, memori terpadu 8 GiB**, 96 token
generasi maksimum dan lima pasangan urutan mesin yang diputar. Ini sudah maksimal
mengamati tingkat dekode dari 50 permintaan terukur per mesin. Lari yang dipertahankan
dimulai pada 12 Desember 2026 pukul 23:34:23 GMT dan selesai pada 23:42:46 GMT.

### Dekode throughput

| Mesin | Kecepatan dekode maksimum yang tercatat | PrismMLX percepatan |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Tolok ukur ini mengukur kecepatan dekode, bukan kebenaran jawaban. PrismMLX dan oMLX
gunakan paket 0,973 GB LFM3 MLX-Q4 yang sama. Ollama menggunakan NVFP4 1,68 GB LFM3
bundel, jadi itu adalah perbandingan keluarga model yang sama, bukan identik byte
kuantisasi. Permintaan dan keluaran lengkap sudah masuk
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Desain

PrismMLX mengarahkan setiap permintaan daripada menerapkan satu mode decoding secara global:

1. Muat dan validasi bundel model lokal.
2. Terapkan pass fusi dan kompilasi yang didukung.
3. Isi terlebih dahulu perintahnya dan pilih hanya target, pencarian, atau DFlash decoding.
4. Verifikasi token spekulatif dengan model target.
5. Streaming token yang dikomit melalui antarmuka yang kompatibel dengan OpenAI.

Runtime saat ini sengaja dibuat berdasarkan permintaan tunggal: pengelompokan berkelanjutan,
penjadwalan multi-klien dan penggunaan kembali cache awalan yang bertahan tidak diterapkan.
Beban kerja tersebut harus diukur secara terpisah dan bukan disimpulkan dari
hasil aliran tunggal di atas.

<a id="documentation"></a>
## Dokumentasi

- [Arsitektur](ARCHITECTURE.md)
- [Metodologi kinerja](PERFORMANCE.md)
- [Rangkaian tolok ukur dan hasil mentah](benchmarks/README.md)
- [Kuantisasi dan validasi paket](quantization/README.md)
- [Berkontribusi](CONTRIBUTING.md)
- [Kebijakan keamanan](SECURITY.md)
- [Lisensi Apache-2.0](LICENSE)

## Aset merek

- [Tanda kata hitam](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Tanda kata putih](assets/brand/PrismMLX-wordmark-white-transparent.png)
