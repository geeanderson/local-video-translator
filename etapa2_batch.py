#!/usr/bin/env python3
"""
Etapa 2 (BATCH) - Tradução de Múltiplas Legendas para PT-BR

Processa todos os arquivos SRT em um diretório (recursivamente) e traduz para PT-BR.

Suporta:
- Processamento recursivo de subdiretórios
- Detecção automática de legendas já traduzidas (ignora *_ptbr.srt)
- Organização automática de saídas
- Resumo consolidado ao final
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from etapa2_traducao import (
    GlossarioTecnico,
    OllamaTranslator,
    SRTTranslator,
    setup_logging
)


# Configuração de logging
logger = setup_logging()


def encontrar_legendas(diretorio: str, recursive: bool = True) -> List[Path]:
    """
    Encontra todos os arquivos SRT em um diretório, excluindo traduções já existentes.

    Args:
        diretorio: Diretório raiz para buscar
        recursive: Se True, busca em subdiretórios

    Returns:
        Lista de caminhos de arquivos SRT encontrados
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
        # Busca recursiva
        pattern = "**/*.srt"
    else:
        # Apenas diretório atual
        pattern = "*.srt"

    # Busca arquivos .srt
    for arquivo in diretorio_path.glob(pattern):
        # Ignora arquivos já traduzidos (que terminam com _ptbr.srt)
        if not arquivo.name.endswith('_ptbr.srt'):
            legendas.append(arquivo)

    # Ordena por nome
    legendas = sorted(set(legendas))

    logger.info(f"✓ Encontrados {len(legendas)} arquivos SRT em {diretorio}")

    return legendas


def processar_legenda(
    srt_path: Path,
    glossario: GlossarioTecnico,
    translator: OllamaTranslator
) -> Dict:
    """
    Processa uma única legenda.

    Args:
        srt_path: Caminho do arquivo SRT original
        glossario: Instância do glossário técnico
        translator: Instância do tradutor Ollama

    Returns:
        Dicionário com resultados do processamento
    """
    resultado = {
        "srt_original": str(srt_path),
        "nome": srt_path.name,
        "sucesso": False,
        "erro": None,
        "srt_ptbr": None,
        "segmentos": 0,
        "sucesso_traducao": 0,
        "falhas_traducao": 0
    }

    try:
        logger.info("")
        logger.info("=" * 70)
        logger.info(f"PROCESSANDO: {srt_path.name}")
        logger.info("=" * 70)

        # Define caminho de saída
        srt_output = srt_path.parent / f"{srt_path.stem}_ptbr.srt"

        # Verifica se já existe tradução
        if srt_output.exists():
            logger.warning(f"⚠️  Tradução já existe: {srt_output}")
            logger.info("   Pulando... (delete o arquivo para re-traduzir)")
            resultado["erro"] = "Tradução já existe"
            resultado["srt_ptbr"] = str(srt_output)
            return resultado

        # Traduzir
        srt_translator = SRTTranslator(
            translator=translator,
            srt_input=str(srt_path),
            srt_output=str(srt_output)
        )

        if not srt_translator.carregar_srt():
            resultado["erro"] = "Falha ao carregar SRT"
            return resultado

        resultado["segmentos"] = len(srt_translator.legendas)

        if not srt_translator.traduzir_legendas():
            resultado["erro"] = "Falha na tradução"
            return resultado

        if not srt_translator.salvar_srt():
            resultado["erro"] = "Falha ao salvar SRT traduzido"
            return resultado

        resultado["srt_ptbr"] = str(srt_output)
        resultado["sucesso"] = True

        logger.info("")
        logger.info(f"✅ CONCLUÍDO: {srt_path.name}")
        logger.info(f"   Tradução: {srt_output}")

        return resultado

    except Exception as e:
        logger.error(f"❌ Erro ao processar {srt_path.name}: {e}")
        resultado["erro"] = str(e)
        return resultado


