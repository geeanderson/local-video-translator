#!/usr/bin/env python3
"""
Etapa 2 - Tradução de Legendas para PT-BR com Ollama (aya:8b)

Pipeline:
1. Leitura do arquivo SRT original
2. Carregamento de glossário de termos técnicos
3. Tradução segmento por segmento usando Ollama
4. Preservação de timestamps originais
5. Geração de arquivo SRT traduzido
"""

import os
import sys
import json
import logging
import requests
import pysrt
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from tqdm import tqdm


# Configuração de logging
def setup_logging(log_dir: str = "logs") -> logging.Logger:
    """Configura sistema de logging com timestamps."""
    Path(log_dir).mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = Path(log_dir) / f"etapa2_{timestamp}.log"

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


class GlossarioTecnico:
    """Gerencia glossário de termos técnicos que devem ser preservados."""

    def __init__(self, glossario_path: str = "glossary.txt"):
        """Inicializa o glossário."""
        self.termos: List[str] = []
        self.glossario_path = glossario_path
        self.carregar_glossario()

    def carregar_glossario(self) -> None:
        """Carrega termos técnicos do arquivo de glossário."""
        if not Path(self.glossario_path).exists():
            logger.warning(f"⚠️  Arquivo de glossário não encontrado: {self.glossario_path}")
            logger.warning("   Tradução continuará sem preservação de termos técnicos")
            return

        try:
            with open(self.glossario_path, 'r', encoding='utf-8') as f:
                linhas = f.readlines()

            # Filtrar comentários e linhas vazias
            self.termos = [
                linha.strip()
                for linha in linhas
                if linha.strip() and not linha.strip().startswith('#')
            ]

            logger.info(f"✓ Glossário carregado: {len(self.termos)} termos técnicos")

        except Exception as e:
            logger.error(f"❌ Erro ao carregar glossário: {e}")
            self.termos = []

    def obter_termos_relevantes(self, texto: str, limite: int = 20) -> List[str]:
        """
        Identifica termos do glossário presentes no texto.

        Args:
            texto: Texto para analisar
            limite: Número máximo de termos a retornar

        Returns:
            Lista de termos encontrados no texto
        """
        texto_lower = texto.lower()
        termos_encontrados = []

        for termo in self.termos:
            # Verifica se o termo está presente (case-insensitive)
            if termo.lower() in texto_lower:
                termos_encontrados.append(termo)

                if len(termos_encontrados) >= limite:
                    break

        return termos_encontrados


