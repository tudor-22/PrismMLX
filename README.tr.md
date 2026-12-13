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
  <strong>Yüksek verimli MLX çıkarım motoru.</strong><br>
  Apple silicon için hassas ayar yapılmıştır.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>MacBook Neo · Apple A18 Pro · 8 GiB birleşik bellek üzerinde test edilmiştir</strong><br>
  M5 Ultra geliştirmesi yakında geliyor.
</p>

<p align="center">
  <a href="#install">Düzenlemek</a> ·
  <a href="#quick-start">Hızlı başlangıç</a> ·
  <a href="#use-the-api">API'si</a> ·
  <a href="#serving-options">Sunum seçenekleri</a> ·
  <a href="#models">Modeller</a> ·
  <a href="#performance">Performans</a> ·
  <a href="#design">Tasarım</a> ·
  <a href="#documentation">Dokümantasyon</a>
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
  <b>Türkçe</b> ·
  <a href="README.ar.md">العربية</a> ·
  <a href="README.hi.md">हिन्दी</a> ·
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

PrismMLX, desteklenen yerel metin modellerine yönelik bir MLX çıkarım motorudur. Birleştirir
iş yüküne duyarlı arama spekülasyonuyla sıradan hedef kod çözme, isteğe bağlı DFlash
spekülasyon ve kesin hedef doğrulama. Ayrıca OpenAI uyumlu bir
odaklanmış bir `prism-mlx serve` komutuyla tamamlama sunucusu.

## Öne Çıkanlar

### Maksimum kaydedilen kod çözme verimi

| Motor | Maksimum kaydedilen | PrismMLX hızlandırma |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7,42× |

12 Aralık 2026'da 23:34:23'ten itibaren gerçek dünyadaki 10 görevlik çalıştırma sırasında ölçülmüştür.
8 GiB Apple A18 Pro üzerinde 23:42:46 GMT'ye.

### Çalışma zamanı

- Spekülasyonun etkinleştirildiği her yerde kesin hedef belirteç doğrulaması.
- Versiyonlandırılmış MLX modeli sağlama toplamları, tensör düzenleri ve takma adlarla birlikte gelir.
- OpenAI uyumlu `/v1/completions` ve `/v1/models` uç noktaları.

<a id="install"></a>
## Yükle

### Tek hatlı yükleyici

PrismMLX çıkarım motorunu, Python 3.12'i ve çalışma zamanını yükleyin
bağımlılıklar:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

Yükleyici `~/.prismmlx`'i oluşturur, `prism-mlx`'i `~/.local/bin`'e bağlar ve
bu dizini kabuk başlangıç dosyanıza ekler. Yeni bir terminal açın ve
`prism-mlx` komutu.

### Manuel geliştirme kurulumu

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX şu anda Apple silicon ve Python 3.12 üzerinde macOS gerektirir.

<a id="quick-start"></a>
## Hızlı başlangıç

Hugging Face'ten veya yerel bir yerden herhangi bir uyumlu LFM3 MLX kontrol noktasına hizmet verin
dizin. Bu örnek, projenin gerçekleştirilmesi sırasında kullanılan yayınlanmış denetim noktasını sabitler.
kalite değerlendirmesi:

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

Uyumlu bir DFlash taslak hazırlayıcı şu şekilde etkinleştirilebilir:
`--draft-model /path/to/compatible-drafter`.

Başlangıç raporları, her aşama tamamlandığında ilerleme kaydeder:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

Geçerli sunucu aynı anda bir çalışan ve bir dizi çalıştırır:
`--max-num-seqs 1`. Hizmet arayüzü kasıtlı olarak odaklanmıştır ve ortaya çıkar
yalnızca PrismMLX çalışma zamanı tarafından uygulanan seçenekler.

<a id="use-the-api"></a>
## API'yi kullanın

Sunulan modeli listeleyin:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Açgözlü bir tamamlama oluşturun:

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

Aynı uç nokta OpenAI uyumlu bir istemciyle çalışır:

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

Durum kontrolleri kimlik doğrulama gerektirmez:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Sunum seçenekleri

`prism-mlx serve` aşağıdaki seçenekleri sunar:

