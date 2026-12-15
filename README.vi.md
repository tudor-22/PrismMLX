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
  <strong>Công cụ suy luận MLX thông lượng cao.</strong><br>
  Được điều chỉnh chính xác cho Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Đã thử nghiệm trên MacBook Neo · Apple A18 Pro · Bộ nhớ hợp nhất 8 GiB</strong><br>
  M5 Ultra sắp phát triển.
</p>

<p align="center">
  <a href="#install">Cài đặt</a> ·
  <a href="#quick-start">Bắt đầu nhanh</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Tùy chọn phục vụ</a> ·
  <a href="#models">Người mẫu</a> ·
  <a href="#performance">Hiệu suất</a> ·
  <a href="#design">Thiết kế</a> ·
  <a href="#documentation">Tài liệu</a>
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
  <b>Tiếng Việt</b> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

> **Mới:** PrismMLX hiện có WebUI tích hợp để trò chuyện trực tiếp với mô hình bạn đang phục vụ. Chạy `prism-mlx serve`, rồi mở
> <http://127.0.0.1:9134> để xem phản hồi được phát trực tuyến, nút bật/tắt Thinking và thống kê token mỗi giây bên dưới mỗi phản hồi.

PrismMLX là công cụ suy luận MLX dành cho các mô hình văn bản cục bộ được hỗ trợ. Nó kết hợp
giải mã mục tiêu thông thường với suy đoán tra cứu nhận biết khối lượng công việc, tùy chọn DFlash
suy đoán và xác minh mục tiêu chính xác. Nó cũng cung cấp khả năng tương thích với OpenAI
máy chủ trò chuyện và hoàn thành bằng lệnh `prism-mlx serve` tập trung.

## Điểm nổi bật

### Thông lượng giải mã được ghi tối đa

| Động cơ | Ghi tối đa | tăng tốc PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Được đo trong quá trình chạy 10 tác vụ trong thế giới thực vào ngày 12 tháng 12 năm 2026 từ 23:34:23
đến 23:42:46 GMT trên 8 GiB Apple A18 Pro.

### Thời gian chạy

- Xác minh mã thông báo mục tiêu chính xác ở bất kỳ nơi nào hoạt động đầu cơ được kích hoạt.
- Các gói mô hình MLX đã được phiên bản có tổng kiểm tra, bố cục tensor và bí danh.
- OpenAI-điểm cuối trò chuyện, hoàn thành và danh sách mô hình tương thích.

<a id="install"></a>
## Cài đặt

### Trình cài đặt một dòng

Cài đặt công cụ suy luận PrismMLX, Python 3.12 và thời gian chạy của nó
phụ thuộc:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Trình cài đặt tạo `~/.prismmlx`, liên kết `prism-mlx` với `~/.local/bin` và
thêm thư mục đó vào tập tin khởi động shell của bạn. Mở một thiết bị đầu cuối mới và sử dụng
Lệnh `prism-mlx`.

### Cài đặt phát triển thủ công

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX hiện yêu cầu macOS trên Apple silicon và Python 3.12.

### Các mô hình được tối ưu hóa

Chọn một mô hình để mở lệnh phục vụ được đề xuất.

<details>
<summary><b>Qwen3.5 0.8B — drafter MTP gốc</b></summary>

Trên Apple A18 Pro, PrismMLX phục vụ điểm kiểm tra Qwen3.5-0.8B 4 bit với các phép chiếu Qwen MLP được hợp nhất và phép đọc tham lam lượng tử hóa chỉ xử lý trạng thái ẩn:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

Điểm kiểm tra mlx-community không nhúng tensor MTP. Trên A18 Pro, PrismMLX tự động tải đầu chính thức 39 MiB đã ghim từ `guru87/Qwen3.5-0.8B-MTP` và dùng vòng lặp MTP chia sẻ KV của mlx-vlm với khối xác minh hai token (một đề xuất và một token thưởng). Trên các câu trả lời đa dạng, khối dài hơn tốn nhiều công của drafter hơn phần thu hồi được. Dùng `--qwen-mtp-model` cho đầu cục bộ hoặc từ Hub khác, hoặc `--no-qwen-mtp` để buộc giải mã chỉ bằng mô hình đích.

