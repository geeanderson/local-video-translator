# Local Video Translator

Pipeline completa de dublagem de vídeo 100% local, sem APIs externas pagas. Transcreve, traduz para Português Brasileiro e gera áudio dublado usando apenas ferramentas open-source.

## Características

- **100% Local**: Sem envio de dados para nuvem ou APIs pagas
- **Open Source**: Ferramentas gratuitas e de código aberto
- **Privacidade Total**: Todos os dados permanecem no seu computador
- **Alta Qualidade**: Whisper para transcrição, Ollama (aya:8b) para tradução
- **Preservação de Termos**: Glossário com 852 termos técnicos preservados

## Stack Tecnológica

| Função | Ferramenta | Versão |
|--------|-----------|--------|
| Extração de áudio | FFmpeg | 8.0+ |
| Transcrição (ASR) | OpenAI Whisper | latest |
| Tradução | Ollama (aya:8b) | latest |
| Síntese de voz | Piper TTS | latest |
| Orquestração | Python | 3.10+ |

## Pipeline

```
┌─────────────────┐
│  Vídeo Original │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────┐
│ ETAPA 1: Transcrição com Whisper       │
│ • Extração de áudio (WAV 16kHz mono)   │
│ • Transcrição automática                │
│ • Geração de SRT com timestamps        │
└────────┬────────────────────────────────┘
         │ audio_original.srt
         ▼
┌─────────────────────────────────────────┐
│ ETAPA 2: Tradução com Ollama (aya:8b)  │
│ • Carregamento de glossário (852 termos)│
│ • Tradução para PT-BR                   │
│ • Preservação de timestamps             │
└────────┬────────────────────────────────┘
         │ legenda_ptbr.srt
         ▼
┌─────────────────────────────────────────┐
│ ETAPA 3: Dublagem com Piper TTS        │
│ • Síntese de voz em PT-BR               │
│ • Ajuste de duração por segmento        │
│ • Concatenação de áudio                 │
└────────┬────────────────────────────────┘
         │ audio_dublado_ptbr.wav
         ▼
┌─────────────────────────────────────────┐
│ ETAPA 4: Mesclagem e Entrega Final     │
│ • Merge de vídeo + áudio dublado        │
│ • Embutir legendas PT-BR e original     │
│ • Manter áudio original como trilha 2   │
└────────┬────────────────────────────────┘
         │
         ▼
   video_final_dublado.mp4
```

## Instalação

### 1. Pré-requisitos

#### macOS
```bash
# FFmpeg
brew install ffmpeg

# Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Python 3.10+
brew install python@3.11
```

#### Ubuntu/Debian
```bash
# FFmpeg
sudo apt update && sudo apt install ffmpeg -y

# Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Python 3.10+
sudo apt install python3.11 python3.11-pip -y
```

### 2. Instalar Dependências Python

```bash
git clone https://github.com/geeanderson/local-video-translator.git
cd local-video-translator
python3 -m pip install -r requirements.txt
```

**Nota:** O modelo de voz PT-BR será baixado automaticamente na primeira execução da Etapa 3.

### 3. Configurar Ollama

```bash
# Iniciar Ollama
ollama serve

# Em outro terminal, baixar o modelo aya:8b
ollama pull aya:8b
```

### 4. Testar Instalação

**Teste Completo (Etapas 1-2):**
```bash
python3 testar_instalacao.py
```

**Teste Etapa 3 (Piper TTS):**
```bash
python3 testar_etapa3.py
```

Deve exibir:
```
✅ Python 3: OK
✅ FFmpeg: OK
✅ FFprobe: OK
✅ Whisper: OK
✅ Piper TTS: OK
✅ TODAS AS DEPENDÊNCIAS INSTALADAS CORRETAMENTE!
```

## Uso Rápido

### Etapa 1: Transcrição

**Vídeo único:**
```bash
# Coloque seu vídeo na pasta input/
cp seu_video.mp4 input/

# Execute a transcrição
python3 etapa1_transcricao.py input/seu_video.mp4
```

**Múltiplos vídeos (BATCH):**
```bash
# Processa todos os vídeos em um diretório (recursivo)
python3 etapa1_batch.py input/

# Ou especifique um diretório com subdiretórios
python3 etapa1_batch.py /path/to/videos
```

**Saída:**
- `temp/video_name/audio_original.wav` - Áudio extraído
- `output/video_name/video_name.srt` - Legenda com timestamps

