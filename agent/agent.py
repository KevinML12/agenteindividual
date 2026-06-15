"""
Agente Organizador de Tareas
Conecta al MCP server via stdio, descubre tools y orquesta con Claude.
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

import anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SKILL_PATH = Path(__file__).parent.parent / "skills" / "organizador-tareas.md"
SERVER_PATH = Path(__file__).parent.parent / "mcp-server" / "server.py"


def cargar_skill() -> str:
    if SKILL_PATH.exists():
        return SKILL_PATH.read_text(encoding="utf-8")
    return "No se encontró la skill. Proceder con criterio propio."


def separador(titulo: str = ""):
    ancho = 60
    if titulo:
        print(f"\n{'=' * ancho}")
        print(f"  {titulo}")
        print(f"{'=' * ancho}")
    else:
        print(f"{'─' * ancho}")


async def ejecutar_agente():
    separador("Agente Organizador de Tareas — Inicio")
    print(f"  Fecha/Hora : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  MCP Server : {SERVER_PATH.name}")
    print(f"  Skill      : {SKILL_PATH.name}")

    skill = cargar_skill()

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)],
        env=None
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Descubrir tools
            separador("Descubrimiento de Tools MCP")
            tools_response = await session.list_tools()
            tool_names = [t.name for t in tools_response.tools]
            print(f"  Tools disponibles ({len(tool_names)}):")
            for t in tools_response.tools:
                print(f"    • {t.name}: {t.description[:70]}...")

            # Convertir tools MCP al formato Anthropic
            anthropic_tools = []
            for tool in tools_response.tools:
                anthropic_tools.append({
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.inputSchema
                })

            client = anthropic.Anthropic()

            system_prompt = f"""Eres un agente organizador de tareas que sigue una skill estructurada.

{skill}

INSTRUCCIONES ADICIONALES:
- Usa exactamente las tools MCP disponibles para obtener datos reales.
- No inventes tareas que no estén en el archivo.
- Genera el plan siguiendo el formato fijo definido en la skill.
- Al terminar, muestra el resumen con el formato fijo al usuario.
- La fecha actual es {datetime.now().strftime('%d/%m/%Y')}."""

            messages = [
                {
                    "role": "user",
                    "content": (
                        "Organiza mis tareas pendientes del archivo TODO.md y "
                        "genera un plan semanal priorizado. Guarda el resultado "
                        "en plan_semanal.md y muestra el resumen final."
                    )
                }
            ]

            separador("Ejecución Agéntica")
            iteration = 0
            max_iterations = 10

            while iteration < max_iterations:
                iteration += 1
                print(f"\n[Iteración {iteration}] Consultando modelo...")

                response = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=4096,
                    system=system_prompt,
                    tools=anthropic_tools,
                    messages=messages
                )

                tool_uses = [b for b in response.content if b.type == "tool_use"]
                text_blocks = [b for b in response.content if b.type == "text"]

                if text_blocks:
                    for tb in text_blocks:
                        if tb.text.strip():
                            print(f"\n{tb.text}")

                if not tool_uses:
                    break

                # Ejecutar tools MCP
                messages.append({"role": "assistant", "content": response.content})
                tool_results = []

                for tool_use in tool_uses:
                    separador(f"Tool: {tool_use.name}")
                    input_str = json.dumps(tool_use.input, ensure_ascii=False, indent=2)
                    print(f"  Input:\n{input_str}")

                    mcp_result = await session.call_tool(tool_use.name, tool_use.input)
                    result_text = (
                        mcp_result.content[0].text
                        if mcp_result.content
                        else "{}"
                    )

                    # Mostrar resultado truncado
                    display = result_text if len(result_text) <= 400 else result_text[:400] + "..."
                    print(f"  Output:\n{display}")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_use.id,
                        "content": result_text
                    })

                messages.append({"role": "user", "content": tool_results})

                if response.stop_reason == "end_turn":
                    break

            separador("Agente finalizado")
            print(f"  Iteraciones usadas : {iteration}")
            print(f"  Archivo de salida  : data/plan_semanal.md")
            output = Path(__file__).parent.parent / "data" / "plan_semanal.md"
            if output.exists():
                print(f"  Estado             : OK — archivo creado ({output.stat().st_size} bytes)")
            else:
                print(f"  Estado             : El archivo no fue creado.")


if __name__ == "__main__":
    asyncio.run(ejecutar_agente())
