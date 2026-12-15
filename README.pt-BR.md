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
  <strong>Mecanismo de inferência MLX de alto rendimento.</strong><br>
  Ajustado com precisão para Apple silicon.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="Apache-2.0 license">
  <img src="https://img.shields.io/badge/python-3.12-green" alt="Python 3.12">
  <img src="https://img.shields.io/badge/platform-Apple%20Silicon-black?logo=apple" alt="Apple Silicon">
</p>

<p align="center">
  <strong>Testado em MacBook Neo · Apple A18 Pro · 8 GiB de memória unificada</strong><br>
  O desenvolvimento M5 Ultra estará disponível em breve.
</p>

<p align="center">
  <a href="#install">Instalar</a> ·
  <a href="#quick-start">Início rápido</a> ·
  <a href="#use-the-api">API</a> ·
  <a href="#serving-options">Opções de serviço</a> ·
  <a href="#models">Modelos</a> ·
  <a href="#performance">Desempenho</a> ·
  <a href="#design">Projeto</a> ·
  <a href="#documentation">Documentação</a>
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
  <b>Português (Brasil)</b> ·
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

> **Novo:** O PrismMLX agora inclui uma WebUI integrada para conversar diretamente com o modelo servido. Execute `prism-mlx serve` e abra
> <http://127.0.0.1:9134> para ver respostas em streaming, um controle para ativar ou desativar o Thinking e estatísticas de tokens por segundo abaixo de cada resposta.

PrismMLX é um mecanismo de inferência MLX para modelos de texto local suportados. Combina
decodificação de destino comum com especulação de pesquisa com reconhecimento de carga de trabalho, opcional DFlash
especulação e verificação exata do alvo. Ele também fornece um compatível com OpenAI
servidor de bate-papo e conclusão com um comando `prism-mlx serve` focado.

## Destaques

### Taxa de transferência máxima de decodificação gravada

| Motor | Máximo registado | PrismMLX aceleração |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

Medido durante a execução de 10 tarefas no mundo real em 12 de dezembro de 2026 a partir das 23:34:23
às 23:42:46 GMT em um 8 GiB Apple A18 Pro.

### Tempo de execução

- Verificação exata do token alvo sempre que a especulação estiver habilitada.
- Pacotes de modelos MLX versionados com somas de verificação, layouts de tensores e aliases.
- Terminais de chat, conclusão e lista de modelos compatíveis com OpenAI.

<a id="install"></a>
## Instalar

### Instalador de uma linha

Instale o mecanismo de inferência PrismMLX, Python 3.12 e seu tempo de execução
dependências:

```sh
curl -fsSL https://github.com/tudor-22/PrismMLX/raw/refs/heads/main/install.sh | sh
```

O instalador cria `~/.prismmlx`, vincula `prism-mlx` a `~/.local/bin` e
adiciona esse diretório ao arquivo de inicialização do shell. Abra um novo terminal e use o
Comando `prism-mlx`.

### Instalação de desenvolvimento manual

```sh
git clone https://github.com/tudor-22/PrismMLX.git
cd PrismMLX
python3.12 -m venv .venv
.venv/bin/pip install -e .
```

PrismMLX atualmente requer macOS em Apple silicon e Python 3.12.

### Modelos otimizados

Selecione um modelo para expandir o comando de serviço recomendado.

<details>
<summary><b>Qwen3.5 0.8B — drafter MTP nativo</b></summary>

No Apple A18 Pro, o PrismMLX serve o checkpoint Qwen3.5-0.8B de 4 bits com projeções Qwen MLP fundidas e leitura greedy quantizada que processa apenas estados ocultos:

```sh
prism-mlx serve mlx-community/Qwen3.5-0.8B-4bit \
  --revision da28692b5f139cb0ec58a356b437486b7dac7462 \
  --served-model-name qwen3.5-0.8b \
  --max-model-len 4096 \
  --api-key local
```

