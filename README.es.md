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
  <strong>Motor de inferencia MLX de alto rendimiento.</strong><br>
  Ajustado con precisión para Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Probado en MacBook Neo · Apple A18 Pro · Memoria unificada de 8 GiB</strong><br>
  ZQXPRISM0008El desarrollo de ZQX llegará pronto.
</p>

<p align="center">
  <a href="#install">Instalar</a> ·
  <a href="#quick-start">Inicio rápido</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Opciones de servicio</a> ·
  <a href="#models">Modelos</a> ·
  <a href="#performance">Actuación</a> ·
  <a href="#design">Diseño</a> ·
  <a href="#documentation">Documentación</a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <b>Español</b> ·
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

PrismMLX es un motor de inferencia MLX para modelos de texto locales compatibles. combina
decodificación de destino ordinaria con especulación de búsqueda consciente de la carga de trabajo, opcional DFlash
especulación y verificación exacta del objetivo. También proporciona un compatible con OpenAI.
servidor de finalización con un comando `prism-mlx serve` enfocado.

## Destacados

### Rendimiento máximo de decodificación registrada

| Motor | Máximo registrado | PrismMLX aceleración |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 ZQXPRISMO0016ZQX | 4,12 × |
| Ollama | 26.88 ZQXPRISMO0016ZQX | 7,42 × |

Medido durante la ejecución de 10 tareas en el mundo real el 12 de diciembre de 2026 a las 23:34:23
a las 23:42:46 GMT en un Apple A18 Pro de 8 GiB.

### Tiempo de ejecución

- Verificación exacta del token objetivo siempre que se permita la especulación.
- Paquetes de modelos MLX versionados con sumas de verificación, diseños de tensor y alias.
- Puntos finales `/v1/completions` y `/v1/models` compatibles con OpenAI.

<a id="install"></a>
## Instalar

### Instalador de una línea

Instale el motor de inferencia PrismMLX, Python 3.12 y su tiempo de ejecución
dependencias:

```sh
curl -fsSL https://raw.githubusercontent.com/tudor-22/PrismMLX/main/install.sh | sh
```

El instalador crea `~/.prismmlx`, vincula `prism-mlx` a `~/.local/bin` y
agrega ese directorio a su archivo de inicio de shell. Abra una nueva terminal y use el
Comando `prism-mlx`.

### Instalación de desarrollo manual

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX actualmente requiere macOS en Apple silicon y Python 3.12.

<a id="quick-start"></a>
## Inicio rápido

Sirve cualquier punto de control compatible LFM3 MLX desde Hugging Face o un local
directorio. Este ejemplo fija el punto de control publicado utilizado durante la ejecución del proyecto.
evaluación de calidad:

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

Se puede habilitar un redactor DFlash compatible con
`--draft-model /path/to/compatible-drafter`.

El inicio informa el progreso a medida que se completa cada etapa:

```text
INFO Initializing PrismMLX engine for mlx-community/LFM3-1.7B-OptiQ-4bit@82d0e45972a9343db2ab5534b257b2d6fb3edd46
INFO Loading checkpoint and validating model configuration
INFO Model ready: prism-mlx/lfm3
INFO Optimizations: 24 fused layers, 13 compiled convolution layers
INFO Starting PrismMLX API server on http://127.0.0.1:8000
INFO Application startup complete
```

El servidor actual ejecuta un trabajador y una secuencia a la vez:
`--max-num-seqs 1`. Su interfaz de servicio está intencionalmente enfocada y expone
sólo opciones implementadas por el tiempo de ejecución PrismMLX.

<a id="use-the-api"></a>
## Utilice la API

Enumere el modelo servido:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Crea una finalización codiciosa:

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

El mismo punto final funciona con un cliente compatible con OpenAI:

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

Los controles de salud no requieren autenticación:

```sh
curl http://127.0.0.1:8000/health
```

<a id="serving-options"></a>
## Opciones de servicio

`prism-mlx serve` expone las siguientes opciones:

