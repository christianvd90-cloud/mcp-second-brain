# 🧠 MCP Second Brain — Integración nativa con Claude (sin API tokens)

Esto convierte tu Second Brain en una herramienta que Claude invoca
automáticamente, usando tu suscripción Pro. Cero créditos API.

## Cómo funciona

```
Tú (en Claude Desktop): "¿Debería cambiar este parámetro?"
        ↓
Claude detecta que es sobre tus proyectos
        ↓
Claude invoca automáticamente: search_second_brain("nombre del parámetro")
        ↓
El MCP server busca en ~/second-brain (local, en tu máquina)
        ↓
Claude responde CON tu contexto, sin que copies/pegues nada
```

## Requisitos

1. **Claude Desktop** (la app, no el navegador)
   - Descarga: https://claude.ai/download
   - Es Electron: funciona incluso en Macs antiguos sin AVX2
   - Inicia sesión con tu cuenta Pro

2. **Second Brain ya indexado** (ver `SECOND-BRAIN-INSTALL.md`)

## Instalación (5 minutos)

### Paso 1: Copiar el servidor MCP

```bash
mkdir -p ~/mcp-second-brain
```

```bash
cp mcp-server/second_brain_mcp.py ~/mcp-second-brain/
```

```bash
chmod +x ~/mcp-second-brain/second_brain_mcp.py
```

### Paso 2: Probar que funciona localmente

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | python3 ~/mcp-second-brain/second_brain_mcp.py
```

Deberías ver un JSON con `search_second_brain` y `list_second_brain_docs`.

### Paso 3: Configurar Claude Desktop

Crea o edita el archivo de configuración:

```bash
mkdir -p ~/Library/"Application Support"/Claude
```

```bash
nano ~/Library/"Application Support"/Claude/claude_desktop_config.json
```

Pega esto (reemplaza `YOUR_USERNAME` por tu usuario real de macOS):

```json
{
  "mcpServers": {
    "second-brain": {
      "command": "python3",
      "args": [
        "/Users/YOUR_USERNAME/mcp-second-brain/second_brain_mcp.py"
      ]
    }
  }
}
```

Guarda: `Ctrl+O`, `Enter`, `Ctrl+X`

**IMPORTANTE**: Si el archivo ya existía con otros servers, agrega
`"second-brain"` dentro de `"mcpServers"` sin borrar lo demás.

### Paso 4: Reiniciar Claude Desktop

Cierra COMPLETAMENTE la app (Cmd+Q) y ábrela de nuevo.

### Paso 5: Verificar

En Claude Desktop, busca el ícono de herramientas bajo el cuadro de texto.
Deberías ver "second-brain" con 2 tools.

## Uso

Simplemente pregunta con normalidad:

```
¿Qué configuración quedó para tal parámetro?
```

Claude invocará `search_second_brain` automáticamente. También puedes
forzarlo explícitamente:

```
Busca en mi second brain sobre [tema] y dime qué se decidió
```

O ver qué conocimiento tiene disponible:

```
¿Qué documentos hay en mi second brain?
```

## Mantenimiento

Cuando agregues/edites documentos en `~/second-brain`:

```bash
cd ~/second-brain && python3 .second-brain/scripts/build-index-tfidf.py
```

El MCP lee el índice en cada búsqueda, así que NO necesitas reiniciar
Claude Desktop después de reindexar.

## Troubleshooting

| Problema | Solución |
|----------|----------|
| No aparece el server en Claude Desktop | Verifica el JSON (sin comas extra), reinicia con Cmd+Q |
| "python3 not found" | Cambia "command" a la ruta completa (verifica con `which python3`) |
| Tool devuelve "Índice no encontrado" | Ejecuta `build-index-tfidf.py` |
| Claude no usa la tool automáticamente | Pídelo explícito: "busca en mi second brain..." |

## Logs (si algo falla)

```bash
tail -f ~/Library/Logs/Claude/mcp*.log
```

---

**Resultado final**: Second Brain nativo en Claude, con tu Pro, $0 en API.
