# Etapa 2 - Tradução de Legendas para PT-BR com Ollama

## Descrição

Esta etapa traduz legendas em SRT do idioma original para Português Brasileiro (PT-BR) usando o modelo **aya:8b** via Ollama, preservando termos técnicos definidos em um glossário.

## Funcionalidades

1. **Tradução com Ollama (aya:8b)**: Tradução de alta qualidade usando modelo local
2. **Preservação de Termos Técnicos**: Glossário personalizado para manter terminologia específica
3. **Preservação de Timestamps**: Mantém sincronização exata das legendas
4. **Tradução Segmento a Segmento**: Processa cada linha individualmente para melhor qualidade
5. **Barra de Progresso**: Acompanhamento visual em tempo real
6. **Logs Detalhados**: Registro completo de todas as operações

## Pré-requisitos

### 1. Ollama Instalado e Rodando

```bash
# Instalar Ollama (macOS)
curl -fsSL https://ollama.com/install.sh | sh

# Iniciar Ollama
ollama serve

# Em outro terminal, baixar o modelo aya:8b
ollama pull aya:8b
```

### 2. Verificar Instalação

```bash
# Verificar se Ollama está rodando
curl http://localhost:11434/api/tags

# Deve mostrar aya:8b na lista de modelos
```

### 3. Dependências Python

Já instaladas na Etapa 1:
```bash
python3 -m pip install -r requirements.txt
```

## Estrutura de Arquivos

```
translate/
├── etapa2_traducao.py       # Script principal da Etapa 2
├── glossary.txt             # Glossário de termos técnicos (852 termos)
├── output/
│   ├── audio_original.srt   # Legenda original (entrada)
│   └── legenda_ptbr.srt     # Legenda traduzida (saída)
└── logs/
    └── etapa2_*.log         # Logs de execução
```

## Como Usar

### Uso Básico

Após executar a Etapa 1, simplesmente execute:

```bash
python3 etapa2_traducao.py
```

### Uso com Parâmetros Personalizados

```bash
python3 etapa2_traducao.py \
  --input output/audio_original.srt \
  --output output/legenda_ptbr.srt \
  --glossary glossary.txt
```

### Parâmetros Disponíveis

| Parâmetro | Descrição | Padrão |
|-----------|-----------|--------|
| `--input` | Caminho do SRT original | `output/audio_original.srt` |
| `--output` | Caminho do SRT traduzido | `output/legenda_ptbr.srt` |
| `--glossary` | Caminho do glossário | `glossary.txt` |

## Glossário de Termos Técnicos

O arquivo `glossary.txt` contém 852 termos técnicos que **não devem ser traduzidos**, incluindo:

- **Kubernetes**: Pod, Deployment, Ingress, kubectl, Helm, etc.
- **Cloud**: AWS, GCP, Azure, Lambda, EC2, S3, etc.
- **DevOps**: Jenkins, GitLab CI, Terraform, Ansible, Docker, etc.
- **Observabilidade**: Prometheus, Grafana, Elasticsearch, Jaeger, etc.
- **Segurança**: DevSecOps, Vault, Zero Trust, mTLS, etc.

### Formato do Glossário

```
# CATEGORIA
Termo1
Termo2
Termo3 (sigla)

# Linhas vazias e comentários (iniciados com #) são ignorados
```

### Como Adicionar Termos

1. Abra `glossary.txt`
2. Adicione o termo técnico em uma nova linha
3. Use comentários `#` para organizar por categoria

Exemplo:
```
# MINHA CATEGORIA
NomeDoProjeto
FeatureFlag
APIEndpoint
```

## Exemplo de Saída

```
============================================================
ETAPA 2 - TRADUÇÃO PARA PT-BR (OLLAMA + aya:8b)
============================================================
[1/4] Carregando glossário de termos técnicos...
✓ Glossário carregado: 852 termos técnicos
✓ Ollama rodando | Modelo aya:8b disponível
✓ SRT carregado: 321 segmentos
[2/3] Traduzindo 321 segmentos...
Traduzindo: 100%|██████████| 321/321 [03:30<00:00,  1.52seg/s]
  Progresso: 50/321 segmentos (50 ok, 0 falhas)
  Progresso: 100/321 segmentos (100 ok, 0 falhas)
  ...
✓ Tradução concluída: 321 sucesso, 0 falhas
[3/3] Salvando legendas traduzidas...
✓ SRT traduzido salvo: output/legenda_ptbr.srt (21.83 KB)

============================================================
✅ ETAPA 2 CONCLUÍDA COM SUCESSO
============================================================
Legenda original: output/audio_original.srt
Legenda PT-BR: output/legenda_ptbr.srt
Termos técnicos preservados: 852
============================================================
```

