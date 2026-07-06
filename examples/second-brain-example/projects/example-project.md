# Ejemplo: Documento de proyecto

> Este es un documento de ejemplo (datos ficticios) para mostrar cómo
> estructurar tu propio Second Brain. Reemplaza esto con tus proyectos reales.

## Overview

Proyecto de ejemplo: un bot de scraping que monitorea precios de un
e-commerce y alerta cuando un producto baja de cierto umbral.

## Arquitectura

- **Lenguaje:** Python 3.11
- **Scheduler:** cron cada 15 minutos
- **Storage:** SQLite local
- **Notificaciones:** Telegram Bot API

## Configuración validada

- Umbral de alerta: 15% de descuento sobre precio histórico
- Ventana de comparación: 30 días
- Rate limit respetado: 1 request cada 3 segundos

## Decisiones clave

1. **SQLite en vez de Postgres** — para un solo usuario, cero overhead
   operacional, y suficiente para el volumen de datos esperado.
2. **Polling en vez de webhooks** — el sitio objetivo no expone webhooks,
   así que el polling con backoff es la única opción viable.

## Lecciones aprendidas

- Los selectores CSS del sitio cambiaron 2 veces en 3 meses → usar
  selectores más robustos (data-attributes en vez de clases de estilo).
- Un rate limit demasiado agresivo generó bloqueos temporales de IP →
  se agregó backoff exponencial.

## Tags

#ejemplo #scraping #python #sqlite

---
**Última actualización:** (fecha de ejemplo)
