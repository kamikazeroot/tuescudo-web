"""Piezas comunes de todas las páginas de la web de TuEscudo (cabecera, menú, pie)."""
import re
from functools import lru_cache
from html import escape
from pathlib import Path

ICONOS = Path(__file__).resolve().parent / "iconos"


@lru_cache(maxsize=None)
def _svg(nombre: str) -> str:
    s = (ICONOS / f"{nombre}.svg").read_text(encoding="utf-8")
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\s+", " ", s).replace("> <", "><").strip()
    # Solo a la etiqueta <svg>: los rectángulos de dentro necesitan su ancho y alto.
    apertura = re.match(r"<svg[^>]*>", s).group(0)
    return re.sub(r'\s(class|width|height)="[^"]*"', "", apertura) + s[len(apertura):]


def icono(nombre: str, clase: str = "ico") -> str:
    """Icono Lucide (licencia ISC) metido en la página, sin cargar nada de fuera."""
    return _svg(nombre).replace("<svg", f'<svg class="{clase}" aria-hidden="true" focusable="false"', 1)

from primeros_pasos import PASOS
from textos import CODIGO, HTML_LANG, IDIOMAS, NOMBRE_IDIOMA, T

# Banderas pequeñas para el selector de idioma (24 × 16).
BANDERAS = {
    "es": '<svg viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="16" fill="#AA151B"/><rect y="4" width="24" height="8" fill="#F1BF00"/></svg>',
    "ca": '<svg viewBox="0 0 24 18" preserveAspectRatio="none" aria-hidden="true"><rect width="24" height="18" fill="#FCDD09"/>'
          + "".join(f'<rect y="{2 + 4 * i}" width="24" height="2" fill="#DA121A"/>' for i in range(4)) + "</svg>",
    "eu": '<svg viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="16" fill="#D52B1E"/>'
          '<path d="M0 0 24 16M24 0 0 16" stroke="#009B48" stroke-width="2.6"/>'
          '<path d="M12 0v16M0 8h24" stroke="#fff" stroke-width="2.4"/></svg>',
    "gl": '<svg viewBox="0 0 24 16" aria-hidden="true"><rect width="24" height="16" fill="#fff"/>'
          '<path d="M0 0 24 16" stroke="#0099CC" stroke-width="3.6"/></svg>',
}


def prefijo(lang: str) -> str:
    """Carpeta de cada idioma dentro de la web (el castellano va en la raíz)."""
    return "" if lang == "es" else f"{lang}/"

SIMBOLO_ESCUDO = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <linearGradient id="grad-escudo" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#3b82f6"/><stop offset=".55" stop-color="#1f5fbf"/><stop offset="1" stop-color="#143f85"/>
    </linearGradient>
  </defs>
  <symbol id="escudo" viewBox="0 0 64 64">
    <rect x="23" y="3" width="36" height="55" rx="9" fill="none" stroke="currentColor" stroke-width="4.5"/>
    <circle cx="41" cy="10" r="2.2" fill="currentColor"/>
    <path class="logo-hueco" d="M24 16 5.5 22.5v13.2C5.5 48.4 13.6 56.9 24 61c10.4-4.1 18.5-12.6 18.5-25.3V22.5Z" fill="url(#grad-escudo)" stroke-width="5" stroke-linejoin="round"/>
    <path d="M24 21.2 10.5 26v9.7c0 9.6 5.8 16 13.5 19.4" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-linecap="round"/>
    <path d="m16 38.5 5.6 5.6L33 32.6" fill="none" stroke="#fff" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
  </symbol>
</svg>"""


def cabecera(raiz: str, activo: str, lang: str = "es", ruta: str = "index.html", idiomas=None) -> str:
    """raiz: camino hasta la raíz de la web; ruta: esta página dentro de la carpeta de su idioma."""
    t = T[lang]
    base = raiz + prefijo(lang)
    menu = [
        (base + "index.html#que-hace", t["m_que"], ""),
        (base + "index.html#como-funciona", t["m_como"], ""),
        (base + "guias/index.html", t["m_guias"], "guias"),
        (base + "avisos.html", t["m_avisos"], "avisos"),
    ]
    enlaces = "\n".join(
        f'      <a href="{href}"{" aria-current=\"page\"" if clave and clave == activo else ""}>{texto}</a>' for href, texto, clave in menu)
    selector = "".join(
        f'<a href="{raiz}{prefijo(l)}{ruta}" hreflang="{HTML_LANG[l]}" lang="{HTML_LANG[l]}" title="{NOMBRE_IDIOMA[l]}"'
        f'{" aria-current=\"true\"" if l == lang else ""}>{BANDERAS[l]}{CODIGO[l]}</a>'
        for l in (idiomas or IDIOMAS))
    return f"""<a class="saltar" href="#contenido">{t["saltar"]}</a>
{SIMBOLO_ESCUDO}
<header class="cabecera">
  <div class="contenedor">
    <a class="marca" href="{base}index.html" aria-label="{t["inicio_aria"]}"><svg aria-hidden="true"><use href="#escudo"/></svg><span>Tu<b>Escudo</b></span></a>
    <button class="boton-icono abrir-menu" aria-controls="menu" aria-expanded="false" aria-label="{t["abrir_menu"]}">☰</button>
    <nav class="menu" id="menu" aria-label="Menú">
{enlaces}
      <span class="idiomas" role="group" aria-label="{t["idioma"]}">{selector}</span>
    </nav>
  </div>
