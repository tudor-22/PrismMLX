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
  <strong>กลไกการอนุมาน MLX ความเร็วสูง</strong><br>
  ปรับแต่งอย่างแม่นยำสำหรับ Apple silicon
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>ทดสอบกับ MacBook Neo · Apple A18 Pro · หน่วยความจำรวม 8 GiB</strong><br>
  การพัฒนา M5 Ultra กำลังจะมาเร็วๆ นี้
</p>

<p align="center">
  <a href="#install">ติดตั้ง</a> ·
  <a href="#quick-start">เริ่มต้นอย่างรวดเร็ว</a> ·
  <a href="#use-the-api">เอพีไอ</a> ·
  <a href="#serving-options">ตัวเลือกการให้บริการ</a> ·
  <a href="#models">โมเดล</a> ·
  <a href="#performance">ผลงาน</a> ·
  <a href="#design">ออกแบบ</a> ·
  <a href="#documentation">เอกสารประกอบ</a>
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
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <b>ไทย</b> ·
  <a href="README.he.md">עברית</a>
</p>

PrismMLX คือเอ็นจิ้นการอนุมาน MLX สำหรับโมเดลข้อความโลคัลที่รองรับ มันรวมกัน
การถอดรหัสเป้าหมายทั่วไปพร้อมการเก็งกำไรการค้นหาที่รับรู้เวิร์กโหลด ตัวเลือกเสริม DFlash
การเก็งกำไรและการตรวจสอบเป้าหมายที่แน่นอน และยังรองรับ OpenAI อีกด้วย
เซิร์ฟเวอร์ที่สมบูรณ์พร้อมคำสั่ง `prism-mlx serve` ที่เน้น

## ไฮไลท์

### ปริมาณการถอดรหัสที่บันทึกไว้สูงสุด

| เครื่องยนต์ | บันทึกสูงสุด | PrismMLX เร่งความเร็ว |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

วัดระหว่างการวิ่ง 10 งานในโลกแห่งความเป็นจริงเมื่อวันที่ 12 ธันวาคม 2569 เวลา 23:34:23 น.
ถึง 23:42:46 GMT บน 8 GiB Apple A18 Pro

### รันไทม์

- การตรวจสอบโทเค็นเป้าหมายที่แน่นอนในทุกที่ที่เปิดใช้งานการเก็งกำไร
- โมเดล MLX เวอร์ชันบันเดิลพร้อมเช็คซัม เค้าโครงเทนเซอร์ และนามแฝง
- จุดสิ้นสุด OpenAI ที่เข้ากันได้กับ `/v1/completions` และ `/v1/models`

<a id="install"></a>
## ติดตั้ง

### ตัวติดตั้งบรรทัดเดียว

ติดตั้งกลไกการอนุมาน PrismMLX, Python 3.12 และรันไทม์
การพึ่งพา:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

โปรแกรมติดตั้งจะสร้าง `~/.prismmlx` เชื่อมโยง `prism-mlx` เข้ากับ `~/.local/bin` และ
เพิ่มไดเร็กทอรีนั้นลงในไฟล์เริ่มต้นเชลล์ของคุณ เปิดเทอร์มินัลใหม่แล้วใช้
คำสั่ง `prism-mlx`

### การติดตั้งการพัฒนาด้วยตนเอง

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

ปัจจุบัน PrismMLX ต้องการ macOS บน Apple silicon และ Python 3.12

<a id="quick-start"></a>
## เริ่มต้นอย่างรวดเร็ว

ให้บริการจุดตรวจสอบ LFM3 MLX ที่เข้ากันได้จาก Hugging Face หรือท้องถิ่น
ไดเรกทอรี ตัวอย่างนี้จะปักหมุดจุดตรวจสอบที่เผยแพร่ซึ่งใช้ในระหว่างโครงการ
การประเมินคุณภาพ:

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

สามารถเปิดใช้งานเครื่องร่าง DFlash ที่เข้ากันได้
`--draft-model /path/to/compatible-drafter`.

การเริ่มต้นรายงานความคืบหน้าเมื่อแต่ละขั้นตอนเสร็จสมบูรณ์:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

