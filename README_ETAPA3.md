# Etapa 3 - Síntese de Voz com Piper TTS

## Descrição

Esta etapa gera áudio dublado em Português Brasileiro usando **Piper TTS** (Text-to-Speech) 100% local. O processo lê as legendas traduzidas, sintetiza cada segmento em áudio, ajusta a duração para corresponder aos timestamps originais e concatena tudo em um único arquivo de áudio final.

## Funcionalidades

1. **Síntese de Voz Local com Piper TTS**: Geração de áudio PT-BR com alta qualidade e sem uso de APIs externas
2. **Ajuste Automático de Duração**: Time-stretching inteligente para sincronizar áudio com timestamps das legendas
3. **Processamento por Segmento**: Gera áudio individual para cada linha da legenda
4. **Concatenação Automática**: Une todos os segmentos em áudio contínuo
5. **Download Automático de Modelo**: Baixa automaticamente a voz PT-BR se não estiver disponível
6. **Barra de Progresso**: Acompanhamento visual em tempo real
7. **Logs Detalhados**: Registro completo de todas as operações

## Pré-requisitos

### 1. Piper TTS Instalado

```bash
# Instalar Piper TTS e dependências
python3 -m pip install piper-tts pathvalidate

# Verificar instalação
piper --help
```

### 2. FFmpeg (já instalado na Etapa 1)

```bash
# Verificar FFmpeg
ffmpeg -version
ffprobe -version
```

### 3. Modelo de Voz PT-BR

O script baixa automaticamente o modelo **pt_BR-faber-medium** na primeira execução. Caso queira baixar manualmente:

```bash
# Criar diretório de modelos
mkdir -p models

# Baixar modelo PT-BR (Faber - Medium quality)
curl -L -o models/pt_BR-faber-medium.onnx \
  https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx

# Baixar arquivo de configuração
curl -L -o models/pt_BR-faber-medium.onnx.json \
  https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx.json
```

### 4. Dependências Python

```bash
python3 -m pip install -r requirements.txt
```

## Estrutura de Arquivos

```
translate/
├── etapa3_tts.py              # Script principal da Etapa 3
├── models/
│   ├── pt_BR-faber-medium.onnx      # Modelo de voz (auto-download)
│   └── pt_BR-faber-medium.onnx.json # Config do modelo
├── output/
│   └── legenda_ptbr.srt       # Legenda traduzida (entrada)
├── temp/
│   ├── segmentos_tts/         # Segmentos individuais de áudio
│   │   ├── seg_0001.wav
│   │   ├── seg_0002.wav
│   │   └── ...
│   └── audio_dublado_ptbr.wav # Áudio final concatenado (saída)
└── logs/
    └── etapa3_*.log           # Logs de execução
```

## Como Usar

### Uso Básico

Após executar as Etapas 1 e 2:

```bash
python3 etapa3_tts.py
```

### Uso com Parâmetros Personalizados

```bash
python3 etapa3_tts.py \
  --input output/legenda_ptbr.srt \
  --output temp/audio_dublado_ptbr.wav \
  --model models/pt_BR-faber-medium.onnx
```

### Parâmetros Disponíveis

| Parâmetro | Descrição | Padrão |
|-----------|-----------|--------|
| `--input` | Caminho do SRT traduzido | `output/legenda_ptbr.srt` |
| `--output` | Caminho do áudio dublado | `temp/audio_dublado_ptbr.wav` |
| `--model` | Caminho do modelo Piper TTS | `models/pt_BR-faber-medium.onnx` |

## Exemplo de Saída

```
============================================================
ETAPA 3 - SÍNTESE DE VOZ COM PIPER TTS
============================================================
Verificando dependências...
✓ ffmpeg instalado
✓ ffprobe instalado
✓ piper instalado
[1/4] Inicializando Piper TTS...
✓ Piper TTS instalado
✓ Modelo de voz disponível: models/pt_BR-faber-medium.onnx
✓ SRT carregado: 321 segmentos
[2/4] Gerando áudio TTS para 321 segmentos...
Sintetizando: 100%|██████████| 321/321 [05:30<00:00,  1.03s/seg]
  Progresso: 50/321 segmentos (50 ok, 0 falhas)
  Progresso: 100/321 segmentos (100 ok, 0 falhas)
  ...
✓ Síntese concluída: 321 sucesso, 0 falhas
[3/4] Concatenando 321 segmentos...
✓ Áudio concatenado: temp/audio_dublado_ptbr.wav (15.42 MB)

============================================================
✅ ETAPA 3 CONCLUÍDA COM SUCESSO
============================================================
Legenda traduzida: output/legenda_ptbr.srt
Áudio dublado: temp/audio_dublado_ptbr.wav
Total de segmentos: 321
============================================================
```

