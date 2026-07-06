#!/usr/bin/env python3
"""
Instalador del Gemini Auditor para tu Second Brain.

Que hace:
  1. Copia gemini_auditor.py a ~/second-brain/.second-brain/scripts/
  2. Crea/actualiza ~/second-brain/.gitignore para NO versionar .env ni venv ni reportes
  3. Crea ~/second-brain/.env de ejemplo (si no existe) para que pongas tu clave
  4. Te imprime los pasos finales (crear venv, instalar SDK, correr)

NO instala paquetes ni toca tu venv: eso lo haces tu en los pasos finales,
para que veas exactamente que se ejecuta.

Uso:
    python3 install_gemini_auditor.py
"""
import os
import shutil
import stat

HOME = os.path.expanduser("~")
SB = os.path.join(HOME, "second-brain")
SCRIPTS_DIR = os.path.join(SB, ".second-brain", "scripts")
AUDITOR_DEST = os.path.join(SCRIPTS_DIR, "gemini-auditor.py")
GITIGNORE_PATH = os.path.join(SB, ".gitignore")
ENV_PATH = os.path.join(SB, ".env")

# El script real vive junto a este instalador
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
AUDITOR_SOURCE = os.path.join(THIS_DIR, "gemini_auditor.py")

GITIGNORE_LINES = [
    "# Credenciales - NUNCA versionar",
    ".env",
    "",
    "# Entorno virtual",
    "venv/",
    "",
    "# Reportes de auditoria generados",
    "decisions/gemini-audit-latest.md",
    "",
    "# Indices internos del Second Brain",
    ".second-brain/index/",
]

ENV_EXAMPLE = "# Pega tu clave de Gemini aqui (sin comillas). Este archivo NO se versiona.\nGEMINI_API_KEY=\n"


def write_auditor():
    os.makedirs(SCRIPTS_DIR, exist_ok=True)
    shutil.copyfile(AUDITOR_SOURCE, AUDITOR_DEST)
    st = os.stat(AUDITOR_DEST)
    os.chmod(AUDITOR_DEST, st.st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    print(f"[OK] Auditor instalado: {AUDITOR_DEST}")


def write_gitignore():
    existing = ""
    if os.path.exists(GITIGNORE_PATH):
        with open(GITIGNORE_PATH, "r", encoding="utf-8") as f:
            existing = f.read()
    needed = [ln for ln in GITIGNORE_LINES if ln and not ln.startswith("#")]
    missing = [ln for ln in needed if ln not in existing]
    if missing or not existing:
        with open(GITIGNORE_PATH, "a", encoding="utf-8") as f:
            if existing and not existing.endswith("\n"):
                f.write("\n")
            f.write("\n".join(GITIGNORE_LINES) + "\n")
        print(f"[OK] .gitignore actualizado: {GITIGNORE_PATH}")
    else:
        print(f"[OK] .gitignore ya cubria lo necesario")


def write_env_example():
    if os.path.exists(ENV_PATH):
        print(f"[SKIP] .env ya existe, no lo toco: {ENV_PATH}")
        return
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.write(ENV_EXAMPLE)
    os.chmod(ENV_PATH, 0o600)
    print(f"[OK] .env de ejemplo creado (permisos 600): {ENV_PATH}")


def main():
    if not os.path.isdir(SB):
        print(f"[ERROR] No existe {SB}. Crea primero tu Second Brain.")
        return
    print("Instalando Gemini Auditor...\n")
    write_auditor()
    write_gitignore()
    write_env_example()

    print("\n" + "=" * 55)
    print("PASOS FINALES (ejecutalos tu):")
    print("=" * 55)
    print("")
    print("1. Pon tu clave de Gemini en el .env:")
    print(f"   nano {ENV_PATH}")
    print("   (rellena la linea GEMINI_API_KEY=...)")
    print("")
    print("2. Crea el entorno virtual e instala el SDK:")
    print("   cd ~/second-brain")
    print("   python3 -m venv venv")
    print("   source venv/bin/activate")
    print("   pip install google-genai")
    print("")
    print("3. Corre la primera auditoria:")
    print("   python3 .second-brain/scripts/gemini-auditor.py")
    print("")
    print("El reporte quedara en decisions/gemini-audit-latest.md")


if __name__ == "__main__":
    main()
