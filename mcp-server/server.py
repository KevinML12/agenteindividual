"""
MCP Server: Organizador de Tareas Local
Expone 3 tools para leer tareas, listar archivos y guardar resultados.
"""

from mcp.server.fastmcp import FastMCP
from pathlib import Path
from datetime import datetime

mcp = FastMCP("organizador-tareas")

# Directorio base del proyecto (dos niveles arriba de este archivo)
BASE_DIR = Path(__file__).parent.parent


@mcp.tool()
def leer_tareas(ruta: str = "data/TODO.md") -> dict:
    """
    Lee un archivo de tareas en formato Markdown y retorna las tareas estructuradas.
    El archivo debe usar el formato: '- [ ] tarea pendiente' o '- [x] tarea completada'.
    Las secciones se detectan con encabezados ## o #.
    """
    try:
        filepath = Path(ruta)
        if not filepath.is_absolute():
            filepath = BASE_DIR / ruta

        if not filepath.exists():
            return {
                "error": f"Archivo no encontrado: {ruta}",
                "tareas": [],
                "total_tareas": 0,
                "pendientes": 0,
                "completadas": 0
            }

        content = filepath.read_text(encoding="utf-8")
        lines = content.split("\n")

        tareas = []
        seccion_actual = "General"

        for line in lines:
            stripped = line.strip()
            if stripped.startswith("## ") or stripped.startswith("# "):
                seccion_actual = stripped.lstrip("#").strip()
            elif stripped.startswith("- [ ]"):
                texto = stripped[5:].strip()
                tareas.append({
                    "texto": texto,
                    "completada": False,
                    "seccion": seccion_actual
                })
            elif stripped.startswith("- [x]") or stripped.startswith("- [X]"):
                texto = stripped[5:].strip()
                tareas.append({
                    "texto": texto,
                    "completada": True,
                    "seccion": seccion_actual
                })

        pendientes = [t for t in tareas if not t["completada"]]
        completadas = [t for t in tareas if t["completada"]]

        return {
            "archivo": str(filepath),
            "total_tareas": len(tareas),
            "pendientes": len(pendientes),
            "completadas": len(completadas),
            "tareas": tareas,
            "ultima_modificacion": datetime.fromtimestamp(
                filepath.stat().st_mtime
            ).isoformat()
        }

    except Exception as e:
        return {"error": str(e), "tareas": [], "total_tareas": 0, "pendientes": 0, "completadas": 0}


@mcp.tool()
def guardar_resultado(contenido: str, nombre_archivo: str = "plan_semanal.md") -> dict:
    """
    Guarda el contenido generado por el agente en la carpeta data/ del proyecto.
    Retorna la ruta del archivo guardado y confirmación de éxito.
    No sobreescribe el archivo TODO.md original por seguridad.
    """
    try:
        if nombre_archivo.strip().lower() == "todo.md":
            return {
                "exito": False,
                "error": "No se permite sobreescribir TODO.md por seguridad."
            }

        output_path = BASE_DIR / "data" / nombre_archivo
        output_path.write_text(contenido, encoding="utf-8")

        return {
            "exito": True,
            "ruta": str(output_path),
            "nombre_archivo": nombre_archivo,
            "bytes_escritos": len(contenido.encode("utf-8")),
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        return {"exito": False, "error": str(e)}


@mcp.tool()
def listar_archivos_data() -> dict:
    """
    Lista todos los archivos disponibles en la carpeta data/ del proyecto.
    Retorna nombre, ruta relativa, tamaño en bytes y fecha de modificación de cada archivo.
    """
    try:
        data_dir = BASE_DIR / "data"

        if not data_dir.exists():
            return {"error": "Carpeta data/ no encontrada", "archivos": [], "total": 0}

        archivos = []
        for f in data_dir.iterdir():
            if f.is_file():
                stat = f.stat()
                archivos.append({
                    "nombre": f.name,
                    "ruta_relativa": f"data/{f.name}",
                    "tamanio_bytes": stat.st_size,
                    "ultima_modificacion": datetime.fromtimestamp(
                        stat.st_mtime
                    ).isoformat()
                })

        archivos.sort(key=lambda x: x["nombre"])

        return {
            "directorio": str(data_dir),
            "total": len(archivos),
            "archivos": archivos
        }

    except Exception as e:
        return {"error": str(e), "archivos": [], "total": 0}


if __name__ == "__main__":
    mcp.run()
