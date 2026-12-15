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
  M5 Ultra geliştirme yakında geliyor.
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

> **Yeni:** PrismMLX artık hizmet verdiğiniz modelle doğrudan sohbet etmek için yerleşik bir WebUI içeriyor. `prism-mlx serve` komutunu çalıştırın, ardından akışlı yanıtlar, Thinking açma/kapama denetimi ve her yanıtın altında saniyedeki jeton istatistikleri için
> <http://127.0.0.1:9134> adresini açın.

PrismMLX, desteklenen yerel metin modellerine yönelik bir MLX çıkarım motorudur. Birleştirir
iş yüküne duyarlı arama spekülasyonuyla sıradan hedef kod çözme, isteğe bağlı DFlash
spekülasyon ve kesin hedef doğrulama. Ayrıca OpenAI uyumlu bir
odaklanmış bir `prism-mlx serve` komutuyla sohbet ve tamamlama sunucusu.

## Öne Çıkanlar

### Maksimum kaydedilen kod çözme verimi

| Motor | Maksimum kaydedilen | PrismMLX hızlandırma |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7,42× |

12 Aralık 2026'da 23:34:23'ten itibaren gerçek dünyadaki 10 görevlik çalıştırma sırasında ölçülmüştür.
8 GiB Apple A18 Pro'da 23:42:46 GMT'ye.

### Çalışma zamanı

- Spekülasyonun etkinleştirildiği her yerde kesin hedef belirteç doğrulaması.
- Sağlama toplamları, tensör düzenleri ve takma adlar içeren sürüm MLX model paketleri.
- OpenAI uyumlu sohbet, tamamlama ve model listesi uç noktaları.

<a id="install"></a>
## Yükle

### Tek hatlı yükleyici

PrismMLX çıkarım motorunu, Python 3.12'yi ve çalışma zamanını yükleyin
bağımlılıklar:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

Yükleyici `~/.prismmlx` oluşturur, `prism-mlx`'yi `~/.local/bin`'e bağlar ve
bu dizini kabuk başlangıç dosyanıza ekler. Yeni bir terminal açın ve
`prism-mlx` komutu.

### Manuel geliştirme kurulumu

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX şu anda Apple silicon ve Python 3.12'de macOS'ü gerektiriyor.

### Optimize edilmiş modeller

Önerilen sunum komutunu genişletmek için bir model seçin.

<details>
<summary><b>Qwen3.5 0.8B — yerel MTP taslak hazırlayıcı</b></summary>

Apple A18 Pro’da PrismMLX, 4 bit Qwen3.5-0.8B kontrol noktasını birleştirilmiş Qwen MLP projeksiyonları ve yalnızca gizli durumları işleyen kuantize açgözlü okuma ile sunar:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

mlx-community kontrol noktası MTP tensörlerini içermez. A18 Pro’da PrismMLX, `guru87/Qwen3.5-0.8B-MTP` deposundaki sabitlenmiş 39 MiB resmi başlığı otomatik indirir ve mlx-vlm’nin paylaşılan KV MTP döngüsünü iki jetonluk doğrulama bloklarıyla (bir öneri ve bir bonus jetonu) kullanır. Daha uzun bloklar çeşitli yanıtlarda taslak hazırlama maliyetini karşılayamaz. Yerel veya farklı bir Hub başlığı için `--qwen-mtp-model`, yalnızca hedef modelle kod çözme için `--no-qwen-mtp` kullanın.

</details>

<details>
<summary><b>LFM3 1.7B — DFlash taslak hazırlayıcı ve optimize A18 profili</b></summary>

Apple A18 Pro’da bu profil derlenmiş evrişimleri, birleştirilmiş dikkati, uyarlamalı arama spekülasyonunu, seçici DFlash taslaklamayı, önbelleğe alınmış dönme konumlarını ve belleğe sabitlenmiş ağırlıkları etkinleştirir. Sabitlenmiş DFlash taslak hazırlayıcı otomatik olarak indirilir:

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
## Hızlı başlangıç

LFM3 MLX numaralı herhangi bir uyumlu kontrol noktasına veya Hugging Face numaralı telefondan hizmet verin
dizin. Bu örnek, projenin gerçekleştirilmesi sırasında kullanılan yayınlanmış denetim noktasını sabitler.
kalite değerlendirmesi:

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