เซิร์ฟเวอร์ปัจจุบันรันผู้ปฏิบัติงานหนึ่งรายและทีละลำดับ:
`--max-num-seqs 1`. ส่วนต่อประสานการให้บริการนั้นเน้นและเปิดเผยอย่างตั้งใจ
เฉพาะตัวเลือกที่ใช้งานโดยรันไทม์ PrismMLX

<a id="use-the-api"></a>
## ใช้ API

แสดงรายการโมเดลที่ให้บริการ:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

สร้างความสำเร็จที่โลภ:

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

ตำแหน่งข้อมูลเดียวกันใช้งานได้กับไคลเอ็นต์ที่เข้ากันได้กับ OpenAI:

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

การตรวจสุขภาพไม่จำเป็นต้องมีการตรวจสอบสิทธิ์:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## ตัวเลือกการให้บริการ

`prism-mlx serve` แสดงตัวเลือกต่อไปนี้:

| ตั้งค่าสถานะ | วัตถุประสงค์ |
|---|---|
| `model` | ไดเร็กทอรี MLX แบบโลคัลหรือ ID ที่เก็บ Hugging Face
| `--revision` | Hugging Face สาขา แท็กหรือคอมมิต |
| `--host`, `--port` | ผูกที่อยู่และพอร์ต HTTP |
| `--api-key` | การพิสูจน์ตัวตน Bearer หรือ `x-api-key` สำหรับเส้นทาง `/v1` |
| `--served-model-name` | ตัวระบุโมเดลที่ส่งคืนโดย `/v1/models` |
| `--max-model-len` | ขีดจำกัดบริบท ต่อยอดโดยการกำหนดค่าจุดตรวจสอบ |
| `--max-num-seqs` | ขอความเห็นพ้องต้องกัน; ปัจจุบันจำกัดอยู่ที่ `1` |
| `--draft-model` | LFM3 DFlash ไดเร็กทอรีผู้ร่าง |
| `--no-speculation` | ปิดการใช้งานการค้นหาและการเก็งกำไร DFlash |
| `--prefill-chunk` | โทเค็นพร้อมท์ที่ประมวลผลต่อก้อนที่เติมไว้ล่วงหน้า |
| `--pipeline` / `--no-pipeline` | เปิดใช้งานหรือปิดใช้งานไปป์ไลน์โฮสต์โทเค็นเดียว |
| `--compile-conv` | คอมไพล์บล็อกการบิด LFM3 |
| `--optimized-attention` | ฟิวส์รองรับการฉายภาพความสนใจระยะสั้น |
| `--upstream-long` | ใช้การสร้างอัปสตรีมสำหรับพร้อมท์ LFM3 |
| `--table-rope` / `--no-table-rope` | แคชทั่วไป LFM3 ตำแหน่งหมุน |
| `--wire-weights` / `--no-wire-weights` | เก็บตุ้มน้ำหนักแบบมีสาย |
| `--stream-interval` | โทเค็นที่จัดกลุ่มไว้ในแต่ละก้อนที่สตรีม |

จำเป็นต้องใช้คีย์ API เมื่อเชื่อมโยงกับที่อยู่ที่ไม่ใช่แบบย้อนกลับ

CLI ยังเปิดเผยการสร้างดิบ:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## โมเดล

| ครอบครัวตัวอย่าง | การสร้างข้อความ | ค้นหาการเก็งกำไร | ประสาท DFlash | การตรวจสอบแบบพิเศษ |
|---|---:|---:|---:|---:|
| LFM3 MLX ข้อความ | ใช่ | ใช่ | ใช่ | LFM3 การบิดและเส้นทางหมุน |
| LFM3 Omni | เส้นทางข้อความ | ไม่ได้วัดประสิทธิภาพ | ไม่ | ส่วนประกอบข้อความที่หลอมรวม |
| ข้อความหนาแน่น Qwen3.5 | ใช่ | ไม่มีสาย | ไม่ | ตัวตรวจสอบ MTP ที่แน่นอนแบบปรับเปลี่ยนได้ |
| Qwen4 หนาแน่น / ข้อความ MoE | ใช่ | ไม่ | ไม่ | การถอดรหัสเป้าหมายทั่วไป |
| ข้อความ Gemma4 | ใช่ | ไม่ | ไม่ | เส้นทางการสร้างต้นน้ำ |