</details>

<details>
<summary><b>LFM3 1.7B — drafter DFlash và hồ sơ A18 được tối ưu hóa</b></summary>

Trên Apple A18 Pro, hồ sơ này bật tích chập đã biên dịch, chú ý hợp nhất, suy đoán tra cứu thích ứng, soạn nháp DFlash có chọn lọc, vị trí quay được lưu đệm và trọng số được ghim trong bộ nhớ. Drafter DFlash đã ghim được tải tự động:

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
## Bắt đầu nhanh

Phục vụ bất kỳ điểm kiểm tra LFM3 MLX tương thích nào từ Hugging Face hoặc địa phương
thư mục. Ví dụ này ghim điểm kiểm tra đã xuất bản được sử dụng trong quá trình thực hiện dự án
đánh giá chất lượng:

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

Đây là cấu hình tốc độ cao dùng cho các phép đo giải mã suy đoán. Khi `--draft-model` là ID kho Hugging Face, PrismMLX tải drafter trong lúc khởi động và nạp nó cùng mô hình đích. Các lần khởi động sau sẽ dùng lại bộ nhớ đệm Hugging Face. `--draft-model` cũng chấp nhận thư mục cục bộ, và `--draft-revision` ghim nhánh, thẻ hoặc commit của Hub độc lập với điểm kiểm tra đích.

Trong trò chuyện tương tác, hội thoại thông thường vẫn dùng bộ giải mã đích có đường ống và chỉ chuyển sang xác minh tra cứu khi xuất hiện phần tiếp tục lặp lại. Các lời nhắc triển khai, số học/suy luận, so sánh dữ liệu và đầu ra có cấu trúc dễ dự đoán có thể dùng drafter DFlash. Trọng số ngữ cảnh và chú ý của nó được chuyển sang lưu trữ affine 8 bit khi nạp, các phép chiếu MLP dùng lưu trữ 4 bit, và mô hình đích dùng phép đọc từ vựng tham lam hợp nhất trong quá trình xác minh suy đoán. Những thay đổi này ưu tiên độ trễ tương tác và không thay đổi hồi tố cấu hình benchmark đã công bố.

Trò chuyện nhiều lượt cũng giữ một vị trí bộ nhớ đệm đích đang hoạt động trong bộ nhớ. Khi cuộc hội thoại kết xuất tiếp theo bắt đầu bằng chuỗi token đã lưu đệm, PrismMLX chỉ điền trước hậu tố mới và báo cáo việc tái sử dụng qua `cached_tokens` và `new_prefill_tokens`. Điều này giảm thời gian đến token đầu tiên trong các cuộc hội thoại đang diễn ra; bộ nhớ đệm không được giữ qua lần khởi động lại máy chủ.

Việc phục vụ cũng khởi chạy PrismMLX Chat tại <http://127.0.0.1:9134>. Giao diện đi kèm tự động dùng mô hình đang phục vụ, phát trực tuyến câu trả lời, có nút bật/tắt Thinking cho các điểm kiểm tra có mẫu trò chuyện hỗ trợ `enable_thinking`, và hiển thị tốc độ giải mã bên dưới mỗi câu trả lời của trợ lý. Giao diện chỉ liên kết với máy cục bộ và chuyển tiếp qua khóa API của máy chủ mô hình. Dùng `--no-webui` để tắt nó.

Khởi động báo cáo tiến độ khi mỗi giai đoạn hoàn thành:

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

Tải mô hình bao gồm thanh tiến trình trong thiết bị đầu cuối:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Trong khi phân phối, PrismMLX báo cáo trạng thái yêu cầu đang hoạt động và công cụ đo lường
thông lượng cứ sau 10 giây:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Đặt `PRISMMLX_LOG_INTERVAL` để thay đổi khoảng thời gian tính bằng giây.

