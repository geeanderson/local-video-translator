# Processamento em Batch - Múltiplos Vídeos

## Visão Geral

Este guia explica como processar múltiplos vídeos simultaneamente usando os scripts batch do projeto.

## Scripts Disponíveis

### 1. etapa1_batch.py

Transcreve múltiplos vídeos gerando legendas SRT.

**Uso básico:**
```bash
python3 etapa1_batch.py /path/to/videos
```

**Opções:**
```bash
# Apenas diretório atual (não recursivo)
python3 etapa1_batch.py /path/to/videos --no-recursive

# Usar modelo Whisper maior
python3 etapa1_batch.py /path/to/videos --model large-v3-turbo

# Parar ao primeiro erro
python3 etapa1_batch.py /path/to/videos --stop-on-error

# Especificar idioma
python3 etapa1_batch.py /path/to/videos --language en
```

### 2. pipeline_completa.py

Executa as 3 etapas (transcrição, tradução, TTS) para múltiplos vídeos.

**Uso básico:**
```bash
python3 pipeline_completa.py /path/to/videos
```

**Opções:**
```bash
# Apenas diretório atual (não recursivo)
python3 pipeline_completa.py /path/to/videos --no-recursive

# Usar modelo Whisper maior
python3 pipeline_completa.py /path/to/videos --model large-v3-turbo
```

## Organização de Arquivos

### Entrada

Organize seus vídeos em qualquer estrutura:

```
videos/
├── curso1/
│   ├── aula1.mp4
│   ├── aula2.mp4
│   └── aula3.mp4
├── curso2/
│   ├── modulo1/
│   │   ├── video1.mkv
│   │   └── video2.mkv
│   └── modulo2/
│       └── video3.avi
└── outros/
    └── apresentacao.mov
```

### Saída Gerada

O script organiza automaticamente as saídas por vídeo:

```
output/
├── aula1/
│   ├── aula1.srt              # Legenda original
│   └── aula1_ptbr.srt         # Legenda traduzida
├── aula2/
│   ├── aula2.srt
│   └── aula2_ptbr.srt
├── video1/
│   ├── video1.srt
│   └── video1_ptbr.srt
└── apresentacao/
    ├── apresentacao.srt
    └── apresentacao_ptbr.srt

temp/
├── aula1/
│   ├── audio_original.wav
│   ├── audio_dublado_ptbr.wav
│   └── segmentos_tts/
│       ├── seg_0001.wav
│       ├── seg_0002.wav
│       └── ...
└── aula2/
    └── ...
```

## Formatos Suportados

Os seguintes formatos de vídeo são automaticamente detectados:

- ✅ `.mp4` - MPEG-4 (mais comum)
- ✅ `.mkv` - Matroska
- ✅ `.avi` - Audio Video Interleave
- ✅ `.mov` - QuickTime
- ✅ `.webm` - WebM
- ✅ `.flv` - Flash Video
- ✅ `.m4v` - iTunes Video
- ✅ `.mpeg` / `.mpg` - MPEG

## Exemplos de Uso

### Exemplo 1: Processar Curso Completo

```bash
# Estrutura:
# cursos/python/
#   ├── 01-introducao.mp4
#   ├── 02-variaveis.mp4
#   └── 03-funcoes.mp4

# Apenas transcrever
python3 etapa1_batch.py cursos/python/

# Resultado:
# output/
#   ├── 01-introducao/01-introducao.srt
#   ├── 02-variaveis/02-variaveis.srt
#   └── 03-funcoes/03-funcoes.srt
```

### Exemplo 2: Pipeline Completa com Múltiplos Cursos

```bash
# Estrutura:
# treinamentos/
#   ├── docker/
#   │   ├── aula1.mp4
#   │   └── aula2.mp4
#   └── kubernetes/
#       ├── aula1.mp4
#       └── aula2.mp4

# Processar tudo (recursivo)
python3 pipeline_completa.py treinamentos/

# Resultado:
# output/
#   ├── aula1/ (docker)
#   │   ├── aula1.srt
#   │   └── aula1_ptbr.srt
#   ├── aula1/ (kubernetes) - ⚠️ CONFLITO!
#   │   └── ...
```

