#!/usr/bin/env python3
"""
Script de Diagnóstico - Análise de Áudio Dublado

Analisa os segmentos de áudio gerados e identifica problemas comuns:
- Time-stretching extremo
- Diferenças grandes entre duração esperada e real
- Taxas de amostragem inconsistentes
- Segmentos com duração anormal
"""

import subprocess
import json
from pathlib import Path
from typing import List, Dict, Optional
import pysrt


def obter_info_audio(audio_path: str) -> Optional[Dict]:
    """Obtém informações detalhadas de um arquivo de áudio."""
    try:
        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            audio_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)

        if "format" in data:
            duracao = float(data["format"].get("duration", 0))
            taxa_amostragem = None

            if "streams" in data and len(data["streams"]) > 0:
                taxa_amostragem = data["streams"][0].get("sample_rate")

            return {
                "duracao": duracao,
                "taxa_amostragem": taxa_amostragem
            }

        return None

    except Exception as e:
        print(f"❌ Erro ao analisar {audio_path}: {e}")
        return None


def analisar_segmentos(segmentos_dir: str = "temp/segmentos_tts") -> List[Dict]:
    """Analisa todos os segmentos de áudio gerados."""
    segmentos_dir = Path(segmentos_dir)

    if not segmentos_dir.exists():
        print(f"❌ Diretório não encontrado: {segmentos_dir}")
        return []

    # Lista todos os arquivos .wav (não _raw)
    arquivos = sorted([
        f for f in segmentos_dir.glob("seg_*.wav")
        if not f.name.endswith("_raw.wav")
    ])

    print(f"Analisando {len(arquivos)} segmentos...")
    print()

    problemas = []

    for idx, arquivo in enumerate(arquivos, 1):
        info = obter_info_audio(str(arquivo))

        if info:
            # Verifica anomalias
            problema = None

            if info["duracao"] > 10:
                problema = f"Duração muito longa: {info['duracao']:.2f}s"
            elif info["duracao"] < 0.1:
                problema = f"Duração muito curta: {info['duracao']:.2f}s"

            if info["taxa_amostragem"] and info["taxa_amostragem"] != "22050":
                if problema:
                    problema += f" | Taxa inconsistente: {info['taxa_amostragem']}Hz"
                else:
                    problema = f"Taxa inconsistente: {info['taxa_amostragem']}Hz"

            if problema:
                problemas.append({
                    "segmento": idx,
                    "arquivo": arquivo.name,
                    "duracao": info["duracao"],
                    "taxa": info["taxa_amostragem"],
                    "problema": problema
                })

    return problemas


def comparar_com_srt(srt_path: str = "output/legenda_ptbr.srt"):
    """Compara duração dos segmentos com timestamps do SRT."""
    if not Path(srt_path).exists():
        print(f"❌ Arquivo SRT não encontrado: {srt_path}")
        return

    legendas = pysrt.open(srt_path, encoding='utf-8')
    segmentos_dir = Path("temp/segmentos_tts")

    print("=" * 70)
    print("COMPARAÇÃO: Segmentos de Áudio vs Timestamps SRT")
    print("=" * 70)
    print()

    diferencas_grandes = []

    for legenda in legendas[:10]:  # Mostra primeiros 10 para exemplo
        idx = legenda.index
        duracao_srt = (legenda.end.ordinal - legenda.start.ordinal) / 1000.0

        arquivo_audio = segmentos_dir / f"seg_{idx:04d}.wav"

        if arquivo_audio.exists():
            info = obter_info_audio(str(arquivo_audio))

            if info:
                duracao_audio = info["duracao"]
                diferenca = abs(duracao_audio - duracao_srt)
                diferenca_pct = (diferenca / duracao_srt) * 100

                status = "✓" if diferenca < duracao_srt * 0.2 else "⚠️"

                print(f"{status} Seg {idx:3d}: SRT={duracao_srt:.2f}s | "
                      f"Áudio={duracao_audio:.2f}s | Dif={diferenca:.2f}s ({diferenca_pct:.0f}%)")

                if diferenca_pct > 20:
                    diferencas_grandes.append({
                        "segmento": idx,
                        "srt": duracao_srt,
                        "audio": duracao_audio,
                        "diferenca_pct": diferenca_pct
                    })

    print()
    return diferencas_grandes


def main():
    print("=" * 70)
    print("DIAGNÓSTICO DE ÁUDIO DUBLADO")
    print("=" * 70)
    print()

    # 1. Analisa segmentos individuais
    print("1️⃣  ANÁLISE DE SEGMENTOS INDIVIDUAIS")
    print("-" * 70)
    problemas = analisar_segmentos()

    if problemas:
        print(f"❌ Encontrados {len(problemas)} segmentos com problemas:")
        print()
        for p in problemas[:20]:  # Mostra primeiros 20
            print(f"  • Seg {p['segmento']:3d} ({p['arquivo']}): {p['problema']}")

        if len(problemas) > 20:
            print(f"  ... e mais {len(problemas) - 20} problemas")
    else:
        print("✅ Nenhum problema encontrado nos segmentos individuais")

    print()
    print()

    # 2. Compara com SRT
    print("2️⃣  COMPARAÇÃO COM TIMESTAMPS SRT")
    print("-" * 70)
    diferencas = comparar_com_srt()

    print()
    print()

    # 3. Analisa áudio final
    print("3️⃣  ANÁLISE DO ÁUDIO FINAL")
    print("-" * 70)
    audio_final = "temp/audio_dublado_ptbr.wav"

    if Path(audio_final).exists():
        info = obter_info_audio(audio_final)
        if info:
            print(f"✓ Arquivo: {audio_final}")
            print(f"✓ Duração: {info['duracao']:.2f}s ({info['duracao']/60:.1f} min)")
            print(f"✓ Taxa de amostragem: {info['taxa_amostragem']} Hz")

            tamanho_mb = Path(audio_final).stat().st_size / (1024 * 1024)
            print(f"✓ Tamanho: {tamanho_mb:.2f} MB")
        else:
            print("❌ Erro ao analisar áudio final")
    else:
        print(f"❌ Áudio final não encontrado: {audio_final}")

    print()
    print("=" * 70)
    print("RECOMENDAÇÕES")
    print("=" * 70)
    print()

    if problemas or (diferencas and len(diferencas) > 0):
        print("⚠️  Problemas detectados. Possíveis soluções:")
        print()
        print("1. Re-executar Etapa 3 com código atualizado:")
        print("   python3 etapa3_tts.py")
        print()
        print("2. Verificar logs detalhados:")
        print("   tail -f logs/etapa3_*.log")
        print()
        print("3. Ajustar legendas muito longas/curtas no SRT antes da Etapa 3")
    else:
        print("✅ Áudio dublado parece estar em boas condições!")
        print()
        print("Próximo passo: Etapa 4 - Mesclagem com vídeo")
        print("   python3 etapa4_mesclagem.py")

    print()


if __name__ == "__main__":
    main()
