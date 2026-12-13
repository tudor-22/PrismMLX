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
  <strong>उच्च-थ्रूपुट MLX अनुमान इंजन।</strong><br>
  Apple silicon के लिए परिशुद्धता से ट्यून किया गया।
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>MacBook Neo · Apple A18 Pro · 8 GiB एकीकृत मेमोरी पर परीक्षण किया गया</strong><br>
  M5 Ultra विकास जल्द ही होने वाला है।
</p>

<p align="center">
  <a href="#install">स्थापित करना</a> ·
  <a href="#quick-start">त्वरित शुरुआत</a> ·
  <a href="#use-the-api">एपीआई</a> ·
  <a href="#serving-options">परोसने के विकल्प</a> ·
  <a href="#models">मॉडल</a> ·
  <a href="#performance">प्रदर्शन</a> ·
  <a href="#design">डिज़ाइन</a> ·
  <a href="#documentation">प्रलेखन</a>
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
  <b>हिन्दी</b> ·
  <a href="README.bn.md">বাংলা</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.he.md">עברית</a>
</p>

PrismMLX समर्थित स्थानीय टेक्स्ट मॉडल के लिए एक MLX अनुमान इंजन है। यह जोड़ती है
कार्यभार-जागरूक लुकअप अटकलों के साथ सामान्य लक्ष्य डिकोडिंग, वैकल्पिक DFlash
अटकलें और सटीक लक्ष्य सत्यापन। यह एक OpenAI-संगतता भी प्रदान करता है
एक केंद्रित `prism-mlx serve` कमांड के साथ चैट और समापन सर्वर।

## हाइलाइट्स

### अधिकतम रिकॉर्ड किया गया डिकोड थ्रूपुट

| इंजन | अधिकतम रिकार्ड किया गया | PrismMLX स्पीडअप |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

12 दिसंबर 2026 को 23:34:23 तक वास्तविक दुनिया के 10-टास्क रन के दौरान मापा गया
8 GiB Apple A18 Pro पर 23:42:46 GMT तक।

### रनटाइम

- जहां भी अटकलें सक्षम हैं, वहां सटीक लक्ष्य-टोकन सत्यापन।
- चेकसम, टेंसर लेआउट और उपनाम के साथ संस्करणित MLX मॉडल बंडल।
- OpenAI-संगत चैट, पूर्णता और मॉडल-सूची समापन बिंदु।

<a id="install"></a>
## स्थापित करें

### एक-पंक्ति इंस्टॉलर

PrismMLX अनुमान इंजन, Python 3.12 और उसका रनटाइम स्थापित करें
निर्भरताएँ:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

इंस्टॉलर `~/.prismmlx` बनाता है, `prism-mlx` को `~/.local/bin` में लिंक करता है, और
उस निर्देशिका को आपकी शेल स्टार्टअप फ़ाइल में जोड़ता है। एक नया टर्मिनल खोलें और इसका उपयोग करें
`prism-mlx` कमांड.

### मैन्युअल विकास स्थापित करें

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX को वर्तमान में Apple silicon और Python 3.12 पर macOS की आवश्यकता है।

<a id="quick-start"></a>
## त्वरित शुरुआत

Hugging Face या किसी स्थानीय से किसी भी संगत चेकपॉइंट की सेवा करें
निर्देशिका. यह उदाहरण प्रोजेक्ट के दौरान उपयोग किए गए प्रकाशित चेकपॉइंट को पिन करता है
गुणवत्ता मूल्यांकन:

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

एक संगत DFlash ड्राफ्टर को इसके साथ सक्षम किया जा सकता है
`--draft-model /path/to/compatible-drafter`.

प्रत्येक चरण पूरा होने पर स्टार्टअप रिपोर्ट प्रगति करती है:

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

मॉडल लोडिंग में एक इन-टर्मिनल प्रगति बार शामिल है:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

सेवा करते समय, PrismMLX सक्रिय अनुरोध स्थिति और मापा इंजन की रिपोर्ट करता है
हर 10 सेकंड में थ्रूपुट:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

सेकंड में अंतराल बदलने के लिए `PRISMMLX_LOG_INTERVAL` सेट करें।