**⚠️ ATENÇÃO:** Vídeos com o mesmo nome em diretórios diferentes causarão sobrescrita!

**Solução:** Renomeie os vídeos antes:
```bash
# Renomear para evitar conflitos
mv treinamentos/docker/aula1.mp4 treinamentos/docker/docker-aula1.mp4
mv treinamentos/kubernetes/aula1.mp4 treinamentos/kubernetes/k8s-aula1.mp4
```

### Exemplo 3: Processar Apenas Novos Vídeos

```bash
# Estrutura:
# videos/
#   ├── video1.mp4  ✓ já processado
#   ├── video2.mp4  ✗ novo
#   └── video3.mp4  ✗ novo

# Verificar quais já foram processados
ls output/

# Mover vídeos já processados
mkdir videos/processados
mv videos/video1.mp4 videos/processados/

# Processar apenas novos
python3 pipeline_completa.py videos/
```

### Exemplo 4: Teste Rápido com Subset

```bash
# Para testar configurações, copie alguns vídeos para pasta temporária
mkdir test_batch
cp videos/video1.mp4 test_batch/
cp videos/video2.mp4 test_batch/

# Teste com modelo pequeno e rápido
python3 pipeline_completa.py test_batch/ --model tiny

# Se funcionar bem, processe todos com modelo maior
python3 pipeline_completa.py videos/ --model large-v3-turbo
```

## Relatório de Processamento

Ao final, o script gera um relatório detalhado:

```
============================================================
RELATÓRIO FINAL
============================================================

Total de vídeos: 10
✅ Pipeline completa: 8
   Apenas Etapa 1: 1
   Até Etapa 2: 1
❌ Falhas: 0
⏱️  Tempo total: 95.3 minutos

VÍDEOS PROCESSADOS COMPLETAMENTE:
--------------------------------------------------------------------
✓ aula1.mp4
  Legenda PT-BR: output/aula1/aula1_ptbr.srt
  Áudio dublado: temp/aula1/audio_dublado_ptbr.wav

✓ aula2.mp4
  Legenda PT-BR: output/aula2/aula2_ptbr.srt
  Áudio dublado: temp/aula2/audio_dublado_ptbr.wav

...

============================================================
```

## Performance e Tempo Estimado

### Etapa 1 (Transcrição)

| Vídeos | Duração Média | Modelo | Tempo Total |
|--------|---------------|--------|-------------|
| 5 | 5 min | tiny | ~3 min |
| 5 | 5 min | base | ~10 min |
| 5 | 5 min | large-v3-turbo | ~20 min |
| 10 | 10 min | base | ~40 min |
| 20 | 5 min | base | ~40 min |

### Pipeline Completa (3 Etapas)

| Vídeos | Duração Média | Tempo Total Aprox. |
|--------|---------------|--------------------|
| 5 | 5 min | ~35 min |
| 10 | 5 min | ~70 min |
| 10 | 10 min | ~2.5 horas |
| 20 | 5 min | ~2.5 horas |

**Fatores que afetam tempo:**
- Hardware (CPU, GPU, RAM)
- Modelo Whisper escolhido
- Qualidade do áudio original
- Comprimento das legendas

## Logs e Debugging

### Localização dos Logs

Logs são salvos em `logs/` com timestamp:

```
logs/
├── etapa1_20250303_143022.log
├── etapa2_20250303_145133.log
└── etapa3_20250303_151245.log
```

### Monitorar Progresso em Tempo Real

```bash
# Em outro terminal, monitore os logs
tail -f logs/etapa1_*.log

# Ou filtrar apenas sucessos
tail -f logs/etapa1_*.log | grep "✓"

# Ou apenas erros
tail -f logs/etapa1_*.log | grep "❌"
```

### Diagnosticar Problemas

```bash
# Verificar se há vídeos com falha
grep "❌" logs/etapa1_*.log

# Ver tempo de processamento de cada vídeo
grep "CONCLUÍDO" logs/etapa1_*.log

# Verificar erros de memória
grep "MemoryError" logs/*.log
```

## Solução de Problemas

### Problema: Script para no meio

**Causa:** Erro em um vídeo específico