Bu, spekülatif kod çözme ölçümlerinde kullanılan yüksek hızlı yapılandırmadır. `--draft-model` bir Hugging Face depo kimliği olduğunda PrismMLX taslak hazırlayıcıyı başlangıçta indirir ve hedef modelle birlikte yükler. Sonraki başlatmalar Hugging Face önbelleğini yeniden kullanır. `--draft-model` yerel bir dizini de kabul eder ve `--draft-revision`, hedef kontrol noktasından bağımsız olarak bir Hub dalını, etiketini veya commit’ini sabitler.

Etkileşimli sohbette sıradan konuşma ardışık düzenli hedef kod çözücüde kalır ve yalnızca tekrarlanan bir devam algılandıktan sonra arama doğrulamasına uyarlanır. Uygulama, aritmetik/akıl yürütme, veri karşılaştırma ve öngörülebilir yapılandırılmış çıktı istemleri DFlash taslak hazırlayıcıyı kullanabilir. Bağlam ve dikkat ağırlıkları yükleme sırasında 8 bit affine depolamaya dönüştürülür, MLP projeksiyonları 4 bit depolama kullanır ve hedef model spekülatif doğrulama sırasında birleştirilmiş açgözlü sözlük okuması kullanır. Bu değişiklikler etkileşimli gecikmeyi önceliklendirir ve yayımlanmış kıyaslama yapılandırmasını geriye dönük değiştirmez.

Çok turlu sohbet ayrıca bellekte etkin bir hedef önbellek yuvası saklar. Sonraki işlenen konuşma önbelleğe alınmış jeton dizisiyle başladığında PrismMLX yalnızca yeni soneki önceden doldurur ve yeniden kullanımı `cached_tokens` ve `new_prefill_tokens` ile bildirir. Bu, başlamış konuşmalarda ilk jeton süresini azaltır; önbellek sunucu yeniden başlatmaları arasında korunmaz.

Sunum başlatıldığında PrismMLX Chat da <http://127.0.0.1:9134> adresinde başlar. Dahili arayüz hizmet verilen modeli otomatik kullanır, yanıtları akış halinde gönderir, sohbet şablonu `enable_thinking` destekleyen kontrol noktaları için Thinking açma/kapama denetimi içerir ve her asistan yanıtının altında kod çözme hızını gösterir. Arayüz yalnızca yerel makineye bağlanır ve model sunucusunun API anahtarı üzerinden vekillik yapar. Devre dışı bırakmak için `--no-webui` kullanın.

Başlangıç raporları, her aşama tamamlandığında ilerleme kaydeder:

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

Model yükleme, terminal içi bir ilerleme çubuğu içerir:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Hizmet verirken PrismMLX aktif istek durumunu ve ölçülen motoru rapor eder
Her 10 saniyede bir verim:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Aralığı saniye cinsinden değiştirmek için `PRISMMLX_LOG_INTERVAL`'yı ayarlayın.

Geçerli sunucu aynı anda bir çalışan ve bir dizi çalıştırır:
`--max-num-seqs 1`. Hizmet arayüzü kasıtlı olarak odaklanmıştır ve ortaya çıkar
yalnızca PrismMLX çalışma zamanı tarafından uygulanan seçenekler.

<a id="use-the-api"></a>
## API'yi kullanın
İsteğin `model` değeri, sunucunun `--served-model-name` değeriyle tam olarak eşleşmelidir. Yukarıdaki hızlı başlangıçla `prismmlx/lfm3`'yi kullanın. Sunucu `unknown model` değerini döndürürse, önce bu iki dizeyi karşılaştırın.


Sunulan modeli listeleyin:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Talimatları takip eden bir sohbet tamamlama oluşturun:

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

Akış için `"stream": true`'i ayarlayın ve sunucu tarafından gönderilen olayları kullanın.
akış `data: [DONE]` ile biter ve bağlantıyı kapatır:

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

Aynı sohbet uç noktası OpenAI uyumlu bir istemciyle çalışır:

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

`/v1/completions` ham metnin devamı için kullanılabilir durumdadır. Kullanım
Sorular ve talimatları takip eden görevler için `/v1/chat/completions`.

Durum kontrolleri kimlik doğrulama gerektirmez:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Sunum seçenekleri

`prism-mlx serve` aşağıdaki seçenekleri gösterir:

| Bayrak | Amaç |
|---|---|
| `model` | Yerel MLX dizini veya Hugging Face depo kimliği |
| `--revision` | Hugging Face dallan, etiketle veya onayla |
| `--host`, `--port` | Bağlantı adresi ve HTTP bağlantı noktası |
| `--api-key` | `/v1` rota için taşıyıcı veya `x-api-key` kimlik doğrulaması |
| `--served-model-name` | `/v1/models` tarafından döndürülen model tanımlayıcı |
| `--max-model-len` | Denetim noktası yapılandırmasıyla sınırlanan bağlam sınırı |
| `--max-num-seqs` | Eşzamanlılık isteyin; şu anda `1` ile sınırlıdır |
| `--draft-model` | LFM3 DFlash taslak hazırlayıcı: yerel dizin veya Hugging Face depo kimliği |
| `--draft-revision` | `--draft-model` için Hugging Face dalı, etiketi veya commit’i |
| `--no-speculation` | Aramayı ve DFlash spekülasyonunu devre dışı bırak |
| `--prefill-chunk` | Ön doldurma öbeği başına işlenen bilgi istemi belirteçleri |
| `--pipeline` / `--no-pipeline` | Tek belirteçli ana makine ardışık düzenini etkinleştirme veya devre dışı bırakma |
| `--compile-conv` | LFM3 evrişim bloğunu derleyin |
| `--optimized-attention` | Sigorta destekli kısa dikkat projeksiyonları |
| `--upstream-long` | Uzun LFM3 istemleri için yukarı akış oluşturmayı kullanın |
| `--qwen-mtp` / `--no-qwen-mtp` | Yerel Qwen3.5 MTP’yi etkinleştir veya devre dışı bırak (A18 Pro’da otomatik) |
| `--qwen-mtp-model` | Yerel MTP başlık dizini veya Hugging Face depo kimliği |
| `--table-rope` / `--no-table-rope` | Önbellek ortak LFM3 döner konumlar |
| `--wire-weights` / `--no-wire-weights` | Hasta ağırlıklarını kablolu tutun |
| `--stream-interval` | Akış halindeki her bir öbek halinde gruplandırılmış jetonlar |
| `--no-webui` | Yerel sohbet arayüzünü başlatma |

Geridöngü olmayan bir adrese bağlanırken bir API anahtarı gereklidir.

Apple A18 Pro’da `--compile-conv` ve `--optimized-attention` varsayılan olarak etkindir. Donanım profilini geçersiz kılmak için `--no-...` biçimlerini kullanın.

`9134` zaten kullanılıyorsa web arayüzünün varsayılan bağlantı noktasını değiştirmek için `PRISMMLX_WEB_PORT` değerini ayarlayın.

CLI ayrıca ham üretimi de ortaya çıkarır:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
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

Model desteği hala kurulu `mlx-vlm` adaptörlere ve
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
aynı 0,973 GB LFM3 MLX-Q4 paketini kullanın. Ollama, 1,68 GB NVFP4 kullanıyor LFM3
paket, yani bu baytla aynı olmaktan ziyade aynı model ailesi karşılaştırmasıdır
nicemleme. Tüm istekler ve çıktılar burada
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Tasarım

PrismMLX, genel olarak tek bir kod çözme modunu uygulamak yerine her isteği yönlendirir:

1. Yerel model paketini yükleyin ve doğrulayın.
2. Desteklenen füzyon ve derleme geçişlerini uygulayın.
3. İstemi önceden doldurun ve yalnızca hedef, arama veya DFlash kod çözmeyi seçin.
4. Spekülatif belirteçleri hedef modelle doğrulayın.
5. Taahhüt edilen belirteçleri OpenAI uyumlu arayüz aracılığıyla aktarın.

Mevcut çalışma zamanı kasıtlı olarak tek istektir: sürekli toplu işlem,
çok istemcili planlama ve kalıcı önek önbelleğinin yeniden kullanımı uygulanmaz.
Bu iş yükleri,
Yukarıdaki tek akışlı sonuçlar.

<a id="documentation"></a>
## Belgeler

- [Mimarlık](ARCHITECTURE.md)
- [Performans metodolojisi](PERFORMANCE.md)
- [Karşılaştırma paketi ve ham sonuçlar](benchmarks/README.md)
- [Kuantizasyon ve paket doğrulama](quantization/README.md)
- [Katkıda Bulunuyor](CONTRIBUTING.md)
- [Güvenlik politikası](SECURITY.md)
- [Apache-2.0 lisansı](LICENSE)

## Marka varlıkları

- [Siyah yazı işareti](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Beyaz marka işareti](assets/brand/PrismMLX-wordmark-white-transparent.png)