### Etapa 2: Tradução

**Vídeo único:**
```bash
# Certifique-se de que Ollama está rodando
ollama serve

# Execute a tradução
python3 etapa2_traducao.py
```

**Múltiplas legendas (BATCH):**
```bash
# Traduz todos os arquivos .srt em output/ (recursivo)
python3 etapa2_batch.py

# Ou especifique um diretório customizado
python3 etapa2_batch.py --input /path/to/legendas
```

**Saída:**
- `output/video_name/video_name_ptbr.srt` - Legenda traduzida para PT-BR

### Etapa 3: Síntese de Voz

**Vídeo único:**
```bash
# Gerar áudio dublado em PT-BR
python3 etapa3_tts.py
```

**Múltiplas legendas (BATCH):**
```bash
# Gera áudio para todas as legendas traduzidas em output/ (recursivo)
python3 etapa3_batch.py

# Ou especifique um diretório customizado
python3 etapa3_batch.py --input /path/to/legendas
```

**Saída:**
- `temp/video_name/audio_dublado_ptbr.wav` - Áudio dublado completo

### Pipeline Completa (Etapas 1 + 2 + 3)

**Vídeo único:**
```bash
python3 etapa1_transcricao.py input/video.mp4 && \
python3 etapa2_traducao.py && \
python3 etapa3_tts.py
```

**Múltiplos vídeos (BATCH):**
```bash
# Processa todos os vídeos através das 3 etapas automaticamente
python3 pipeline_completa.py input/

# Com modelo Whisper maior
python3 pipeline_completa.py input/ --model large-v3-turbo
```

## Estrutura de Diretórios

```
local-video-translator/
├── README.md                 # Este arquivo
├── requirements.txt          # Dependências Python
├── .gitignore               # Arquivos ignorados pelo git
├── glossary.txt             # 852 termos técnicos preservados
│
├── etapa1_transcricao.py    # Script da Etapa 1 (vídeo único)
├── etapa2_traducao.py       # Script da Etapa 2 (vídeo único)
├── etapa3_tts.py            # Script da Etapa 3 (vídeo único)
├── etapa1_batch.py          # Etapa 1 para múltiplos vídeos
├── etapa2_batch.py          # Etapa 2 para múltiplas legendas
├── etapa3_batch.py          # Etapa 3 para múltiplas legendas
├── pipeline_completa.py     # Pipeline completa (batch)
├── diagnosticar_audio.py    # Diagnóstico de áudio dublado
├── testar_instalacao.py     # Validação de dependências (Etapas 1-2)
├── testar_etapa3.py         # Validação de dependências (Etapa 3)
│
├── README_ETAPA1.md         # Documentação detalhada Etapa 1
├── README_ETAPA2.md         # Documentação detalhada Etapa 2
├── README_ETAPA3.md         # Documentação detalhada Etapa 3
│
├── input/                   # Coloque seus vídeos aqui
├── temp/                    # Arquivos temporários (áudio)
│   ├── segmentos_tts/       # Segmentos de áudio TTS
│   └── audio_dublado_ptbr.wav
├── output/                  # Legendas geradas
├── models/                  # Modelos de voz Piper TTS
└── logs/                    # Logs de execução
```

## Glossário de Termos Técnicos

O arquivo `glossary.txt` contém **852 termos** que não são traduzidos, incluindo:

- **Kubernetes**: Pod, Deployment, Ingress, kubectl, Helm
- **Cloud**: AWS, GCP, Azure, Lambda, EC2, S3
- **DevOps**: Jenkins, GitLab CI, Terraform, Ansible, Docker
- **Observabilidade**: Prometheus, Grafana, Elasticsearch
- **Segurança**: DevSecOps, Vault, Zero Trust, mTLS

### Adicionar Novos Termos

Edite `glossary.txt` e adicione o termo em uma nova linha:

```
# MINHA CATEGORIA
MeuTermo
OutroTermo
API Gateway
```

## Performance

### Etapa 1 - Transcrição (Whisper)

| Vídeo | Modelo | Tempo Aprox. |
|-------|--------|-------------|
| 5 min | base | ~2 min |
| 13 min | base | ~4 min |
| 30 min | base | ~8 min |

### Etapa 2 - Tradução (Ollama aya:8b)