def gerar_relatorio(resultados: List[Dict], tempo_total: float) -> None:
    """Gera relatório consolidado do processamento em batch."""
    logger.info("")
    logger.info("=" * 70)
    logger.info("RELATÓRIO FINAL - TRADUÇÃO EM BATCH")
    logger.info("=" * 70)
    logger.info("")

    total = len(resultados)
    sucessos = sum(1 for r in resultados if r["sucesso"])
    ja_existem = sum(1 for r in resultados if r.get("erro") == "Tradução já existe")
    falhas = total - sucessos - ja_existem

    logger.info(f"Total de legendas: {total}")
    logger.info(f"✅ Sucesso: {sucessos}")
    logger.info(f"⚠️  Já existiam: {ja_existem}")
    logger.info(f"❌ Falhas: {falhas}")
    logger.info(f"⏱️  Tempo total: {tempo_total/60:.1f} minutos")
    logger.info("")

    if sucessos > 0:
        logger.info("LEGENDAS TRADUZIDAS COM SUCESSO:")
        logger.info("-" * 70)
        total_segmentos = 0
        for r in resultados:
            if r["sucesso"]:
                segmentos = r.get("segmentos", 0)
                total_segmentos += segmentos
                logger.info(f"✓ {r['nome']}")
                logger.info(f"  Segmentos: {segmentos}")
                logger.info(f"  Tradução: {r['srt_ptbr']}")
                logger.info("")

        logger.info(f"📊 Total de segmentos traduzidos: {total_segmentos}")

    if ja_existem > 0:
        logger.info("")
        logger.info("LEGENDAS JÁ TRADUZIDAS (PULADAS):")
        logger.info("-" * 70)
        for r in resultados:
            if r.get("erro") == "Tradução já existe":
                logger.info(f"⊙ {r['nome']}")

    if falhas > 0:
        logger.info("")
        logger.info("LEGENDAS COM FALHA:")
        logger.info("-" * 70)
        for r in resultados:
            if not r["sucesso"] and r.get("erro") != "Tradução já existe":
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
    glossario_path: str = "glossary.txt",
    recursive: bool = True,
    continuar_em_erro: bool = True
) -> bool:
    """
    Processa todas as legendas em um diretório.

    Args:
        diretorio: Diretório contendo legendas SRT
        glossario_path: Caminho do arquivo de glossário
        recursive: Se True, processa subdiretórios
        continuar_em_erro: Se True, continua mesmo após erro

    Returns:
        True se todos foram processados com sucesso
    """
    logger.info("=" * 70)
    logger.info("ETAPA 2 (BATCH) - TRADUÇÃO DE MÚLTIPLAS LEGENDAS")
    logger.info("=" * 70)
    logger.info("")

    # Carregar glossário
    logger.info("[1/3] Carregando glossário de termos técnicos...")
    glossario = GlossarioTecnico(glossario_path)

    # Inicializar tradutor
    logger.info("[2/3] Inicializando tradutor Ollama (aya:8b)...")
    translator = OllamaTranslator(model="aya:8b", glossario=glossario)

    if not translator.verificar_disponibilidade():
        logger.error("❌ Ollama não está disponível")
        logger.error("   Inicie com: ollama serve")
        return False

    # Encontrar legendas
    logger.info(f"[3/3] Buscando legendas em: {diretorio}")
    logger.info(f"Busca recursiva: {'Sim' if recursive else 'Não'}")
    logger.info("")

    legendas = encontrar_legendas(diretorio, recursive)

    if not legendas:
        logger.error("❌ Nenhuma legenda encontrada")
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
    inicio = datetime.now()
    resultados = []

    for idx, legenda in enumerate(legendas, 1):
        logger.info(f"[{idx}/{len(legendas)}] Processando: {legenda.name}")

        resultado = processar_legenda(legenda, glossario, translator)
        resultados.append(resultado)

        if not resultado["sucesso"] and not continuar_em_erro:
            # Ignora erro "Tradução já existe"
            if resultado.get("erro") != "Tradução já existe":
                logger.error(f"❌ Parando processamento devido a erro em: {legenda.name}")
                break

    # Tempo total
    fim = datetime.now()
    tempo_total = (fim - inicio).total_seconds()

    # Gerar relatório
    gerar_relatorio(resultados, tempo_total)

    # Retorna True apenas se todos tiveram sucesso ou já existiam
    todos_ok = all(
        r["sucesso"] or r.get("erro") == "Tradução já existe"
        for r in resultados
    )
    return todos_ok


def main():
    """Ponto de entrada principal."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Etapa 2 (BATCH) - Tradução de múltiplas legendas",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:

  # Processar todas as legendas em output/ (recursivo)
  python3 etapa2_batch.py

  # Especificar diretório customizado
  python3 etapa2_batch.py --input /path/to/legendas

  # Processar apenas diretório atual (não recursivo)
  python3 etapa2_batch.py --no-recursive

  # Usar glossário customizado
  python3 etapa2_batch.py --glossary meu_glossario.txt

  # Parar ao primeiro erro
  python3 etapa2_batch.py --stop-on-error

Notas:
  - Ignora arquivos que já foram traduzidos (*_ptbr.srt)
  - Para re-traduzir, delete o arquivo *_ptbr.srt correspondente
  - Ollama deve estar rodando (ollama serve)
  - Modelo aya:8b deve estar disponível (ollama pull aya:8b)
        """
    )

    parser.add_argument(
        "--input",
        default="output",
        help="Diretório contendo legendas SRT (padrão: output)"
    )
    parser.add_argument(
        "--glossary",
        default="glossary.txt",
        help="Caminho do arquivo de glossário (padrão: glossary.txt)"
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
        glossario_path=args.glossary,
        recursive=not args.no_recursive,
        continuar_em_erro=not args.stop_on_error
    )

    if sucesso:
        logger.info("✅ Todas as legendas foram processadas com sucesso!")
        sys.exit(0)
    else:
        logger.error("⚠️  Algumas legendas falharam. Verifique o relatório acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
