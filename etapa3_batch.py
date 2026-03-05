#!/usr/bin/env python3
"""
Etapa 3 (BATCH) - Síntese de Voz para Múltiplas Legendas

Processa todos os arquivos SRT traduzidos (recursivamente) e gera áudio dublado.

Suporta:
- Processamento recursivo de subdiretórios
- Busca automática por legendas traduzidas (*_ptbr.srt)
- Detecção de áudios já gerados (ignora se existir)
- Resumo consolidado ao final
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from etapa3_tts import (
    PiperTTS,
    AudioProcessor,
    SRTDubber,
    verificar_dependencias,
    setup_logging
)


# Configuração de logging
logger = setup_logging()


def encontrar_legendas_ptbr(diretorio: str, recursive: bool = True) -> List[Path]:
    """
    Encontra todos os arquivos SRT traduzidos em um diretório.

    Args:
        diretorio: Diretório raiz para buscar
        recursive: Se True, busca em subdiretórios

    Returns:
        Lista de caminhos de arquivos SRT traduzidos
    """
    diretorio_path = Path(diretorio)

    if not diretorio_path.exists():
        logger.error(f"❌ Diretório não encontrado: {diretorio}")
        return []

    if not diretorio_path.is_dir():
        logger.error(f"❌ O caminho não é um diretório: {diretorio}")
        return []

    legendas = []

    if recursive:
        # Busca recursiva por arquivos *_ptbr.srt
        pattern = "**/*_ptbr.srt"
    else:
        # Apenas diretório atual
        pattern = "*_ptbr.srt"

    # Busca arquivos traduzidos
    for arquivo in diretorio_path.glob(pattern):
        legendas.append(arquivo)

    # Ordena por nome
    legendas = sorted(set(legendas))

    logger.info(f"✓ Encontradas {len(legendas)} legendas traduzidas em {diretorio}")

    return legendas


def processar_dublagem(
    srt_path: Path,
    tts: PiperTTS,
    audio_processor: AudioProcessor
) -> Dict:
    """
    Processa uma única legenda para gerar áudio dublado.

    Args:
        srt_path: Caminho do arquivo SRT traduzido
        tts: Instância do PiperTTS
        audio_processor: Instância do AudioProcessor

    Returns:
        Dicionário com resultados do processamento
    """
    resultado = {
        "srt_ptbr": str(srt_path),
        "nome": srt_path.name,
        "sucesso": False,
        "erro": None,
        "audio_dublado": None,
        "segmentos": 0,
        "segmentos_sucesso": 0,
        "segmentos_falha": 0
    }

    try:
        logger.info("")
        logger.info("=" * 70)
        logger.info(f"PROCESSANDO: {srt_path.name}")
        logger.info("=" * 70)

        # Define estrutura de saída baseada no SRT
        # Ex: output/video1/video1_ptbr.srt -> temp/video1/audio_dublado_ptbr.wav
        video_dir = srt_path.parent.name
        temp_dir = Path("temp") / video_dir
        temp_dir.mkdir(parents=True, exist_ok=True)

        segmentos_dir = temp_dir / "segmentos_tts"
        segmentos_dir.mkdir(exist_ok=True)

        audio_output = temp_dir / "audio_dublado_ptbr.wav"

        # Verifica se já existe áudio dublado
        if audio_output.exists():
            logger.warning(f"⚠️  Áudio dublado já existe: {audio_output}")
            logger.info("   Pulando... (delete o arquivo para re-processar)")
            resultado["erro"] = "Áudio já existe"
            resultado["audio_dublado"] = str(audio_output)
            return resultado

        # Atualizar diretório de saída do TTS
        tts.output_dir = segmentos_dir

        # Processar dublagem
        dubber = SRTDubber(
            srt_input=str(srt_path),
            tts=tts,
            audio_processor=audio_processor,
            output_audio=str(audio_output)
        )

        if not dubber.carregar_srt():
            resultado["erro"] = "Falha ao carregar SRT"
            return resultado

        resultado["segmentos"] = len(dubber.legendas)

        audio_files = dubber.processar_segmentos()

        if not audio_files:
            resultado["erro"] = "Nenhum segmento de áudio foi processado"
            return resultado

        if not dubber.gerar_audio_final(audio_files):
            resultado["erro"] = "Falha ao gerar áudio final"
            return resultado

        resultado["audio_dublado"] = str(audio_output)
        resultado["segmentos_sucesso"] = len(audio_files)
        resultado["sucesso"] = True

        logger.info("")
        logger.info(f"✅ CONCLUÍDO: {srt_path.name}")
        logger.info(f"   Áudio: {audio_output}")

        return resultado

    except Exception as e:
        logger.error(f"❌ Erro ao processar {srt_path.name}: {e}")
        resultado["erro"] = str(e)
        return resultado


def gerar_relatorio(resultados: List[Dict], tempo_total: float) -> None:
    """Gera relatório consolidado do processamento em batch."""
    logger.info("")
    logger.info("=" * 70)
    logger.info("RELATÓRIO FINAL - DUBLAGEM EM BATCH")
    logger.info("=" * 70)
    logger.info("")

    total = len(resultados)
    sucessos = sum(1 for r in resultados if r["sucesso"])
    ja_existem = sum(1 for r in resultados if r.get("erro") == "Áudio já existe")
    falhas = total - sucessos - ja_existem

    logger.info(f"Total de legendas: {total}")
    logger.info(f"✅ Sucesso: {sucessos}")
    logger.info(f"⚠️  Já existiam: {ja_existem}")
    logger.info(f"❌ Falhas: {falhas}")
    logger.info(f"⏱️  Tempo total: {tempo_total/60:.1f} minutos")
    logger.info("")

    if sucessos > 0:
        logger.info("ÁUDIOS DUBLADOS COM SUCESSO:")
        logger.info("-" * 70)
        total_segmentos = 0
        for r in resultados:
            if r["sucesso"]:
                segmentos = r.get("segmentos", 0)
                total_segmentos += segmentos
                logger.info(f"✓ {r['nome']}")
                logger.info(f"  Segmentos: {segmentos}")
                logger.info(f"  Áudio: {r['audio_dublado']}")
                logger.info("")

        logger.info(f"📊 Total de segmentos processados: {total_segmentos}")

    if ja_existem > 0:
        logger.info("")
        logger.info("ÁUDIOS JÁ EXISTENTES (PULADOS):")
        logger.info("-" * 70)
        for r in resultados:
            if r.get("erro") == "Áudio já existe":
                logger.info(f"⊙ {r['nome']}")

    if falhas > 0:
        logger.info("")
        logger.info("LEGENDAS COM FALHA:")
        logger.info("-" * 70)
        for r in resultados:
            if not r["sucesso"] and r.get("erro") != "Áudio já existe":
                logger.info(f"✗ {r['nome']}")
                logger.info(f"  Erro: {r['erro']}")
                logger.info("")

    logger.info("=" * 70)

    # Estatísticas
    if sucessos > 0:
        logger.info(f"📊 Tempo médio por legenda: {tempo_total/total:.1f} segundos")
        logger.info("=" * 70)


def processar_batch(
    diretorio: str = "output",
    model_path: str = "models/pt_BR-faber-medium.onnx",
    recursive: bool = True,
    continuar_em_erro: bool = True
) -> bool:
    """
    Processa todas as legendas traduzidas em um diretório.

    Args:
        diretorio: Diretório contendo legendas traduzidas
        model_path: Caminho do modelo Piper TTS
        recursive: Se True, processa subdiretórios
        continuar_em_erro: Se True, continua mesmo após erro

    Returns:
        True se todos foram processados com sucesso
    """
    logger.info("=" * 70)
    logger.info("ETAPA 3 (BATCH) - DUBLAGEM DE MÚLTIPLAS LEGENDAS")
    logger.info("=" * 70)
    logger.info("")

    # Verificar dependências
    if not verificar_dependencias():
        logger.error("❌ Dependências faltando. Instale-as antes de continuar.")
        return False

    # Inicializar Piper TTS
    logger.info("[1/2] Inicializando Piper TTS...")
    tts = PiperTTS(model_path=model_path)

    if not tts.verificar_disponibilidade():
        logger.error("❌ Piper TTS não está disponível")
        return False

    # Encontrar legendas traduzidas
    logger.info(f"[2/2] Buscando legendas traduzidas em: {diretorio}")
    logger.info(f"Busca recursiva: {'Sim' if recursive else 'Não'}")
    logger.info("")

    legendas = encontrar_legendas_ptbr(diretorio, recursive)

    if not legendas:
        logger.error("❌ Nenhuma legenda traduzida encontrada (*_ptbr.srt)")
        return False

    logger.info(f"Legendas a processar:")
    for idx, legenda in enumerate(legendas, 1):
        # Mostra caminho relativo se possível
        try:
            rel_path = legenda.relative_to(Path.cwd())
        except ValueError:
            rel_path = legenda
        logger.info(f"  {idx}. {rel_path}")
    logger.info("")

    # Processar cada legenda
    audio_processor = AudioProcessor()
    inicio = datetime.now()
    resultados = []

    for idx, legenda in enumerate(legendas, 1):
        logger.info(f"[{idx}/{len(legendas)}] Processando: {legenda.name}")

        resultado = processar_dublagem(legenda, tts, audio_processor)
        resultados.append(resultado)

        if not resultado["sucesso"] and not continuar_em_erro:
            # Ignora erro "Áudio já existe"
            if resultado.get("erro") != "Áudio já existe":
                logger.error(f"❌ Parando processamento devido a erro em: {legenda.name}")
                break

    # Tempo total
    fim = datetime.now()
    tempo_total = (fim - inicio).total_seconds()

    # Gerar relatório
    gerar_relatorio(resultados, tempo_total)

    # Retorna True apenas se todos tiveram sucesso ou já existiam
    todos_ok = all(
        r["sucesso"] or r.get("erro") == "Áudio já existe"
        for r in resultados
    )
    return todos_ok


def main():
    """Ponto de entrada principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Etapa 3 (BATCH) - Dublagem de múltiplas legendas",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:

  # Processar todas as legendas traduzidas em output/ (recursivo)
  python3 etapa3_batch.py

  # Especificar diretório customizado
  python3 etapa3_batch.py --input /path/to/legendas

  # Processar apenas diretório atual (não recursivo)
  python3 etapa3_batch.py --no-recursive

  # Usar modelo de voz customizado
  python3 etapa3_batch.py --model models/pt_BR-faber-high.onnx

  # Parar ao primeiro erro
  python3 etapa3_batch.py --stop-on-error

Notas:
  - Busca apenas arquivos *_ptbr.srt
  - Ignora áudios já gerados (audio_dublado_ptbr.wav)
  - Para re-processar, delete o arquivo audio_dublado_ptbr.wav correspondente
        """
    )

    parser.add_argument(
        "--input",
        default="output",
        help="Diretório contendo legendas traduzidas (padrão: output)"
    )
    parser.add_argument(
        "--model",
        default="models/pt_BR-faber-medium.onnx",
        help="Caminho do modelo Piper TTS (padrão: models/pt_BR-faber-medium.onnx)"
    )
    parser.add_argument(
        "--no-recursive",
        action="store_true",
        help="Não processar subdiretórios"
    )
    parser.add_argument(
        "--stop-on-error",
        action="store_true",
        help="Parar processamento ao primeiro erro"
    )

    args = parser.parse_args()

    sucesso = processar_batch(
        diretorio=args.input,
        model_path=args.model,
        recursive=not args.no_recursive,
        continuar_em_erro=not args.stop_on_error
    )

    if sucesso:
        logger.info("✅ Todas as legendas foram dubladas com sucesso!")
        sys.exit(0)
    else:
        logger.error("⚠️  Algumas legendas falharam. Verifique o relatório acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