</header>"""


def pie(raiz: str, lang: str = "es") -> str:
    t = T[lang]
    base = raiz + prefijo(lang)
    return f"""<footer class="pie">
  <div class="contenedor">
    <div class="columnas">
      <div>
        <a class="marca" href="{base}index.html"><svg aria-hidden="true" style="width:44px;height:44px"><use href="#escudo"/></svg><span>Tu<b>Escudo</b></span></a>
        <p style="margin-top:12px;font-size:1.2rem;font-weight:800;color:#fff">{t["eslogan"]}</p>
        <p>{t["pie_sub"]}</p>
      </div>
      <div>
        <ul>
          <li><a href="{base}index.html#que-hace">{t["m_que"]}</a></li>
          <li><a href="{base}guias/index.html">{t["pie_guias"]}</a></li>
          <li><a href="{base}guias/primeros-pasos.html">{PASOS[lang]["pie"]}</a></li>
          <li><a href="{raiz}descargas/{t["pdf"]}" download>{t["pie_pdf"]}</a></li>
          <li><a href="{base}avisos.html">{t["pie_avisos"]}</a></li>
          <li><a href="{base}privacidad.html">{t["pie_priv"]}</a></li>
        </ul>
      </div>
      <div>
        <p>{t["pie_dudas"]}</p>
        <a class="ayuda-017" href="tel:017">{icono("phone")}{t["llama_017"]}</a>
        <p style="margin-top:8px;font-size:.9rem">{t["linea_017"]}</p>
      </div>
    </div>
    <div class="legal">{t["legal"]}</div>
  </div>
</footer>"""


def version() -> str:
    """Huella de la hoja de estilos y el script: si cambian, el navegador no usa la copia vieja."""
    import hashlib
    web = Path(__file__).resolve().parent.parent / "web" / "assets"
    h = hashlib.sha1()
    for f in ("estilo.css", "web.js"):
        h.update((web / f).read_bytes())
    return h.hexdigest()[:8]


def con_iconos(html: str) -> str:
    """Sustituye {{i:nombre}} por el icono."""
    return re.sub(r"\{\{i:([a-z0-9-]+)\}\}", lambda m: icono(m.group(1)), html)


def ocultar_correo(html: str) -> str:
    """El correo se escribe con entidades HTML: se ve y se pulsa igual, pero cuesta más a los robots de spam."""
    codificar = lambda t: "".join(f"&#{ord(c)};" for c in t)
    return html.replace("mailto:info@tuescudo.es", codificar("mailto:info@tuescudo.es")).replace("info@tuescudo.es", codificar("info@tuescudo.es"))


def pagina(titulo: str, descripcion: str, cuerpo: str, raiz: str = "", activo: str = "", extra_head: str = "",
           lang: str = "es", ruta: str = "index.html", idiomas=None) -> str:
    cuerpo = ocultar_correo(con_iconos(cuerpo))
    alternos = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{raiz}{prefijo(l)}{ruta}">\n' for l in (idiomas or IDIOMAS))
    extra_head = alternos + extra_head
    return f"""<!doctype html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(titulo)}</title>
<meta name="description" content="{escape(descripcion)}">
<meta name="theme-color" content="#1c2e4a">
<link rel="icon" href="{raiz}assets/escudo.svg" type="image/svg+xml">
<link rel="stylesheet" href="{raiz}assets/estilo.css?v={version()}">
<script src="{raiz}assets/web.js?v={version()}"></script>
{extra_head}</head>
<body>
{cabecera(raiz, activo, lang, ruta, idiomas)}

<main id="contenido">
{cuerpo}
</main>

{pie(raiz, lang)}
</body>
</html>
"""