वर्तमान सर्वर एक समय में एक कार्यकर्ता और एक अनुक्रम चलाता है:
`--max-num-seqs 1`. इसका सर्विंग इंटरफ़ेस जानबूझकर केंद्रित और उजागर है
केवल PrismMLX रनटाइम द्वारा कार्यान्वित विकल्प।

<a id="use-the-api"></a>
## एपीआई का उपयोग करें
अनुरोध `model` मान सर्वर के `--served-model-name` से बिल्कुल मेल खाना चाहिए। उपरोक्त क्विकस्टार्ट के साथ, `prismmlx/lfm3` का उपयोग करें। यदि सर्वर `unknown model` लौटाता है, तो पहले इन दो स्ट्रिंग्स की तुलना करें।


प्रस्तुत मॉडल की सूची बनाएं:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

एक अनुदेश-निम्नलिखित चैट पूर्णता बनाएँ:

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

स्ट्रीमिंग के लिए, `"stream": true` सेट करें और सर्वर द्वारा भेजे गए ईवेंट का उपभोग करें। द
स्ट्रीम `data: [DONE]` पर समाप्त होती है और कनेक्शन बंद कर देती है:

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

वही चैट एंडपॉइंट OpenAI-संगत क्लाइंट के साथ काम करता है:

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

`/v1/completions` कच्चे पाठ की निरंतरता के लिए उपलब्ध रहता है। उपयोग करें
`/v1/chat/completions` प्रश्नों और अनुदेश-पालन कार्यों के लिए।

स्वास्थ्य जांच के लिए प्रमाणीकरण की आवश्यकता नहीं है:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## परोसने के विकल्प

`prism-mlx serve` निम्नलिखित विकल्पों को उजागर करता है:

| झंडा | उद्देश्य |
|---|---|
| `model` | स्थानीय MLX निर्देशिका या Hugging Face रिपॉजिटरी आईडी |
| `--revision` | Hugging Face शाखा, टैग या प्रतिबद्धता |
| `--host`, `--port` | बाइंड एड्रेस और HTTP पोर्ट |
| `--api-key` | `/v1` मार्गों के लिए वाहक या `x-api-key` प्रमाणीकरण |
| `--served-model-name` | मॉडल पहचानकर्ता `/v1/models` | द्वारा लौटाया गया
| `--max-model-len` | संदर्भ सीमा, चेकपॉइंट कॉन्फ़िगरेशन द्वारा सीमित |
| `--max-num-seqs` | समवर्तीता का अनुरोध करें; वर्तमान में `1` | तक सीमित है
| `--draft-model` | LFM3 DFlash ड्राफ्टर निर्देशिका |
| `--no-speculation` | लुकअप और DFlash अटकलें अक्षम करें |
| `--prefill-chunk` | प्रीफ़िल खंड के अनुसार शीघ्र टोकन संसाधित |
| `--pipeline` / `--no-pipeline` | एक-टोकन होस्ट पाइपलाइनिंग को सक्षम या अक्षम करें |
| `--compile-conv` | LFM3 कनवल्शन ब्लॉक संकलित करें |
| `--optimized-attention` | फ़्यूज़ समर्थित लघु ध्यान प्रक्षेपण |
| `--upstream-long` | लंबे LFM3 संकेतों के लिए अपस्ट्रीम जेनरेशन का उपयोग करें |
| `--table-rope` / `--no-table-rope` | कैश सामान्य LFM3 रोटरी स्थिति |
| `--wire-weights` / `--no-wire-weights` | निवासी वज़न को तार-तार करके रखें |
| `--stream-interval` | प्रत्येक स्ट्रीम किए गए खंड में समूहीकृत टोकन |

गैर-लूपबैक पते पर बाइंडिंग करते समय एक एपीआई कुंजी की आवश्यकता होती है।

सीएलआई कच्ची पीढ़ी को भी उजागर करता है:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## मॉडल