Máy chủ hiện tại chạy một trình tự và một trình tự tại một thời điểm:
`--max-num-seqs 1`. Giao diện phục vụ của nó được cố ý tập trung và bộc lộ
chỉ các tùy chọn được triển khai bởi thời gian chạy PrismMLX.

<a id="use-the-api"></a>
## Sử dụng API
Giá trị `model` của yêu cầu phải khớp chính xác với `--served-model-name` của máy chủ. Với khởi động nhanh ở trên, hãy sử dụng `prismmlx/lfm3`. Nếu máy chủ trả về `unknown model`, trước tiên hãy so sánh hai chuỗi này.


Liệt kê mô hình được phục vụ:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Tạo phần hoàn thành trò chuyện theo hướng dẫn:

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

Để phát trực tuyến, hãy đặt `"stream": true` và sử dụng các sự kiện do máy chủ gửi. các
luồng kết thúc bằng `data: [DONE]` và đóng kết nối:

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

Điểm cuối trò chuyện tương tự hoạt động với ứng dụng khách tương thích với OpenAI:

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

`/v1/completions` vẫn có sẵn để tiếp tục văn bản thô. sử dụng
`/v1/chat/completions` cho các câu hỏi và nhiệm vụ hướng dẫn sau.

Kiểm tra sức khỏe không yêu cầu xác thực:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Tùy chọn phục vụ

`prism-mlx serve` hiển thị các tùy chọn sau:

| Cờ | Mục đích |
|---|---|
| `model` | Thư mục MLX cục bộ hoặc ID kho lưu trữ Hugging Face |
| `--revision` | Hugging Face nhánh, thẻ hoặc cam kết |
| `--host`, `--port` | Liên kết địa chỉ và cổng HTTP |
| `--api-key` | Xác thực mang hoặc `x-api-key` cho các tuyến `/v1` |
| `--served-model-name` | Mã định danh mô hình được trả về bởi `/v1/models` |
| `--max-model-len` | Giới hạn ngữ cảnh, bị giới hạn bởi cấu hình điểm kiểm tra |
| `--max-num-seqs` | Yêu cầu đồng thời; hiện bị giới hạn ở `1` |
| `--draft-model` | Drafter DFlash của LFM3: thư mục cục bộ hoặc ID kho Hugging Face |
| `--draft-revision` | Nhánh, thẻ hoặc commit Hugging Face cho `--draft-model` |
| `--no-speculation` | Tắt tính năng tra cứu và suy đoán DFlash |
| `--prefill-chunk` | Mã thông báo nhắc nhở được xử lý trên mỗi đoạn điền trước |
| `--pipeline` / `--no-pipeline` | Kích hoạt hoặc vô hiệu hóa đường dẫn máy chủ một mã thông báo |
| `--compile-conv` | Biên dịch LFM3 khối chập |
| `--optimized-attention` | Fuse hỗ trợ các phép chiếu chú ý ngắn |
| `--upstream-long` | Sử dụng tính năng tạo ngược dòng cho các lời nhắc LFM3 dài |
| `--qwen-mtp` / `--no-qwen-mtp` | Bật hoặc tắt MTP gốc của Qwen3.5 (tự động trên A18 Pro) |
| `--qwen-mtp-model` | Thư mục đầu MTP cục bộ hoặc ID kho Hugging Face |
| `--table-rope` / `--no-table-rope` | Bộ nhớ đệm chung LFM3 vị trí quay |
| `--wire-weights` / `--no-wire-weights` | Giữ trọng lượng thường trú có dây |
| `--stream-interval` | Các mã thông báo được nhóm thành từng đoạn được phát trực tuyến |
| `--no-webui` | Không khởi chạy giao diện trò chuyện cục bộ |

Cần có khóa API khi liên kết với địa chỉ không vòng lặp.

Trên Apple A18 Pro, `--compile-conv` và `--optimized-attention` được bật theo mặc định. Dùng dạng `--no-...` tương ứng để ghi đè hồ sơ phần cứng.

