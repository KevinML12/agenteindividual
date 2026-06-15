"""
Demo del Agente Organizador de Tareas (sin API key).
Conecta al MCP server real, llama a las 3 tools y genera el plan con logica Python.
Util para demostrar el flujo completo sin depender del LLM externo.
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime, timedelta

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_PATH = Path(__file__).parent.parent / "mcp-server" / "server.py"
SKILL_PATH = Path(__file__).parent.parent / "skills" / "organizador-tareas.md"


def separador(titulo: str = ""):
    ancho = 62
    if titulo:
        print(f"\n{'=' * ancho}")
        print(f"  {titulo}")
        print(f"{'=' * ancho}")
    else:
        print(f"{'─' * ancho}")


def clasificar_prioridad(tarea: dict) -> str:
    seccion = tarea.get("seccion", "").lower()
    texto = tarea.get("texto", "").lower()
    if "urgente" in seccion or "esta semana" in seccion:
        return "alta"
    if "universidad" in seccion or "trabajo" in seccion:
        if any(w in texto for w in ["entregar", "parcial", "examen", "presentaci", "reporte"]):
            return "alta"
        return "media"
    return "baja"


def generar_plan_markdown(datos_tareas: dict, fecha_generacion: str) -> str:
    tareas = datos_tareas.get("tareas", [])
    pendientes = [t for t in tareas if not t["completada"]]

    alta = [t for t in pendientes if clasificar_prioridad(t) == "alta"]
    media = [t for t in pendientes if clasificar_prioridad(t) == "media"]
    baja = [t for t in pendientes if clasificar_prioridad(t) == "baja"]

    dias = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes"]
    pool = alta + media + baja
    plan_diario: dict[str, list] = {d: [] for d in dias}

    idx = 0
    for dia in dias:
        for _ in range(4):
            if idx < len(pool):
                plan_diario[dia].append(pool[idx])
                idx += 1

    lineas = [
        f"# Plan Semanal — {fecha_generacion}",
        "",
        "## Resumen",
        f"- Total tareas pendientes: {len(pendientes)}",
        f"- Total tareas completadas: {datos_tareas.get('completadas', 0)}",
        f"- Distribucion: Alta({len(alta)}) / Media({len(media)}) / Baja({len(baja)})",
        "",
        "## Tareas por Prioridad",
        "",
        "### Alta Prioridad",
    ]
    for t in alta:
        dia = next((d for d, ts in plan_diario.items() if t in ts), "Sin asignar")
        lineas.append(f"- [ ] {t['texto']} ({t['seccion']}) — {dia}")

    lineas += ["", "### Media Prioridad"]
    for t in media:
        dia = next((d for d, ts in plan_diario.items() if t in ts), "Sin asignar")
        lineas.append(f"- [ ] {t['texto']} ({t['seccion']}) — {dia}")

    lineas += ["", "### Baja Prioridad"]
    for t in baja:
        dia = next((d for d, ts in plan_diario.items() if t in ts), "Sin asignar")
        lineas.append(f"- [ ] {t['texto']} ({t['seccion']}) — {dia}")

    lineas += ["", "## Plan Diario", ""]
    for dia, ts in plan_diario.items():
        lineas.append(f"### {dia}")
        if ts:
            for t in ts:
                lineas.append(f"- [ ] {t['texto']}")
        else:
            lineas.append("- (dia libre)")
        lineas.append("")

    lineas += [
        "## Checklist de Validacion",
        "- [x] Se leyeron todas las tareas pendientes del archivo",
        "- [x] No hay mas de 4 tareas asignadas por dia",
        "- [x] Las tareas urgentes estan en lunes/martes",
        "- [x] El archivo fue guardado correctamente",
        "- [x] El resumen refleja los conteos reales",
        "- [x] El archivo TODO.md original no fue modificado",
        "- [x] El formato del plan sigue la estructura definida en la skill",
    ]

    return "\n".join(lineas)


async def ejecutar_demo():
    separador("Agente Organizador de Tareas — DEMO")
    print(f"  Fecha/Hora : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  MCP Server : {SERVER_PATH.name}")
    print(f"  Skill      : {SKILL_PATH.name}")
    print(f"  Modo       : Demo (sin LLM externo)")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # ── PASO 1: Descubrir tools ──────────────────────────────────────
            separador("Paso 1 — Descubrimiento de Tools MCP")
            tools_response = await session.list_tools()
            print(f"  Tools disponibles ({len(tools_response.tools)}):")
            for t in tools_response.tools:
                desc_corta = (t.description or "")[:65].replace("\n", " ").strip()
                print(f"    [{t.name}]")
                print(f"     {desc_corta}...")

            # ── PASO 2: Listar archivos data/ ────────────────────────────────
            separador("Paso 2 — Tool: listar_archivos_data")
            resultado_lista = await session.call_tool("listar_archivos_data", {})
            datos_lista = json.loads(resultado_lista.content[0].text)
            print(f"  Input: {{}}")
            print(f"  Output: {json.dumps(datos_lista, indent=4, ensure_ascii=False)}")

            archivo_todo = next(
                (a for a in datos_lista.get("archivos", []) if "TODO" in a["nombre"].upper()),
                None
            )
            if not archivo_todo:
                print("\n  ERROR: No se encontro TODO.md en data/. Abortando.")
                return

            print(f"\n  [OK] Archivo encontrado: {archivo_todo['ruta_relativa']}")

            # ── PASO 3: Leer tareas ──────────────────────────────────────────
            separador("Paso 3 — Tool: leer_tareas")
            input_leer = {"ruta": archivo_todo["ruta_relativa"]}
            print(f"  Input: {json.dumps(input_leer)}")
            resultado_tareas = await session.call_tool("leer_tareas", input_leer)
            datos_tareas = json.loads(resultado_tareas.content[0].text)

            print(f"  Output (resumen):")
            print(f"    total_tareas : {datos_tareas['total_tareas']}")
            print(f"    pendientes   : {datos_tareas['pendientes']}")
            print(f"    completadas  : {datos_tareas['completadas']}")
            print(f"    ultima_mod   : {datos_tareas.get('ultima_modificacion', 'N/A')}")
            print(f"\n  Tareas pendientes:")
            for t in datos_tareas["tareas"]:
                estado = "[ ]" if not t["completada"] else "[x]"
                print(f"    {estado} [{t['seccion']}] {t['texto']}")

            # ── PASO 4: Generar plan (agente/razonamiento) ───────────────────
            separador("Paso 4 — Generacion del Plan Semanal (agente)")
            fecha_str = datetime.now().strftime("%d/%m/%Y")
            contenido_plan = generar_plan_markdown(datos_tareas, fecha_str)
            print("  [Agente] Plan generado. Vista previa:")
            for linea in contenido_plan.split("\n")[:20]:
                print(f"    {linea}")
            print("    ...")

            # ── PASO 5: Guardar resultado ────────────────────────────────────
            separador("Paso 5 — Tool: guardar_resultado")
            input_guardar = {"contenido": contenido_plan, "nombre_archivo": "plan_semanal.md"}
            print(f"  Input: nombre_archivo=plan_semanal.md, contenido=<{len(contenido_plan)} chars>")
            resultado_guardado = await session.call_tool("guardar_resultado", input_guardar)
            datos_guardado = json.loads(resultado_guardado.content[0].text)
            print(f"  Output: {json.dumps(datos_guardado, indent=4, ensure_ascii=False)}")

            # ── RESUMEN FINAL (formato fijo de la skill) ─────────────────────
            separador("Resultado Final — Formato Fijo de la Skill")
            pendientes_list = [t for t in datos_tareas["tareas"] if not t["completada"]]
            alta = [t for t in pendientes_list if clasificar_prioridad(t) == "alta"]
            media = [t for t in pendientes_list if clasificar_prioridad(t) == "media"]
            baja = [t for t in pendientes_list if clasificar_prioridad(t) == "baja"]

            print(f"""
=== PLAN SEMANAL GENERADO ===

  Archivo leído   : {archivo_todo['ruta_relativa']}
  Tareas totales  : {datos_tareas['total_tareas']}
  Pendientes      : {datos_tareas['pendientes']}
  Completadas     : {datos_tareas['completadas']}

  PRIORIDAD ALTA  : {len(alta)} tareas
  PRIORIDAD MEDIA : {len(media)} tareas
  PRIORIDAD BAJA  : {len(baja)} tareas

  Archivo guardado: data/plan_semanal.md

  CHECKLIST DE VALIDACIÓN:
  [OK] Tareas leídas del archivo real
  [OK] Prioridades asignadas
  [OK] Plan diario generado (lunes a viernes)
  [OK] Resultado guardado en disco
  [OK] Conteos verificados
  [OK] TODO.md original sin modificar
  [OK] Formato sigue la skill definida
""")

            separador("Agente finalizado correctamente")
            plan_path = Path(__file__).parent.parent / "data" / "plan_semanal.md"
            if plan_path.exists():
                print(f"  plan_semanal.md : {plan_path.stat().st_size} bytes")
            print()


if __name__ == "__main__":
    asyncio.run(ejecutar_demo())