O checkpoint mlx-community não inclui tensores MTP. No A18 Pro, o PrismMLX baixa automaticamente a cabeça oficial fixada de 39 MiB em `guru87/Qwen3.5-0.8B-MTP` e usa o loop MTP com KV compartilhada do mlx-vlm com blocos de verificação de dois tokens (uma proposta e um token de bônus). Blocos mais longos adicionam mais trabalho do drafter do que recuperam em respostas variadas. Use `--qwen-mtp-model` para uma cabeça local ou de outro Hub, ou `--no-qwen-mtp` para forçar a decodificação apenas com o modelo alvo.

</details>

<details>
<summary><b>LFM3 1.7B — drafter DFlash e perfil A18 otimizado</b></summary>

No Apple A18 Pro, este perfil ativa convoluções compiladas, atenção fundida, especulação adaptativa por busca, rascunho DFlash seletivo, posições rotativas em cache e pesos fixados na memória. O drafter DFlash fixado é baixado automaticamente:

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
## Início rápido

Sirva qualquer ponto de verificação LFM3 MLX compatível de Hugging Face ou local
diretório. Este exemplo fixa o ponto de verificação publicado usado durante o projeto
avaliação de qualidade:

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

Esta é a configuração de alta velocidade usada nas medições de decodificação especulativa. Quando `--draft-model` é um ID de repositório do Hugging Face, o PrismMLX baixa o drafter durante a inicialização e o carrega junto com o modelo alvo. Inicializações posteriores reutilizam o cache do Hugging Face. `--draft-model` também aceita um diretório local, e `--draft-revision` fixa um branch, tag ou commit do Hub independentemente do checkpoint alvo.

No chat interativo, a conversa comum permanece no decodificador alvo com pipeline e passa à verificação por busca somente depois que uma continuação repetida aparece. Prompts de implementação, aritmética/raciocínio, comparação de dados e saída estruturada previsível podem usar o drafter DFlash. Seus pesos de contexto e atenção são convertidos para armazenamento affine de 8 bits no carregamento, as projeções MLP usam armazenamento de 4 bits e o modelo alvo usa uma leitura greedy fundida do vocabulário durante a verificação especulativa. Essas alterações favorecem a latência interativa e não mudam retroativamente a configuração de benchmark publicada.

O chat com vários turnos também mantém um slot ativo de cache do alvo na memória. Quando a próxima conversa renderizada começa com a sequência de tokens armazenada, o PrismMLX pré-preenche apenas o novo sufixo e informa a reutilização por meio de `cached_tokens` e `new_prefill_tokens`. Isso reduz o tempo até o primeiro token em conversas já iniciadas; o cache não é mantido entre reinicializações do servidor.

Ao servir, o PrismMLX Chat também é iniciado em <http://127.0.0.1:9134>. A interface incluída usa automaticamente o modelo servido, transmite respostas, inclui um controle para ativar ou desativar o Thinking em checkpoints cujo modelo de chat aceita `enable_thinking` e mostra a velocidade de decodificação abaixo de cada resposta do assistente. A interface escuta apenas a máquina local e usa como proxy a chave de API do servidor de modelos. Use `--no-webui` para desativá-la.

A inicialização relata o progresso à medida que cada estágio é concluído:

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

O carregamento do modelo inclui uma barra de progresso no terminal:

```text
Loading PrismMLX: 100%|████████████████████████| ready
```

Durante a veiculação, PrismMLX relata o estado da solicitação ativa e o mecanismo medido
taxa de transferência a cada 10 segundos:

```text
INFO 12-13 11:52:01 [loggers.py] Engine 000: Avg prompt throughput: 12.4 tokens/s, Avg generation throughput: 38.1 tokens/s, Running: 1 reqs, Waiting: 0 reqs, Context: 80/4096 tokens, Output budget: 128, MLX memory: 0.92 GiB (peak 0.96 GiB)
```

Defina `PRISMMLX_LOG_INTERVAL` para alterar o intervalo em segundos.

