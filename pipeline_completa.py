#!/usr/bin/env python3
"""
Pipeline Completa (BATCH) - Etapas 1, 2 e 3

Processa múltiplos vídeos automaticamente através de todas as etapas:
1. Transcrição com Whisper
2. Tradução com Ollama (aya:8b)
3. Síntese de voz com Piper TTS

Uso:
    python3 pipeline_completa.py /path/to/videos
"""

import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from etapa1_batch import encontrar_videos, setup_logging
from etapa1_transcricao import (
    VideoValidator,
    AudioExtractor,
    WhisperTranscriber,
    verificar_dependencias
)
from etapa2_traducao import (
    GlossarioTecnico,
    OllamaTranslator,
    SRTTranslator
)
from etapa3_tts import (
    PiperTTS,
    AudioProcessor,
    SRTDubber
)


logger = setup_logging()


def processar_video_completo(
    video_path: Path,
    output_base: str = "output",
    whisper_model: str = "base",
    piper_model: str = "models/pt_BR-faber-medium.onnx",
    glossario_path: str = "glossary.txt"
) -> Dict:
    """
    Processa um vídeo através das 3 etapas.

    Args:
        video_path: Caminho do vídeo
        output_base: Diretório base de saída
        whisper_model: Modelo Whisper
        piper_model: Modelo Piper TTS
        glossario_path: Caminho do glossário

    Returns:
        Dicionário com resultados
    """
    resultado = {
        "video": str(video_path),
        "nome": video_path.name,
        "sucesso_etapa1": False,
        "sucesso_etapa2": False,
        "sucesso_etapa3": False,
        "erro": None,
        "srt_original": None,
        "srt_ptbr": None,
        "audio_dublado": None
    }

    try:
        video_name = video_path.stem

        # Estrutura de diretórios
        output_dir = Path(output_base) / video_name
        temp_dir = Path("temp") / video_name
        output_dir.mkdir(parents=True, exist_ok=True)
        temp_dir.mkdir(parents=True, exist_ok=True)

        logger.info("")
        logger.info("=" * 70)
        logger.info(f"PIPELINE COMPLETA: {video_path.name}")
        logger.info("=" * 70)

        # ========================================
        # ETAPA 1: Transcrição
        # ========================================
        logger.info("")
        logger.info("[ETAPA 1/3] TRANSCRIÇÃO COM WHISPER")
        logger.info("-" * 70)

        audio_path = temp_dir / "audio_original.wav"

        # Validar vídeo
        if not VideoValidator.validar_arquivo(str(video_path)):
            resultado["erro"] = "Validação do vídeo falhou"
            return resultado

        metadados = VideoValidator.extrair_metadados(str(video_path))
        if not metadados:
            resultado["erro"] = "Não foi possível extrair metadados"
            return resultado

        # Extrair áudio
        if not AudioExtractor.extrair_audio(str(video_path), str(audio_path)):
            resultado["erro"] = "Falha ao extrair áudio"
            return resultado

        # Transcrever
        srt_original = WhisperTranscriber.transcrever(
            audio_path=str(audio_path),
            output_dir=str(output_dir),
            model=whisper_model,
            language="auto"
        )

        if not srt_original:
            resultado["erro"] = "Falha na transcrição"
            return resultado

        resultado["srt_original"] = srt_original
        resultado["sucesso_etapa1"] = True
        logger.info(f"✓ Etapa 1 concluída: {srt_original}")

        # ========================================
        # ETAPA 2: Tradução
        # ========================================
        logger.info("")
        logger.info("[ETAPA 2/3] TRADUÇÃO PARA PT-BR")
        logger.info("-" * 70)

        srt_ptbr = output_dir / f"{video_name}_ptbr.srt"

        # Carregar glossário
        glossario = GlossarioTecnico(glossario_path)

        # Inicializar tradutor
        translator = OllamaTranslator(model="aya:8b", glossario=glossario)

        if not translator.verificar_disponibilidade():
            resultado["erro"] = "Ollama não está disponível"
            return resultado

        # Traduzir
        srt_translator = SRTTranslator(
            translator=translator,
            srt_input=srt_original,
            srt_output=str(srt_ptbr)
        )

        if not srt_translator.carregar_srt():
            resultado["erro"] = "Falha ao carregar SRT"
            return resultado

        if not srt_translator.traduzir_legendas():
            resultado["erro"] = "Falha na tradução"
            return resultado

        if not srt_translator.salvar_srt():
            resultado["erro"] = "Falha ao salvar SRT traduzido"
            return resultado

        resultado["srt_ptbr"] = str(srt_ptbr)
        resultado["sucesso_etapa2"] = True
        logger.info(f"✓ Etapa 2 concluída: {srt_ptbr}")

        # ========================================
        # ETAPA 3: Síntese de Voz
        # ========================================
        logger.info("")
        logger.info("[ETAPA 3/3] SÍNTESE DE VOZ COM PIPER TTS")
        logger.info("-" * 70)

        audio_dublado = temp_dir / "audio_dublado_ptbr.wav"
        segmentos_dir = temp_dir / "segmentos_tts"
        segmentos_dir.mkdir(exist_ok=True)

        # Inicializar Piper TTS
        tts = PiperTTS(model_path=piper_model, output_dir=str(segmentos_dir))

        if not tts.verificar_disponibilidade():
            resultado["erro"] = "Piper TTS não está disponível"
            return resultado

        # Processar dublagem
        audio_processor = AudioProcessor()
        dubber = SRTDubber(
            srt_input=str(srt_ptbr),
            tts=tts,
            audio_processor=audio_processor,
            output_audio=str(audio_dublado)
        )

        if not dubber.carregar_srt():
            resultado["erro"] = "Falha ao carregar SRT traduzido"
            return resultado

        audio_files = dubber.processar_segmentos()

        if not audio_files:
            resultado["erro"] = "Nenhum segmento de áudio foi processado"
            return resultado

        if not dubber.gerar_audio_final(audio_files):
            resultado["erro"] = "Falha ao gerar áudio final"
            return resultado

        resultado["audio_dublado"] = str(audio_dublado)
        resultado["sucesso_etapa3"] = True
        logger.info(f"✓ Etapa 3 concluída: {audio_dublado}")

        # Sucesso completo
        logger.info("")
        logger.info("=" * 70)
        logger.info(f"✅ PIPELINE COMPLETA: {video_path.name}")
        logger.info("=" * 70)
        logger.info(f"   Legenda original: {srt_original}")
        logger.info(f"   Legenda PT-BR: {srt_ptbr}")
        logger.info(f"   Áudio dublado: {audio_dublado}")
        logger.info("=" * 70)

        return resultado

    except Exception as e:
        logger.error(f"❌ Erro ao processar {video_path.name}: {e}")
        resultado["erro"] = str(e)
        return resultado


