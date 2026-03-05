#!/usr/bin/env python3
"""
Script de Teste - Etapa 3 (Piper TTS)

Valida se todas as dependências da Etapa 3 estão instaladas corretamente.
"""

import subprocess
import sys
from pathlib import Path


def verificar_comando(nome: str, cmd: list) -> bool:
    """Verifica se um comando está disponível."""
    try:
        subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            timeout=5
        )
        print(f"✅ {nome}: OK")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        print(f"❌ {nome}: NÃO ENCONTRADO")
        return False


def verificar_modulo(nome: str) -> bool:
    """Verifica se um módulo Python está instalado."""
    try:
        __import__(nome)
        print(f"✅ {nome}: OK")
        return True
    except ImportError:
        print(f"❌ {nome}: NÃO INSTALADO")
        return False


def main():
    print("=" * 60)
    print("TESTE DE INSTALAÇÃO - ETAPA 3 (PIPER TTS)")
    print("=" * 60)
    print()

    todas_ok = True

    # Verifica comandos do sistema
    print("Comandos do Sistema:")
    todas_ok &= verificar_comando("FFmpeg", ["ffmpeg", "-version"])
    todas_ok &= verificar_comando("FFprobe", ["ffprobe", "-version"])
    todas_ok &= verificar_comando("Piper TTS", ["piper", "--help"])
    print()

    # Verifica módulos Python
    print("Módulos Python:")
    todas_ok &= verificar_modulo("pysrt")
    todas_ok &= verificar_modulo("tqdm")
    todas_ok &= verificar_modulo("pathvalidate")
    print()

    # Resultado final
    print("=" * 60)
    if todas_ok:
        print("✅ TODAS AS DEPENDÊNCIAS INSTALADAS CORRETAMENTE!")
        print()
        print("Próximos passos:")
        print("1. Execute as Etapas 1 e 2 para gerar legendas traduzidas")
        print("2. Execute: python3 etapa3_tts.py")
        print()
        print("Nota: O modelo de voz PT-BR (~63 MB) será baixado")
        print("      automaticamente na primeira execução.")
    else:
        print("❌ ALGUMAS DEPENDÊNCIAS ESTÃO FALTANDO")
        print()
        print("Execute: python3 -m pip install -r requirements.txt")
    print("=" * 60)

    sys.exit(0 if todas_ok else 1)


if __name__ == "__main__":
    main()
