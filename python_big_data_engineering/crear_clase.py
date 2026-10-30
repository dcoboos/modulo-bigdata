#!/usr/bin/env python3
"""
Crea la estructura de carpetas de una clase a partir del nombre de la carpeta padre.

Uso (desde python_big_data_engineering):
    python crear_clase.py clase_19_metodos_encapsulamiento
    python crear_clase.py clase_19_metodos_encapsulamiento --titulo "Métodos y encapsulamiento"
    python crear_clase.py clase_19_metodos_encapsulamiento --gitkeep

Resultado:
    clase_19_metodos_encapsulamiento/
    ├── README.md
    ├── teoria/
    ├── ejercicios_basicos/
    ├── ejercicios_intermedios/
    ├── ejercicios_avanzados/
    └── caso_estudio/
"""

import argparse
import re
import sys
from pathlib import Path

SUBCARPETAS = [
    ("teoria", "Ejemplos de teoría"),
    ("ejercicios_basicos", "Ejercicios básicos"),
    ("ejercicios_intermedios", "Ejercicios intermedios"),
    ("ejercicios_avanzados", "Ejercicios avanzados"),
    ("caso_estudio", "Caso de estudio"),
]


def titulo_desde_nombre(nombre: str) -> str:
    """
    'clase_18_clases_objetos' -> 'Clase 18 · Clases objetos'
    (usa --titulo si quieres un título más fino, p. ej. 'Clases y objetos')
    """
    partes = nombre.split("_")
    if len(partes) >= 3 and partes[0].lower() == "clase" and partes[1].isdigit():
        resto = " ".join(partes[2:]).capitalize()
        return f"Clase {partes[1]} · {resto}"
    return nombre.replace("_", " ").capitalize()


def generar_readme(titulo: str) -> str:
    lineas = [f"# {titulo}", "", "## Progreso"]
    for carpeta, etiqueta in SUBCARPETAS:
        lineas.append(f"- [ ] {etiqueta} (`{carpeta}/`)")
    return "\n".join(lineas) + "\n"


def crear_estructura(nombre: str, titulo: str | None, gitkeep: bool) -> int:
    if not re.fullmatch(r"[\w\-]+", nombre):
        print(f"Nombre no válido: '{nombre}'. Usa solo letras, números, '_' o '-'.")
        return 1

    base = Path.cwd() / nombre
    existia = base.exists()

    for carpeta, _ in SUBCARPETAS:
        ruta = base / carpeta
        ruta.mkdir(parents=True, exist_ok=True)
        if gitkeep:
            (ruta / ".gitkeep").touch(exist_ok=True)

    readme = base / "README.md"
    if readme.exists():
        print("README.md ya existe: no se sobrescribe.")
    else:
        readme.write_text(
            generar_readme(titulo or titulo_desde_nombre(nombre)), encoding="utf-8"
        )

    print(f"{'Completada' if existia else 'Creada'} la estructura en: {base}")
    for carpeta, _ in SUBCARPETAS:
        print(f"  - {carpeta}/")
    print("  - README.md")
    print("\nRecuerda copiar los .md de la clase (teoría en teoria/, ejercicios en la raíz)")
    print("y añadir la fila de la clase al README.md común.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Crea la estructura de carpetas de una clase."
    )
    parser.add_argument("nombre", help="Nombre de la carpeta padre, p. ej. clase_19_metodos")
    parser.add_argument("--titulo", help="Título del README (por defecto, se deduce del nombre)")
    parser.add_argument(
        "--gitkeep",
        action="store_true",
        help="Crea un .gitkeep en cada subcarpeta para que Git las suba aunque estén vacías",
    )
    args = parser.parse_args()
    return crear_estructura(args.nombre, args.titulo, args.gitkeep)


if __name__ == "__main__":
    sys.exit(main())
