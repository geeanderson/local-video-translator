#!/usr/bin/env python3
"""
Etapa 1 (BATCH) - Transcrição de Múltiplos Vídeos com Whisper

Processa todos os vídeos em um diretório (recursivamente) e gera legendas SRT.

Suporta:
- Processamento recursivo de subdiretórios
- Múltiplos formatos: .mp4, .mkv, .avi, .mov, .webm, .flv
- Organização automática de saídas por vídeo
- Resumo consolidado ao final
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from etapa1_transcricao import (
    VideoValidator,
    AudioExtractor,
    WhisperTranscriber,
    verificar_dependencias,
    setup_logging
)


# Configuração de logging
logger = setup_logging()


# Formatos de vídeo suportados
VIDEO_EXTENSIONS = ['.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv', '.m4v', '.mpeg', '.mpg', '.ts']


def encontrar_videos(diretorio: str, recursive: bool = True) -> List[Path]:
    """
    Encontra todos os arquivos de vídeo em um diretório.

    Args:
        diretorio: Diretório raiz para buscar
        recursive: Se True, busca em subdiretórios

    Returns:
        Lista de caminhos de arquivos de vídeo encontrados
    """
    diretorio_path = Path(diretorio)

    if not diretorio_path.exists():
        logger.error(f"❌ Diretório não encontrado: {diretorio}")
        return []

    if not diretorio_path.is_dir():
        logger.error(f"❌ O caminho não é um diretório: {diretorio}")
        return []

    videos = []

    if recursive:
        # Busca recursiva
        pattern = "**/*"
    else:
        # Apenas diretório atual
        pattern = "*"

    for ext in VIDEO_EXTENSIONS:
        videos.extend(diretorio_path.glob(f"{pattern}{ext}"))
        videos.extend(diretorio_path.glob(f"{pattern}{ext.upper()}"))

    # Ordena por nome
    videos = sorted(set(videos))

    logger.info(f"✓ Encontrados {len(videos)} arquivos de vídeo em {diretorio}")

    return videos


def criar_estrutura_saida(video_path: Path, base_output_dir: str = "output") -> Dict[str, Path]:
    """
    Cria estrutura de diretórios para saídas organizadas por vídeo.

    Args:
        video_path: Caminho do vídeo
        base_output_dir: Diretório base de saída

    Returns:
        Dicionário com caminhos de saída
    """
    # Nome do vídeo sem extensão
    video_name = video_path.stem

    # Cria subdiretório para este vídeo
    output_dir = Path(base_output_dir) / video_name
    temp_dir = Path("temp") / video_name

    output_dir.mkdir(parents=True, exist_ok=True)
    temp_dir.mkdir(parents=True, exist_ok=True)

    return {
        "output_dir": output_dir,
        "temp_dir": temp_dir,
        "audio_path": temp_dir / "audio_original.wav",
        "srt_path": output_dir / f"{video_name}.srt"
    }


def processar_video(
    video_path: Path,
    model: str = "base",
    language: str = "auto"
) -> Dict:
    """
    Processa um único vídeo.

    Args:
        video_path: Caminho do arquivo de vídeo
        model: Modelo Whisper a usar
        language: Idioma do áudio

    Returns:
        Dicionário com resultados do processamento
    """
    resultado = {
        "video": str(video_path),
        "nome": video_path.name,
        "sucesso": False,
        "erro": None,
        "metadados": None,
        "srt_path": None,
        "audio_path": None
    }

    try:
        logger.info("")
        logger.info("=" * 70)
        logger.info(f"PROCESSANDO: {video_path.name}")
        logger.info("=" * 70)

        # Cria estrutura de saída
        paths = criar_estrutura_saida(video_path)

        # [1/3] Validar e extrair metadados
        logger.info("[1/3] Validando vídeo e extraindo metadados...")

        if not VideoValidator.validar_arquivo(str(video_path)):
            resultado["erro"] = "Validação falhou"
            return resultado

        metadados = VideoValidator.extrair_metadados(str(video_path))
        if not metadados:
            resultado["erro"] = "Não foi possível extrair metadados"
            return resultado

        resultado["metadados"] = metadados

        # [2/3] Extrair áudio
        logger.info("[2/3] Extraindo áudio...")
        if not AudioExtractor.extrair_audio(str(video_path), str(paths["audio_path"])):
            resultado["erro"] = "Falha ao extrair áudio"
            return resultado

        resultado["audio_path"] = str(paths["audio_path"])

        # [3/3] Transcrever com Whisper
        logger.info(f"[3/3] Transcrevendo com Whisper (modelo: {model})...")
        srt_path = WhisperTranscriber.transcrever(
            audio_path=str(paths["audio_path"]),
            output_dir=str(paths["output_dir"]),
            model=model,
            language=language
        )

        if not srt_path:
            resultado["erro"] = "Falha na transcrição"
            return resultado

        resultado["srt_path"] = srt_path
        resultado["sucesso"] = True

        logger.info("")
        logger.info(f"✅ CONCLUÍDO: {video_path.name}")
        logger.info(f"   Legenda: {srt_path}")

        return resultado

    except Exception as e:
        logger.error(f"❌ Erro ao processar {video_path.name}: {e}")
        resultado["erro"] = str(e)
        return resultado


def gerar_relatorio(resultados: List[Dict], tempo_total: float) -> None:
    """Gera relatório consolidado do processamento em batch."""
    logger.info("")
    logger.info("=" * 70)
    logger.info("RELATÓRIO FINAL - PROCESSAMENTO EM BATCH")
    logger.info("=" * 70)
    logger.info("")

    total = len(resultados)
    sucessos = sum(1 for r in resultados if r["sucesso"])
    falhas = total - sucessos

    logger.info(f"Total de vídeos: {total}")
    logger.info(f"✅ Sucesso: {sucessos}")
    logger.info(f"❌ Falhas: {falhas}")
    logger.info(f"⏱️  Tempo total: {tempo_total/60:.1f} minutos")
    logger.info("")

    if sucessos > 0:
        logger.info("VÍDEOS PROCESSADOS COM SUCESSO:")
        logger.info("-" * 70)
        for r in resultados:
            if r["sucesso"]:
                duracao = r["metadados"].get("duracao_formatada", "N/A")
                logger.info(f"✓ {r['nome']}")
                logger.info(f"  Duração: {duracao}")
                logger.info(f"  Legenda: {r['srt_path']}")
                logger.info("")

    if falhas > 0:
        logger.info("VÍDEOS COM FALHA:")
        logger.info("-" * 70)
        for r in resultados:
            if not r["sucesso"]:
                logger.info(f"✗ {r['nome']}")
                logger.info(f"  Erro: {r['erro']}")
                logger.info("")

    logger.info("=" * 70)

    # Estatísticas
    if sucessos > 0:
        duracao_total = sum(
            r["metadados"].get("duracao_segundos", 0)
            for r in resultados if r["sucesso"]
        )
        logger.info(f"📊 Duração total processada: {duracao_total/60:.1f} minutos")
        logger.info(f"📊 Tempo médio por vídeo: {tempo_total/total:.1f} segundos")
        logger.info("=" * 70)


def processar_batch(
    diretorio: str,
    model: str = "base",
    language: str = "auto",
    recursive: bool = True,
    continuar_em_erro: bool = True
) -> bool:
    """
    Processa todos os vídeos em um diretório.

    Args:
        diretorio: Diretório contendo vídeos
        model: Modelo Whisper a usar
        language: Idioma do áudio
        recursive: Se True, processa subdiretórios
        continuar_em_erro: Se True, continua mesmo após erro

    Returns:
        True se todos foram processados com sucesso
    """
    logger.info("=" * 70)
    logger.info("ETAPA 1 (BATCH) - TRANSCRIÇÃO DE MÚLTIPLOS VÍDEOS")
    logger.info("=" * 70)
    logger.info("")

    # Verificar dependências
    if not verificar_dependencias():
        logger.error("❌ Dependências faltando. Instale-as antes de continuar.")
        return False

    # Encontrar vídeos
    logger.info(f"Buscando vídeos em: {diretorio}")
    logger.info(f"Busca recursiva: {'Sim' if recursive else 'Não'}")
    logger.info("")

    videos = encontrar_videos(diretorio, recursive)

    if not videos:
        logger.error("❌ Nenhum vídeo encontrado")
        return False

    logger.info(f"Vídeos a processar:")
    for idx, video in enumerate(videos, 1):
        # Mostra caminho relativo se possível
        try:
            rel_path = video.relative_to(Path.cwd())
        except ValueError:
            rel_path = video
        logger.info(f"  {idx}. {rel_path}")
    logger.info("")

    # Confirmar processamento
    logger.info(f"Modelo Whisper: {model}")
    logger.info(f"Idioma: {language}")
    logger.info("")

    # Processar cada vídeo
    inicio = datetime.now()
    resultados = []

    for idx, video in enumerate(videos, 1):
        logger.info(f"[{idx}/{len(videos)}] Processando: {video.name}")

        resultado = processar_video(video, model, language)
        resultados.append(resultado)

        if not resultado["sucesso"] and not continuar_em_erro:
            logger.error(f"❌ Parando processamento devido a erro em: {video.name}")
            break

    # Tempo total
    fim = datetime.now()
    tempo_total = (fim - inicio).total_seconds()

    # Gerar relatório
    gerar_relatorio(resultados, tempo_total)

    # Retorna True apenas se todos tiveram sucesso
    todos_sucesso = all(r["sucesso"] for r in resultados)
    return todos_sucesso


def main():
    """Ponto de entrada principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Etapa 1 (BATCH) - Transcrição de múltiplos vídeos",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:

  # Processar todos os vídeos em um diretório (recursivo)
  python3 etapa1_batch.py /path/to/videos

  # Processar apenas diretório atual (não recursivo)
  python3 etapa1_batch.py /path/to/videos --no-recursive

  # Usar modelo Whisper maior
  python3 etapa1_batch.py /path/to/videos --model large-v3-turbo

  # Parar ao primeiro erro
  python3 etapa1_batch.py /path/to/videos --stop-on-error

Formatos de vídeo suportados:
  .mp4, .mkv, .avi, .mov, .webm, .flv, .m4v, .mpeg, .mpg
        """
    )

    parser.add_argument(
        "diretorio",
        help="Diretório contendo vídeos para processar"
    )
    parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large", "large-v3-turbo"],
        help="Modelo Whisper a usar (padrão: base)"
    )
    parser.add_argument(
        "--language",
        default="auto",
        help="Idioma do áudio (padrão: auto - detecção automática)"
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
        diretorio=args.diretorio,
        model=args.model,
        language=args.language,
        recursive=not args.no_recursive,
        continuar_em_erro=not args.stop_on_error
    )

    if sucesso:
        logger.info("✅ Todos os vídeos foram processados com sucesso!")
        sys.exit(0)
    else:
        logger.error("⚠️  Alguns vídeos falharam. Verifique o relatório acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