| Bayrak | Amaç |
|---|---|
| `model` | Yerel MLX dizini veya Hugging Face depo kimliği |
| `--revision` | Hugging Face dallandırma, etiketleme veya taahhüt etme |
| `--host`, `--port` | Bağlantı adresi ve HTTP bağlantı noktası |
| `--api-key` | `/v1` rotaları için taşıyıcı veya `x-api-key` kimlik doğrulaması |
| `--served-model-name` | `/v1/models` tarafından döndürülen model tanımlayıcı |
| `--max-model-len` | Denetim noktası yapılandırmasıyla sınırlanan bağlam sınırı |
| `--max-num-seqs` | Eşzamanlılık isteyin; şu anda `1` ile sınırlıdır |
| `--draft-model` | LFM3 DFlash taslak hazırlayıcı dizini |
| `--no-speculation` | Aramayı ve DFlash spekülasyonunu devre dışı bırakın |
| `--prefill-chunk` | Ön doldurma öbeği başına işlenen bilgi istemi belirteçleri |
| `--pipeline` / `--no-pipeline` | Tek belirteçli ana makine ardışık düzenini etkinleştirme veya devre dışı bırakma |
| `--compile-conv` | LFM3 evrişim bloklarını derleyin |
| `--optimized-attention` | Sigorta destekli kısa dikkat projeksiyonları |
| `--upstream-long` | Uzun LFM3 istemleri için yukarı akış oluşturmayı kullanın |
| `--table-rope` / `--no-table-rope` | Ortak LFM3 döner konumlarını önbelleğe alın |
| `--wire-weights` / `--no-wire-weights` | Hasta ağırlıklarını kablolu tutun |
| `--stream-interval` | Akış halindeki her bir öbek halinde gruplandırılmış jetonlar |

Geridöngü olmayan bir adrese bağlanırken bir API anahtarı gereklidir.

CLI ayrıca ham üretimi de ortaya çıkarır:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Modeller

| Model ailesi | Metin oluşturma | Arama spekülasyonu | Sinirsel DFlash | Uzmanlaşmış doğrulama |
|---|---:|---:|---:|---:|
| LFM3 MLX metin | Evet | Evet | Evet | LFM3 evrişim ve döner yollar |
| LFM3 Çok Yönlü | Metin yolu | Karşılaştırma yapılmadı | Hayır | Birleştirilmiş metin bileşenleri |
| Qwen3.5 yoğun metin | Evet | Kablolu değil | Hayır | Uyarlanabilir tam MTP doğrulayıcı |
| Qwen4 yoğun / MoE metni | Evet | Hayır | Hayır | Genel hedef kod çözme |
| Gemma4 metni | Evet | Hayır | Hayır | Yukarı akış nesil yolu |

Model desteği hala kurulu `mlx-vlm` adaptörlerine ve
kontrol noktasının tensör düzeni. PrismMLX daha önce kendi versiyonlu paketlerini doğruluyor
onları yüklüyorum:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Performans

Aşağıdaki tüm sonuçlar **Apple A18 Pro, 8 GiB birleşik bellek**, 96 jeton kullanır
maksimum nesiller ve beş döndürülmüş motor sırası çifti. Bunlar maksimum
Motor başına ölçülen 50 talepten gözlemlenen kod çözme oranları. Tutulan çalıştırma
12 Aralık 2026 23:34:23 GMT'de başladı ve 23:42:46 GMT'de sona erdi.

### Kod çözme verimi

| Motor | Maksimum kaydedilen kod çözme hızı | PrismMLX hızlandırma |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7,42× |

Karşılaştırma, yanıt doğruluğunu değil kod çözme hızını ölçer. PrismMLX ve oMLX
aynı 0,973 GB LFM3 MLX-Q4 paketini kullanın. Ollama, 1,68 GB NVFP4 LFM3 kullanır
paket, yani bu baytla aynı olmaktan ziyade aynı model ailesi karşılaştırmasıdır
nicemleme. Tüm istekler ve çıktılar burada
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Tasarım

PrismMLX genel olarak tek bir kod çözme modu uygulamak yerine her isteği yönlendirir:

1. Yerel model paketini yükleyin ve doğrulayın.
2. Desteklenen füzyon ve derleme geçişlerini uygulayın.
3. İstemi önceden doldurun ve yalnızca hedef, arama veya DFlash kod çözmeyi seçin.
4. Spekülatif belirteçleri hedef modelle doğrulayın.
5. Taahhütlü belirteçleri OpenAI uyumlu arayüz aracılığıyla aktarın.

Mevcut çalışma zamanı kasıtlı olarak tek istektir: sürekli toplu işlem,
çok istemcili planlama ve kalıcı önek önbelleğinin yeniden kullanımı uygulanmaz.
Bu iş yükleri,
Yukarıdaki tek akışlı sonuçlar.

<a id="documentation"></a>
## Belgeler

- [Mimari](ARCHITECTURE.md)
- [Performans metodolojisi](PERFORMANCE.md)
- [Karşılaştırma paketi ve ham sonuçlar](benchmarks/README.md)
- [Kuantizasyon ve paket doğrulaması](quantization/README.md)
- [Katkıda Bulunuyor](CONTRIBUTING.md)
- [Güvenlik politikası](SECURITY.md)
- [Apache-2.0 lisansı](LICENSE)

## Marka varlıkları

- [Siyah yazı işareti](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Beyaz marka işareti](assets/brand/PrismMLX-wordmark-white-transparent.png)
