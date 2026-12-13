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
  Sắp có sự phát triển M5 Ultra.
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

PrismMLX là công cụ suy luận MLX dành cho các mô hình văn bản cục bộ được hỗ trợ. Nó kết hợp
giải mã mục tiêu thông thường với suy đoán tra cứu nhận biết khối lượng công việc, DFlash tùy chọn
suy đoán và xác minh mục tiêu chính xác. Nó cũng cung cấp giao diện tương thích OpenAI
máy chủ hoàn thành bằng lệnh `prism-mlx serve` tập trung.

## Điểm nổi bật

### Thông lượng giải mã được ghi tối đa

| Động cơ | Ghi tối đa | Tăng tốc PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Được đo trong quá trình chạy 10 tác vụ trong thế giới thực vào ngày 12 tháng 12 năm 2026 từ 23:34:23
đến 23:42:46 GMT trên Apple A18 Pro 8 GiB.

### Thời gian chạy

- Xác minh mã thông báo mục tiêu chính xác ở bất kỳ nơi nào hoạt động đầu cơ được kích hoạt.
- Gói mô hình MLX đã được phiên bản với tổng kiểm tra, bố cục tensor và bí danh.
- Điểm cuối `/v1/models` và `/v1/models` tương thích với OpenAI.

<a id="install"></a>
## Cài đặt

### Trình cài đặt một dòng

Cài đặt công cụ suy luận PrismMLX, Python 3.12 và thời gian chạy của nó
phụ thuộc:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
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

<a id="quick-start"></a>
## Bắt đầu nhanh

Phục vụ bất kỳ điểm kiểm tra LFM3 MLX tương thích nào từ Hugging Face hoặc cục bộ
thư mục. Ví dụ này ghim điểm kiểm tra đã xuất bản được sử dụng trong quá trình thực hiện dự án
đánh giá chất lượng:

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

Có thể bật trình soạn thảo DFlash tương thích với
`--draft-model /path/to/compatible-drafter`.

Khởi động báo cáo tiến độ khi mỗi giai đoạn hoàn thành:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

Máy chủ hiện tại chạy một trình tự và một trình tự tại một thời điểm:
`--max-num-seqs 1`. Giao diện phục vụ của nó được cố ý tập trung và bộc lộ
chỉ các tùy chọn được triển khai bởi thời gian chạy PrismMLX.

<a id="use-the-api"></a>
## Sử dụng API

Liệt kê mô hình được phục vụ:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Tạo một sự hoàn thành tham lam:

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

Điểm cuối tương tự hoạt động với máy khách tương thích OpenAI:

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
| `--revision` | Chi nhánh, thẻ hoặc cam kết Hugging Face |
| `--host`, `--port` | Liên kết địa chỉ và cổng HTTP |
| `--api-key` | Xác thực mang hoặc `x-api-key` cho các tuyến `/v1` |
| `--served-model-name` | Mã định danh mô hình được trả về bởi `/v1/models` |
| `--max-model-len` | Giới hạn ngữ cảnh, bị giới hạn bởi cấu hình điểm kiểm tra |
| `--max-num-seqs` | Yêu cầu đồng thời; hiện bị giới hạn ở `1` |
| `--draft-model` | Thư mục soạn thảo LFM3 DFlash |
| `--no-speculation` | Vô hiệu hóa tra cứu và suy đoán DFlash |
| `--prefill-chunk` | Mã thông báo nhắc nhở được xử lý trên mỗi đoạn điền trước |
| `--pipeline` / `--no-pipeline` | Kích hoạt hoặc vô hiệu hóa đường dẫn máy chủ một mã thông báo |
| `--compile-conv` | Biên dịch khối chập LFM3 |
| `--optimized-attention` | Fuse hỗ trợ các phép chiếu chú ý ngắn |
| `--upstream-long` | Sử dụng thế hệ ngược dòng cho lời nhắc LFM3 dài |
| `--table-rope` / `--no-table-rope` | Cache các vị trí quay LFM3 chung |
| `--wire-weights` / `--no-wire-weights` | Giữ trọng lượng thường trú có dây |
| `--stream-interval` | Các mã thông báo được nhóm thành từng đoạn được phát trực tuyến |

