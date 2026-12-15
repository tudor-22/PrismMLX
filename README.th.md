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
  <strong>ทดสอบบน MacBook Neo · Apple A18 Pro · หน่วยความจำรวม 8 GiB</strong><br>
  การพัฒนา M5 Ultra กำลังจะมาในเร็วๆ นี้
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

> **ใหม่:** PrismMLX มี WebUI ในตัวสำหรับแชทโดยตรงกับโมเดลที่คุณให้บริการ เรียกใช้ `prism-mlx serve` แล้วเปิด
> <http://127.0.0.1:9134> เพื่อดูคำตอบแบบสตรีม ควบคุมการเปิด/ปิด Thinking และสถิติโทเค็นต่อวินาทีใต้แต่ละคำตอบ

PrismMLX เป็นเครื่องมืออนุมาน MLX สำหรับโมเดลข้อความในเครื่องที่รองรับ มันรวมกัน
การถอดรหัสเป้าหมายทั่วไปพร้อมการเก็งกำไรการค้นหาที่รับรู้เวิร์กโหลด ตัวเลือก DFlash
การเก็งกำไรและการตรวจสอบเป้าหมายที่แน่นอน นอกจากนี้ยังมี OpenAI ที่เข้ากันได้
เซิร์ฟเวอร์แชทและเสร็จสิ้นด้วยคำสั่ง `prism-mlx serve` ที่เน้น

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
- ชุดโมเดล MLX เวอร์ชันที่มีเช็คซัม เค้าโครงเทนเซอร์ และนามแฝง
- OpenAI - จุดสิ้นสุดการแชทที่เข้ากันได้ ความสมบูรณ์ และรายการโมเดล

<a id="install"></a>
## ติดตั้ง

### ตัวติดตั้งบรรทัดเดียว

ติดตั้งเครื่องมืออนุมาน PrismMLX Python 3.12 และรันไทม์
การพึ่งพา:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

โปรแกรมติดตั้งจะสร้าง `~/.prismmlx` ลิงก์ `prism-mlx` เข้าสู่ `~/.local/bin` และ
เพิ่มไดเร็กทอรีนั้นลงในไฟล์เริ่มต้นเชลล์ของคุณ เปิดเทอร์มินัลใหม่แล้วใช้
คำสั่ง `prism-mlx`

### การติดตั้งการพัฒนาด้วยตนเอง

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

ขณะนี้ PrismMLX ต้องใช้ macOS บน Apple silicon และ Python 3.12

### โมเดลที่ปรับให้เหมาะสม

เลือกโมเดลเพื่อแสดงคำสั่งให้บริการที่แนะนำ

<details>
<summary><b>Qwen3.5 0.8B — ตัวร่าง MTP แบบเนทีฟ</b></summary>

บน Apple A18 Pro PrismMLX ให้บริการเช็กพอยต์ Qwen3.5-0.8B แบบ 4 บิต ด้วยการฉาย Qwen MLP แบบหลอมรวมและการอ่านแบบ greedy แบบควอนไทซ์ที่ประมวลผลเฉพาะสถานะซ่อน:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

เช็กพอยต์ mlx-community ไม่มีเทนเซอร์ MTP ฝังอยู่ บน A18 Pro PrismMLX จะดาวน์โหลดส่วนหัวทางการขนาด 39 MiB แบบปักหมุดจาก `guru87/Qwen3.5-0.8B-MTP` โดยอัตโนมัติ และใช้ลูป MTP แบบใช้ KV ร่วมของ mlx-vlm พร้อมบล็อกตรวจสอบสองโทเค็น (ข้อเสนอหนึ่งและโทเค็นโบนัสหนึ่ง) ในคำตอบที่หลากหลาย บล็อกที่ยาวขึ้นเพิ่มงานให้ตัวร่างมากกว่าที่ชดเชยได้ ใช้ `--qwen-mtp-model` สำหรับส่วนหัวในเครื่องหรือ Hub อื่น หรือ `--no-qwen-mtp` เพื่อบังคับการถอดรหัสด้วยโมเดลเป้าหมายเท่านั้น

