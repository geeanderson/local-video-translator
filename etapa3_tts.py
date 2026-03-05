#!/usr/bin/env python3
"""
Etapa 3 - Síntese de Voz com Piper TTS

Pipeline:
1. Leitura do arquivo SRT traduzido (PT-BR)
2. Geração de áudio TTS para cada segmento
3. Ajuste de duração por segmento (time-stretching)
4. Concatenação de todos os segmentos em áudio final
"""

import os
import sys
import json
import subprocess
import logging
import pysrt
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict
from tqdm import tqdm


# Configuração de logging
def setup_logging(log_dir: str = "logs") -> logging.Logger:
    """Configura sistema de logging com timestamps."""
    Path(log_dir).mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = Path(log_dir) / f"etapa3_{timestamp}.log"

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


class PiperTTS:
    """Cliente para síntese de voz com Piper TTS."""

    def __init__(
        self,
        model_path: str = "models/pt_BR-faber-medium.onnx",
        output_dir: str = "temp/segmentos_tts"
    ):
        """
        Inicializa o Piper TTS.

        Args:
            model_path: Caminho do modelo de voz ONNX
            output_dir: Diretório para salvar segmentos de áudio
        """
        self.model_path = model_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def verificar_disponibilidade(self) -> bool:
        """Verifica se Piper está instalado e o modelo está disponível."""
        try:
            # Verifica se Piper está instalado
            result = subprocess.run(
                ["piper", "--help"],
                capture_output=True,
                text=True,
                timeout=5
            )

            logger.info("✓ Piper TTS instalado")

            # Verifica se o modelo existe
            if not Path(self.model_path).exists():
                logger.warning(f"⚠️  Modelo de voz não encontrado: {self.model_path}")
                logger.info(f"   Baixando modelo PT-BR...")

                if not self._baixar_modelo():
                    logger.error("❌ Falha ao baixar modelo de voz")
                    return False

            logger.info(f"✓ Modelo de voz disponível: {self.model_path}")
            return True

        except FileNotFoundError:
            logger.error("❌ Piper TTS não encontrado")
            logger.error("   Instale com: pip install piper-tts")
            return False
        except Exception as e:
            logger.error(f"❌ Erro ao verificar Piper: {e}")
            return False

    def _baixar_modelo(self) -> bool:
        """Baixa o modelo de voz PT-BR automaticamente."""
        try:
            model_dir = Path(self.model_path).parent
            model_dir.mkdir(parents=True, exist_ok=True)

            # URL do modelo PT-BR Faber (medium quality)
            model_url = "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx"
            config_url = "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx.json"

            logger.info(f"Baixando modelo de {model_url}...")

            # Download do modelo
            subprocess.run(
                ["curl", "-L", "-o", str(self.model_path), model_url],
                check=True,
                capture_output=True
            )

            # Download do config
            config_path = f"{self.model_path}.json"
            subprocess.run(
                ["curl", "-L", "-o", config_path, config_url],
                check=True,
                capture_output=True
            )

            logger.info("✓ Modelo baixado com sucesso")
            return True

        except Exception as e:
            logger.error(f"❌ Erro ao baixar modelo: {e}")
            return False

    def sintetizar_texto(
        self,
        texto: str,
        output_file: str,
        timeout: int = 30
    ) -> bool:
        """
        Sintetiza texto em áudio usando Piper.

        Args:
            texto: Texto para sintetizar
            output_file: Caminho do arquivo de saída WAV
            timeout: Timeout em segundos

        Returns:
            True se sucesso, False caso contrário
        """
        if not texto or not texto.strip():
            logger.warning("⚠️  Texto vazio, pulando síntese")
            return False

        try:
            # Usa echo para passar o texto via stdin para o Piper
            # Formato: echo "texto" | piper -m MODEL -f OUTPUT
            cmd = f'echo "{texto}" | piper -m {self.model_path} -f {output_file}'

            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=True
            )

            if Path(output_file).exists():
                return True
            else:
                logger.error(f"❌ Arquivo não foi criado: {output_file}")
                return False

        except subprocess.TimeoutExpired:
            logger.error(f"❌ Timeout ao sintetizar: {texto[:50]}...")
            return False
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao sintetizar: {e}")
            logger.error(f"Stderr: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"❌ Erro inesperado: {e}")
            return False


class AudioProcessor:
    """Processador de áudio para ajuste de duração e concatenação."""

    @staticmethod
    def adicionar_silencio(
        audio_input: str,
        duracao_adicional: float,
        audio_output: str
    ) -> bool:
        """
        Adiciona silêncio ao final do áudio para atingir duração alvo.

        Args:
            audio_input: Caminho do áudio original
            duracao_adicional: Duração do silêncio a adicionar (segundos)
            audio_output: Caminho do áudio com silêncio

        Returns:
            True se sucesso, False caso contrário
        """
        try:
            cmd = [
                "ffmpeg",
                "-i", audio_input,
                "-af", f"apad=pad_dur={duracao_adicional}",
                "-ar", "22050",
                "-ac", "1",
                "-y",
                audio_output
            ]

            subprocess.run(cmd, capture_output=True, text=True, check=True)
            return Path(audio_output).exists()

        except Exception as e:
            logger.error(f"❌ Erro ao adicionar silêncio: {e}")
            return False

    @staticmethod
    def obter_duracao(audio_path: str) -> Optional[float]:
        """
        Obtém a duração de um arquivo de áudio em segundos.

        Args:
            audio_path: Caminho do arquivo de áudio

        Returns:
            Duração em segundos ou None em caso de erro
        """
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                audio_path
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            duracao = float(result.stdout.strip())
            return duracao

        except Exception as e:
            logger.error(f"❌ Erro ao obter duração: {e}")
            return None

    @staticmethod
    def ajustar_duracao(
        audio_input: str,
        duracao_alvo: float,
        audio_output: str,
        segmento_id: int = 0
    ) -> bool:
        """
        Ajusta a duração do áudio usando time-stretching conservador (ffmpeg atempo).

        Args:
            audio_input: Caminho do áudio original
            duracao_alvo: Duração desejada em segundos
            audio_output: Caminho do áudio ajustado
            segmento_id: ID do segmento para logging

        Returns:
            True se sucesso, False caso contrário
        """
        try:
            duracao_atual = AudioProcessor.obter_duracao(audio_input)

            if not duracao_atual:
                logger.error("❌ Não foi possível obter duração atual")
                return False

            # Calcula fator de velocidade (speed factor)
            fator = duracao_atual / duracao_alvo

            # Log detalhado para debug
            if segmento_id > 0 and segmento_id % 50 == 0:
                logger.debug(f"Seg {segmento_id}: {duracao_atual:.2f}s → {duracao_alvo:.2f}s (fator: {fator:.2f}x)")

            # Se o fator for muito próximo de 1.0, não faz ajuste
            if 0.95 <= fator <= 1.05:
                # Apenas normaliza taxa de amostragem e copia
                cmd = [
                    "ffmpeg",
                    "-i", audio_input,
                    "-ar", "22050",  # Normaliza para 22.05kHz
                    "-ac", "1",       # Mono
                    "-y",
                    audio_output
                ]
                subprocess.run(cmd, capture_output=True, check=True)
                return True

            # ESTRATÉGIA: Para áudio muito curto, adicionar silêncio em vez de time-stretching extremo
            # Isso evita o efeito "slow motion" que ocorre com fatores muito baixos
            if fator < 0.66:  # Áudio TTS muito curto (precisa ficar 1.5x+ mais lento)
                duracao_faltante = duracao_alvo - duracao_atual
                if duracao_faltante > 0:
                    logger.warning(f"⚠️  Seg {segmento_id}: Adicionando {duracao_faltante:.2f}s de silêncio "
                                 f"(evitando slow motion)")
                    return AudioProcessor.adicionar_silencio(
                        audio_input,
                        duracao_faltante,
                        audio_output
                    )

            # Limites CONSERVADORES para evitar artefatos
            # Fatores muito extremos causam distorção tipo "slow motion"
            FATOR_MAX = 1.5   # Máximo 1.5x mais rápido

            if fator > FATOR_MAX:
                logger.warning(f"⚠️  Seg {segmento_id}: Fator {fator:.2f}x muito alto, limitando a {FATOR_MAX}x")
                fator = FATOR_MAX

            # Aplica filtro atempo com normalização de taxa de amostragem
            # Usar taxa fixa evita problemas de concatenação
            filter_chain = f"atempo={fator:.3f}"

            cmd = [
                "ffmpeg",
                "-i", audio_input,
                "-filter:a", filter_chain,
                "-ar", "22050",  # Normaliza taxa de amostragem
                "-ac", "1",       # Força mono
                "-y",
                audio_output
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            if Path(audio_output).exists():
                # Verifica se a duração ficou próxima do esperado
                duracao_final = AudioProcessor.obter_duracao(audio_output)
                if duracao_final:
                    diferenca = abs(duracao_final - duracao_alvo)
                    if diferenca > duracao_alvo * 0.2:  # Mais de 20% de diferença
                        logger.warning(f"⚠️  Seg {segmento_id}: Diferença grande: "
                                     f"{duracao_final:.2f}s vs {duracao_alvo:.2f}s alvo")
                return True
            else:
                logger.error("❌ Arquivo ajustado não foi criado")
                return False

        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao ajustar duração seg {segmento_id}: {e}")
            if e.stderr:
                logger.error(f"Stderr: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"❌ Erro inesperado seg {segmento_id}: {e}")
            return False

    @staticmethod
    def concatenar_audios(
        audio_files: List[str],
        output_file: str
    ) -> bool:
        """
        Concatena múltiplos arquivos de áudio em um único arquivo.

        Args:
            audio_files: Lista de caminhos dos arquivos de áudio
            output_file: Caminho do arquivo de saída

        Returns:
            True se sucesso, False caso contrário
        """
        if not audio_files:
            logger.error("❌ Nenhum arquivo de áudio para concatenar")
            return False

        try:
            # Cria arquivo de lista temporário para o FFmpeg
            list_file = "temp/concat_list.txt"
            Path(list_file).parent.mkdir(parents=True, exist_ok=True)

            with open(list_file, 'w') as f:
                for audio_file in audio_files:
                    # FFmpeg concat requer caminhos absolutos ou relativos ao list file
                    abs_path = Path(audio_file).resolve()
                    f.write(f"file '{abs_path}'\n")

            # Concatena usando o protocolo concat do FFmpeg
            cmd = [
                "ffmpeg",
                "-f", "concat",
                "-safe", "0",
                "-i", list_file,
                "-c", "copy",
                "-y",
                output_file
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            # Remove arquivo temporário
            Path(list_file).unlink()

            if Path(output_file).exists():
                tamanho_mb = round(Path(output_file).stat().st_size / (1024 * 1024), 2)
                logger.info(f"✓ Áudio concatenado: {output_file} ({tamanho_mb} MB)")
                return True
            else:
                logger.error("❌ Arquivo concatenado não foi criado")
                return False

        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao concatenar áudios: {e}")
            logger.error(f"Stderr: {e.stderr}")
            return False
        except Exception as e:
            logger.error(f"❌ Erro inesperado: {e}")
            return False


class SRTDubber:
    """Gerenciador de dublagem de SRT com TTS."""

    def __init__(
        self,
        srt_input: str,
        tts: PiperTTS,
        audio_processor: AudioProcessor,
        output_audio: str = "temp/audio_dublado_ptbr.wav"
    ):
        """
        Inicializa o dublador de SRT.

        Args:
            srt_input: Caminho do arquivo SRT traduzido
            tts: Instância do PiperTTS
            audio_processor: Instância do AudioProcessor
            output_audio: Caminho do áudio final dublado
        """
        self.srt_input = srt_input
        self.tts = tts
        self.audio_processor = audio_processor
        self.output_audio = output_audio
        self.legendas: Optional[pysrt.SubRipFile] = None

    def carregar_srt(self) -> bool:
        """Carrega arquivo SRT traduzido."""
        try:
            if not Path(self.srt_input).exists():
                logger.error(f"❌ Arquivo SRT não encontrado: {self.srt_input}")
                return False

            self.legendas = pysrt.open(self.srt_input, encoding='utf-8')
            logger.info(f"✓ SRT carregado: {len(self.legendas)} segmentos")

            return True

        except Exception as e:
            logger.error(f"❌ Erro ao carregar SRT: {e}")
            return False

    def processar_segmentos(self) -> List[str]:
        """
        Processa todos os segmentos: gera TTS e ajusta duração.

        Returns:
            Lista de caminhos dos arquivos de áudio processados
        """
        if not self.legendas:
            logger.error("❌ Nenhuma legenda carregada")
            return []

        logger.info(f"[2/4] Gerando áudio TTS para {len(self.legendas)} segmentos...")

        audio_files = []
        total = len(self.legendas)
        sucesso = 0
        falhas = 0

        with tqdm(total=total, desc="Sintetizando", unit="seg") as pbar:
            for idx, legenda in enumerate(self.legendas, 1):
                texto = legenda.text

                # Calcula duração alvo baseada nos timestamps do SRT
                duracao_alvo = (legenda.end.ordinal - legenda.start.ordinal) / 1000.0  # ms para segundos

                # Define caminhos dos arquivos
                audio_raw = self.tts.output_dir / f"seg_{idx:04d}_raw.wav"
                audio_ajustado = self.tts.output_dir / f"seg_{idx:04d}.wav"

                # Gera áudio TTS
                if self.tts.sintetizar_texto(texto, str(audio_raw)):
                    # Ajusta duração
                    if self.audio_processor.ajustar_duracao(
                        str(audio_raw),
                        duracao_alvo,
                        str(audio_ajustado),
                        segmento_id=idx
                    ):
                        audio_files.append(str(audio_ajustado))
                        sucesso += 1

                        # Remove arquivo raw temporário
                        audio_raw.unlink()
                    else:
                        logger.warning(f"⚠️  Falha ao ajustar duração do segmento {idx}")
                        falhas += 1
                else:
                    logger.warning(f"⚠️  Falha ao sintetizar segmento {idx}")
                    falhas += 1

                pbar.update(1)

                # Log a cada 50 segmentos
                if idx % 50 == 0:
                    logger.info(f"  Progresso: {idx}/{total} segmentos ({sucesso} ok, {falhas} falhas)")

        logger.info(f"✓ Síntese concluída: {sucesso} sucesso, {falhas} falhas")

        return audio_files

    def gerar_audio_final(self, audio_files: List[str]) -> bool:
        """
        Concatena todos os segmentos em áudio final.

        Args:
            audio_files: Lista de arquivos de áudio processados

        Returns:
            True se sucesso, False caso contrário
        """
        if not audio_files:
            logger.error("❌ Nenhum arquivo de áudio para concatenar")
            return False

        logger.info(f"[3/4] Concatenando {len(audio_files)} segmentos...")

        # Garante que o diretório de saída existe
        Path(self.output_audio).parent.mkdir(parents=True, exist_ok=True)

        return self.audio_processor.concatenar_audios(
            audio_files,
            self.output_audio
        )


def verificar_dependencias() -> bool:
    """Verifica se todas as dependências estão instaladas."""
    logger.info("Verificando dependências...")

    dependencias = {
        "ffmpeg": ["ffmpeg", "-version"],
        "ffprobe": ["ffprobe", "-version"],
        "piper": ["piper", "--help"]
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
            if nome == "piper":
                logger.error(f"  Instale com: pip install piper-tts pathvalidate")
            elif nome in ["ffmpeg", "ffprobe"]:
                logger.error(f"  Instale com: brew install ffmpeg (macOS) ou apt install ffmpeg (Linux)")

    return todas_ok


def executar_pipeline_etapa3(
    srt_input: str = "output/legenda_ptbr.srt",
    audio_output: str = "temp/audio_dublado_ptbr.wav",
    model_path: str = "models/pt_BR-faber-medium.onnx"
) -> bool:
    """
    Executa a pipeline completa da Etapa 3.

    Args:
        srt_input: Caminho do SRT traduzido
        audio_output: Caminho do áudio final dublado
        model_path: Caminho do modelo Piper TTS

    Returns:
        True se sucesso, False caso contrário
    """
    logger.info("=" * 60)
    logger.info("ETAPA 3 - SÍNTESE DE VOZ COM PIPER TTS")
    logger.info("=" * 60)

    # Verificar dependências
    if not verificar_dependencias():
        logger.error("❌ Dependências faltando. Instale-as antes de continuar.")
        return False

    # [1/4] Inicializar Piper TTS
    logger.info("[1/4] Inicializando Piper TTS...")
    tts = PiperTTS(model_path=model_path)

    if not tts.verificar_disponibilidade():
        logger.error("❌ Piper TTS não está disponível")
        return False

    # [2/4] Processar segmentos
    audio_processor = AudioProcessor()
    dubber = SRTDubber(
        srt_input=srt_input,
        tts=tts,
        audio_processor=audio_processor,
        output_audio=audio_output
    )

    if not dubber.carregar_srt():
        return False

    audio_files = dubber.processar_segmentos()

    if not audio_files:
        logger.error("❌ Nenhum segmento de áudio foi processado")
        return False

    # [3/4] Gerar áudio final
    if not dubber.gerar_audio_final(audio_files):
        logger.error("❌ Falha ao gerar áudio final")
        return False

    # [4/4] Relatório final
    logger.info("")
    logger.info("=" * 60)
    logger.info("✅ ETAPA 3 CONCLUÍDA COM SUCESSO")
    logger.info("=" * 60)
    logger.info(f"Legenda traduzida: {srt_input}")
    logger.info(f"Áudio dublado: {audio_output}")
    logger.info(f"Total de segmentos: {len(audio_files)}")
    logger.info("=" * 60)

    return True


def main():
    """Ponto de entrada principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Etapa 3 - Síntese de voz com Piper TTS"
    )
    parser.add_argument(
        "--input",
        default="output/legenda_ptbr.srt",
        help="Caminho do arquivo SRT traduzido (padrão: output/legenda_ptbr.srt)"
    )
    parser.add_argument(
        "--output",
        default="temp/audio_dublado_ptbr.wav",
        help="Caminho do áudio dublado (padrão: temp/audio_dublado_ptbr.wav)"
    )
    parser.add_argument(
        "--model",
        default="models/pt_BR-faber-medium.onnx",
        help="Caminho do modelo Piper TTS (padrão: models/pt_BR-faber-medium.onnx)"
    )

    args = parser.parse_args()

    sucesso = executar_pipeline_etapa3(
        srt_input=args.input,
        audio_output=args.output,
        model_path=args.model
    )

    if sucesso:
        sys.exit(0)
    else:
        logger.error("❌ Pipeline falhou. Verifique os logs acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
