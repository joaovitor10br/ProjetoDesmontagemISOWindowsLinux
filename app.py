#!/usr/bin/env python3
"""
extract_iso_auto.py

Extrai automaticamente a ISO mais recente da pasta Downloads, ou você pode fornecer argumentos.
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

def run(cmd, check=True):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, check=check)

def has_executable(name):
    from shutil import which
    return which(name) is not None

def extract_with_7z(iso_path, out_dir):
    if not has_executable("7z"):
        raise RuntimeError("7z não encontrado no PATH.")
    os.makedirs(out_dir, exist_ok=True)
    cmd = ["7z", "x", "-y", "-o" + out_dir, iso_path]
    run(cmd)
    print("Extração com 7z concluída.")

def mount_loop_linux_and_copy(iso_path, out_dir):
    if platform.system() != "Linux":
        raise RuntimeError("mount_loop_linux_and_copy só disponível em Linux.")
    mount_dir = tempfile.mkdtemp(prefix="iso-mount-")
    try:
        mount_cmd = ["mount", "-o", "loop,ro", iso_path, mount_dir]
        try:
            run(mount_cmd)
        except subprocess.CalledProcessError:
            print("Tentativa de montagem sem sudo falhou; tentando com sudo...")
            run(["sudo"] + mount_cmd)
        print(f"Copiando do ponto de montagem {mount_dir} para {out_dir}...")
        if not os.path.exists(out_dir):
            shutil.copytree(mount_dir, out_dir)
        else:
            for root, dirs, files in os.walk(mount_dir):
                rel = os.path.relpath(root, mount_dir)
                target_root = os.path.join(out_dir, rel) if rel != "." else out_dir
                os.makedirs(target_root, exist_ok=True)
                for f in files:
                    src = os.path.join(root, f)
                    dst = os.path.join(target_root, f)
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.copy2(src, dst)
        print("Cópia concluída.")
    finally:
        try:
            run(["umount", mount_dir])
        except subprocess.CalledProcessError:
            try:
                run(["sudo", "umount", mount_dir])
            except subprocess.CalledProcessError as e:
                print("Erro ao desmontar:", e, file=sys.stderr)
        try:
            os.rmdir(mount_dir)
        except OSError:
            pass

def find_latest_iso(downloads_folder):
    downloads = Path(downloads_folder).expanduser()
    if not downloads.exists():
        return None
    isos = list(downloads.glob("*.iso"))
    if not isos:
        return None
    # Escolhe o mais recente
    return max(isos, key=lambda f: f.stat().st_mtime)

def main():
    parser = argparse.ArgumentParser(description="Extrai uma ISO. Se nenhum argumento for passado, procura a ISO mais recente na pasta Downloads.")
    parser.add_argument("iso", nargs="?", help="Caminho para a ISO (opcional)")
    parser.add_argument("out", nargs="?", help="Diretório de saída (opcional)")
    parser.add_argument("--force-7z", action="store_true", help="Forçar uso do 7z mesmo em Linux")
    args = parser.parse_args()

    iso_path = args.iso
    out_dir = args.out

    # Se não passou ISO, procura na Downloads
    if not iso_path:
        iso_path_obj = find_latest_iso("~/Downloads")
        if not iso_path_obj:
            print("Nenhuma ISO encontrada na pasta ~/Downloads. Por favor, baixe uma ISO ou passe o caminho manualmente.")
            sys.exit(1)
        iso_path = str(iso_path_obj)
        print(f"ISO mais recente encontrada: {iso_path}")

    iso_path = os.path.abspath(iso_path)

    # Se não passou saída, cria padrão
    if not out_dir:
        base_name = Path(iso_path).stem
        out_dir = os.path.join(str(Path.home()), "Documents", f"ISO_Extraido_{base_name}")
        print(f"Pasta de saída padrão: {out_dir}")

    os.makedirs(out_dir, exist_ok=True)

    tried = []
    if platform.system() == "Linux" and not args.force_7z:
        try:
            print("Tentando montar a ISO via loop (Linux)...")
            mount_loop_linux_and_copy(iso_path, out_dir)
            print("Operação concluída com montagem loop.")
            return
        except Exception as e:
            tried.append(("mount_loop", str(e)))
            print("Montagem via loop falhou:", e)

    try:
        print("Tentando extrair com 7z...")
        extract_with_7z(iso_path, out_dir)
        print("Operação concluída com 7z.")
        return
    except Exception as e:
        tried.append(("7z", str(e)))
        print("Extração com 7z falhou:", e)

    print("\nNão foi possível extrair a ISO automaticamente. Resumo das tentativas:")
    for method, reason in tried:
        print(f" - {method}: {reason}")
    sys.exit(1)

if __name__ == "__main__":
    main()
