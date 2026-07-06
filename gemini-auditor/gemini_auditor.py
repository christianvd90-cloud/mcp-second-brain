#!/usr/bin/env python3
"""
Gemini Auditor - Auditor externo de tu Second Brain.

Empaqueta todos los .md de tu base de conocimiento, los envía a Gemini para un
análisis de consistencia (contradicciones entre reglas, riesgos no mitigados,
mejoras), y guarda el reporte en decisions/gemini-audit-latest.md.

SDK: google-genai (actual, no el legacy google-generativeai)
Modelo: configurable via AUDIT_MODEL (ver abajo)
API key: se lee de ~/second-brain/.env (NO se versiona, NO se indexa)

Uso:
    cd ~/second-brain
    source venv/bin/activate
    python3 .second-brain/scripts/gemini-auditor.py
"""

import os
import sys
import glob
from datetime import datetime

try:
    from google import genai
    from google.genai import types
except ImportError:
    print("[ERROR] Falta el SDK. Instala con:")
    print("        pip install google-genai")
    sys.exit(1)

# ==========================================
# 1. Configuracion de rutas
# ==========================================
SECOND_BRAIN_PATH = os.path.expanduser("~/second-brain")
REPORT_PATH = os.path.join(SECOND_BRAIN_PATH, "decisions", "gemini-audit-latest.md")
ENV_PATH = os.path.join(SECOND_BRAIN_PATH, ".env")

# Modelo de auditoria. Ajusta según disponibilidad/costo (ej. variante "flash" para más rápido/barato).
AUDIT_MODEL = "gemini-2.5-pro"

# Nombres/segmentos de ruta que NUNCA deben entrar al contexto enviado a Gemini
EXCLUDE_SEGMENTS = (
    ".second-brain",   # indices, scripts, metadata
    "venv",            # entorno virtual
    ".env",            # credenciales
    "gemini-audit",    # cualquier reporte de auditoria previo (evita loops)
    "TEMPLATE",        # plantillas sin rellenar (ruido)
)


# ==========================================
# 2. Cargar API key desde .env
# ==========================================
def load_api_key():
    """Lee GEMINI_API_KEY de ~/second-brain/.env sin dependencias externas."""
    # Prioridad 1: variable de entorno ya presente
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key

    # Prioridad 2: archivo .env
    if not os.path.exists(ENV_PATH):
        print(f"[ERROR] No existe {ENV_PATH}")
        print("        Crea el archivo con esta linea (sin comillas):")
        print("        GEMINI_API_KEY=tu_clave_aqui")
        sys.exit(1)

    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("GEMINI_API_KEY"):
                # soporta GEMINI_API_KEY=valor  y  export GEMINI_API_KEY=valor
                _, _, value = line.partition("=")
                value = value.strip().strip('"').strip("'")
                if value:
                    return value

    print(f"[ERROR] No se encontro GEMINI_API_KEY dentro de {ENV_PATH}")
    sys.exit(1)


# ==========================================
# 3. Recoleccion de datos
# ==========================================
def gather_second_brain_context(base_path):
    context = ""
    file_count = 0
    search_pattern = os.path.join(base_path, "**", "*.md")

    for filepath in sorted(glob.iglob(search_pattern, recursive=True)):
        # Excluir rutas sensibles o ruidosas
        if any(seg in filepath for seg in EXCLUDE_SEGMENTS):
            continue

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            rel = filepath.replace(base_path, "")
            context += f"\n\n--- INICIO DE ARCHIVO: {rel} ---\n"
            context += content
            context += "\n--- FIN DE ARCHIVO ---\n"
            file_count += 1
        except Exception as e:
            print(f"[WARN] Error leyendo {filepath}: {e}")

    return context, file_count


# ==========================================
# 4. Prompt de auditoria
# ==========================================
def generate_audit_prompt(context):
    today = datetime.now().strftime("%Y-%m-%d")
    return f"""Actua como un auditor experto de sistemas de software y deuda tecnica.
A continuacion te proporcionare el volcado completo de mi "Segundo Cerebro" de desarrollo.

Analiza la informacion, detecta contradicciones entre las reglas documentadas,
identifica riesgos no mitigados y propon mejoras concretas.

Devuelve tu analisis EXACTAMENTE en el siguiente formato Markdown:

# [AUDITORIA-IA] Reporte de Consistencia y Mejora Continua
**Fecha:** {today}
**Modelo:** {AUDIT_MODEL}

## 1. Resumen Ejecutivo
[Resumen de 3-5 lineas]

## 2. Inconsistencias y Riesgos Detectados
| ID | Ubicacion (Archivo) | Severidad | Descripcion del Hallazgo | Accion Recomendada |
| :--- | :--- | :--- | :--- | :--- |
[Una fila por hallazgo. Severidad: CRITICA / ALTA / MEDIA / BAJA]

## 3. Contexto Ampliado para Claude (Payload)
[Instrucciones directas y accionables para que Claude las ejecute. Se especifico:
que archivo tocar, que cambio hacer, y por que. No incluyas claves ni secretos.]

---
AQUI ESTA EL CONTENIDO DEL SEGUNDO CEREBRO:
{context}
"""


# ==========================================
# 5. Main
# ==========================================
def main():
    print("[1/4] Cargando API key...")
    api_key = load_api_key()

    print("[2/4] Empaquetando Segundo Cerebro...")
    context, n = gather_second_brain_context(SECOND_BRAIN_PATH)
    if not context:
        print("[ERROR] No se encontraron archivos Markdown para auditar.")
        return
    print(f"        {n} archivos empaquetados ({len(context):,} caracteres)")

    print(f"[3/4] Enviando a Gemini ({AUDIT_MODEL})...")
    client = genai.Client(api_key=api_key)
    prompt = generate_audit_prompt(context)

    try:
        response = client.models.generate_content(
            model=AUDIT_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3,  # auditoria: mas determinista
            ),
        )
    except Exception as e:
        print(f"[ERROR] Fallo la llamada a Gemini: {e}")
        print("        Verifica: (1) API key valida, (2) modelo disponible,")
        print(f"        (3) prueba cambiar AUDIT_MODEL a otra variante disponible.")
        sys.exit(1)

    text = getattr(response, "text", None)
    if not text:
        print("[ERROR] Gemini devolvio una respuesta vacia.")
        sys.exit(1)

    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    print(f"[4/4] Escribiendo reporte en {REPORT_PATH}...")
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(text)

    print("\n[OK] Auditoria completada.")
    print(f"     Reporte: {REPORT_PATH}")
    print("     Pidele a Claude que lea el reporte y ejecute la seccion 3.")


if __name__ == "__main__":
    main()
