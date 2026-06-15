# Skill: Organizador de Tareas con Plan Semanal

## Nombre
organizador-tareas

## Descripcion
Organiza las tareas pendientes de un archivo TODO.md, las prioriza por urgencia e importancia, y genera un plan semanal estructurado en Markdown. Guarda el resultado en un archivo de salida.

### Cuándo usar esta skill
- El usuario quiere saber en qué trabajar esta semana.
- Existe un archivo TODO.md con tareas mezcladas sin prioridad clara.
- Se necesita un plan diario ordenado a partir de una lista desordenada.

### Cuándo NO usar esta skill
- El archivo TODO.md no existe o está vacío.
- El usuario solo quiere consultar tareas sin generar un plan.
- Las tareas requieren información externa que no está en el archivo.

---

## Inputs esperados
- `ruta_todo`: ruta al archivo de tareas (por defecto: `data/TODO.md`)
- `nombre_salida`: nombre del archivo de salida (por defecto: `plan_semanal.md`)

### Preguntas si falta información
- Si no se especifica el archivo, preguntar: "¿En qué archivo están tus tareas?"
- Si no se indica el nombre de salida, usar `plan_semanal.md` por defecto.

---

## Pasos del procedimiento

### Paso 1 — Listar archivos disponibles
Invocar tool MCP: `listar_archivos_data`
- Verificar que el archivo TODO.md existe en la carpeta data/.
- Si no existe, informar al usuario y detener.

### Paso 2 — Leer las tareas
Invocar tool MCP: `leer_tareas` con `ruta = "data/TODO.md"`
- Obtener la lista de tareas pendientes y completadas.
- Identificar secciones (Universidad, Trabajo, Personal, Urgente).

### Paso 3 — Analizar y priorizar (razonamiento del agente)
Sin herramienta MCP adicional: el agente razona sobre los datos.
- Clasificar tareas por urgencia (alta / media / baja) considerando:
  * Tareas en sección "Esta Semana" → urgencia ALTA
  * Tareas académicas con entrega implícita → urgencia ALTA o MEDIA
  * Tareas personales sin fecha → urgencia BAJA o MEDIA
- Asignar día de la semana sugerido (Lunes a Viernes).
- No asignar más de 4 tareas por día.

### Paso 4 — Generar el plan semanal
Construir el contenido Markdown con este formato exacto:

```
# Plan Semanal — [fecha generación]

## Resumen
- Total tareas pendientes: N
- Total tareas completadas: N
- Distribución: Alta(N) / Media(N) / Baja(N)

## Tareas por Prioridad

### Alta Prioridad
- [ ] Tarea (Sección) — Día sugerido

### Media Prioridad
- [ ] Tarea (Sección) — Día sugerido

### Baja Prioridad
- [ ] Tarea (Sección) — Día sugerido

## Plan Diario

### Lunes
- [ ] Tarea 1
- [ ] Tarea 2

### Martes
...

## Checklist de Validación
- [x] Se leyeron todas las tareas pendientes del archivo
- [x] No hay más de 4 tareas asignadas por día
- [x] Las tareas urgentes están en lunes/martes
- [x] El archivo fue guardado correctamente
- [x] El resumen refleja los conteos reales
```

### Paso 5 — Guardar el resultado
Invocar tool MCP: `guardar_resultado` con el contenido generado y `nombre_archivo = "plan_semanal.md"`
- Verificar que `exito == true` en la respuesta.
- Reportar la ruta del archivo guardado al usuario.

---

## Formato fijo del output al usuario

```
=== PLAN SEMANAL GENERADO ===

Archivo leído   : data/TODO.md
Tareas totales  : N
Pendientes      : N
Completadas     : N

PRIORIDAD ALTA  : N tareas
PRIORIDAD MEDIA : N tareas
PRIORIDAD BAJA  : N tareas

Archivo guardado: data/plan_semanal.md

CHECKLIST DE VALIDACIÓN:
[OK] Tareas leídas del archivo real
[OK] Prioridades asignadas
[OK] Plan diario generado (lunes a viernes)
[OK] Resultado guardado en disco
[OK] Conteos verificados
```

---

## Checklist de validación (mínimo 5 puntos)

1. Las tareas mostradas coinciden con las del archivo TODO.md (sin inventar tareas).
2. El conteo de pendientes y completadas es correcto según los datos leídos.
3. Ningún día tiene más de 4 tareas asignadas.
4. Las tareas de la sección "Urgente" aparecen en los primeros días de la semana.
5. El archivo plan_semanal.md existe en disco después de la ejecución.
6. El resumen final al usuario incluye todos los campos del formato fijo.
7. No se modificó ni eliminó el archivo TODO.md original.
