# MCP Second Brain — Terminal Claude + Second Brain local + Auditor Gemini

Stack de desarrollo local que conecta Claude con una base de conocimiento
personal (Second Brain) vía **Model Context Protocol (MCP)**, con un
auditor externo en Gemini para validación cruzada de decisiones.

Construido y probado en un MacBook Pro A1278 (2012, Core i5 Ivy Bridge,
**solo AVX1.0** — incompatible con Claude Code y la mayoría de binarios
ML modernos). Cero dependencias de cloud, cero costo de infraestructura.

## Por qué existe esto

Claude Code y varias librerías ML modernas están compiladas con AVX2,
que procesadores Ivy Bridge (2012 y anteriores) no soportan → `SIGILL`.

En vez de descartar el hardware, este proyecto construye un stack
alternativo:

```
Terminal (zsh) → tmux → claude-chat (CLI puro, curl + API)
                              ↓
                    Second Brain (Markdown + TF-IDF, local)
                              ↓
                    MCP Server (Python stdlib + scikit-learn)
                              ↓
                    Claude Desktop (contexto automático, $0 API)
                              ↓
                    Auditor Gemini (validación externa, opcional)
```

## Componentes

### 1. `terminal/claude-chat.sh`
Cliente de terminal para Claude sin necesidad de la extensión de VS Code.
Usa `curl` + la API de Anthropic directamente. Incluye un delimitador
(`;;`) para evitar que pegar texto multi-línea dispare múltiples
requests accidentalmente.

**Requiere:** variable de entorno `ANTHROPIC_API_KEY`.

```bash
export ANTHROPIC_API_KEY="tu-key-aqui"
./terminal/claude-chat.sh
```

### 2. `mcp-server/second_brain_mcp.py`
Servidor MCP nativo que expone tu Second Brain (documentos Markdown
indexados con TF-IDF) como herramienta que Claude Desktop invoca
automáticamente. Cero tokens de API consumidos en las búsquedas — usa
tu suscripción Pro.

Ver `docs/MCP-INSTALL.md` para la instalación completa.

### 3. `docs/SECOND-BRAIN-INSTALL.md`
Guía para montar tu propia base de conocimiento local: estructura de
carpetas, indexación TF-IDF, búsqueda, y buenas prácticas de
mantenimiento.

### 4. `gemini-auditor/`
Auditor externo que empaqueta tu Second Brain y lo envía a Gemini para
detectar inconsistencias, riesgos no mitigados, y sugerencias de mejora.
Diseñado para ser un segundo par de ojos — **la decisión final siempre
es tuya**, el auditor solo señala.

Incluye filtros que excluyen automáticamente credenciales, reportes
previos, y templates sin rellenar del contexto enviado.

```bash
python3 gemini-auditor/install_gemini_auditor.py
# luego, en ~/second-brain:
#   nano .env         → pega tu GEMINI_API_KEY
#   python3 -m venv venv && source venv/bin/activate
#   pip install google-genai
#   python3 .second-brain/scripts/gemini-auditor.py
```

### 5. `examples/second-brain-example/`
Ejemplo **ficticio** de cómo estructurar documentos para que la
búsqueda TF-IDF funcione bien. No es contenido real de ningún proyecto —
solo para que entiendas el patrón.

## Seguridad

- Ninguna API key vive en el código — todo se lee de variables de
  entorno o de un `.env` con permisos `600`, excluido de git.
- El `.gitignore` recomendado excluye `.env`, `venv/`, índices internos,
  y reportes de auditoría generados.
- El auditor Gemini filtra explícitamente rutas sensibles antes de
  construir el contexto que se envía a la API externa.
- Este repo **no incluye** el contenido real de ningún Second Brain
  personal — solo el código que lo hace funcionar.

## Requisitos

- Python 3.9+ (sin dependencias de compilación pesadas — funciona en
  hardware antiguo)
- `scikit-learn` + `numpy` para indexación TF-IDF
- Claude Desktop (para la integración MCP)
- Cuenta de Anthropic (CLI) y opcionalmente de Google AI Studio (auditor)

## Licencia

MIT — usa, adapta, y construye tu propio Second Brain.

---

*Escrito sobre un MacBook Pro de 2012. Si tu hardware es "demasiado
viejo" para AI development, probablemente no lo sea.*
