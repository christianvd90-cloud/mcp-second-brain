# 🧠 Second Brain: Installation Guide

Tu sistema de conocimiento optimizado para tokens con búsqueda semántica local.

## 📦 Lo que obtienes

✅ Búsqueda inteligente en tus documentos (semantic search)
✅ Inyección automática de contexto en claude-chat
✅ Cero dependencias externas (embeddings locales)
✅ Historial de decisiones y conclusiones
✅ Token savings: 50-60%

## 🚀 Installation (Tu Mac)

### Paso 1: Descargar archivos

Los archivos están disponibles en outputs. Descárgalos a tu Mac:

```
second-brain/
├── README.md
├── QUICK-START.md
├── projects/
│   └── trading-bots/
│       └── my-trading-bot.md
├── learnings/
│   └── trading-wisdom.md
├── decisions/
└── .second-brain/
    ├── config.json
    └── scripts/
        ├── build-index.py
        ├── search.py
        └── claude-chat-with-context.sh
```

### Paso 2: Copiar a tu home

```bash
# Desde tu Mac (donde descargaste)
cp -r ~/Downloads/second-brain ~/second-brain

# Verificar
ls -la ~/second-brain
```

### Paso 3: Instalar dependencias

```bash
pip install sentence-transformers numpy

# Verificar instalación
python3 -c "from sentence_transformers import SentenceTransformer; print('✓ OK')"
```

### Paso 4: Construir índice

```bash
cd ~/second-brain
python .second-brain/scripts/build-index.py
```

**Esperado:**
```
🧠 Building Second Brain Index...
⏳ Loading embedding model...
✓ Model loaded
📄 Found 3 documents
✓ my-trading-bot.md (3 chunks)
✓ trading-wisdom.md (5 chunks)
✓ README.md (1 chunk)
✅ Index built successfully!
```

### Paso 5: Probar

```bash
python .second-brain/scripts/search.py "PARAM_X config"
```

**Debería mostrar:**
```
🔍 Searching: 'PARAM_X config'

✅ Found 1 relevant document

1. [0.945] projects/trading-bots/my-trading-bot.md (chunk 2)
   📝 PARAM_X=8 candles, Purpose: Prevent whipsaws...
```

## 📚 Estructura de documentos

### projects/ — Proyectos activos
```
projects/trading-bots/
├── my-trading-bot.md          ← Tu bot live (incluido como ejemplo)
├── signal-validation.md     ← Crea este con parámetros OFD
├── other-bot.md             ← Restaura desde backup
└── config-winners.md     ← Configuraciones que funcionaron

projects/ml-research/
├── forecasting-integration.md
├── validation-methodology.md
└── research-conclusions.md

projects/api-services/
├── market-summarizer.md
└── data-scraper.md
```

### learnings/ — Conclusiones
```
learnings/trading-wisdom.md        ← Incluido (183 conclusiones)
learnings/bugs-fixed.md             ← Errores resueltos
learnings/failed-strategies.md      ← Qué no funcionó
learnings/anti-patterns.md          ← Anti-patrones identificados
```

### decisions/ — Log de decisiones
```
decisions/2026-07-06-ofd-signal.md      ← Go-live decision
decisions/2026-07-06-bot-tuning.md      ← Parameter variants
decisions-log.md                        ← Historial cronológico
```

## 🔧 Cómo usar

### Búsqueda manual

```bash
# Desde ~/second-brain
python .second-brain/scripts/search.py "tu pregunta" [max_results] [threshold]

# Ejemplos
python .second-brain/scripts/search.py "strategy parameter"
python .second-brain/scripts/search.py "signal validation" 3 0.75
python .second-brain/scripts/search.py "forecasting model integration" 5 0.65
```

### Integración con claude-chat (recomendado)

**Opción A: Manual**
```bash
# 1. Buscar
python .second-brain/scripts/search.py "PARAM_X"

# 2. Copiar sección "CONTEXT FOR CLAUDE"

# 3. Abrir chat
claude-chat

# 4. Pegar contexto + tu pregunta
You> [contexto copiado]
You> ¿Debería cambiar PARAM_X a 12?
```