## Como Funciona

### 1. Leitura do SRT Traduzido

O script carrega o arquivo `.srt` com as legendas em PT-BR geradas na Etapa 2.

### 2. Síntese de Voz por Segmento

Para cada linha da legenda:
```bash
# Texto da legenda
texto="Qual é a sua principal área de especialização?"

# Gera áudio TTS
echo "$texto" | piper -m pt_BR-faber-medium.onnx -f seg_0001_raw.wav
```

### 3. Ajuste de Duração (Time-Stretching)

Cada segmento é ajustado para corresponder à duração do timestamp original:

```python
# Calcula duração alvo
timestamp_inicio = 00:02:880
timestamp_fim = 00:06:760
duracao_alvo = 3.88 segundos

# Ajusta velocidade do áudio com FFmpeg atempo
fator = duracao_atual / duracao_alvo
ffmpeg -i seg_0001_raw.wav -filter:a "atempo={fator}" seg_0001.wav
```

**Limitações do filtro `atempo`:**
- Mínimo: 0.5x (áudio 2x mais lento)
- Máximo: 2.0x (áudio 2x mais rápido)
- Para fatores fora dessa faixa, o script encadeia múltiplos filtros automaticamente

### 4. Concatenação dos Segmentos

Todos os segmentos ajustados são unidos em um único arquivo:

```bash
# FFmpeg concat protocol
ffmpeg -f concat -safe 0 -i concat_list.txt -c copy audio_dublado_ptbr.wav
```

## Modelos de Voz Disponíveis

### Vozes PT-BR (Português Brasileiro)

| Voz | Qualidade | Tamanho | Velocidade | Recomendado |
|-----|-----------|---------|------------|-------------|
| **faber-medium** | Média | ~63 MB | Rápida | ✅ **Produção** |
| faber-high | Alta | ~125 MB | Média | Melhor qualidade |
| edresson-low | Baixa | ~25 MB | Muito rápida | Testes rápidos |

### Como Trocar a Voz

1. Baixe outro modelo de https://huggingface.co/rhasspy/piper-voices
2. Salve em `models/`
3. Execute com parâmetro `--model`:

```bash
python3 etapa3_tts.py --model models/pt_BR-edresson-low.onnx
```

## Performance

### Velocidade de Síntese

| Modelo | Velocidade Média | Uso de Memória |
|--------|------------------|----------------|
| faber-medium | ~1.0 seg/segmento | ~200 MB |
| faber-high | ~1.8 seg/segmento | ~400 MB |
| edresson-low | ~0.5 seg/segmento | ~100 MB |

### Tempo Total (Exemplo)

**Vídeo de 13 minutos (321 segmentos):**
- Síntese TTS: ~5 minutos
- Ajuste de duração: ~2 minutos
- Concatenação: ~30 segundos
- **Total: ~7-8 minutos**

**Vídeo de 30 minutos (750 segmentos):**
- Síntese TTS: ~12 minutos
- Ajuste de duração: ~5 minutos
- Concatenação: ~1 minuto
- **Total: ~18-20 minutos**

## Solução de Problemas

### Erro: "piper: command not found"

```bash
# Instale Piper TTS e dependências
python3 -m pip install piper-tts pathvalidate
```

### Erro: "ModuleNotFoundError: No module named 'pathvalidate'"

```bash
# Instale a dependência faltante
python3 -m pip install pathvalidate
```

### Erro: "Modelo de voz não encontrado"

O script tenta baixar automaticamente. Se falhar:

```bash
# Baixe manualmente
mkdir -p models
cd models
curl -L -O https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx
curl -L -O https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx.json
```

### Áudio Muito Rápido ou Muito Lento

Isso acontece quando o ajuste de duração excede os limites do filtro `atempo` (0.5x - 2.0x).

**Solução 1: Aceitar limitação**
- O script já limita automaticamente entre 0.5x e 2.0x

**Solução 2: Adicionar pausas**
- Edite o SRT traduzido para incluir pausas entre frases longas

**Solução 3: Usar modelo mais rápido/lento**
- Alguns modelos de voz falam naturalmente mais rápido/devagar

### Áudio com Qualidade Ruim

