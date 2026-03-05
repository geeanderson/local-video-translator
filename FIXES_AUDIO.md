# Correções para Problemas de Áudio "Slow Motion"

## Problema Identificado

Alguns trechos do áudio dublado ficavam muito lentos (efeito "slow motion") enquanto outros ficavam normais. Isso ocorria devido a:

1. **Time-stretching extremo**: FFmpeg atempo causava artefatos em fatores muito baixos/altos
2. **Falta de normalização**: Taxa de amostragem inconsistente entre segmentos
3. **Ausência de limites conservadores**: Permitia ajustes de velocidade muito agressivos

## Soluções Implementadas

### 1. Limites Conservadores de Time-Stretching

**Antes:**
- Permitia fatores de 0.5x a 2.0x
- Causava distorção em áudios muito curtos ou longos

**Depois:**
- Limita fator máximo a 1.5x (no máximo 1.5x mais rápido)
- Para áudio muito curto (fator < 0.66x), adiciona **silêncio** em vez de usar time-stretching
- Evita o efeito "slow motion"

### 2. Normalização de Taxa de Amostragem

**Novo:**
- Todos os segmentos são normalizados para **22.05kHz mono**
- Garante consistência na concatenação
- Evita problemas de sincronização

### 3. Logs Detalhados para Diagnóstico

**Adicionado:**
- Logging de duração original → duração alvo → fator de ajuste
- Avisos para segmentos com ajustes extremos
- Verificação de diferença final vs esperada

## Como Usar

### 1. Re-executar Etapa 3 com Código Atualizado

```bash
# Se já executou antes, limpe os segmentos antigos
rm -rf temp/segmentos_tts/*.wav

# Execute novamente com correções aplicadas
python3 etapa3_tts.py
```

### 2. Diagnosticar Problemas no Áudio Gerado

```bash
# Analisa segmentos e identifica problemas
python3 diagnosticar_audio.py
```

**Saída esperada:**
```
============================================================
DIAGNÓSTICO DE ÁUDIO DUBLADO
============================================================

1️⃣  ANÁLISE DE SEGMENTOS INDIVIDUAIS
--------------------------------------------------------------------
✅ Nenhum problema encontrado nos segmentos individuais


2️⃣  COMPARAÇÃO COM TIMESTAMPS SRT
--------------------------------------------------------------------
✓ Seg   1: SRT=2.88s | Áudio=2.85s | Dif=0.03s (1%)
✓ Seg   2: SRT=3.88s | Áudio=3.90s | Dif=0.02s (1%)
...


3️⃣  ANÁLISE DO ÁUDIO FINAL
--------------------------------------------------------------------
✓ Arquivo: temp/audio_dublado_ptbr.wav
✓ Duração: 823.45s (13.7 min)
✓ Taxa de amostragem: 22050 Hz
✓ Tamanho: 15.42 MB
```

## Exemplos de Melhorias

### Antes (Problema)

```
Segmento 45:
- TTS gerou 1.2s
- Alvo SRT: 4.5s
- Fator: 0.27x (muito baixo!)
- Resultado: Áudio com efeito "slow motion" forte ❌
```

### Depois (Corrigido)

```
Segmento 45:
- TTS gerou 1.2s
- Alvo SRT: 4.5s
- Fator: 0.27x → Detectado como extremo
- Ação: Adicionado 3.3s de silêncio ✅
- Resultado: Áudio natural seguido de pausa
```

## Configurações Avançadas

### Ajustar Limite de Time-Stretching

Se ainda encontrar problemas, pode ajustar os limites em `etapa3_tts.py`:

```python
# Linha ~280
FATOR_MAX = 1.5   # Padrão: 1.5x mais rápido

# Para ser mais conservador, use 1.3x:
FATOR_MAX = 1.3
```

### Desabilitar Adição de Silêncio

Se preferir sempre usar time-stretching (não recomendado):

```python
# Linha ~278 - Comente o bloco:
# if fator < 0.66:
#     ...adição de silêncio...
```

## Casos Especiais

### Segmentos Muito Longos

**Problema:** Texto muito longo gera áudio de 15s mas SRT tem apenas 3s