การสนับสนุนโมเดลยังคงขึ้นอยู่กับอะแด็ปเตอร์ `mlx-vlm` ที่ติดตั้งไว้และ
รูปแบบเทนเซอร์ของจุดตรวจ PrismMLX ตรวจสอบบันเดิลเวอร์ชันของตัวเองก่อน
กำลังโหลด:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## ประสิทธิภาพ

ผลลัพธ์ทั้งหมดด้านล่างใช้ **Apple A18 Pro, หน่วยความจำรวม 8 GiB**, 96-token
รุ่นสูงสุดและคู่ลำดับเครื่องยนต์แบบหมุนได้ห้าคู่ สิ่งเหล่านี้สูงสุด
อัตราการถอดรหัสที่สังเกตได้จากคำขอที่วัดได้ 50 รายการต่อเครื่องยนต์ การวิ่งที่เก็บไว้
เริ่มวันที่ 12 ธันวาคม 2026 เวลา 23:34:23 GMT และสิ้นสุดเมื่อ 23:42:46 GMT

### ถอดรหัสปริมาณงาน

| เครื่องยนต์ | อัตราการถอดรหัสสูงสุดที่บันทึกไว้ | PrismMLX เร่งความเร็ว |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

เกณฑ์มาตรฐานวัดอัตราการถอดรหัส ไม่ใช่คำตอบที่ถูกต้อง PrismMLX และ oMLX
ใช้บันเดิล LFM3 MLX-Q4 ขนาด 0.973 GB เดียวกัน Ollama ใช้ NVFP4 1.68 GB LFM3
บันเดิลเพื่อให้เป็นการเปรียบเทียบตระกูลรุ่นเดียวกันแทนที่จะเป็นไบต์ที่เหมือนกัน
การหาปริมาณ คำขอและเอาต์พุตทั้งหมดอยู่ในแล้ว
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl)

<a id="design"></a>
## การออกแบบ

PrismMLX กำหนดเส้นทางคำขอแต่ละรายการแทนที่จะใช้โหมดถอดรหัสเดียวทั่วโลก:

1. โหลดและตรวจสอบความถูกต้องของชุดโมเดลในเครื่อง
2. ใช้ฟิวชั่นและการคอมไพล์พาสที่รองรับ
3. กรอกข้อความแจ้งล่วงหน้าและเลือกเฉพาะเป้าหมาย การค้นหา หรือการถอดรหัส DFlash
4. ตรวจสอบโทเค็นเก็งกำไรด้วยโมเดลเป้าหมาย
5. สตรีมโทเค็นที่คอมมิตผ่านอินเทอร์เฟซที่เข้ากันได้กับ OpenAI

รันไทม์ปัจจุบันเป็นการจงใจขอครั้งเดียว: การแบตช์อย่างต่อเนื่อง
การตั้งเวลาแบบหลายไคลเอนต์และการใช้แคชคำนำหน้าที่มีอยู่ซ้ำจะไม่ถูกนำมาใช้
ปริมาณงานเหล่านั้นควรได้รับการเปรียบเทียบแยกกัน แทนที่จะอนุมานจาก
ผลลัพธ์แบบสตรีมเดี่ยวด้านบน

<a id="documentation"></a>
## เอกสารประกอบ

- [สถาปัตยกรรม](ARCHITECTURE.md)
- [วิธีการปฏิบัติงาน](PERFORMANCE.md)
- [ชุดเกณฑ์มาตรฐานและผลลัพธ์ดิบ](benchmarks/README.md)
- [การตรวจสอบปริมาณและการรวมกลุ่ม](quantization/README.md)
- [มีส่วนร่วม](CONTRIBUTING.md)
- [นโยบายความปลอดภัย](SECURITY.md)
- [ใบอนุญาต Apache-2.0](LICENSE)

## ทรัพย์สินของแบรนด์

- [ตัวอักษรสีดำ](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [ตัวอักษรสีขาว](assets/brand/PrismMLX-wordmark-white-transparent.png)
