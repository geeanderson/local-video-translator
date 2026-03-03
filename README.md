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

### 3. Configurar Ollama

```bash
# Iniciar Ollama
ollama serve

# Em outro terminal, baixar o modelo aya:8b
ollama pull aya:8b
```

### 4. Testar Instalação

```bash
python3 testar_instalacao.py
```

Deve exibir:
```
✅ Python 3: OK
✅ FFmpeg: OK
✅ FFprobe: OK
✅ Whisper: OK
✅ TODAS AS DEPENDÊNCIAS INSTALADAS CORRETAMENTE!
```

## Uso Rápido

### Etapa 1: Transcrição

```bash
# Coloque seu vídeo na pasta input/
cp seu_video.mp4 input/

# Execute a transcrição
python3 etapa1_transcricao.py input/seu_video.mp4
```

**Saída:**
- `temp/audio_original.wav` - Áudio extraído
- `output/audio_original.srt` - Legenda com timestamps

### Etapa 2: Tradução

```bash
# Certifique-se de que Ollama está rodando
ollama serve

# Execute a tradução
python3 etapa2_traducao.py
```

**Saída:**
- `output/legenda_ptbr.srt` - Legenda traduzida para PT-BR

### Pipeline Completa (Etapa 1 + 2)

```bash
python3 etapa1_transcricao.py input/video.mp4 && \
python3 etapa2_traducao.py
```

## Estrutura de Diretórios

```
local-video-translator/
├── README.md                 # Este arquivo
├── requirements.txt          # Dependências Python
├── .gitignore               # Arquivos ignorados pelo git
├── glossary.txt             # 852 termos técnicos preservados
│
├── etapa1_transcricao.py    # Script da Etapa 1
├── etapa2_traducao.py       # Script da Etapa 2
├── testar_instalacao.py     # Validação de dependências
│
├── README_ETAPA1.md         # Documentação detalhada Etapa 1
├── README_ETAPA2.md         # Documentação detalhada Etapa 2
│
├── input/                   # Coloque seus vídeos aqui
├── temp/                    # Arquivos temporários (áudio)
├── output/                  # Legendas geradas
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
- [ ] Etapa 3: Síntese de voz com Piper TTS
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
