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
  <strong>높은 처리량 MLX 추론 엔진.</strong><br>
  Apple silicon에 맞게 정밀 조정되었습니다.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>MacBook Neo · Apple A18 Pro · 8 GiB 통합 메모리에서 테스트되었습니다.</strong><br>
  M5 Ultra 개발이 곧 시작됩니다.
</p>

<p align="center">
  <a href="#install">설치하다</a> ·
  <a href="#quick-start">빠른 시작</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">제공 옵션</a> ·
  <a href="#models">모델</a> ·
  <a href="#performance">성능</a> ·
  <a href="#design">설계</a> ·
  <a href="#documentation">선적 서류 비치</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <b>한국어</b> ·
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

PrismMLX은 지원되는 로컬 텍스트 모델을 위한 MLX 추론 엔진입니다. 그것은 결합한다
워크로드 인식 조회 추측을 사용한 일반 대상 디코딩, 옵션 DFlash
추측과 정확한 목표 검증. 또한 OpenAI 호환 기능을 제공합니다.
집중된 `prism-mlx serve` 명령을 사용하는 채팅 및 완료 서버입니다.

## 하이라이트

### 최대 기록된 디코드 처리량

| 엔진 | 최대 기록 | PrismMLX 속도 향상 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

2026년 12월 12일 23:34:23부터 실제 10개 작업을 실행하는 동안 측정되었습니다.
8 GiB Apple A18 Pro에서 23:42:46 GMT까지.

### 런타임

- 추측이 활성화된 곳마다 정확한 대상 토큰 검증.
- 체크섬, 텐서 레이아웃 및 별칭이 포함된 버전 MLX 모델 번들입니다.
- OpenAI 호환 채팅, 완성 및 모델 목록 엔드포인트.

<a id="install"></a>
## 설치

### 한 줄 설치 프로그램

PrismMLX 추론 엔진, Python 3.12 및 해당 런타임을 설치합니다.
종속성:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

설치 프로그램은 `~/.prismmlx`을 생성하고 `prism-mlx`를 `~/.local/bin`에 연결합니다.
해당 디렉토리를 쉘 시작 파일에 추가합니다. 새 터미널을 열고 다음을 사용하십시오.
`prism-mlx` 명령.

### 수동 개발 설치

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX에는 현재 Apple silicon 및 Python 3.12에 macOS가 필요합니다.

<a id="quick-start"></a>
## 빠른 시작

Hugging Face 또는 로컬에서 호환 가능한 LFM3 MLX 체크포인트 제공
디렉토리. 이 예에서는 프로젝트 중에 사용된 게시된 체크포인트를 고정합니다.
품질 평가:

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

호환 가능한 DFlash 초안 작성 도구는 다음을 사용하여 활성화할 수 있습니다.
`--draft-model /path/to/compatible-drafter`.

시작은 각 단계가 완료될 때 진행 상황을 보고합니다.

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

모델 로딩에는 터미널 내 진행률 표시줄이 포함됩니다.

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

서비스를 제공하는 동안 PrismMLX은 활성 요청 상태 및 측정된 엔진을 보고합니다.
10초마다 처리량:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

간격을 초 단위로 변경하려면 `PRISMMLX_LOG_INTERVAL`을 설정하십시오.

현재 서버는 한 번에 하나의 워커와 하나의 시퀀스를 실행합니다.
`--max-num-seqs 1`. 제공 인터페이스는 의도적으로 초점을 맞추고 노출합니다.
PrismMLX 런타임에 의해 구현된 옵션만 해당됩니다.

<a id="use-the-api"></a>
## API 사용
요청 `model` 값은 서버의 `--served-model-name`과 정확히 일치해야 합니다. 위의 빠른 시작에서는 `prismmlx/lfm3`를 사용합니다. 서버가 `unknown model`을 반환하는 경우 먼저 이 두 문자열을 비교하세요.


제공된 모델을 나열합니다.

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

지침에 따라 채팅 완료를 만듭니다.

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

스트리밍의 경우 `"stream": true`을 설정하고 서버에서 보낸 이벤트를 사용합니다. 는
스트림은 `data: [DONE]`로 끝나고 연결을 닫습니다.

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

동일한 채팅 엔드포인트가 OpenAI 호환 클라이언트에서 작동합니다.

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

`/v1/completions`은 원시 텍스트 연속에 계속 사용할 수 있습니다. 사용
질문 및 지침에 따른 작업은 `/v1/chat/completions`입니다.

상태 확인에는 인증이 필요하지 않습니다.

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## 제공 옵션

`prism-mlx serve`는 다음 옵션을 노출합니다.

