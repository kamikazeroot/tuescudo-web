#!/usr/bin/env python3
"""Construye web/clases.html: pone los códigos QR en el contenido y lo cifra con usuario y contraseña.

Uso:
    python construir_clases.py                     # usa el usuario y la contraseña de CLAVE-CLASES.txt
    python construir_clases.py USUARIO CONTRASEÑA  # cambia la clave (y la guarda en CLAVE-CLASES.txt)

El contenido se cifra (AES-256-GCM con una llave sacada de usuario+contraseña con PBKDF2) con Node,
que ya trae el cifrado incorporado. Sin la clave, nadie puede leer la zona de clases aunque la web
esté publicada. Necesita: Python con "qrcode" y Node 18 o más moderno.
"""
import json
import re
import secrets
import subprocess
import sys
from pathlib import Path

import qrcode
import qrcode.image.svg

import sitio

AQUI = Path(__file__).resolve().parent
WEB = AQUI.parent / "web"
CLAVE = AQUI / "CLAVE-CLASES.txt"

QRS = {
    "segura": "https://www.rtve.es",
    "phishing": "https://phishing.testcategory.com/",
    "correos": "https://correos-entrega.example/pago",
    "wifi_abierta": "WIFI:T:nopass;S:Cafeteria-Gratis;;",
    "wifi_clave": "WIFI:T:WPA;S:Aula-TuEscudo;P:clase2026;;",
    "pago": "BCD\n002\n1\nSCT\n\nAparcamiento Zona Azul\nES9121000418450200051332\nEUR2.50\n\n\nTicket aparcamiento",
    "cripto": "bitcoin:bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh?amount=0.01",
    "app": "market://details?id=com.limpiador.turbo.example",
    "telefono": "tel:017",
    "wifi_aula_abierta": "WIFI:T:nopass;S:Aula-Abierta;;",
    "web": "https://tuescudo.es",
    "libreta": "https://tuescudo.es/test/libreta.html",
    # Imitación de bbva.com con la última «a» cirílica (U+0430): la app y el servidor la bloquean.
    "homografo": "https://www.bbvа.com",
}


def qr_svg(texto: str) -> str:
    img = qrcode.make(texto, image_factory=qrcode.image.svg.SvgPathImage, border=2)
    svg = img.to_string(encoding="unicode")
    # Sin cabecera XML y con tamaño adaptable (lo marca la hoja de estilos).
    svg = svg[svg.index("<svg"):]
    return svg.replace('width="', 'data-w="', 1).replace('height="', 'data-h="', 1)


def leer_clave():
    if len(sys.argv) == 3:
        usuario, contrasena = sys.argv[1].strip(), sys.argv[2]
    elif CLAVE.exists():
        lineas = CLAVE.read_text(encoding="utf-8").splitlines()
        datos = dict(l.split(":", 1) for l in lineas if ":" in l)
        usuario, contrasena = datos["usuario"].strip(), datos["contraseña"].strip()
    else:
        usuario = "profesor"
        contrasena = "-".join(secrets.choice(PALABRAS) for _ in range(3)) + "-" + str(secrets.randbelow(90) + 10)
    CLAVE.write_text(
        "Zona de aprendizaje de la web de TuEscudo. NO subas este archivo a GitHub.\n"
        f"usuario: {usuario}\ncontraseña: {contrasena}\n",
        encoding="utf-8",
    )
    return usuario, contrasena


PALABRAS = ["escudo", "faro", "brujula", "girasol", "candado", "olivo", "puente", "cometa", "ancla", "trigo",
            "naranja", "volcan", "lince", "tomillo", "castaña", "molino", "lucero", "pradera", "roble", "acequia"]


def main():
    usuario, contrasena = leer_clave()
    contenido = (AQUI / "clases-contenido.html").read_text(encoding="utf-8")
    contenido = re.sub(r"<!--.*?-->", "", contenido, flags=re.S).strip()  # los comentarios no se publican
    for nombre, texto in QRS.items():
        contenido = contenido.replace("{{qr:" + nombre + "}}", qr_svg(texto))
    contenido = contenido.replace('href="descargas/', 'href="../descargas/')  # la zona está en /test/
    if "{{qr:" in contenido:
        sys.exit("Falta algún QR en QRS: " + contenido[contenido.index("{{qr:"):][:40])

    entrada = json.dumps({"usuario": usuario.lower(), "contrasena": contrasena, "texto": contenido})
    salida = subprocess.run(["node", str(AQUI / "cifrar.mjs")], input=entrada, capture_output=True, text=True, encoding="utf-8")
    if salida.returncode != 0:
        sys.exit(salida.stderr)
    paquete = salida.stdout.strip()

    # La zona de aprendizaje vive en /test/: no sale en el menú, solo entra quien sabe la dirección.
    oculta = '<meta name="robots" content="noindex, nofollow">' + chr(10)
    carpeta = WEB / "test"
    carpeta.mkdir(exist_ok=True)
    cuerpo = (AQUI / "paginas" / "clases.html").read_text(encoding="utf-8").replace("{{PAQUETE}}", paquete)
    html = sitio.pagina("Zona de aprendizaje · TuEscudo", "Prácticas para proyectar en clase y probar TuEscudo.", cuerpo,
                        raiz="../", activo="clases", ruta="test/index.html", idiomas=["es"], extra_head=oculta)
    (carpeta / "index.html").write_text(html, encoding="utf-8")
    # Práctica de la libreta cifrada: formularios de mentira para guardar y rellenar contraseñas.
    libreta = (AQUI / "paginas" / "test-libreta.html").read_text(encoding="utf-8")
    html = sitio.pagina("Práctica: Mi libreta cifrada · TuEscudo", "Formularios de prueba para la libreta de TuEscudo.", libreta,
                        raiz="../", activo="clases", ruta="test/libreta.html", idiomas=["es"], extra_head=oculta)
    (carpeta / "libreta.html").write_text(html, encoding="utf-8")
    (WEB / "aprendizaje.html").unlink(missing_ok=True)  # la dirección antigua ya no existe
    print(f"web/test/ creada. Usuario: {usuario}  (la contraseña está en {CLAVE.name})")


if __name__ == "__main__":
    main()