O servidor atual executa um trabalhador e uma sequência por vez:
`--max-num-seqs 1`. Sua interface de atendimento é intencionalmente focada e expõe
apenas opções implementadas pelo tempo de execução PrismMLX.

99100000074</a>
<a id="use-the-api"></a>
## Use a API
O valor da solicitação `model` deve corresponder exatamente ao `--served-model-name` do servidor. Com o início rápido acima, use `prismmlx/lfm3`. Se o servidor retornar `unknown model`, compare essas duas strings primeiro.


Liste o modelo atendido:

```sh
curl http://127.0.0.1:8000/v1/models \
  -H "Authorization: Bearer local"
```

Crie uma conclusão de bate-papo com instruções:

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

Para streaming, defina `"stream": true` e consuma os eventos enviados pelo servidor. O
stream termina com `data: [DONE]` e fecha a conexão:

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

O mesmo endpoint de chat funciona com um cliente compatível com OpenAI:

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

`/v1/completions` permanece disponível para continuação de texto bruto. Usar
`/v1/chat/completions` para perguntas e tarefas de acompanhamento de instruções.

As verificações de integridade não exigem autenticação:

```sh
curl http://127.0.0.1:8000/health
```

99100000076</a>
<a id="serving-options"></a>
## Opções de exibição

`prism-mlx serve` expõe as seguintes opções:

| Bandeira | Finalidade |
|---|---|
| `model` | Diretório local MLX ou ID do repositório Hugging Face |
| `--revision` | Hugging Face branch, tag ou commit |
| `--host`, `--port` | Endereço de ligação e porta HTTP |
| `--api-key` | Autenticação ao portador ou `x-api-key` para rotas `/v1` |
| `--served-model-name` | Identificador do modelo retornado por `/v1/models` |
| `--max-model-len` | Limite de contexto, limitado pela configuração do ponto de verificação |
| `--max-num-seqs` | Solicitar simultaneidade; atualmente limitado a `1` |
| `--draft-model` | Drafter DFlash do LFM3: diretório local ou ID de repositório do Hugging Face |
| `--draft-revision` | Branch, tag ou commit do Hugging Face para `--draft-model` |
| `--no-speculation` | Desativar pesquisa e especulação DFlash |
| `--prefill-chunk` | Tokens de prompt processados ​​por bloco de pré-preenchimento |
| `--pipeline` / `--no-pipeline` | Habilitar ou desabilitar pipeline de host de um token |
| `--compile-conv` | Compilar LFM3 blocos de convolução |
| `--optimized-attention` | Projeções de atenção curta suportadas por fusível |
| `--upstream-long` | Use geração upstream para prompts longos LFM3 |
| `--qwen-mtp` / `--no-qwen-mtp` | Ativar ou desativar o MTP nativo do Qwen3.5 (automático no A18 Pro) |
| `--qwen-mtp-model` | Diretório local da cabeça MTP ou ID de repositório do Hugging Face |
| `--table-rope` / `--no-table-rope` | Cache comum LFM3 posições rotativas |
| `--wire-weights` / `--no-wire-weights` | Mantenha os pesos dos residentes conectados |
| `--stream-interval` | Tokens agrupados em cada pedaço transmitido |
| `--no-webui` | Não iniciar a interface de chat local |

Uma chave de API é necessária ao vincular a um endereço sem loopback.

Em um Apple A18 Pro, `--compile-conv` e `--optimized-attention` são ativados por padrão. Use suas formas `--no-...` para substituir o perfil de hardware.

Defina `PRISMMLX_WEB_PORT` para substituir a porta padrão da interface web quando `9134` já estiver em uso.

A CLI também expõe a geração bruta:

```sh
.venv/bin/prism-mlx generate tudor-iustin22/LFM3-1.7B-PrismMLX \
  --revision 4ac130b4d7f7f4e0d1bf2d96730d742c262453d9 \
  "Explain quicksort." \
  --max-tokens 128 \
  --fuse-ffn \
  --table-rope
```

