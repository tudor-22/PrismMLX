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
  <strong>Diuji pada MacBook Neo · Apple A18 Pro · memori terpadu 8 GiB</strong><br>
  Pengembangan M5 Ultra akan segera hadir.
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
server penyelesaian dengan perintah `prism-mlx serve` yang terfokus.

## Sorotan

### Throughput dekode maksimum yang direkam

| Mesin | Maksimum yang tercatat | Kecepatan PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Diukur selama menjalankan 10 tugas di dunia nyata pada 12 Desember 2026 mulai pukul 23:34:23
hingga 23:42:46 GMT pada 8 GiB Apple A18 Pro.

### Waktu proses

- Verifikasi token target yang tepat di mana pun spekulasi diaktifkan.
- Paket model MLX berversi dengan checksum, tata letak tensor, dan alias.
- Titik akhir OpenAI yang kompatibel dengan `/v1/completions` dan `/v1/models`.

<a id="install"></a>
## Instal

### Pemasang satu baris

Instal mesin inferensi PrismMLX, Python 3.12 dan runtime-nya
ketergantungan:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

Penginstal membuat `~/.prismmlx`, menautkan `prism-mlx` ke `~/.local/bin`, dan
menambahkan direktori itu ke file startup shell Anda. Buka terminal baru dan gunakan
Perintah `prism-mlx`.

### Penginstalan pengembangan manual

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX saat ini memerlukan macOS di Apple silicon dan Python 3.12.

<a id="quick-start"></a>
## Mulai cepat

Melayani pos pemeriksaan LFM3 MLX yang kompatibel dari Hugging Face atau lokal
direktori. Contoh ini menyematkan pos pemeriksaan yang diterbitkan yang digunakan selama proyek berlangsung
evaluasi kualitas:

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

Perancang DFlash yang kompatibel dapat diaktifkan dengan
`--draft-model /path/to/compatible-drafter`.

Startup melaporkan kemajuan saat setiap tahap selesai:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

Server saat ini menjalankan satu pekerja dan satu urutan dalam satu waktu:
`--max-num-seqs 1`. Antarmuka penyajiannya sengaja difokuskan dan diekspos
hanya opsi yang diterapkan oleh runtime PrismMLX.

<a id="use-the-api"></a>
## Gunakan APInya

Daftar model yang disajikan:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Buat penyelesaian serakah:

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

Titik akhir yang sama berfungsi dengan klien yang kompatibel dengan OpenAI:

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

Pemeriksaan kondisi tidak memerlukan autentikasi:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Opsi penyajian

`prism-mlx serve` memperlihatkan opsi berikut:

| Bendera | Tujuan |
|---|---|
| `model` | Direktori MLX lokal atau ID repositori Hugging Face |
| `--revision` | Cabang Hugging Face, tag atau komit |
| `--host`, `--port` | Ikat alamat dan port HTTP |
| `--api-key` | Otentikasi pembawa atau `x-api-key` untuk rute `/v1` |
| `--served-model-name` | Pengidentifikasi model dikembalikan oleh `/v1/models` |
| `--max-model-len` | Batas konteks, dibatasi oleh konfigurasi pos pemeriksaan |
| `--max-num-seqs` | Minta konkurensi; saat ini terbatas pada `1` |
| `--draft-model` | Direktori perancang LFM3 DFlash |
| `--no-speculation` | Nonaktifkan pencarian dan spekulasi DFlash |
| `--prefill-chunk` | Token cepat diproses per potongan pra-pengisian |
| `--pipeline` / `--no-pipeline` | Mengaktifkan atau menonaktifkan pipeline host satu token |
| `--compile-conv` | Kompilasi blok konvolusi LFM3 |
| `--optimized-attention` | Fuse mendukung proyeksi perhatian pendek |
| `--upstream-long` | Gunakan generasi upstream untuk perintah LFM3 yang panjang |
| `--table-rope` / `--no-table-rope` | Cache posisi putar LFM3 yang umum |
| `--wire-weights` / `--no-wire-weights` | Pertahankan beban penduduk tetap terhubung |
| `--stream-interval` | Token dikelompokkan ke dalam setiap potongan yang dialirkan |

Kunci API diperlukan saat mengikat ke alamat non-loopback.

CLI juga memperlihatkan generasi mentah:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Model

| Keluarga teladan | Pembuatan teks | Spekulasi pencarian | DFlash saraf | Verifikasi khusus |
|---|---:|---:|---:|---:|
| LFM3 MLX teks | Ya | Ya | Ya | LFM3 konvolusi dan jalur putar |
| LFM3 Omni | Jalur teks | Tidak dijadikan patokan | Tidak | Komponen teks menyatu |
| Qwen3.5 teks padat | Ya | Tidak berkabel | Tidak | Pemverifikasi MTP tepat adaptif |
| Teks Qwen4 padat / MoE | Ya | Tidak | Tidak | Penguraian kode target umum |
| Teks Gemma4 | Ya | Tidak | Tidak | Jalur pembangkitan hulu |

Dukungan model masih bergantung pada adaptor `mlx-vlm` yang diinstal dan
tata letak tensor pos pemeriksaan. PrismMLX memvalidasi bundel versinya sendiri sebelumnya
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

| Mesin | Kecepatan dekode maksimum yang tercatat | Kecepatan PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Tolok ukur ini mengukur kecepatan dekode, bukan kebenaran jawaban. PrismMLX dan oMLX
gunakan bundel LFM3 MLX-Q4 0,973 GB yang sama. Ollama menggunakan NVFP4 1,68 GB LFM3
bundel, jadi itu adalah perbandingan keluarga model yang sama, bukan identik byte
kuantisasi. Permintaan dan keluaran lengkap sudah masuk
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Desain

PrismMLX merutekan setiap permintaan daripada menerapkan satu mode decoding secara global:

1. Muat dan validasi bundel model lokal.
2. Terapkan pass fusi dan kompilasi yang didukung.
3. Isi terlebih dahulu prompt dan pilih decoding hanya target, pencarian, atau DFlash.
4. Verifikasi token spekulatif dengan model target.
5. Streaming token yang berkomitmen melalui antarmuka yang kompatibel dengan OpenAI.

Runtime saat ini sengaja dibuat berdasarkan permintaan tunggal: pengelompokan berkelanjutan,
penjadwalan multi-klien dan penggunaan kembali cache awalan yang bertahan tidak diterapkan.
Beban kerja tersebut harus diukur secara terpisah dan bukan disimpulkan dari
hasil aliran tunggal di atas.

<a id="documentation"></a>
## Dokumentasi

- [Arsitektur](ARCHITECTURE.md)
- [Metodologi kinerja](PERFORMANCE.md)
- [Paket patokan dan hasil mentah](benchmarks/README.md)
- [Kuantisasi dan validasi bundel](quantization/README.md)
- [Berkontribusi](CONTRIBUTING.md)
- [Kebijakan keamanan](SECURITY.md)
- [Lisensi Apache-2.0](LICENSE)

## Aset merek

- [Tanda kata hitam](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Tanda kata putih](assets/brand/PrismMLX-wordmark-white-transparent.png)
