#!/usr/bin/env python3
"""
Etapa 1 - Transcrição de Vídeo com Whisper

Pipeline:
1. Validação e leitura de metadados do vídeo
2. Extração de áudio em formato WAV mono 16kHz
3. Transcrição com Whisper (large-v3-turbo)
4. Geração de arquivo SRT com timestamps
"""

import os
import sys
import json
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional


# Configuração de logging
def setup_logging(log_dir: str = "logs") -> logging.Logger:
    """Configura sistema de logging com timestamps."""
    Path(log_dir).mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = Path(log_dir) / f"etapa1_{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )

    return logging.getLogger(__name__)


logger = setup_logging()


class VideoValidator:
    """Valida e extrai metadados de arquivos de vídeo."""

    @staticmethod
    def validar_arquivo(video_path: str) -> bool:
        """Verifica se o arquivo existe e é legível."""
        path = Path(video_path)

        if not path.exists():
            logger.error(f"❌ Arquivo não encontrado: {video_path}")
            return False

        if not path.is_file():
            logger.error(f"❌ O caminho não é um arquivo: {video_path}")
            return False

        if path.stat().st_size == 0:
            logger.error(f"❌ Arquivo vazio: {video_path}")
            return False

        logger.info(f"✓ Arquivo validado: {video_path}")
        return True

    @staticmethod
    def extrair_metadados(video_path: str) -> Optional[Dict]:
        """Extrai metadados do vídeo usando ffprobe."""
        try:
            cmd = [
                "ffprobe",
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                video_path
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            metadata = json.loads(result.stdout)

            # Extrai informações relevantes
            info = {
                "arquivo": Path(video_path).name,
                "caminho": video_path,
                "tamanho_mb": round(Path(video_path).stat().st_size / (1024 * 1024), 2),
            }

            # Informações do formato
            if "format" in metadata:
                fmt = metadata["format"]
                info["formato"] = fmt.get("format_name", "desconhecido")
                info["duracao_segundos"] = float(fmt.get("duration", 0))
                info["duracao_formatada"] = VideoValidator._formatar_duracao(
                    info["duracao_segundos"]
                )

            # Informações dos streams de vídeo e áudio
            video_streams = [s for s in metadata.get("streams", []) if s["codec_type"] == "video"]
            audio_streams = [s for s in metadata.get("streams", []) if s["codec_type"] == "audio"]

            if video_streams:
                v = video_streams[0]
                info["video"] = {
                    "codec": v.get("codec_name", "desconhecido"),
                    "resolucao": f"{v.get('width', 0)}x{v.get('height', 0)}",
                    "fps": eval(v.get("r_frame_rate", "0/1"))
                }

            if audio_streams:
                a = audio_streams[0]
                info["audio"] = {
                    "codec": a.get("codec_name", "desconhecido"),
                    "sample_rate": a.get("sample_rate", "desconhecido"),
                    "canais": a.get("channels", 0),
                    "idioma": a.get("tags", {}).get("language", "auto")
                }

            logger.info(f"✓ Metadados extraídos: {info['arquivo']}")
            logger.info(f"  Duração: {info['duracao_formatada']} | "
                       f"Resolução: {info.get('video', {}).get('resolucao', 'N/A')} | "
                       f"Tamanho: {info['tamanho_mb']} MB")

            return info

        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao executar ffprobe: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"❌ Erro ao decodificar JSON do ffprobe: {e}")
            return None

    @staticmethod
    def _formatar_duracao(segundos: float) -> str:
        """Formata duração em segundos para HH:MM:SS."""
        horas = int(segundos // 3600)
        minutos = int((segundos % 3600) // 60)
        segs = int(segundos % 60)
        return f"{horas:02d}:{minutos:02d}:{segs:02d}"


class AudioExtractor:
    """Extrai áudio de vídeo em formato otimizado para Whisper."""

    @staticmethod
    def extrair_audio(video_path: str, output_path: str = "temp/audio_original.wav") -> bool:
        """
        Extrai áudio do vídeo em formato WAV mono 16kHz.

        Formato ideal para Whisper:
        - WAV PCM 16-bit
        - Mono (1 canal)
        - 16000 Hz sample rate
        """
        try:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)

            logger.info(f"[2/4] Extraindo áudio...")

            cmd = [
                "ffmpeg",
                "-i", video_path,
                "-vn",  # Sem vídeo
                "-acodec", "pcm_s16le",  # PCM 16-bit
                "-ar", "16000",  # 16kHz
                "-ac", "1",  # Mono
                output_path,
                "-y"  # Sobrescrever sem perguntar
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            if output_file.exists():
                tamanho_mb = round(output_file.stat().st_size / (1024 * 1024), 2)
                logger.info(f"✓ Áudio extraído: {output_path} ({tamanho_mb} MB)")
                return True
            else:
                logger.error(f"❌ Arquivo de áudio não foi criado")
                return False

        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao extrair áudio: {e}")
            logger.error(f"Stderr: {e.stderr}")
            return False


class WhisperTranscriber:
    """Transcreve áudio usando Whisper e gera arquivo SRT."""

    @staticmethod
    def verificar_whisper() -> bool:
        """Verifica se Whisper está instalado."""
        try:
            result = subprocess.run(
                ["python3", "-m", "whisper", "--help"],
                capture_output=True,
                text=True,
                check=True
            )
            logger.info("✓ Whisper instalado")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("❌ Whisper não encontrado. Instale com: pip install openai-whisper")
            return False

    @staticmethod
    def transcrever(
        audio_path: str,
        output_dir: str = "output",
        model: str = "large-v3-turbo",
        language: str = "auto"
    ) -> Optional[str]:
        """
        Transcreve áudio usando Whisper e gera arquivo SRT.

        Args:
            audio_path: Caminho do arquivo de áudio WAV
            output_dir: Diretório para salvar a transcrição
            model: Modelo Whisper (tiny, base, small, medium, large, large-v3-turbo)
            language: Idioma do áudio ('auto' para detecção automática)

        Returns:
            Caminho do arquivo SRT gerado ou None em caso de erro
        """
        try:
            Path(output_dir).mkdir(parents=True, exist_ok=True)

            logger.info(f"[3/4] Transcrevendo com Whisper (modelo: {model})...")
            logger.info(f"  Isso pode levar alguns minutos dependendo do tamanho do áudio...")

            cmd = [
                "python3", "-m", "whisper",
                audio_path,
                "--model", model,
                "--output_format", "srt",
                "--output_dir", output_dir,
            ]

            # Adiciona idioma se não for auto-detecção
            if language != "auto":
                cmd.extend(["--language", language])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            # Whisper salva o arquivo com o mesmo nome do áudio, mas extensão .srt
            audio_name = Path(audio_path).stem
            srt_path = Path(output_dir) / f"{audio_name}.srt"

            if srt_path.exists():
                # Contar número de segmentos
                with open(srt_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    num_segmentos = content.count('\n\n')

                logger.info(f"✓ Transcrição concluída: {srt_path}")
                logger.info(f"  Total de segmentos: {num_segmentos}")
                return str(srt_path)
            else:
                logger.error(f"❌ Arquivo SRT não foi criado")
                return None

        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao transcrever com Whisper: {e}")
            logger.error(f"Stderr: {e.stderr}")
            return None


def verificar_dependencias() -> bool:
    """Verifica se todas as dependências estão instaladas."""
    logger.info("Verificando dependências...")

    dependencias = {
        "ffmpeg": ["ffmpeg", "-version"],
        "ffprobe": ["ffprobe", "-version"],
        "whisper": ["whisper", "--help"]
    }

    todas_ok = True

    for nome, cmd in dependencias.items():
        try:
            subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            logger.info(f"✓ {nome} instalado")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error(f"❌ {nome} não encontrado")
            todas_ok = False

            # Sugestões de instalação
            if nome == "ffmpeg" or nome == "ffprobe":
                logger.error(f"  Instale com: brew install ffmpeg (macOS) ou apt install ffmpeg (Linux)")
            elif nome == "whisper":
                logger.error(f"  Instale com: pip install openai-whisper")

    return todas_ok


def executar_pipeline_etapa1(video_path: str) -> bool:
    """
    Executa a pipeline completa da Etapa 1.

    Args:
        video_path: Caminho do arquivo de vídeo de entrada

    Returns:
        True se sucesso, False caso contrário
    """
    logger.info("=" * 60)
    logger.info("ETAPA 1 - TRANSCRIÇÃO DE VÍDEO")
    logger.info("=" * 60)

    # Verificar dependências
    if not verificar_dependencias():
        logger.error("❌ Dependências faltando. Instale-as antes de continuar.")
        return False

    # [1/4] Validar e extrair metadados
    logger.info("[1/4] Validando vídeo e extraindo metadados...")

    if not VideoValidator.validar_arquivo(video_path):
        return False

    metadados = VideoValidator.extrair_metadados(video_path)
    if not metadados:
        logger.error("❌ Não foi possível extrair metadados do vídeo")
        return False

    # [2/4] Extrair áudio
    audio_path = "temp/audio_original.wav"
    if not AudioExtractor.extrair_audio(video_path, audio_path):
        logger.error("❌ Falha ao extrair áudio")
        return False

    # [3/4] Transcrever com Whisper
    srt_path = WhisperTranscriber.transcrever(
        audio_path=audio_path,
        output_dir="output",
        model="base",  # Usar modelo base para teste rápido
        language="auto"
    )

    if not srt_path:
        logger.error("❌ Falha na transcrição")
        return False

    # [4/4] Relatório final
    logger.info("")
    logger.info("=" * 60)
    logger.info("✅ ETAPA 1 CONCLUÍDA COM SUCESSO")
    logger.info("=" * 60)
    logger.info(f"Vídeo original: {metadados['arquivo']}")
    logger.info(f"Duração: {metadados['duracao_formatada']}")
    logger.info(f"Áudio extraído: {audio_path}")
    logger.info(f"Legenda original: {srt_path}")
    logger.info("=" * 60)

    return True


def main():
    """Ponto de entrada principal."""
    if len(sys.argv) < 2:
        print("Uso: python etapa1_transcricao.py <caminho_do_video>")
        print("Exemplo: python etapa1_transcricao.py input/video.mp4")
        sys.exit(1)

    video_path = sys.argv[1]

    sucesso = executar_pipeline_etapa1(video_path)

    if sucesso:
        sys.exit(0)
    else:
        logger.error("❌ Pipeline falhou. Verifique os logs acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
