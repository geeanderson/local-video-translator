# Etapa 1 - Transcrição de Vídeo com Whisper

## Descrição

Esta etapa extrai o áudio de um vídeo e gera uma transcrição em formato SRT usando o Whisper da OpenAI.

## Funcionalidades

1. **Validação de Vídeo**: Verifica integridade e extrai metadados
2. **Extração de Áudio**: Converte áudio para formato WAV mono 16kHz (otimizado para Whisper)
3. **Transcrição**: Utiliza Whisper para gerar transcrição com timestamps
4. **Geração SRT**: Cria arquivo de legenda com sincronização precisa

## Pré-requisitos

### Dependências do Sistema

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg -y
```

### Dependências Python

```bash
pip install -r requirements.txt
```

Ou manualmente:
```bash
pip install openai-whisper pysrt requests
```

## Estrutura de Diretórios

```
translate/
├── etapa1_transcricao.py    # Script principal
├── input/                    # Coloque seus vídeos aqui
├── temp/                     # Arquivos temporários (áudio)
│   └── audio_original.wav
├── output/                   # Legendas geradas (.srt)
│   └── audio_original.srt
└── logs/                     # Logs de execução
    └── etapa1_YYYYMMDD_HHMMSS.log
```

## Como Usar

### 1. Coloque seu vídeo na pasta `input/`

```bash
cp /caminho/do/seu/video.mp4 input/
```

### 2. Execute o script

```bash
python etapa1_transcricao.py input/video.mp4
```

### 3. Verifique os resultados

- **Legenda original**: `output/audio_original.srt`
- **Áudio extraído**: `temp/audio_original.wav`
- **Logs detalhados**: `logs/etapa1_*.log`

## Modelos Whisper Disponíveis

O script usa o modelo `base` por padrão para testes rápidos. Você pode modificar no código:

| Modelo | Tamanho | Velocidade | Qualidade | Recomendado para |
|--------|---------|------------|-----------|------------------|
| `tiny` | 39M | Muito rápida | Baixa | Testes rápidos |
| `base` | 74M | Rápida | Razoável | Desenvolvimento |
| `small` | 244M | Moderada | Boa | Produção leve |
| `medium` | 769M | Lenta | Muito boa | Produção |
| `large` | 1550M | Muito lenta | Excelente | Máxima qualidade |
| `large-v3-turbo` | - | Otimizada | Excelente | **Recomendado** |

Para alterar o modelo, edite a linha em `etapa1_transcricao.py:326`:

```python
model="base",  # Trocar para "large-v3-turbo" para melhor qualidade
```

## Detecção Automática de Idioma

O Whisper detecta automaticamente o idioma do áudio. Para forçar um idioma específico:

```python
language="en"  # Inglês
language="pt"  # Português
language="es"  # Espanhol
```

## Exemplo de Saída

```
============================================================
ETAPA 1 - TRANSCRIÇÃO DE VÍDEO
============================================================
✓ Arquivo validado: input/video.mp4
✓ Metadados extraídos: video.mp4
  Duração: 00:05:23 | Resolução: 1920x1080 | Tamanho: 45.2 MB
[2/4] Extraindo áudio...
✓ Áudio extraído: temp/audio_original.wav (8.3 MB)
[3/4] Transcrevendo com Whisper (modelo: base)...
  Isso pode levar alguns minutos dependendo do tamanho do áudio...
✓ Transcrição concluída: output/audio_original.srt
  Total de segmentos: 156

============================================================
✅ ETAPA 1 CONCLUÍDA COM SUCESSO
============================================================
Vídeo original: video.mp4
Duração: 00:05:23
Áudio extraído: temp/audio_original.wav
Legenda original: output/audio_original.srt
============================================================
```

## Solução de Problemas

### Erro: "ffmpeg não encontrado"

```bash
# Instale o ffmpeg
brew install ffmpeg  # macOS
sudo apt install ffmpeg  # Linux
```

### Erro: "Whisper não encontrado"

```bash
pip install openai-whisper
```

### Erro: "CUDA out of memory" (GPU)

Use um modelo menor ou force CPU:

```bash
# Edite a função WhisperTranscriber.transcrever() e adicione:
cmd.extend(["--device", "cpu"])
```

### Transcrição muito lenta

- Use modelo `base` ou `small` para testes
- Use `large-v3-turbo` para melhor custo/benefício em produção
- Considere usar `faster-whisper` para aceleração

## Próximos Passos

Após concluir a Etapa 1, você terá:
- ✅ Legenda original em `.srt`
- ✅ Áudio extraído em `.wav`

**Próxima etapa**: Etapa 2 - Tradução com Ollama (aya:8b)

## Formato do Arquivo SRT

```srt
1
00:00:00,000 --> 00:00:03,120
Este é o primeiro segmento de legenda.

2
00:00:03,120 --> 00:00:06,890
E este é o segundo segmento.
```

## Logs

Todos os logs são salvos em `logs/etapa1_YYYYMMDD_HHMMSS.log` com:
- Timestamps de cada operação
- Mensagens de erro detalhadas
- Metadados do processamento

## Licença

Este projeto segue as especificações do CLAUDE.md para pipeline 100% local.