## Comparação de Tradução

### Original (Inglês)
```
1
00:00:00,000 --> 00:00:02,880
Before I explain to you, could you explain to me briefly

2
00:00:02,880 --> 00:00:06,760
what's your main area of expertise?
```

### Traduzido (PT-BR)
```
1
00:00:00,000 --> 00:00:02,880
Antes de explicar para você, poderia explicar para mim brevemente?

2
00:00:02,880 --> 00:00:06,760
Qual é a sua principal área de especialização?
```

## Performance

### Velocidade de Tradução

| Modelo | Velocidade Média | Recomendado para |
|--------|------------------|------------------|
| aya:8b | 1.4-1.8 seg/segmento | **Produção** |
| aya:13b | 2.5-3.5 seg/segmento | Maior qualidade |
| aya:35b | 5.0-8.0 seg/segmento | Máxima qualidade |

### Exemplo de Tempo Total

- **Vídeo de 5 minutos**: ~120 segmentos → ~3 minutos de tradução
- **Vídeo de 13 minutos**: ~321 segmentos → ~8 minutos de tradução
- **Vídeo de 30 minutos**: ~750 segmentos → ~18 minutos de tradução

## Solução de Problemas

### Erro: "Ollama não está rodando"

```bash
# Inicie o Ollama
ollama serve
```

### Erro: "Modelo aya:8b não encontrado"

```bash
# Baixe o modelo
ollama pull aya:8b
```

### Tradução Muito Lenta

1. Verifique se Ollama está usando GPU:
   ```bash
   ollama list  # Verifica modelos disponíveis
   ```

2. Use modelo menor para teste rápido:
   - Edite `etapa2_traducao.py` linha 273
   - Troque `model="aya:8b"` por modelo menor (se disponível)

### Tradução com Qualidade Ruim

1. **Ajuste a temperatura**:
   ```python
   # Em etapa2_traducao.py, linha 167
   "temperature": 0.3,  # Valores menores = mais conservador
   ```

2. **Use modelo maior**:
   ```bash
   ollama pull aya:13b
   # Edite o script para usar aya:13b
   ```

### Termos Técnicos Sendo Traduzidos

1. Verifique se o termo está no `glossary.txt`
2. Adicione o termo exato como aparece no texto
3. Execute novamente a tradução

## Configurações Avançadas

### Personalizar Prompt de Tradução

Edite o método `construir_prompt()` em `etapa2_traducao.py:129`:

```python
prompt_base = f"""Você é um tradutor profissional...

INSTRUÇÕES ADICIONAIS:
- Use linguagem informal/formal (conforme necessário)
- Preserve gírias ou expressões idiomáticas
- Adapte referências culturais
"""
```

### Traduzir para Outro Idioma

1. Edite o prompt em `etapa2_traducao.py`
2. Troque "Português Brasileiro (PT-BR)" pelo idioma desejado
3. Ajuste o glossário conforme necessário

## Integração com Pipeline Completa

```bash
# Executar Etapa 1 + Etapa 2 em sequência
python3 etapa1_transcricao.py input/video.mp4 && \
python3 etapa2_traducao.py
```

## Próximos Passos

Após concluir a Etapa 2, você terá:
- ✅ Legenda original (inglês) em `.srt`
- ✅ Legenda traduzida (PT-BR) em `.srt`

**Próxima etapa**: Etapa 3 - Geração de Áudio Dublado com Piper TTS

## Qualidade da Tradução

O modelo **aya:8b** é especializado em multilinguagem e oferece:
- ✅ Suporte nativo a Português Brasileiro
- ✅ Tradução contextual (não palavra-por-palavra)
- ✅ Preservação de tom e intenção
- ✅ Adaptação cultural automática
- ✅ Alta velocidade de processamento

## Logs

Logs detalhados são salvos em `logs/etapa2_YYYYMMDD_HHMMSS.log` contendo:
- Timestamp de cada operação
- Progresso detalhado a cada 50 segmentos
- Erros e avisos com contexto
- Estatísticas finais

## Licença

Este projeto segue as especificações do CLAUDE.md para pipeline 100% local.