def processar_batch_completo(
    diretorio: str,
    whisper_model: str = "base",
    recursive: bool = True
) -> bool:
    """
    Processa todos os vídeos de um diretório através da pipeline completa.

    Args:
        diretorio: Diretório contendo vídeos
        whisper_model: Modelo Whisper a usar
        recursive: Se True, processa subdiretórios

    Returns:
        True se todos foram processados com sucesso
    """
    logger.info("=" * 70)
    logger.info("PIPELINE COMPLETA (BATCH) - ETAPAS 1, 2 E 3")
    logger.info("=" * 70)
    logger.info("")

    # Verificar dependências
    logger.info("Verificando dependências...")
    if not verificar_dependencias():
        logger.error("❌ Dependências da Etapa 1 faltando")
        return False

    # Verificar Ollama
    translator_test = OllamaTranslator()
    if not translator_test.verificar_disponibilidade():
        logger.error("❌ Ollama não está disponível")
        logger.error("   Inicie com: ollama serve")
        return False

    # Verificar Piper
    tts_test = PiperTTS()
    if not tts_test.verificar_disponibilidade():
        logger.error("❌ Piper TTS não está disponível")
        return False

    logger.info("✓ Todas as dependências disponíveis")
    logger.info("")

    # Encontrar vídeos
    videos = encontrar_videos(diretorio, recursive)

    if not videos:
        logger.error("❌ Nenhum vídeo encontrado")
        return False

    logger.info(f"Vídeos a processar:")
    for idx, video in enumerate(videos, 1):
        try:
            rel_path = video.relative_to(Path.cwd())
        except ValueError:
            rel_path = video
        logger.info(f"  {idx}. {rel_path}")
    logger.info("")

    # Processar cada vídeo
    inicio = datetime.now()
    resultados = []

    for idx, video in enumerate(videos, 1):
        logger.info("")
        logger.info(f"{'='*70}")
        logger.info(f"VÍDEO {idx}/{len(videos)}")
        logger.info(f"{'='*70}")

        resultado = processar_video_completo(video, whisper_model=whisper_model)
        resultados.append(resultado)

    # Tempo total
    fim = datetime.now()
    tempo_total = (fim - inicio).total_seconds()

    # Relatório final
    logger.info("")
    logger.info("=" * 70)
    logger.info("RELATÓRIO FINAL")
    logger.info("=" * 70)
    logger.info("")

    total = len(resultados)
    completos = sum(1 for r in resultados if r["sucesso_etapa3"])
    etapa1_ok = sum(1 for r in resultados if r["sucesso_etapa1"])
    etapa2_ok = sum(1 for r in resultados if r["sucesso_etapa2"])

    logger.info(f"Total de vídeos: {total}")
    logger.info(f"✅ Pipeline completa: {completos}")
    logger.info(f"   Apenas Etapa 1: {etapa1_ok - etapa2_ok}")
    logger.info(f"   Até Etapa 2: {etapa2_ok - completos}")
    logger.info(f"❌ Falhas: {total - etapa1_ok}")
    logger.info(f"⏱️  Tempo total: {tempo_total/60:.1f} minutos")
    logger.info("")

    if completos > 0:
        logger.info("VÍDEOS PROCESSADOS COMPLETAMENTE:")
        logger.info("-" * 70)
        for r in resultados:
            if r["sucesso_etapa3"]:
                logger.info(f"✓ {r['nome']}")
                logger.info(f"  Legenda PT-BR: {r['srt_ptbr']}")
                logger.info(f"  Áudio dublado: {r['audio_dublado']}")
                logger.info("")

    logger.info("=" * 70)

    return completos == total


def main():
    """Ponto de entrada principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Pipeline completa (BATCH) - Etapas 1, 2 e 3",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:

  # Processar todos os vídeos em um diretório
  python3 pipeline_completa.py /path/to/videos

  # Usar modelo Whisper maior
  python3 pipeline_completa.py /path/to/videos --model large-v3-turbo

  # Processar apenas diretório atual (não recursivo)
  python3 pipeline_completa.py /path/to/videos --no-recursive

Requisitos:
  - Ollama deve estar rodando (ollama serve)
  - Modelo aya:8b deve estar disponível (ollama pull aya:8b)
  - Piper TTS deve estar instalado (pip install piper-tts pathvalidate)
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
        "--no-recursive",
        action="store_true",
        help="Não processar subdiretórios"
    )

    args = parser.parse_args()

    sucesso = processar_batch_completo(
        diretorio=args.diretorio,
        whisper_model=args.model,
        recursive=not args.no_recursive
    )

    if sucesso:
        logger.info("✅ Todos os vídeos foram processados completamente!")
        sys.exit(0)
    else:
        logger.error("⚠️  Alguns vídeos falharam. Verifique o relatório acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