class OllamaTranslator:
    """Cliente para tradução usando Ollama com modelo aya:8b."""

    def __init__(
        self,
        model: str = "aya:8b",
        base_url: str = "http://localhost:11434",
        glossario: Optional[GlossarioTecnico] = None
    ):
        """
        Inicializa o tradutor Ollama.

        Args:
            model: Nome do modelo Ollama a usar
            base_url: URL base da API Ollama
            glossario: Instância do glossário técnico
        """
        self.model = model
        self.base_url = base_url
        self.api_url = f"{base_url}/api/generate"
        self.glossario = glossario

    def verificar_disponibilidade(self) -> bool:
        """Verifica se Ollama está rodando e o modelo está disponível."""
        try:
            # Verifica se Ollama está rodando
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()

            # Verifica se o modelo aya:8b está disponível
            models_data = response.json()
            models = [m["name"] for m in models_data.get("models", [])]

            if self.model not in models:
                logger.error(f"❌ Modelo {self.model} não encontrado")
                logger.error(f"   Modelos disponíveis: {', '.join(models)}")
                logger.error(f"   Execute: ollama pull {self.model}")
                return False

            logger.info(f"✓ Ollama rodando | Modelo {self.model} disponível")
            return True

        except requests.exceptions.ConnectionError:
            logger.error("❌ Ollama não está rodando")
            logger.error("   Inicie com: ollama serve")
            return False
        except Exception as e:
            logger.error(f"❌ Erro ao verificar Ollama: {e}")
            return False

    def construir_prompt(self, texto: str) -> str:
        """
        Constrói prompt de tradução com instruções e glossário.

        Args:
            texto: Texto a ser traduzido

        Returns:
            Prompt completo para o modelo
        """
        prompt_base = f"""Você é um tradutor profissional especializado em tradução de inglês para Português Brasileiro (PT-BR).

TAREFA: Traduza o texto abaixo para Português Brasileiro.

INSTRUÇÕES IMPORTANTES:
1. Use linguagem natural e fluente do Brasil
2. Preserve o significado e o tom original
3. Mantenha a mesma estrutura de frases quando possível
4. NÃO adicione explicações ou comentários
5. Retorne APENAS o texto traduzido"""

        # Adiciona termos do glossário se disponível
        if self.glossario and self.glossario.termos:
            termos_relevantes = self.glossario.obter_termos_relevantes(texto)

            if termos_relevantes:
                prompt_base += f"""

TERMOS TÉCNICOS - Preserve estes termos SEM traduzir:
{', '.join(termos_relevantes)}"""

        prompt_base += f"""

TEXTO ORIGINAL:
{texto}

TRADUÇÃO PT-BR:"""

        return prompt_base

    def traduzir_texto(self, texto: str, timeout: int = 30) -> Optional[str]:
        """
        Traduz um texto usando Ollama.

        Args:
            texto: Texto a ser traduzido
            timeout: Timeout em segundos

        Returns:
            Texto traduzido ou None em caso de erro
        """
        if not texto or not texto.strip():
            return texto

        try:
            prompt = self.construir_prompt(texto)

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,  # Baixa temperatura para tradução mais consistente
                    "top_p": 0.9,
                }
            }

            response = requests.post(
                self.api_url,
                json=payload,
                timeout=timeout
            )
            response.raise_for_status()

            result = response.json()
            traducao = result.get("response", "").strip()

            if not traducao:
                logger.warning(f"⚠️  Tradução vazia para: {texto[:50]}...")
                return texto

            return traducao

        except requests.exceptions.Timeout:
            logger.error(f"❌ Timeout ao traduzir: {texto[:50]}...")
            return None
        except Exception as e:
            logger.error(f"❌ Erro ao traduzir: {e}")
            return None


class SRTTranslator:
    """Tradutor de arquivos SRT."""

    def __init__(
        self,
        translator: OllamaTranslator,
        srt_input: str,
        srt_output: str = "output/legenda_ptbr.srt"
    ):
        """
        Inicializa o tradutor de SRT.

        Args:
            translator: Instância do OllamaTranslator
            srt_input: Caminho do arquivo SRT original
            srt_output: Caminho do arquivo SRT traduzido
        """
        self.translator = translator
        self.srt_input = srt_input
        self.srt_output = srt_output
        self.legendas: Optional[pysrt.SubRipFile] = None

    def carregar_srt(self) -> bool:
        """Carrega arquivo SRT original."""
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

    def traduzir_legendas(self, batch_size: int = 1) -> bool:
        """
        Traduz todas as legendas.

        Args:
            batch_size: Número de segmentos por requisição (1 = individual)

        Returns:
            True se sucesso, False caso contrário
        """
        if not self.legendas:
            logger.error("❌ Nenhuma legenda carregada")
            return False

        logger.info(f"[2/3] Traduzindo {len(self.legendas)} segmentos...")

        legendas_traduzidas = pysrt.SubRipFile()
        total = len(self.legendas)
        sucesso = 0
        falhas = 0

        # Usa tqdm para barra de progresso
        with tqdm(total=total, desc="Traduzindo", unit="seg") as pbar:
            for idx, legenda in enumerate(self.legendas, 1):
                texto_original = legenda.text

                # Traduz o texto
                texto_traduzido = self.translator.traduzir_texto(texto_original)

                if texto_traduzido:
                    # Cria nova entrada com timestamps preservados
                    nova_legenda = pysrt.SubRipItem(
                        index=legenda.index,
                        start=legenda.start,
                        end=legenda.end,
                        text=texto_traduzido
                    )
                    legendas_traduzidas.append(nova_legenda)
                    sucesso += 1
                else:
                    # Em caso de erro, mantém original
                    logger.warning(f"⚠️  Mantendo original no segmento {idx}")
                    legendas_traduzidas.append(legenda)
                    falhas += 1

                pbar.update(1)

                # Log a cada 50 segmentos
                if idx % 50 == 0:
                    logger.info(f"  Progresso: {idx}/{total} segmentos ({sucesso} ok, {falhas} falhas)")

        logger.info(f"✓ Tradução concluída: {sucesso} sucesso, {falhas} falhas")

        # Salva legendas traduzidas
        self.legendas = legendas_traduzidas
        return True

    def salvar_srt(self) -> bool:
        """Salva arquivo SRT traduzido."""
        try:
            if not self.legendas:
                logger.error("❌ Nenhuma legenda para salvar")
                return False

            output_path = Path(self.srt_output)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            self.legendas.save(str(output_path), encoding='utf-8')

            tamanho_kb = round(output_path.stat().st_size / 1024, 2)
            logger.info(f"✓ SRT traduzido salvo: {self.srt_output} ({tamanho_kb} KB)")

            return True

        except Exception as e:
            logger.error(f"❌ Erro ao salvar SRT: {e}")
            return False