| Vídeo | Segmentos | Tempo Aprox. |
|-------|-----------|-------------|
| 5 min | ~120 | ~3 min |
| 13 min | ~321 | ~8 min |
| 30 min | ~750 | ~18 min |

**Velocidade média**: 1.4-1.8 seg/segmento

### Etapa 3 - Síntese de Voz (Piper TTS)

| Vídeo | Segmentos | Tempo Aprox. |
|-------|-----------|-------------|
| 5 min | ~120 | ~2 min |
| 13 min | ~321 | ~7 min |
| 30 min | ~750 | ~18 min |

**Velocidade média**: 1.0 seg/segmento (modelo faber-medium)

## Exemplos

### Vídeo de Teste (13 min)

**Entrada:**
- `input/pix.mp4` (61 MB, 1920x1080, 13:43 min)

**Saída:**
- 321 segmentos transcritos
- 321 segmentos traduzidos (100% sucesso)
- Tempo total: ~12 minutos

**Comparação:**

| Original (EN) | Traduzido (PT-BR) |
|---------------|-------------------|
| "Before I explain to you, could you explain to me briefly what's your main area of expertise?" | "Antes de explicar para você, poderia explicar para mim brevemente? Qual é a sua principal área de especialização?" |
| "That's what I know." | "Isso é o que eu sei." |
| "Okay, thank you anyway." | "Tudo bem, obrigado de qualquer maneira." |

## Processamento em Batch (Múltiplos Vídeos)

### Visão Geral

O projeto suporta processamento de múltiplos vídeos simultaneamente através de scripts batch dedicados:

- **`etapa1_batch.py`**: Transcreve múltiplos vídeos
- **`etapa2_batch.py`**: Traduz múltiplas legendas
- **`etapa3_batch.py`**: Gera áudio dublado para múltiplas legendas
- **`pipeline_completa.py`**: Executa as 3 etapas para múltiplos vídeos

### Estrutura de Saída

Ao processar múltiplos vídeos, a saída é organizada automaticamente:

```
output/
├── video1/
│   ├── video1.srt          # Legenda original
│   └── video1_ptbr.srt     # Legenda traduzida
├── video2/
│   ├── video2.srt
│   └── video2_ptbr.srt
└── video3/
    ├── video3.srt
    └── video3_ptbr.srt

temp/
├── video1/
│   ├── audio_original.wav
│   ├── audio_dublado_ptbr.wav
│   └── segmentos_tts/
├── video2/
│   └── ...
└── video3/
    └── ...
```

### Uso de etapa1_batch.py (Transcrição)

```bash
# Processar todos os vídeos em um diretório (recursivo)
python3 etapa1_batch.py /path/to/videos

# Apenas diretório atual (não recursivo)
python3 etapa1_batch.py /path/to/videos --no-recursive

# Usar modelo Whisper maior
python3 etapa1_batch.py /path/to/videos --model large-v3-turbo

# Parar ao primeiro erro
python3 etapa1_batch.py /path/to/videos --stop-on-error
```

**Formatos suportados:**
- .mp4, .mkv, .avi, .mov, .webm, .flv, .m4v, .mpeg, .mpg, .ts

### Uso de etapa2_batch.py (Tradução)

```bash
# Traduzir todas as legendas em output/ (recursivo)
python3 etapa2_batch.py

# Especificar diretório customizado
python3 etapa2_batch.py --input /path/to/legendas

# Usar glossário customizado
python3 etapa2_batch.py --glossary meu_glossario.txt

# Parar ao primeiro erro
python3 etapa2_batch.py --stop-on-error
```

**Nota:** Ignora legendas já traduzidas (*_ptbr.srt)

### Uso de etapa3_batch.py (Dublagem)

```bash
# Dublar todas as legendas traduzidas em output/ (recursivo)
python3 etapa3_batch.py

# Especificar diretório customizado
python3 etapa3_batch.py --input /path/to/legendas

# Usar modelo de voz customizado
python3 etapa3_batch.py --model models/pt_BR-faber-high.onnx

# Parar ao primeiro erro
python3 etapa3_batch.py --stop-on-error
```

**Nota:** Ignora áudios já gerados (audio_dublado_ptbr.wav)

### Uso de pipeline_completa.py

```bash
# Pipeline completa para todos os vídeos
python3 pipeline_completa.py /path/to/videos

# Com modelo Whisper maior
python3 pipeline_completa.py /path/to/videos --model large-v3-turbo

# Apenas diretório atual (não recursivo)
python3 pipeline_completa.py /path/to/videos --no-recursive
```