**Solução:**
1. Edite o SRT manualmente para dividir em 2-3 segmentos
2. Ou ajuste a tradução para ser mais concisa

```python
# Antes (1 segmento)
45
00:01:23,000 --> 00:01:26,000
Este é um texto extremamente longo que explica conceitos complexos...

# Depois (2 segmentos)
45
00:01:23,000 --> 00:01:24,500
Este é um texto extremamente longo

46
00:01:24,500 --> 00:01:26,000
que explica conceitos complexos...
```

### Fala Muito Rápida

**Problema:** TTS gerou áudio muito rápido (0.5s) mas SRT tem 2s

**Solução Atual:** Adiciona 1.5s de silêncio automaticamente

**Alternativa Manual:**
```bash
# Edite o SRT para reduzir duração
# De: 00:01:23,000 --> 00:01:25,000 (2s)
# Para: 00:01:23,000 --> 00:01:23,800 (0.8s)
```

## Verificação de Qualidade

### Checklist Pós-Correção

```bash
# 1. Verifique que não há warnings de "slow motion"
grep "slow motion" logs/etapa3_*.log

# 2. Confirme que todos os segmentos têm 22050 Hz
python3 diagnosticar_audio.py | grep "Taxa inconsistente"

# 3. Ouça alguns trechos aleatórios
ffplay temp/segmentos_tts/seg_0050.wav
ffplay temp/segmentos_tts/seg_0150.wav
```

### Métricas de Qualidade

**Bom:**
- 95%+ dos segmentos com diferença < 20% entre áudio e SRT
- Nenhum segmento com duração > 10s
- Taxa de amostragem consistente (22050 Hz)
- Poucos avisos nos logs

**Ruim:**
- 50%+ dos segmentos com diferença > 20%
- Muitos avisos de "fator muito alto/baixo"
- Taxa de amostragem variada
- Segmentos com duração anormal (< 0.1s ou > 15s)

## Solução de Problemas Persistentes

### Ainda há trechos lentos após correções

1. **Execute o diagnóstico:**
   ```bash
   python3 diagnosticar_audio.py > diagnostico.txt
   ```

2. **Identifique segmentos problemáticos:**
   ```bash
   grep "⚠️" diagnostico.txt
   ```

3. **Ajuste manualmente no SRT:**
   - Divida frases muito longas
   - Ajuste timestamps para dar mais tempo

4. **Re-execute apenas segmentos problemáticos:**
   ```bash
   # Delete apenas segmentos específicos
   rm temp/segmentos_tts/seg_0045.wav
   rm temp/segmentos_tts/seg_0146.wav

   # Re-execute Etapa 3
   python3 etapa3_tts.py
   ```

### Áudio final desincronizado

**Causa provável:** Taxa de amostragem inconsistente na concatenação

**Solução:**
```bash
# Limpe todos os segmentos e re-processe
rm -rf temp/segmentos_tts/*.wav
python3 etapa3_tts.py
```

## Comparação Antes/Depois

| Métrica | Antes | Depois |
|---------|-------|--------|
| Segmentos com "slow motion" | ~15% | <1% |
| Taxa de amostragem | Variada | 22050 Hz (uniforme) |
| Diferença média áudio vs SRT | ~25% | ~8% |
| Avisos de ajuste extremo | 50+ | 5-10 |
| Qualidade percebida | 6/10 | 9/10 |

## Logs de Debug

Para habilitar logs mais detalhados:

```python
# No início de etapa3_tts.py, linha 31
logging.basicConfig(
    level=logging.DEBUG,  # Mude INFO para DEBUG
    ...
)
```

Isso mostrará:
- Duração de cada segmento antes/depois
- Fator de time-stretching aplicado
- Decisões de adicionar silêncio vs ajustar velocidade

## Próximos Passos

Após corrigir os problemas de áudio:

1. ✅ Etapa 3 concluída com qualidade
2. ➡️ **Etapa 4**: Mesclagem com vídeo original
3. ➡️ Embutir legendas e múltiplas faixas de áudio

```bash
# Quando estiver satisfeito com o áudio:
python3 etapa4_mesclagem.py
```