def executar_pipeline_etapa2(
    srt_input: str = "output/audio_original.srt",
    srt_output: str = "output/legenda_ptbr.srt",
    glossario_path: str = "glossary.txt"
) -> bool:
    """
    Executa a pipeline completa da Etapa 2.

    Args:
        srt_input: Caminho do SRT original
        srt_output: Caminho do SRT traduzido
        glossario_path: Caminho do arquivo de glossário

    Returns:
        True se sucesso, False caso contrário
    """
    logger.info("=" * 60)
    logger.info("ETAPA 2 - TRADUÇÃO PARA PT-BR (OLLAMA + aya:8b)")
    logger.info("=" * 60)

    # [1/4] Carregar glossário
    logger.info("[1/4] Carregando glossário de termos técnicos...")
    glossario = GlossarioTecnico(glossario_path)

    # [2/4] Inicializar tradutor
    translator = OllamaTranslator(
        model="aya:8b",
        glossario=glossario
    )

    if not translator.verificar_disponibilidade():
        logger.error("❌ Ollama não está disponível")
        return False

    # [3/4] Traduzir legendas
    srt_translator = SRTTranslator(
        translator=translator,
        srt_input=srt_input,
        srt_output=srt_output
    )

    if not srt_translator.carregar_srt():
        return False

    if not srt_translator.traduzir_legendas():
        return False

    # [4/4] Salvar resultado
    logger.info("[3/3] Salvando legendas traduzidas...")
    if not srt_translator.salvar_srt():
        return False

    # Relatório final
    logger.info("")
    logger.info("=" * 60)
    logger.info("✅ ETAPA 2 CONCLUÍDA COM SUCESSO")
    logger.info("=" * 60)
    logger.info(f"Legenda original: {srt_input}")
    logger.info(f"Legenda PT-BR: {srt_output}")
    logger.info(f"Termos técnicos preservados: {len(glossario.termos)}")
    logger.info("=" * 60)

    return True


def main():
    """Ponto de entrada principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Etapa 2 - Tradução de legendas para PT-BR com Ollama"
    )
    parser.add_argument(
        "--input",
        default="output/audio_original.srt",
        help="Caminho do arquivo SRT original (padrão: output/audio_original.srt)"
    )
    parser.add_argument(
        "--output",
        default="output/legenda_ptbr.srt",
        help="Caminho do arquivo SRT traduzido (padrão: output/legenda_ptbr.srt)"
    )
    parser.add_argument(
        "--glossary",
        default="glossary.txt",
        help="Caminho do arquivo de glossário (padrão: glossary.txt)"
    )

    args = parser.parse_args()

    sucesso = executar_pipeline_etapa2(
        srt_input=args.input,
        srt_output=args.output,
        glossario_path=args.glossary
    )

    if sucesso:
        sys.exit(0)
    else:
        logger.error("❌ Pipeline falhou. Verifique os logs acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
