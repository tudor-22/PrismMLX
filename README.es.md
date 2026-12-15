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
  El desarrollo M5 Ultra llegará pronto.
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

> **Nuevo:** PrismMLX ahora incluye una WebUI integrada para conversar directamente con el modelo que sirve. Ejecute `prism-mlx serve` y después abra
> <http://127.0.0.1:9134> para ver respuestas en streaming, un control para activar o desactivar Thinking y las cifras de tokens por segundo debajo de cada respuesta.

PrismMLX es un motor de inferencia MLX para modelos de texto locales compatibles. combina
decodificación de destino ordinaria con especulación de búsqueda consciente de la carga de trabajo, opcional DFlash
especulación y verificación exacta del objetivo. También proporciona un compatible con OpenAI
Servidor de chat y finalización con un comando `prism-mlx serve` enfocado.

## Destacados

### Rendimiento máximo de decodificación registrada

| Motor | Máximo registrado | PrismMLX aceleración |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12 × |
| Ollama | 26,88 tokens/s | 7,42 × |

Medido durante la ejecución de 10 tareas en el mundo real el 12 de diciembre de 2026 a las 23:34:23
a las 23:42:46 GMT en un 8 GiB Apple A18 Pro.

### Tiempo de ejecución

- Verificación exacta del token objetivo siempre que se permita la especulación.
- Paquetes de modelos MLX versionados con sumas de verificación, diseños de tensor y alias.
- Puntos finales de lista de modelos, finalización y chat compatibles con OpenAI.

<a id="install"></a>
## Instalar

### Instalador de una línea

Instale el motor de inferencia PrismMLX, Python 3.12 y su tiempo de ejecución
dependencias:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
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

### Modelos optimizados

Seleccione un modelo para expandir su comando de servicio recomendado.

<details>
<summary><b>Qwen3.5 0.8B — borrador MTP nativo</b></summary>

En Apple A18 Pro, PrismMLX sirve el punto de control Qwen3.5-0.8B de 4 bits con proyecciones MLP de Qwen fusionadas y una lectura codiciosa cuantizada que solo procesa estados ocultos:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

El punto de control de mlx-community no incorpora tensores MTP. En A18 Pro, PrismMLX descarga automáticamente la cabeza oficial fijada de 39 MiB de `guru87/Qwen3.5-0.8B-MTP` y usa el bucle MTP con KV compartida de mlx-vlm con bloques de verificación de dos tokens (una propuesta y un token de bonificación). Los bloques más largos añaden más trabajo del borrador del que recuperan en respuestas variadas. Use `--qwen-mtp-model` para una cabeza local o de otro Hub, o `--no-qwen-mtp` para forzar la decodificación solo con el modelo objetivo.

</details>

<details>
<summary><b>LFM3 1.7B — borrador DFlash y perfil A18 optimizado</b></summary>

En Apple A18 Pro, este perfil activa convoluciones compiladas, atención fusionada, especulación adaptativa por búsqueda, borrador DFlash selectivo, posiciones rotativas en caché y pesos fijados en memoria. El borrador DFlash fijado se descarga automáticamente:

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
## Inicio rápido

Sirve cualquier punto de control compatible LFM3 MLX desde Hugging Face o un local
directorio. Este ejemplo fija el punto de control publicado utilizado durante la ejecución del proyecto.
evaluación de calidad:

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

Esta es la configuración de alta velocidad utilizada para las mediciones de decodificación especulativa. Cuando `--draft-model` es un ID de repositorio de Hugging Face, PrismMLX descarga el borrador durante el inicio y lo carga junto con el modelo objetivo. Los inicios posteriores reutilizan la caché de Hugging Face. `--draft-model` también acepta un directorio local y `--draft-revision` fija una rama, etiqueta o confirmación del Hub independientemente del punto de control objetivo.

En el chat interactivo, la conversación normal permanece en el decodificador objetivo canalizado y se adapta a la verificación por búsqueda solo cuando aparece una continuación repetida. Las solicitudes de implementación, aritmética/razonamiento, comparación de datos y salida estructurada predecible pueden usar el borrador DFlash. Sus pesos de contexto y atención se convierten a almacenamiento affine de 8 bits durante la carga, las proyecciones MLP usan almacenamiento de 4 bits y el modelo objetivo usa una lectura de vocabulario codiciosa fusionada durante la verificación especulativa. Estos cambios favorecen la latencia interactiva y no modifican retroactivamente la configuración de referencia publicada.

El chat de varios turnos también conserva una ranura activa de caché del objetivo en memoria. Cuando la siguiente conversación renderizada comienza con la secuencia de tokens almacenada, PrismMLX solo precarga el sufijo nuevo y notifica la reutilización mediante `cached_tokens` y `new_prefill_tokens`. Esto reduce el tiempo hasta el primer token en conversaciones existentes; la caché no se conserva entre reinicios del servidor.

