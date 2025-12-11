#!/usr/bin/env python3
"""
extract_iso_crossplatform.py

Extrai automaticamente a ISO mais recente da pasta Downloads, funciona em Linux, Windows e macOS.
Usa 7z para extração (deve estar instalado).
"""

import subprocess
import sys
import shutil
from pathlib import Path
import os

def has_executable(name):
    from shutil import which
    return which(name) is not None

def run(cmd, check=True):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, check=check)

def extract_with_7z(iso_path, out_dir):
    """Extrai ISO usando 7z."""
    if not has_executable("7z"):
        raise RuntimeError("7z não encontrado no PATH. Instale o 7-Zip ou p7zip.")
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["7z", "x", "-y", f"-o{out_dir}", str(iso_path)]
    run(cmd)
    print(f"Extração concluída em {out_dir}")

def find_latest_iso(downloads_folder):
    """Procura a ISO mais recente na pasta Downloads."""
    if not downloads_folder.exists():
        return None
    isos = list(downloads_folder.glob("*.iso"))
    if not isos:
        return None
    return max(isos, key=lambda f: f.stat().st_mtime)

def main():
    home = Path.home()
    downloads = home / "Downloads"
    documents = home / "Documents"

    iso_path = find_latest_iso(downloads)
    if not iso_path:
        print(f"Nenhuma ISO encontrada na pasta {downloads}. Por favor, baixe uma ISO ou passe o caminho manualmente.")
        sys.exit(1)

    print(f"ISO mais recente encontrada: {iso_path}")

    # Pasta de saída
    out_dir = documents / f"ISO_Extraido_{iso_path.stem}"
    print(f"Pasta de saída: {out_dir}")

    try:
        extract_with_7z(iso_path, out_dir)
    except Exception as e:
        print("Erro ao extrair a ISO:", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
