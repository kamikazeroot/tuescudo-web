#!/usr/bin/env python3
"""Copia la web a la carpeta del repositorio público (../publicar-web) y, si se pide, la sube.

Uso:
    python publicar.py            # copia web/ y web-fuentes/ (sin lo privado) a ../publicar-web
    python publicar.py --subir    # además hace commit y push (GitHub Pages la publica sola)

Nunca se copian: la clave de la zona de aprendizaje, su contenido sin cifrar ni archivos temporales.
"""
import fnmatch
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
DESTINO = RAIZ / "publicar-web"

# Lo que NUNCA se publica (además de lo que diga web-fuentes/.gitignore).
PRIVADO = ["CLAVE-CLASES.txt", "clases-contenido.html", "guia-imprimible*.html", "__pycache__", "*.pyc"]


def ignorar(_carpeta, nombres):
    return [n for n in nombres if any(fnmatch.fnmatch(n, p) for p in PRIVADO)]


def copiar():
    for nombre in ("web", "web-fuentes"):
        destino = DESTINO / nombre
        if destino.exists():
            shutil.rmtree(destino)
        shutil.copytree(RAIZ / nombre, destino, ignore=ignorar)
    # La tarea automática de GitHub vive en .github/workflows.
    flujos = DESTINO / ".github" / "workflows"
    flujos.mkdir(parents=True, exist_ok=True)
    for f in (AQUI / "github" / "workflows").glob("*.yml"):
        shutil.copy2(f, flujos / f.name)
    shutil.copy2(AQUI / ".gitignore", DESTINO / ".gitignore")
    # Comprobación final: nada privado en la copia.
    malos = [p for p in DESTINO.rglob("*") if any(fnmatch.fnmatch(p.name, x) for x in PRIVADO) and ".git" not in p.parts]
    if malos:
        sys.exit("¡Se ha colado algo privado! " + ", ".join(map(str, malos)))
    print(f"Copiado en {DESTINO}")


def subir():
    def git(*args):
        subprocess.run(["git", "-C", str(DESTINO), *args], check=True)
    git("pull", "--rebase", "--autostash")
    copiar()
    git("add", "-A")
    if subprocess.run(["git", "-C", str(DESTINO), "diff", "--cached", "--quiet"]).returncode != 0:
        git("commit", "-m", "Web actualizada")
        git("push")
        print("Subida: GitHub Pages la publica en un par de minutos.")
    else:
        print("No había cambios.")


if __name__ == "__main__":
    DESTINO.mkdir(exist_ok=True)
    if "--subir" in sys.argv:
        subir()
    else:
        copiar()