**Requisitos:**
- Ollama rodando (`ollama serve`)
- Modelo aya:8b disponível (`ollama pull aya:8b`)
- Piper TTS instalado

### Workflow com Scripts Batch Individuais

Se preferir executar cada etapa separadamente:

```bash
# 1. Transcrever todos os vídeos
python3 etapa1_batch.py input/

# 2. Traduzir todas as legendas geradas
python3 etapa2_batch.py

# 3. Gerar áudio dublado para todas as legendas traduzidas
python3 etapa3_batch.py
```

**Vantagens:**
- ✅ Mais controle sobre cada etapa
- ✅ Pode revisar/editar legendas entre etapas
- ✅ Reprocessar apenas etapas específicas
- ✅ Pausar e continuar entre etapas

### Exemplo de Saída

```
============================================================
PIPELINE COMPLETA (BATCH) - ETAPAS 1, 2 E 3
============================================================

Verificando dependências...
✓ Todas as dependências disponíveis

Vídeos a processar:
  1. input/aula1.mp4
  2. input/aula2.mp4
  3. input/subdir/aula3.mkv

============================================================
VÍDEO 1/3
============================================================
PIPELINE COMPLETA: aula1.mp4
...
✅ PIPELINE COMPLETA: aula1.mp4
   Legenda original: output/aula1/aula1.srt
   Legenda PT-BR: output/aula1/aula1_ptbr.srt
   Áudio dublado: temp/aula1/audio_dublado_ptbr.wav

============================================================
RELATÓRIO FINAL
============================================================

Total de vídeos: 3
✅ Pipeline completa: 3
❌ Falhas: 0
⏱️  Tempo total: 45.2 minutos

VÍDEOS PROCESSADOS COMPLETAMENTE:
✓ aula1.mp4
  Legenda PT-BR: output/aula1/aula1_ptbr.srt
  Áudio dublado: temp/aula1/audio_dublado_ptbr.wav
...
```

### Performance Batch

| Vídeos | Duração Total | Tempo Aprox. (Pipeline Completa) |
|--------|---------------|----------------------------------|
| 5 vídeos (5 min cada) | 25 min | ~35 minutos |
| 10 vídeos (10 min cada) | 100 min | ~2.5 horas |
| 20 vídeos (5 min cada) | 100 min | ~2 horas |

**Nota:** Tempo varia conforme hardware e modelos usados.

## Solução de Problemas

### Ollama não está rodando

```bash
# Inicie o Ollama
ollama serve
```

### Modelo aya:8b não encontrado

```bash
ollama pull aya:8b
```

### Erro de NumPy

```bash
python3 -m pip install "numpy<2"
```

### FFmpeg não encontrado

```bash
# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

## Contribuindo

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## Roadmap

- [x] Etapa 1: Transcrição com Whisper
- [x] Etapa 2: Tradução com Ollama (aya:8b)
- [x] Etapa 3: Síntese de voz com Piper TTS
- [ ] Etapa 4: Mesclagem e entrega final
- [ ] Interface web (Gradio/Streamlit)
- [ ] Suporte a múltiplos idiomas
- [ ] Seleção de vozes personalizadas
- [ ] Processamento em batch

## Licença

Este projeto é open-source e está disponível sob a licença MIT.

## Tecnologias

- [OpenAI Whisper](https://github.com/openai/whisper) - Transcrição de áudio
- [Ollama](https://ollama.com/) - Execução local de LLMs
- [aya:8b](https://ollama.com/library/aya) - Modelo multilingual da Cohere
- [FFmpeg](https://ffmpeg.org/) - Processamento de vídeo/áudio
- [Piper TTS](https://github.com/rhasspy/piper) - Síntese de voz
- [pysrt](https://github.com/byroot/pysrt) - Manipulação de SRT

## Autor

**Geanderson**
- GitHub: [@geeanderson](https://github.com/geeanderson)

## Agradecimentos

- OpenAI pela criação do Whisper
- Cohere pelo modelo aya multilingual
- Ollama por tornar LLMs locais acessíveis
- Comunidade open-source de TTS e processamento de vídeo

---

**Nota**: Este projeto não utiliza APIs externas pagas. Todos os dados são processados localmente, garantindo privacidade total.