Đặt `PRISMMLX_WEB_PORT` để ghi đè cổng mặc định của giao diện web khi `9134` đang được sử dụng.

CLI cũng cho thấy thế hệ thô:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Người mẫu

| Gia đình kiểu mẫu | Tạo văn bản | Tra cứu suy đoán | Thần kinh DFlash | Xác minh chuyên ngành |
|---|---:|---:|---:|---:|
| LFM3 MLX văn bản | Có | Có | Có | LFM3 đường tích chập và đường quay |
| LFM3 Omni | Đường dẫn văn bản | Không được điểm chuẩn | Không | Thành phần văn bản hợp nhất |
| Văn bản dày đặc Qwen3.5 | Có | Không có dây | Không | Trình xác minh MTP chính xác thích ứng |
| Qwen4 dày đặc / văn bản MoE | Có | Không | Không | Giải mã mục tiêu chung |
| Văn bản Gemma4 | Có | Không | Không | Con đường tạo ngược dòng |

Hỗ trợ mô hình vẫn phụ thuộc vào bộ điều hợp `mlx-vlm` đã cài đặt và
cách bố trí tensor của trạm kiểm soát. PrismMLX xác thực các gói được phiên bản của chính nó trước đó
đang tải chúng:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Hiệu suất

Tất cả các kết quả bên dưới đều sử dụng **Apple A18 Pro, bộ nhớ hợp nhất 8 GiB**, 96 mã thông báo
thế hệ tối đa và năm cặp động cơ được luân phiên đặt hàng. Đây là mức tối đa
tốc độ giải mã được quan sát từ 50 yêu cầu được đo trên mỗi công cụ. Lượt chạy được giữ lại
bắt đầu vào ngày 12 tháng 12 năm 2026 lúc 23:34:23 GMT và kết thúc lúc 23:42:46 GMT.

### Giải mã thông lượng

| Động cơ | Tốc độ giải mã được ghi tối đa | tăng tốc PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Điểm chuẩn đo lường tốc độ giải mã chứ không phải độ chính xác của câu trả lời. PrismMLX và oMLX
sử dụng cùng gói 0,973 GB LFM3 MLX-Q4. Ollama sử dụng NVFP4 1,68 GB LFM3
gói, do đó, đó là so sánh cùng mô hình-họ chứ không phải giống hệt byte
lượng tử hóa. Các yêu cầu và đầu ra đầy đủ đều có trong
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
##Thiết kế

PrismMLX định tuyến từng yêu cầu thay vì áp dụng một chế độ giải mã trên toàn cầu:

1. Tải và xác thực gói mô hình cục bộ.
2. Áp dụng các lượt tổng hợp và biên dịch được hỗ trợ.
3. Điền trước lời nhắc và chọn giải mã chỉ mục tiêu, tra cứu hoặc giải mã DFlash.
4. Xác minh mã thông báo đầu cơ với mô hình mục tiêu.
5. Truyền phát mã thông báo đã cam kết thông qua giao diện tương thích với OpenAI.

Thời gian chạy hiện tại chủ yếu là một yêu cầu duy nhất: phân khối liên tục,
lập kế hoạch nhiều khách hàng và tái sử dụng bộ đệm tiền tố liên tục không được triển khai.
Những khối lượng công việc đó phải được đánh giá riêng thay vì được suy ra từ
kết quả một luồng ở trên.

<a id="documentation"></a>
## Tài liệu

- [Kiến trúc](ARCHITECTURE.md)
- [Phương pháp thực hiện](PERFORMANCE.md)
- [Bộ điểm chuẩn và kết quả thô](benchmarks/README.md)
- [Xác thực lượng tử hóa và gói](quantization/README.md)
- [Đóng góp](CONTRIBUTING.md)
- [Chính sách bảo mật](SECURITY.md)
- [Giấy phép Apache-2.0](LICENSE)

## Tài sản thương hiệu

- [Dấu từ màu đen](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Dấu từ màu trắng](assets/brand/PrismMLX-wordmark-white-transparent.png)