1. **Use modelo de maior qualidade**:
   ```bash
   python3 etapa3_tts.py --model models/pt_BR-faber-high.onnx
   ```

2. **Verifique se o texto está correto**:
   - Revise `output/legenda_ptbr.srt`
   - Corrija erros de tradução se necessário

3. **Ajuste a tradução**:
   - Textos muito longos podem gerar áudio ruim
   - Quebre frases longas em segmentos menores

### Segmentos Falhando

Se muitos segmentos falham (mostrado nos logs):

```bash
✓ Síntese concluída: 250 sucesso, 71 falhas
```

**Causas comuns:**
1. Texto vazio ou com caracteres especiais
2. Timeout (texto muito longo)
3. Problemas no modelo de voz

**Solução:**
```bash
# Verifique os logs detalhados
tail -f logs/etapa3_*.log

# Filtre segmentos problemáticos
grep "Falha" logs/etapa3_*.log
```

## Configurações Avançadas

### Ajustar Timeout da Síntese

Para textos muito longos:

```python
# Em etapa3_tts.py, linha 94 (método sintetizar_texto)
timeout: int = 60  # Aumenta de 30 para 60 segundos
```

### Preservar Segmentos Intermediários

Por padrão, o script remove arquivos `_raw.wav` após ajuste. Para mantê-los:

```python
# Em etapa3_tts.py, linha 521
# Comente esta linha:
# audio_raw.unlink()
```

### Usar Outro Engine TTS

O código é modular. Para usar outro TTS (ex: Coqui TTS):

1. Crie nova classe `CoquiTTS` seguindo padrão de `PiperTTS`
2. Implemente método `sintetizar_texto()`
3. Substitua na função `executar_pipeline_etapa3()`

## Integração com Pipeline Completa

```bash
# Executar Etapas 1 + 2 + 3 em sequência
python3 etapa1_transcricao.py input/video.mp4 && \
python3 etapa2_traducao.py && \
python3 etapa3_tts.py
```

## Próximos Passos

Após concluir a Etapa 3, você terá:
- ✅ Legenda original (idioma fonte)
- ✅ Legenda traduzida (PT-BR)
- ✅ Áudio dublado em PT-BR

**Próxima etapa**: Etapa 4 - Mesclagem e Entrega Final

Na Etapa 4, o áudio dublado será combinado com o vídeo original, mantendo ambas as faixas de áudio (original + PT-BR) e embutindo as legendas.

## Qualidade do Áudio

### Modelo pt_BR-faber-medium

- ✅ Pronúncia natural em Português Brasileiro
- ✅ Entonação adequada para frases afirmativas e interrogativas
- ✅ Velocidade ajustável sem perda significativa de qualidade
- ✅ Suporte a textos técnicos e especializados
- ⚠️  Pode ter dificuldade com siglas longas ou nomes estrangeiros

### Comparação com Outras Vozes

| Voz | Naturalidade | Clareza | Velocidade |
|-----|--------------|---------|------------|
| faber-medium | 8/10 | 9/10 | Rápida |
| faber-high | 9/10 | 9/10 | Média |
| edresson-low | 6/10 | 7/10 | Muito rápida |

## Logs

Logs detalhados são salvos em `logs/etapa3_YYYYMMDD_HHMMSS.log` contendo:
- Timestamp de cada operação
- Progresso detalhado a cada 50 segmentos
- Erros de síntese com texto problemático
- Avisos de ajustes de duração extremos (fator > 1.5x ou < 0.66x)
- Estatísticas finais de sucesso/falhas

## Estrutura dos Segmentos

```
temp/segmentos_tts/
├── seg_0001_raw.wav    # Áudio TTS bruto (removido após ajuste)
├── seg_0001.wav        # Áudio ajustado
├── seg_0002.wav
├── ...
└── seg_0321.wav
```

Cada segmento contém:
- **Taxa de amostragem**: 22050 Hz (padrão Piper)
- **Formato**: WAV PCM 16-bit
- **Canais**: Mono (1 canal)

## Licença

Este projeto segue as especificações do CLAUDE.md para pipeline 100% local.

## Tecnologias

- [Piper TTS](https://github.com/rhasspy/piper) - Síntese de voz neural local
- [Rhasspy Voices](https://huggingface.co/rhasspy/piper-voices) - Modelos de voz multilingual
- [FFmpeg](https://ffmpeg.org/) - Processamento e manipulação de áudio
- [pysrt](https://github.com/byroot/pysrt) - Parser de arquivos SRT