Cần có khóa API khi liên kết với địa chỉ không vòng lặp.

CLI cũng cho thấy thế hệ thô:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Người mẫu

| Gia đình kiểu mẫu | Tạo văn bản | Tra cứu suy đoán | DFlash thần kinh | Xác minh chuyên ngành |
|---|---:|---:|---:|---:|
| Văn bản LFM3 MLX | Có | Có | Có | LFM3 tích chập và đường quay |
| LFM3 Omni | Đường dẫn văn bản | Không được điểm chuẩn | Không | Thành phần văn bản hợp nhất |
| Văn bản dày đặc Qwen3.5 | Có | Không có dây | Không | Trình xác minh MTP chính xác thích ứng |
| Qwen4 dày đặc / văn bản MoE | Có | Không | Không | Giải mã mục tiêu chung |
| Văn bản Gemma4 | Có | Không | Không | Con đường tạo ngược dòng |

Hỗ trợ mô hình vẫn phụ thuộc vào bộ điều hợp `mlx-vlm` đã cài đặt và
cách bố trí tensor của trạm kiểm soát. PrismMLX xác thực các gói được phiên bản của riêng nó trước
đang tải chúng:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Hiệu suất

Tất cả các kết quả bên dưới đều sử dụng **Apple A18 Pro, bộ nhớ hợp nhất 8 GiB**, 96-token
thế hệ tối đa và năm cặp động cơ được luân phiên đặt hàng. Đây là mức tối đa
tốc độ giải mã được quan sát từ 50 yêu cầu được đo trên mỗi công cụ. Lượt chạy được giữ lại
bắt đầu vào ngày 12 tháng 12 năm 2026 lúc 23:34:23 GMT và kết thúc lúc 23:42:46 GMT.

### Giải mã thông lượng

| Động cơ | Tốc độ giải mã được ghi tối đa | Tăng tốc PrismMLX |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Điểm chuẩn đo lường tốc độ giải mã chứ không phải độ chính xác của câu trả lời. PrismMLX và oMLX
sử dụng cùng gói 0,973 GB LFM3 MLX-Q4. Ollama sử dụng NVFP4 LFM3 1,68 GB
gói, do đó, đó là so sánh cùng mô hình-họ chứ không phải giống hệt byte
lượng tử hóa. Các yêu cầu và đầu ra đầy đủ đều có trong
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
##Thiết kế

PrismMLX định tuyến từng yêu cầu thay vì áp dụng một chế độ giải mã trên toàn cầu:

1. Tải và xác thực gói mô hình cục bộ.
2. Áp dụng các lượt tổng hợp và biên dịch được hỗ trợ.
3. Điền trước lời nhắc và chọn giải mã chỉ mục tiêu, tra cứu hoặc DFlash.
4. Xác minh mã thông báo đầu cơ với mô hình mục tiêu.
5. Truyền phát mã thông báo đã cam kết thông qua giao diện tương thích OpenAI.

Thời gian chạy hiện tại chủ yếu là một yêu cầu duy nhất: phân khối liên tục,
lập kế hoạch nhiều khách hàng và tái sử dụng bộ đệm tiền tố liên tục không được triển khai.
Những khối lượng công việc đó phải được đánh giá riêng thay vì được suy ra từ
kết quả một luồng ở trên.

<a id="documentation"></a>
## Tài liệu

- [Kiến trúc](ARCHITECTURE.md)
- [Phương pháp thực hiện](PERFORMANCE.md)
- [Bộ điểm chuẩn và kết quả thô] (benchmarks/README.md)
- [Xác thực lượng tử hóa và gói] (quantization/README.md)
- [Đóng góp](CONTRIBUTING.md)
- [Chính sách bảo mật](SECURITY.md)
- [Giấy phép Apache-2.0](LICENSE)

## Tài sản thương hiệu

- [Dấu từ màu đen](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Dấu từ màu trắng](assets/brand/PrismMLX-wordmark-white-transparent.png)