Al servir también se inicia PrismMLX Chat en <http://127.0.0.1:9134>. La interfaz incluida usa automáticamente el modelo servido, transmite respuestas, incluye un control para activar o desactivar Thinking en puntos de control cuyo chat template admite `enable_thinking` y muestra la velocidad de decodificación debajo de cada respuesta del asistente. La interfaz se enlaza solo a la máquina local y usa como proxy la clave API del servidor de modelos. Use `--no-webui` para desactivarla.

El inicio informa el progreso a medida que se completa cada etapa:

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

La carga del modelo incluye una barra de progreso en la terminal:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Durante el servicio, PrismMLX informa el estado de la solicitud activa y el motor medido
rendimiento cada 10 segundos:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Configure `PRISMMLX_LOG_INTERVAL` para cambiar el intervalo en segundos.

El servidor actual ejecuta un trabajador y una secuencia a la vez:
`--max-num-seqs 1`. Su interfaz de servicio está enfocada intencionalmente y expone
sólo opciones implementadas por el tiempo de ejecución PrismMLX.

<a id="use-the-api"></a>
## Utilice la API
El valor de la solicitud `model` debe coincidir exactamente con el `--served-model-name` del servidor. Con el inicio rápido anterior, use `prismmlx/lfm3`. Si el servidor devuelve `unknown model`, compare estas dos cadenas primero.


Enumere el modelo servido:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Cree una finalización de chat siguiendo instrucciones:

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

Para transmisión, configure `"stream": true` y consuma los eventos enviados por el servidor. el
La transmisión termina con `data: [DONE]` y cierra la conexión:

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

El mismo punto final de chat funciona con un cliente compatible con OpenAI:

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

`/v1/completions` permanece disponible para la continuación del texto sin formato. uso
`/v1/chat/completions` para consultas y tareas de seguimiento de instrucciones.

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
| `--draft-model` | Borrador DFlash de LFM3: directorio local o ID de repositorio de Hugging Face |
| `--draft-revision` | Rama, etiqueta o confirmación de Hugging Face para `--draft-model` |
| `--no-speculation` | Deshabilitar búsqueda y especulación DFlash |
| `--prefill-chunk` | Tokens de aviso procesados ​​por fragmento de precarga |
| `--pipeline` / `--no-pipeline` | Habilitar o deshabilitar la canalización de host de un token |
| `--compile-conv` | Compilar LFM3 bloques de convolución |
| `--optimized-attention` | Fusibles apoyados proyecciones de atención corta |
| `--upstream-long` | Utilice la generación ascendente para mensajes LFM3 largos |
| `--qwen-mtp` / `--no-qwen-mtp` | Activar o desactivar MTP nativo de Qwen3.5 (automático en A18 Pro) |
| `--qwen-mtp-model` | Directorio local de la cabeza MTP o ID de repositorio de Hugging Face |
| `--table-rope` / `--no-table-rope` | Caché común LFM3 posiciones rotativas |
| `--wire-weights` / `--no-wire-weights` | Mantenga las pesas de los residentes conectadas |
| `--stream-interval` | Tokens agrupados en cada fragmento transmitido |
| `--no-webui` | No iniciar la interfaz de chat local |

Se requiere una clave API cuando se vincula a una dirección sin bucle invertido.

En un Apple A18 Pro, `--compile-conv` y `--optimized-attention` están activados de forma predeterminada. Use sus formas `--no-...` para anular el perfil de hardware.

Establezca `PRISMMLX_WEB_PORT` para anular el puerto predeterminado de la interfaz web cuando `9134` ya esté en uso.

La CLI también expone la generación sin formato:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

<a id="models"></a>
## Modelos

| Familia de modelos | Generación de texto | Especulación de búsqueda | Neuronal DFlash | Verificación especializada |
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

Todos los resultados a continuación utilizan una **Apple A18 Pro, memoria unificada de 8 GiB**, 96 tokens
generaciones máximas y cinco pares de orden de motor rotados. estos son maximos
Tasas de decodificación observadas a partir de 50 solicitudes medidas por motor. La carrera retenida
comenzó el 12 de diciembre de 2026 a las 23:34:23 GMT y finalizó a las 23:42:46 GMT.

### Rendimiento de decodificación

| Motor | Tasa máxima de decodificación registrada | PrismMLX aceleración |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12 × |
| Ollama | 26,88 tokens/s | 7,42 × |

El punto de referencia mide la tasa de decodificación, no la exactitud de las respuestas. PrismMLX y oMLX
utilice el mismo paquete de 0,973 GB LFM3 MLX-Q4. Ollama utiliza un NVFP4 de 1,68 GB LFM3
paquete, por lo que es una comparación del mismo modelo de familia en lugar de bytes idénticos
cuantización. Las solicitudes y resultados completos están en
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Diseño

PrismMLX enruta cada solicitud en lugar de aplicar un modo de decodificación globalmente:

1. Cargue y valide el paquete de modelos local.
2. Aplique pases de compilación y fusión compatibles.
3. Complete previamente el mensaje y elija decodificación de solo destino, búsqueda o DFlash.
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
