# Agente Organizador de Tareas — MCP + Skills

Agente local que lee un archivo `TODO.md`, prioriza las tareas y genera un plan semanal usando un MCP server propio y una skill estructurada.

## Requisitos

- Python 3.10 o superior
- Variable de entorno `ANTHROPIC_API_KEY` configurada

## Instalación

```bash
pip install mcp anthropic
```

## Estructura

```
agenteindividual/
  mcp-server/
    server.py          # MCP server con 3 tools
    requirements.txt
  agent/
    agent.py           # Cliente/agente que consume tools + skill
    requirements.txt
  skills/
    organizador-tareas.md   # Skill con procedimiento y validación
  data/
    TODO.md            # Archivo de tareas de entrada
    plan_semanal.md    # Generado al ejecutar el agente
  README.md
```

## Tools MCP expuestas

| Tool | Descripción |
|------|-------------|
| `listar_archivos_data` | Lista archivos en la carpeta `data/` |
| `leer_tareas` | Lee y parsea un archivo de tareas Markdown |
| `guardar_resultado` | Guarda el plan generado en `data/` |

## Cómo ejecutar

### Paso 1 — Verificar que el server funciona (opcional)

```bash
python mcp-server/server.py
```

Inicia el servidor MCP en modo stdio. Ctrl+C para salir.

### Paso 2 — Ejecutar el agente

```bash
python agent/agent.py
```

El agente:
1. Arranca el MCP server como subproceso
2. Descubre las tools disponibles
3. Lee `data/TODO.md` usando la tool `leer_tareas`
4. Genera el plan semanal con Claude Sonnet
5. Guarda el resultado en `data/plan_semanal.md`

## Salida esperada

El agente genera `data/plan_semanal.md` con:
- Resumen de tareas (totales, pendientes, completadas)
- Tareas clasificadas por prioridad (Alta / Media / Baja)
- Plan diario distribuido de lunes a viernes
- Checklist de validación

## Configuración de la API key

Windows PowerShell:
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```

Windows CMD:
```cmd
set ANTHROPIC_API_KEY=sk-ant-...
```