| आदर्श परिवार | पाठ निर्माण | लुकअप अटकलें | तंत्रिका DFlash | विशिष्ट सत्यापन |
|---|---:|---:|---:|---:|
| LFM3 MLX टेक्स्ट | हाँ | हाँ | हाँ | LFM3 कनवल्शन और रोटरी पथ |
| LFM3 ओमनी | पाठ पथ | बेंचमार्क नहीं किया गया | नहीं | जुड़े हुए पाठ घटक |
| Qwen3.5 सघन पाठ | हाँ | वायर्ड नहीं | नहीं | अनुकूली सटीक एमटीपी सत्यापनकर्ता |
| Qwen4 सघन / MoE पाठ | हाँ | नहीं | नहीं | सामान्य लक्ष्य डिकोडिंग |
| जेम्मा4 टेक्स्ट | हाँ | नहीं | नहीं | अपस्ट्रीम पीढ़ी पथ |

मॉडल समर्थन अभी भी स्थापित `mlx-vlm` एडेप्टर और पर निर्भर करता है
चेकपॉइंट का टेंसर लेआउट। PrismMLX पहले अपने स्वयं के संस्करणित बंडलों को मान्य करता है
उन्हें लोड कर रहा हूँ:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## प्रदर्शन

नीचे दिए गए सभी परिणाम **Apple A18 Pro, 8 GiB एकीकृत मेमोरी**, 96-टोकन का उपयोग करते हैं
अधिकतम पीढ़ियाँ और पाँच घुमाए गए इंजन-ऑर्डर जोड़े। ये अधिकतम हैं
प्रति इंजन 50 मापे गए अनुरोधों से डिकोड दरें देखी गईं। बरकरार रखा गया रन
12 दिसंबर 2026 को 23:34:23 GMT पर शुरू हुआ और 23:42:46 GMT पर समाप्त हुआ।

### डिकोड थ्रूपुट

| इंजन | अधिकतम दर्ज की गई डिकोड दर | PrismMLX स्पीडअप |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

बेंचमार्क डिकोड दर को मापता है, उत्तर की शुद्धता को नहीं। PrismMLX और oMLX
उसी 0.973 जीबी LFM3 MLX-Q4 बंडल का उपयोग करें। Ollama 1.68 जीबी एनवीएफपी4 LFM3 का उपयोग करता है
बंडल, इसलिए यह बाइट-समान के बजाय एक समान-मॉडल-परिवार तुलना है
परिमाणीकरण. पूर्ण अनुरोध और आउटपुट मौजूद हैं
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## डिज़ाइन

विश्व स्तर पर एक डिकोडिंग मोड लागू करने के बजाय PrismMLX प्रत्येक अनुरोध को रूट करता है:

1. स्थानीय मॉडल बंडल को लोड करें और सत्यापित करें।
2. समर्थित फ़्यूज़न और संकलन पास लागू करें।
3. प्रॉम्प्ट को पहले से भरें और केवल-लक्ष्य, लुकअप या DFlash डिकोडिंग चुनें।
4. लक्ष्य मॉडल के साथ सट्टा टोकन सत्यापित करें।
5. OpenAI-संगत इंटरफ़ेस के माध्यम से प्रतिबद्ध टोकन स्ट्रीम करें।

वर्तमान रनटाइम जानबूझकर एकल-अनुरोध है: निरंतर बैचिंग,
मल्टी-क्लाइंट शेड्यूलिंग और निरंतर उपसर्ग-कैश पुन: उपयोग लागू नहीं किया गया है।
उन कार्यभारों को अनुमान लगाने के बजाय अलग से बेंचमार्क किया जाना चाहिए
उपरोक्त एकल-स्ट्रीम परिणाम।

<a id="documentation"></a>
## दस्तावेज़ीकरण

- [वास्तुकला](ARCHITECTURE.md)
- [प्रदर्शन पद्धति](PERFORMANCE.md)
- [बेंचमार्क सुइट और कच्चे परिणाम](benchmarks/README.md)
- [परिमाणीकरण और बंडल सत्यापन](quantization/README.md)
- [योगदान](CONTRIBUTING.md)
- [सुरक्षा नीति](SECURITY.md)
- [अपाचे-2.0 लाइसेंस](LICENSE)

## ब्रांड संपत्ति

- [काला वर्डमार्क](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [सफ़ेद वर्डमार्क](assets/brand/PrismMLX-wordmark-white-transparent.png)