**Opción B: Script (experimental)**
```bash
# Instalar
chmod +x .second-brain/scripts/claude-chat-with-context.sh
cp .second-brain/scripts/claude-chat-with-context.sh ~/.local/bin/claude-context

# Usar
claude-context "strategy parameter"
```

## 📝 Agregar tus documentos

### Crear nuevo documento

```bash
# Por ejemplo, signal validation parameters
vim ~/second-brain/projects/trading-bots/signal-validation.md
```

### Template básico

```markdown
# [Nombre del proyecto/conclusión]

## Overview/Summary
[1-2 párrafos]

## Key Points
- Point 1
- Point 2
- Point 3

## Details
[Explicación detallada]

## Related
[Link a otros documentos]

## Tags
#tag1 #tag2

---
**Last Updated**: [date]
```

### Rebuild índice

```bash
# Después de agregar/editar documentos
python .second-brain/scripts/build-index.py

# Ya está búsquedable
python .second-brain/scripts/search.py "tu contenido nuevo"
```

## 🎯 Próximos pasos para ti

### Esta semana:
1. ✅ Instala segundo-brain
2. ✅ Prueba búsqueda
3. ✅ Agrega documentos signal validation
4. ✅ Agrega documentos secondary bot recovery
5. ✅ Integra con claude-chat

### Próximas 2 semanas:
- Documenta conclusiones de testing PARAM_X variants
- Documenta resultados de forecasting model integration
- Registra decisiones importantes en decisions/
- Reorganiza bugs-fixed.md con problemas resueltos

### Evaluación (2 semanas después):
- ¿Funciona bien la búsqueda?
- ¿Ahorras tiempo con contexto automático?
- ¿Necesitas pasar a Opción C (Obsidian)?

## 💡 Best Practices

1. **Documentos enfocados**: 1 documento = 1 tema
   - ✅ `my-trading-bot.md` (todo sobre my trading bot)
   - ❌ `trading-and-ml-and-roblox.md` (demasiado)

2. **Actualiza regularmente**: Si cambias config, updatea documento
   - Especialmente: PARAM_X values, ADX thresholds, block rules

3. **Usa tags**: Al final de cada doc, agrega tags para mejor búsqueda
   - `#trading #live #bots #validated`
   - `#research #ml #timesfm`

4. **Versionea**: Todos los .md están en Git, perfectos para control de cambios
   - Opcional: Excluye embeddings del repo
   ```bash
   echo ".second-brain/embeddings/" >> .gitignore
   echo ".second-brain/index/" >> .gitignore
   ```

5. **Rebuild frecuente**: No es caro, hazlo cada vez que agregues docs
   ```bash
   python .second-brain/scripts/build-index.py
   ```

## 🔍 Búsqueda de ejemplos

```bash
# Query sobre trading
python .second-brain/scripts/search.py "PARAM_X config validation"

# Query sobre decisiones
python .second-brain/scripts/search.py "when to go live OFD signal"

# Query sobre bugs
python .second-brain/scripts/search.py "API call parameter error"

# Query vaga (encuentra similar por semántica)
python .second-brain/scripts/search.py "how to validate strategy"
```

## 📊 Stats del Second Brain

```bash
# Ver metadata
cat .second-brain/index/metadata.json | jq '.stats'

# Ver documentos
cat .second-brain/index/metadata.json | jq '.documents[].source_file'
```

## 🐛 Troubleshooting

| Problema | Solución |
|----------|----------|
| `ModuleNotFoundError` | `pip install sentence-transformers numpy` |
| Índice no encontrado | `python .second-brain/scripts/build-index.py` |
| Búsqueda lenta | Normal 1ª vez. Después <100ms. Si persiste: rebuild. |
| Documentos no encontrados | Verifica: en projects/, learnings/, decisions/ y extensión .md |
| Contexto irrelevante | Baja threshold: `search.py "query" 5 0.6` |

## 📞 Soporte

Documentación completa:
- `README.md` — Visión general
- `QUICK-START.md` — Primeros 5 minutos
- `.second-brain/config.json` — Parámetros ajustables
- `.second-brain/scripts/search.py` — Código de búsqueda

---

**¿Listo?**

```bash
cd ~/second-brain
python .second-brain/scripts/build-index.py
python .second-brain/scripts/search.py "PARAM_X"
```

¡Empezamos! 🚀