| 플래그 | 목적 |
|---|---|
| `model` | 로컬 MLX 디렉터리 또는 Hugging Face 저장소 ID |
| `--revision` | Hugging Face 분기, 태그 또는 커밋 |
| `--host`, `--port` | 바인딩 주소 및 HTTP 포트 |
| `--api-key` | `/v1` 경로에 대한 베어러 또는 `x-api-key` 인증 |
| `--served-model-name` | `/v1/models`에서 반환된 모델 식별자 |
| `--max-model-len` | 체크포인트 구성으로 제한되는 컨텍스트 제한 |
| `--max-num-seqs` | 동시성을 요청합니다. 현재 `1`로 제한됨 |
| `--draft-model` | LFM3 DFlash 제도자 디렉토리 |
| `--no-speculation` | 조회 및 DFlash 추측 비활성화 |
| `--prefill-chunk` | 미리 채우기 청크별로 처리되는 프롬프트 토큰 |
| `--pipeline` / `--no-pipeline` | 단일 토큰 호스트 파이프라인 활성화 또는 비활성화 |
| `--compile-conv` | LFM3 컨볼루션 블록 컴파일 |
| `--optimized-attention` | 퓨즈는 짧은 관심 예측을 지원했습니다 |
| `--upstream-long` | 긴 LFM3 프롬프트에 업스트림 생성 사용 |
| `--table-rope` / `--no-table-rope` | 캐시 공통 LFM3 회전 위치 |
| `--wire-weights` / `--no-wire-weights` | 상주 중량을 유선으로 유지 |
| `--stream-interval` | 스트리밍된 각 청크로 그룹화된 토큰 |

루프백이 아닌 주소에 바인딩하려면 API 키가 필요합니다.

CLI는 원시 생성도 공개합니다.

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## 모델

| 모델 패밀리 | 텍스트 생성 | 조회 추측 | 신경 DFlash | 전문 검증 |
|---|---:|---:|---:|---:|
| LFM3 MLX 텍스트 | 예 | 예 | 예 | LFM3 컨볼루션 및 로터리 경로 |
| LFM3 옴니 | 텍스트 경로 | 벤치마킹되지 않음 | 아니요 | 융합된 텍스트 구성요소 |
| Qwen3.5 조밀한 텍스트 | 예 | 유선 연결되지 않음 | 아니요 | 적응형 정확한 MTP 검증기 |
| Qwen4 밀도/MoE 텍스트 | 예 | 아니요 | 아니요 | 일반 대상 디코딩 |
| Gemma4 텍스트 | 예 | 아니요 | 아니요 | 업스트림 생성 경로 |

모델 지원은 설치된 `mlx-vlm` 어댑터와
체크포인트의 텐서 레이아웃. PrismMLX은 이전에 자체 버전의 번들을 검증합니다.
로드 중:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## 성능

아래의 모든 결과는 **Apple A18 Pro, 8GiB 통합 메모리**, 96-토큰을 사용합니다.
최대 세대 및 5개의 회전된 엔진-주문 쌍. 이는 최대
엔진당 측정된 요청 50개에서 디코딩 속도를 관찰했습니다. 유지된 실행
2026년 12월 12일 23:34:23 GMT에 시작하여 23:42:46 GMT에 완료되었습니다.

### 디코드 처리량

| 엔진 | 최대 기록된 디코드 속도 | PrismMLX 속도 향상 |
|---|---:|---:|
| **PrismMLX** | **199.43 tokens/s** | **1.00×** |
| oMLX | 48.36 tokens/s | 4.12× |
| Ollama | 26.88 tokens/s | 7.42× |

벤치마크는 응답 정확성이 아닌 디코드 속도를 측정합니다. PrismMLX 및 oMLX
동일한 0.973GB LFM3 MLX-Q4 번들을 사용합니다. Ollama는 1.68GB NVFP4 LFM3를 사용합니다.
번들이므로 이는 바이트 동일이 아닌 동일 모델 제품군 비교입니다.
양자화. 전체 요청 및 출력은 다음과 같습니다.
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## 디자인

PrismMLX은 하나의 디코딩 모드를 전체적으로 적용하는 대신 각 요청을 라우팅합니다.

1. 로컬 모델 번들을 로드하고 검증합니다.
2. 지원되는 융합 및 컴파일 패스를 적용합니다.
3. 프롬프트를 미리 입력하고 대상 전용, 조회 또는 DFlash 디코딩을 선택합니다.
4. 대상 모델로 투기성 토큰을 확인합니다.
5. OpenAI 호환 인터페이스를 통해 커밋된 토큰을 스트리밍합니다.

현재 런타임은 의도적으로 단일 요청(지속적인 일괄 처리,
다중 클라이언트 예약 및 지속형 접두사 캐시 재사용은 구현되지 않습니다.
이러한 워크로드는 데이터에서 추론하기보다는 별도로 벤치마킹해야 합니다.
위의 단일 스트림 결과.

<a id="documentation"></a>
## 문서

- [건축](ARCHITECTURE.md)
- [성능 방법론](PERFORMANCE.md)
- [벤치마크 제품군 및 원시 결과](benchmarks/README.md)
- [양자화 및 번들 검증](quantization/README.md)
- [기여중](CONTRIBUTING.md)
- [보안정책](SECURITY.md)
- [Apache-2.0 라이선스](LICENSE)

## 브랜드 자산

- [블랙 워드마크](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [흰색 워드마크](assets/brand/PrismMLX-wordmark-white-transparent.png)