</details>

<details>
<summary><b>LFM3 1.7B — ตัวร่าง DFlash และโปรไฟล์ A18 ที่ปรับให้เหมาะสม</b></summary>

บน Apple A18 Pro โปรไฟล์นี้เปิดใช้คอนโวลูชันที่คอมไพล์แล้ว แอตเทนชันแบบหลอมรวม การเก็งกำไรด้วยการค้นหาแบบปรับตัว การร่าง DFlash แบบเลือกสรร ตำแหน่งการหมุนที่แคชไว้ และน้ำหนักที่ยึดไว้ในหน่วยความจำ ตัวร่าง DFlash แบบปักหมุดจะถูกดาวน์โหลดโดยอัตโนมัติ:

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
## เริ่มต้นอย่างรวดเร็ว

ให้บริการจุดตรวจสอบ LFM3 MLX ที่เข้ากันได้จาก Hugging Face หรือท้องถิ่น
ไดเรกทอรี ตัวอย่างนี้จะปักหมุดจุดตรวจสอบที่เผยแพร่ซึ่งใช้ในระหว่างโครงการ
การประเมินคุณภาพ:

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

นี่คือการกำหนดค่าความเร็วสูงที่ใช้ในการวัดการถอดรหัสเชิงเก็งกำไร เมื่อ `--draft-model` เป็น ID ของรีโพ Hugging Face PrismMLX จะดาวน์โหลดตัวร่างระหว่างเริ่มระบบและโหลดพร้อมกับโมเดลเป้าหมาย การเริ่มระบบครั้งต่อไปจะใช้แคช Hugging Face ซ้ำ `--draft-model` ยังรับไดเรกทอรีในเครื่อง และ `--draft-revision` ปักหมุดสาขา แท็ก หรือคอมมิตของ Hub แยกจากเช็กพอยต์เป้าหมาย

ในการแชทแบบโต้ตอบ บทสนทนาทั่วไปยังคงใช้ตัวถอดรหัสเป้าหมายแบบไปป์ไลน์ และจะเปลี่ยนไปใช้การตรวจสอบด้วยการค้นหาเฉพาะเมื่อพบส่วนต่อเนื่องซ้ำ พรอมต์ด้านการใช้งานเลขคณิต/การใช้เหตุผล การเปรียบเทียบข้อมูล และเอาต์พุตแบบมีโครงสร้างที่คาดการณ์ได้สามารถใช้ตัวร่าง DFlash น้ำหนักบริบทและแอตเทนชันจะถูกแปลงเป็นที่เก็บแบบ affine 8 บิตเมื่อโหลด การฉาย MLP ใช้ที่เก็บ 4 บิต และโมเดลเป้าหมายใช้การอ่านคำศัพท์แบบ greedy ที่หลอมรวมระหว่างการตรวจสอบเชิงเก็งกำไร การเปลี่ยนแปลงเหล่านี้ ช่วยลดความหน่วงแบบโต้ตอบและไม่เปลี่ยนการกำหนดค่ามาตรฐานที่เผยแพร่ย้อนหลัง

แชทหลายรอบยังเก็บช่องแคชเป้าหมายที่ใช้งานอยู่หนึ่งช่องในหน่วยความจำ เมื่อบทสนทนาที่เรนเดอร์ครั้งถัดไปเริ่มด้วยลำดับโทเค็นที่แคชไว้ PrismMLX จะเติมเฉพาะส่วนต่อท้ายใหม่และรายงานการใช้ซ้ำผ่าน `cached_tokens` และ `new_prefill_tokens` ซึ่งช่วยลดเวลาถึงโทเค็นแรกในบทสนทนาที่มีอยู่ แคชจะไม่คงอยู่ข้ามการรีสตาร์ตเซิร์ฟเวอร์