| Bandera | Propósito |
|---|---|
| `model` | Directorio local MLX o ID del repositorio Hugging Face |
| `--revision` | Hugging Face rama, etiqueta o confirmación |
| `--host`, `--port` | Dirección de enlace y puerto HTTP |
| `--api-key` | Autenticación de portador o `x-api-key` para rutas `/v1` |
| `--served-model-name` | Identificador de modelo devuelto por `/v1/models` |
| `--max-model-len` | Límite de contexto, limitado por la configuración del punto de control |
| `--max-num-seqs` | Solicitar concurrencia; actualmente limitado a `1` |
| `--draft-model` | LFM3 DFlash directorio redactor |
| `--no-speculation` | Deshabilitar búsqueda y especulación DFlash |
| `--prefill-chunk` | Tokens de aviso procesados ​​por fragmento de precarga |
| `--pipeline` / `--no-pipeline` | Habilitar o deshabilitar la canalización de host de un token |
| `--compile-conv` | Compilar bloques de convolución LFM3 |
| `--optimized-attention` | Fusibles apoyados proyecciones de atención corta |
| `--upstream-long` | Utilice la generación ascendente para mensajes LFM3 largos |
| `--table-rope` / `--no-table-rope` | Caché de posiciones rotativas comunes LFM3 |
| `--wire-weights` / `--no-wire-weights` | Mantenga las pesas de los residentes conectadas |
| `--stream-interval` | Tokens agrupados en cada fragmento transmitido |

Se requiere una clave API cuando se vincula a una dirección sin bucle invertido.

La CLI también expone la generación sin formato:

```sh
.venv/bin/prism-mlx generate mlx-community/LFM3-1.7B-OptiQ-4bit \
  --revision 82d0e45972a9343db2ab5534b257b2d6fb3edd46 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Modelos

| Familia de modelos | Generación de texto | Especulación de búsqueda | Neural DFlash | Verificación especializada |
|---|---:|---:|---:|---:|
| LFM3 MLX texto | Sí | Sí | Sí | LFM3 convolución y rutas rotativas |
| LFM3 Omni | Ruta de texto | No evaluado | No | Componentes de texto fusionados |
| Texto denso Qwen3.5 | Sí | Sin cable | No | Verificador MTP exacto adaptativo |
| Qwen4 denso / texto MoE | Sí | No | No | Decodificación de destino genérico |
| Texto de Gemma4 | Sí | No | No | Ruta de generación ascendente |

La compatibilidad del modelo aún depende de los adaptadores `mlx-vlm` instalados y del
Diseño del tensor del punto de control. PrismMLX valida sus propios paquetes versionados antes
cargándolos:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

<a id="performance"></a>
## Rendimiento

Todos los resultados a continuación utilizan **Apple A18 Pro, memoria unificada de 8 GiB**, 96 tokens
generaciones máximas y cinco pares de orden de motor rotados. estos son maximos
Tasas de decodificación observadas a partir de 50 solicitudes medidas por motor. La carrera retenida
comenzó el 12 de diciembre de 2026 a las 23:34:23 GMT y finalizó a las 23:42:46 GMT.

### Rendimiento de decodificación

| Motor | Tasa máxima de decodificación registrada | PrismMLX aceleración |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48.36 ZQXPRISMO0016ZQX | 4,12 × |
| Ollama | 26.88 ZQXPRISMO0016ZQX | 7,42 × |

El punto de referencia mide la tasa de decodificación, no la exactitud de las respuestas. PrismMLX y oMLX
utilice el mismo paquete LFM3 MLX-Q4 de 0,973 GB. Ollama utiliza un NVFP4 de 1,68 GB LFM3
paquete, por lo que es una comparación del mismo modelo de familia en lugar de bytes idénticos
cuantización. Las solicitudes y resultados completos están en
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Diseño

PrismMLX enruta cada solicitud en lugar de aplicar un modo de decodificación globalmente:

1. Cargue y valide el paquete de modelos local.
2. Aplique pases de compilación y fusión compatibles.
3. Complete previamente el mensaje y elija decodificación de solo destino, de búsqueda o DFlash.
4. Verificar tokens especulativos con el modelo objetivo.
5. Transmita tokens comprometidos a través de la interfaz compatible con OpenAI.

El tiempo de ejecución actual es deliberadamente de solicitud única: procesamiento por lotes continuo,
La programación multicliente y la reutilización persistente de la caché de prefijos no están implementadas.
Esas cargas de trabajo deben compararse por separado en lugar de inferirse de la
resultados de flujo único arriba.

<a id="documentation"></a>
## Documentación

- [Arquitectura](ARCHITECTURE.md)
- [Metodología de desempeño](PERFORMANCE.md)
- [Suite de referencia y resultados sin procesar](benchmarks/README.md)
- [Cuantización y validación de paquetes](quantization/README.md)
- [Contribuyendo](CONTRIBUTING.md)
- [Política de seguridad](SECURITY.md)
- [Licencia Apache-2.0](LICENSE)

## Activos de marca

- [Marca denominativa negra](assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Marca denominativa blanca](assets/brand/PrismMLX-wordmark-white-transparent.png)
