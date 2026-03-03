#!/usr/bin/env python3
"""Script para testar se todas as dependências estão instaladas corretamente."""

import subprocess
import sys

def testar_comando(nome, comando):
    """Testa se um comando está disponível."""
    try:
        result = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=10
        )
        print(f"✅ {nome}: OK")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as e:
        print(f"❌ {nome}: FALHOU")
        return False

def main():
    print("=" * 60)
    print("TESTANDO INSTALAÇÃO - ETAPA 1")
    print("=" * 60)
    print()

    testes = [
        ("Python 3", ["python3", "--version"]),
        ("FFmpeg", ["ffmpeg", "-version"]),
        ("FFprobe", ["ffprobe", "-version"]),
        ("Whisper", ["python3", "-m", "whisper", "--help"]),
    ]

    resultados = []

    for nome, comando in testes:
        resultado = testar_comando(nome, comando)
        resultados.append(resultado)

    print()
    print("=" * 60)

    if all(resultados):
        print("✅ TODAS AS DEPENDÊNCIAS INSTALADAS CORRETAMENTE!")
        print()
        print("Próximos passos:")
        print("1. Coloque um vídeo na pasta 'input/'")
        print("2. Execute: python3 etapa1_transcricao.py input/seu_video.mp4")
        return 0
    else:
        print("❌ ALGUMAS DEPENDÊNCIAS ESTÃO FALTANDO")
        print()
        print("Execute:")
        print("  python3 -m pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())