การให้บริการยังเริ่ม PrismMLX Chat ที่ <http://127.0.0.1:9134> อินเทอร์เฟซที่รวมมาจะใช้โมเดลที่ให้บริการโดยอัตโนมัติ สตรีมคำตอบ มีการควบคุมการเปิด/ปิด Thinking สำหรับเช็กพอยต์ที่เทมเพลตแชทรองรับ `enable_thinking` และแสดงความเร็วในการถอดรหัสใต้แต่ละคำตอบของผู้ช่วย อินเทอร์เฟซผูกเฉพาะกับเครื่องในเครื่องและพร็อกซีผ่านคีย์ API ของเซิร์ฟเวอร์โมเดล ใช้ `--no-webui` เพื่อปิดการใช้งาน

การเริ่มต้นรายงานความคืบหน้าเมื่อแต่ละขั้นตอนเสร็จสมบูรณ์:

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

การโหลดโมเดลจะมีแถบความคืบหน้าในเทอร์มินัล:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

ขณะให้บริการ PrismMLX รายงานสถานะคำขอที่ใช้งานอยู่และเครื่องมือที่วัดได้
ปริมาณงานทุกๆ 10 วินาที:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

ตั้งค่า `PRISMMLX_LOG_INTERVAL` เพื่อเปลี่ยนช่วงเวลาเป็นวินาที

เซิร์ฟเวอร์ปัจจุบันรันผู้ปฏิบัติงานหนึ่งรายและทีละลำดับ:
`--max-num-seqs 1`. ส่วนต่อประสานการให้บริการนั้นเน้นและเปิดเผยอย่างตั้งใจ
เฉพาะตัวเลือกที่ใช้งานโดยรันไทม์ PrismMLX

<a id="use-the-api"></a>
## ใช้ API
ค่าคำขอ `model` ต้องตรงกับ `--served-model-name` ของเซิร์ฟเวอร์ทุกประการ ด้วยการเริ่มต้นอย่างรวดเร็วด้านบน ให้ใช้ `prismmlx/lfm3` หากเซิร์ฟเวอร์ส่งคืน `unknown model` ให้เปรียบเทียบสองสตริงนี้ก่อน


แสดงรายการโมเดลที่ให้บริการ:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

สร้างคำสั่งตามการแชทให้เสร็จสิ้น:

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

สำหรับการสตรีม ให้ตั้งค่า `"stream": true` และใช้เหตุการณ์ที่เซิร์ฟเวอร์ส่ง ที่
สตรีมลงท้ายด้วย `data: [DONE]` และปิดการเชื่อมต่อ:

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

จุดสิ้นสุดการแชทเดียวกันใช้งานได้กับไคลเอ็นต์ที่เข้ากันได้กับ OpenAI:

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

`/v1/completions` ยังคงพร้อมใช้งานสำหรับข้อความดิบต่อเนื่อง ใช้
`/v1/chat/completions` สำหรับคำถามและงานตามคำสั่ง

การตรวจสุขภาพไม่จำเป็นต้องมีการตรวจสอบสิทธิ์:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## ตัวเลือกการให้บริการ

`prism-mlx serve` เปิดเผยตัวเลือกต่อไปนี้:

| ตั้งค่าสถานะ | วัตถุประสงค์ |
|---|---|
| `model` | ไดเร็กทอรี MLX ในเครื่องหรือ ID ที่เก็บ Hugging Face |
| `--revision` | Hugging Face สาขา แท็ก หรือคอมมิต |
| `--host`, `--port` | ผูกที่อยู่และพอร์ต HTTP |
| `--api-key` | การตรวจสอบสิทธิ์ผู้ถือหรือ `x-api-key` สำหรับเส้นทาง `/v1` |
| `--served-model-name` | ตัวระบุโมเดลที่ส่งคืนโดย `/v1/models` |
| `--max-model-len` | ขีดจำกัดบริบท ต่อยอดโดยการกำหนดค่าจุดตรวจสอบ |
| `--max-num-seqs` | ขอความเห็นพ้องต้องกัน; ปัจจุบันจำกัดอยู่ที่ `1` |
| `--draft-model` | ตัวร่าง DFlash ของ LFM3: ไดเรกทอรีในเครื่องหรือ ID รีโพ Hugging Face |
| `--draft-revision` | สาขา แท็ก หรือคอมมิต Hugging Face สำหรับ `--draft-model` |
| `--no-speculation` | ปิดการใช้งานการค้นหาและการเก็งกำไร DFlash |
| `--prefill-chunk` | โทเค็นพร้อมท์ที่ประมวลผลต่อก้อนที่เติมไว้ล่วงหน้า |
| `--pipeline` / `--no-pipeline` | เปิดใช้งานหรือปิดใช้งานไปป์ไลน์โฮสต์โทเค็นเดียว |
| `--compile-conv` | คอมไพล์ LFM3 บล็อกการบิด |
| `--optimized-attention` | ฟิวส์รองรับการฉายภาพความสนใจระยะสั้น |
| `--upstream-long` | ใช้การสร้างอัปสตรีมเป็นเวลานาน LFM3 พร้อมท์ |
| `--qwen-mtp` / `--no-qwen-mtp` | เปิดหรือปิด MTP แบบเนทีฟของ Qwen3.5 (อัตโนมัติบน A18 Pro) |
| `--qwen-mtp-model` | ไดเรกทอรีส่วนหัว MTP ในเครื่องหรือ ID รีโพ Hugging Face |
| `--table-rope` / `--no-table-rope` | แคชทั่วไป LFM3 ตำแหน่งหมุน |
| `--wire-weights` / `--no-wire-weights` | เก็บตุ้มน้ำหนักแบบมีสาย |
| `--stream-interval` | โทเค็นที่จัดกลุ่มไว้ในแต่ละก้อนที่สตรีม |
| `--no-webui` | ไม่เริ่มอินเทอร์เฟซแชทในเครื่อง |

จำเป็นต้องใช้คีย์ API เมื่อเชื่อมโยงกับที่อยู่ที่ไม่ใช่แบบย้อนกลับ

บน Apple A18 Pro `--compile-conv` และ `--optimized-attention` เปิดใช้งานตามค่าเริ่มต้น ใช้รูปแบบ `--no-...` เพื่อเขียนทับโปรไฟล์ฮาร์ดแวร์

ตั้งค่า `PRISMMLX_WEB_PORT` เพื่อเขียนทับพอร์ตเริ่มต้นของอินเทอร์เฟซเว็บเมื่อ `9134` ถูกใช้งานแล้ว

CLI ยังเปิดเผยการสร้างดิบ:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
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

การสนับสนุนโมเดลยังคงขึ้นอยู่กับอะแดปเตอร์ `mlx-vlm` ที่ติดตั้งและ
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
ใช้บันเดิล 0.973 GB LFM3 MLX-Q4 เดียวกัน Ollama ใช้ NVFP4 ขนาด 1.68 GB LFM3
บันเดิลเพื่อให้เป็นการเปรียบเทียบตระกูลรุ่นเดียวกันแทนที่จะเป็นไบต์ที่เหมือนกัน
การหาปริมาณ คำขอและเอาต์พุตทั้งหมดอยู่ในแล้ว
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl)

<a id="design"></a>
## การออกแบบ

PrismMLX กำหนดเส้นทางคำขอแต่ละรายการแทนที่จะใช้โหมดถอดรหัสเดียวทั่วโลก:

1. โหลดและตรวจสอบความถูกต้องของชุดโมเดลในเครื่อง
2. ใช้ฟิวชั่นและการคอมไพล์พาสที่รองรับ
3. กรอกข้อความแจ้งล่วงหน้าและเลือกเฉพาะเป้าหมาย การค้นหา หรือถอดรหัส DFlash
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
- [ชุดมาตรฐานและผลลัพธ์ดิบ](benchmarks/README.md)
- [การตรวจสอบปริมาณและการรวมกลุ่ม](quantization/README.md)
- [มีส่วนร่วม](CONTRIBUTING.md)
- [นโยบายความปลอดภัย](SECURITY.md)
- [ใบอนุญาต Apache-2.0](LICENSE)

## ทรัพย์สินของแบรนด์

- [ตัวอักษรสีดำ](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [ตัวอักษรสีขาว](assets/brand/PrismMLX-wordmark-white-transparent.png)