99100000078</a>
<a id="models"></a>
## Modelos

| Família modelo | Geração de texto | Especulação de pesquisa | Neural DFlash | Verificação especializada |
|---|---:|---:|---:|---:|
| LFM3 MLX texto | Sim | Sim | Sim | LFM3 convolução e trajetórias rotativas |
| LFM3 Omni | Caminho do texto | Não avaliado | Não | Componentes de texto fundidos |
| Texto denso Qwen3.5 | Sim | Não conectado | Não | Verificador MTP exato adaptativo |
| Texto denso / MoE Qwen4 | Sim | Não | Não | Decodificação de alvo genérico |
| Texto Gemma4 | Sim | Não | Não | Caminho de geração a montante |

O suporte do modelo ainda depende dos adaptadores `mlx-vlm` instalados e do
layout do tensor do ponto de verificação. PrismMLX valida seus próprios pacotes com versão antes
carregando-os:

```sh
BUNDLE="/path/to/versioned-bundle"
.venv/bin/python quantization/verify_bundle.py "$BUNDLE"
```

99100000080</a>
<a id="performance"></a>
## Desempenho

Todos os resultados abaixo usam uma memória unificada **Apple A18 Pro, 8 GiB** e 96 tokens
gerações máximas e cinco pares de ordem de motor rotacionados. Estes são máximos
taxas de decodificação observadas de 50 solicitações medidas por mecanismo. A corrida retida
começou em 12 de dezembro de 2026 às 23:34:23 GMT e terminou às 23:42:46 GMT.

### Taxa de transferência de decodificação

| Motor | Taxa máxima de descodificação registada | PrismMLX aceleração |
|---|---:|---:|
| **PrismMLX** | **199,43 tokens/s** | **1,00×** |
| oMLX | 48,36 tokens/s | 4,12× |
| Ollama | 26,88 tokens/s | 7,42× |

O benchmark mede a taxa de decodificação, não a correção da resposta. PrismMLX e oMLX
use o mesmo pacote LFM3 MLX-Q4 de 0,973 GB. Ollama usa um NVFP4 de 1,68 GB LFM3
pacote, de modo que é uma comparação da mesma família de modelos em vez de byte idêntico
quantização. Solicitações e resultados completos estão em
[`benchmarks/real-world-prism-final5-v4.jsonl`](benchmarks/real-world-prism-final5-v4.jsonl).

<a id="design"></a>
## Projeto

PrismMLX roteia cada solicitação em vez de aplicar um modo de decodificação globalmente:

1. Carregue e valide o pacote configurável do modelo local.
2. Aplique passes de fusão e compilação suportados.
3. Preencha previamente o prompt e escolha somente destino, pesquisa ou decodificação DFlash.
4. Verifique tokens especulativos com o modelo alvo.
5. Transmita tokens confirmados por meio da interface compatível com OpenAI.

O tempo de execução atual é deliberadamente de solicitação única: lote contínuo,
o agendamento multicliente e a reutilização persistente do cache de prefixo não são implementados.
Essas cargas de trabalho devem ser avaliadas separadamente, em vez de inferidas a partir do
resultados de fluxo único acima.

99100000084</a>
<a id="documentation"></a>
## Documentação

- [Arquitetura](ARCHITECTURE.md)
- [Metodologia de desempenho](PERFORMANCE.md)
- [Conjunto de benchmarks e resultados brutos](benchmarks/README.md)
- [Quantização e validação de pacote](quantization/README.md)
- [Contribuindo](CONTRIBUTING.md)
- [Política de segurança](SECURITY.md)
- [Licença Apache-2.0](LICENSE)

## Ativos da marca

- [Marca preta] (assets/brand/PrismMLX-wordmark-black-transparent.png)
- [Marca branca] (assets/brand/PrismMLX-wordmark-white-transparent.png)