**Solução:**
```bash
# Identificar vídeo problemático nos logs
grep "Erro ao processar" logs/etapa1_*.log

# Mover vídeo problemático temporariamente
mv videos/video_problema.mp4 videos/debug/

# Re-executar batch
python3 etapa1_batch.py videos/

# Processar vídeo problemático individualmente para debug
python3 etapa1_transcricao.py videos/debug/video_problema.mp4
```

### Problema: Memória insuficiente

**Causa:** Muitos vídeos ou vídeos muito grandes

**Solução:**
```bash
# Processar em lotes menores
python3 etapa1_batch.py videos/lote1/ --no-recursive
python3 etapa1_batch.py videos/lote2/ --no-recursive

# Ou usar modelo Whisper menor
python3 etapa1_batch.py videos/ --model tiny
```

### Problema: Ollama desconectando durante batch

**Causa:** Timeout ou sobrecarga do Ollama

**Solução:**
```bash
# Reiniciar Ollama antes do batch
pkill ollama
ollama serve &

# Ou processar etapas separadamente
python3 etapa1_batch.py videos/
# ... aguardar conclusão ...
# ... depois processar Etapa 2 manualmente para cada vídeo
```

### Problema: Vídeos com mesmo nome sobrescrevendo

**Causa:** Múltiplos vídeos com nomes idênticos em subdiretórios

**Solução:**
```bash
# Renomear com prefixo do diretório
cd videos
for dir in */; do
  cd "$dir"
  for file in *.mp4; do
    mv "$file" "${dir%/}-$file"
  done
  cd ..
done

# Ou usar script Python para renomear automaticamente
```

## Boas Práticas

### 1. Teste com Subset Primeiro

Sempre teste com 2-3 vídeos antes de processar lote grande:

```bash
mkdir test
cp videos/video1.mp4 test/
cp videos/video2.mp4 test/
python3 pipeline_completa.py test/ --model tiny
```

### 2. Use --no-recursive se Estrutura for Complexa

Se tiver muitos subdiretórios, processe por nível:

```bash
# Nível 1
python3 etapa1_batch.py videos/ --no-recursive

# Depois subdiretórios específicos
python3 etapa1_batch.py videos/curso1/
python3 etapa1_batch.py videos/curso2/
```

### 3. Monitore Espaço em Disco

Áudio WAV e segmentos TTS ocupam bastante espaço:

```bash
# Verificar espaço antes
df -h

# Limpar temp após cada batch
rm -rf temp/video_name/

# Ou configurar limpeza automática
```

### 4. Backup de Vídeos Originais

Sempre mantenha backup dos vídeos originais:

```bash
# Fazer backup antes de processar
cp -r videos/ videos_backup/

# Ou usar rsync
rsync -av videos/ backup/videos/
```

### 5. Paralelizar Etapas

Para múltiplos vídeos, processe etapas em paralelo quando possível:

```bash
# Terminal 1: Transcrição
python3 etapa1_batch.py videos/lote1/

# Terminal 2: Tradução dos já transcritos
for srt in output/*/video*.srt; do
  python3 etapa2_traducao.py --input "$srt"
done
```

## Automação

### Script Bash para Automação Completa

```bash
#!/bin/bash
# processar_videos.sh

VIDEO_DIR="$1"
MODEL="${2:-base}"

echo "Processando vídeos em: $VIDEO_DIR"
echo "Modelo Whisper: $MODEL"
echo ""

# Verificar Ollama
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
  echo "❌ Ollama não está rodando"
  echo "Iniciando Ollama..."
  ollama serve &
  sleep 5
fi

# Processar
python3 pipeline_completa.py "$VIDEO_DIR" --model "$MODEL"

# Verificar sucesso
if [ $? -eq 0 ]; then
  echo "✅ Processamento concluído!"

  # Limpar arquivos temporários (opcional)
  # rm -rf temp/
else
  echo "❌ Processamento falhou"
  exit 1
fi
```

**Uso:**
```bash
chmod +x processar_videos.sh
./processar_videos.sh /path/to/videos large-v3-turbo
```

## Próximos Passos

Após processar múltiplos vídeos:

1. ✅ Verificar qualidade das legendas geradas
2. ✅ Testar áudio dublado com `diagnosticar_audio.py`
3. ➡️ Etapa 4: Mesclar áudio dublado com vídeos (em desenvolvimento)
