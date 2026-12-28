#!/usr/bin/env python3
"""Avisos de estafas del INCIBE para la web: los descarga del canal oficial y dice cómo protege TuEscudo.

Uso: python avisos.py   → guarda datos/avisos.json (luego construir_web.py los pone en la web).
Se puede ejecutar a diario (por ejemplo con GitHub Actions) para que la web esté siempre al día.
De cada aviso solo se guarda el título, la fecha, el enlace y una frase de resumen: el aviso completo
se lee en la web del INCIBE.
"""
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from textos import T

FEED = "https://www.incibe.es/ciudadania/avisos/feed"
DESTINO = Path(__file__).resolve().parent / "datos" / "avisos.json"
MAXIMO = 12

# Palabras del aviso → qué hace TuEscudo (el primero que encaja).
PROTECCION = [
    (r"\bqr\b", "📷", "Escanear QR te dice a dónde lleva un código antes de abrirlo."),
    (r"wifi|wi-fi|red p[uú]blica", "📶", "En wifis públicas TuEscudo cifra todo solo y avisa de las wifis falsas."),
    (r"whatsapp|vincular", "🔐", "Protección en mis cuentas te ayuda a activar la verificación en dos pasos de WhatsApp; y si llega un enlace, Analizar mensajes lo revisa."),
    (r"llamad|vishing", "📞", "Bloqueo de llamadas frena las comerciales y las del extranjero, y avisa de números ocultos."),
    (r"\bapps?\b|aplicaci[oó]n|instal|apk|malware|troyano", "📲", "Análisis de mis apps avisa de apps peligrosas y salta al instalar una de control remoto."),
    (r"tienda|anuncio|compra", "🛡️", "El escudo bloquea las webs de estafa conocidas, también las que se esconden detrás de anuncios engañosos."),
    (r"sms|smishing|correo|email|mensaje|enlace|phishing|suplant|notificaci", "📩",
     "Analizar mensajes revisa los enlaces y el escudo bloquea las webs de estafa conocidas."),
    (r"contrase[nñ]a|filtraci|brecha", "🔎", "Vigilar mis datos te avisa si tu correo aparece en una filtración."),
]
PROTECCION_GENERAL = ("🛡️", "TuEscudo revisa mensajes, enlaces, QR, wifis, llamadas y apps por ti, sin que tengas que hacer nada.")


def proteccion(*texto: str):
    for t in texto:  # primero el título y el resumen; si nada encaja, el aviso completo
        for patron, emoji, frase in PROTECCION:
            if re.search(patron, t.lower()):
                return emoji, frase
    return PROTECCION_GENERAL


def limpiar(fragmento: str) -> str:
    t = html.unescape(fragmento)
    t = re.sub(r"<(style|script)\b.*?</\1>", " ", t, flags=re.S | re.I)  # código de estilo que algunas webs meten en el RSS
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"@import\s+url\([^)]*\)\s*;?", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def primera_frase(texto: str) -> str:
    texto = re.sub(r"^¿Hay un nuevo timo circulando\?\s*", "", texto)  # entradilla fija de Maldita
    frase = re.split(r"(?<=[.!?])\s", texto, maxsplit=1)[0] if texto else ""
    return frase if len(frase) <= 220 else frase[:217].rsplit(" ", 1)[0] + "…"


def resumen(descripcion_html: str) -> str:
    """Una frase de resumen. Avisos del INCIBE: su campo «Descripción»; resto: el principio del texto."""
    d = html.unescape(descripcion_html)
    m = re.search(r'field__label">\s*Descripci[oó]n\s*</div>(.*?)</div>', d, re.S)
    texto = limpiar(m.group(1)) if m else limpiar(d)
    texto = re.sub(r"^Desde INCIBE (hemos|se ha)[^.]*?consultas[^.]*\.\s*", "", texto)
    texto = re.sub(r"^.*?\d{2}/\d{2}/\d{4} - \d{2}:\d{2}\s*", "", texto)  # cabecera de fecha del blog del INCIBE
    return primera_frase(texto)


# Fuentes: los avisos oficiales del INCIBE, sus consejos para la ciudadanía y los timos que recoge Maldita.es
# (publican mucho más a menudo). De Maldita solo se quedan las noticias que hablan de estafas.
FUENTES = [
    {"url": "https://www.incibe.es/ciudadania/avisos/feed", "nombre": "Aviso del INCIBE", "web": "incibe.es", "filtrar": False},
    {"url": "https://www.incibe.es/ciudadania/blog/feed", "nombre": "Consejo del INCIBE", "web": "incibe.es", "filtrar": False},
    {"url": "https://maldita.es/timo/feed/", "nombre": "Maldita.es", "web": "maldita.es", "filtrar": True},
]
ESTAFA = re.compile(r"\b(estafa|estafas|estafador|timo|timos|fraude|fraudulent[oa]s?|phishing|smishing|vishing|suplant\w*|"
                    r"ciberdelincuent\w*|enga[nñ]o|hackeo|robo de cuentas?|se hacen? pasar|hacerse pasar|robar|roban|"
                    r"web falsa|falsa web|tienda falsa)\b", re.I)
MESES_MAXIMO = 8


def fecha_iso(item, desc) -> str:
    m = re.search(r'datetime="(\d{4}-\d{2}-\d{2})', html.unescape(desc))
    if m:
        return m.group(1)
    pub = item.findtext("pubDate", "")
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(pub).date().isoformat()
    except (TypeError, ValueError):
        return ""


def leer_fuente(f):
    req = urllib.request.Request(f["url"], headers={"User-Agent": "Mozilla/5.0 (web de TuEscudo; avisos)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raiz = ET.fromstring(r.read())
    salida = []
    for item in raiz.iter("item"):
        titulo = limpiar(item.findtext("title", ""))
        enlace = item.findtext("link", "").strip()
        desc = item.findtext("description", "")
        if not titulo or not enlace.startswith("https://"):
            continue
        frase = resumen(desc)
        if f["filtrar"] and not (ESTAFA.search(titulo) or ESTAFA.search(frase)):
            continue
        emoji, protege = proteccion(titulo + " " + frase, limpiar(desc)[:1500])
        clave = next((k for k, v in T["es"]["protege"].items() if v == protege), "general")
        salida.append({"titulo": titulo, "enlace": enlace, "fecha": fecha_iso(item, desc), "resumen": frase,
                       "emoji": emoji, "protege": protege, "clave": clave, "fuente": f["nombre"], "web": f["web"]})
    return salida


def main():
    from datetime import date, timedelta
    limite = (date.today() - timedelta(days=30 * MESES_MAXIMO)).isoformat()
    avisos, fallos = [], []
    for f in FUENTES:
        try:
            avisos += leer_fuente(f)
        except Exception as e:  # una fuente caída no impide actualizar con las demás
            fallos.append(f"{f['nombre']}: {e}")
    avisos = [a for a in avisos if a["fecha"] >= limite]
    avisos.sort(key=lambda a: a["fecha"], reverse=True)
    vistos, unicos = set(), []
    for a in avisos:
        if a["enlace"] not in vistos:
            vistos.add(a["enlace"])
            unicos.append(a)
    unicos = unicos[:MAXIMO]
    if not unicos:
        sys.exit("Ninguna fuente ha devuelto avisos; se deja el archivo anterior. " + "; ".join(fallos))
    DESTINO.parent.mkdir(exist_ok=True)
    DESTINO.write_text(json.dumps(unicos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(unicos)} avisos guardados en {DESTINO}" + (f" (fallaron: {'; '.join(fallos)})" if fallos else ""))


if __name__ == "__main__":
    main()
