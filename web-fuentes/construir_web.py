#!/usr/bin/env python3
"""Construye toda la web de TuEscudo en ../web a partir de las fuentes de esta carpeta, en cada idioma.

Uso:
    python avisos.py          # (opcional) descarga los últimos avisos (INCIBE y Maldita.es)
    python construir_web.py   # crea portada, guías, avisos y privacidad en cada idioma, y la zona de aprendizaje

Idiomas: castellano en la raíz de la web; català, euskara y galego en /ca/, /eu/ y /gl/.
Un idioma se publica cuando existen sus traducciones: paginas/<idioma>/portada.html,
paginas/<idioma>/privacidad.html y guias_<idioma>.py.
"""
import importlib
import json
from datetime import date
from html import escape
from pathlib import Path

import construir_clases
import primeros_pasos
import traer_contrasenas
import sitio
from textos import IDIOMAS, T, fecha

AQUI = Path(__file__).resolve().parent
WEB = AQUI.parent / "web"

ICONO_GUIA = {
    "mensajes-falsos": "message-square-warning", "llamadas-falsas": "phone-off", "qr-trampa": "scan-qr-code",
    "wifi-publica": "wifi", "hijo-en-apuros": "message-circle-heart", "apps-peligrosas": "layout-grid",
    "contrasenas": "key-round", "me-han-estafado": "siren",
}
ICONO_PROTEGE = {"qr": "scan-qr-code", "wifi": "wifi", "whatsapp": "key-round", "llamadas": "phone-off", "apps": "layout-grid",
                 "tiendas": "shield-check", "mensajes": "message-square-warning", "datos": "user-search", "general": "shield-check"}
# Avisos guardados antes de que avisos.py guardara la «clave»: se deduce del emoji.
CLAVE_POR_EMOJI = {"📷": "qr", "📶": "wifi", "🔐": "whatsapp", "📞": "llamadas", "📲": "apps",
                   "🛡️": "tiendas", "📩": "mensajes", "🔎": "datos"}


def ico(nombre):
    return "{{i:" + nombre + "}}"


def guias_de(lang):
    return importlib.import_module("guias" if lang == "es" else f"guias_{lang}").GUIAS


def pagina_fuente(lang, nombre):
    return AQUI / "paginas" / (nombre if lang == "es" else f"{lang}/{nombre}")


def idiomas_disponibles():
    disponibles = []
    for l in IDIOMAS:
        if l == "es" or (pagina_fuente(l, "portada.html").exists() and pagina_fuente(l, "privacidad.html").exists()
                         and (AQUI / f"guias_{l}.py").exists()):
            disponibles.append(l)
    return disponibles


def fecha_larga(lang, iso):
    try:
        return fecha(lang, date.fromisoformat(iso))
    except ValueError:
        return ""


def caja_ayuda(lang, fuentes):
    """«¿Dudas? Llama al 017» con botones en vez de enlaces subrayados."""
    t = T[lang]
    botones = "".join(
        f'<a class="boton boton-secundario" href="{u}" rel="noopener" target="_blank">{ico("external-link")} {escape(n.split(" (")[0].split(",")[0])}</a>'
        for n, u in fuentes if "017" not in n)
    return f"""<div class="ayuda-caja">
      <div class="texto"><span class="chip-ico">{ico('phone')}</span><div><b>{t['dudas_t']}</b><span>{t['linea_017']}</span></div></div>
      <div class="botones"><a class="boton boton-rojo" href="tel:017">{ico('phone')} {t['llamar_017']}</a>{botones}</div>
    </div>"""


def tarjeta_guia(lang, g, base=""):
    return f"""<article class="tarjeta">
  <div class="portadilla">{ico(ICONO_GUIA[g['slug']])}</div>
  <div class="cuerpo-t"><span class="chip">{escape(g['chip'])}</span><h3>{escape(g['titulo'])}</h3><p>{escape(g['resumen'])}</p>
  <a class="boton boton-suave" href="{base}guias/{g['slug']}.html">{ico('book-open')} {T[lang]['leer_guia']}</a></div>
</article>"""


def tarjeta_aviso(lang, a):
    t = T[lang]
    clave = a.get("clave") or CLAVE_POR_EMOJI.get(a.get("emoji"), "general")
    fuente = {"Aviso del INCIBE": t["f_aviso"], "Consejo del INCIBE": t["f_consejo"]}.get(a.get("fuente", "Aviso del INCIBE"), a.get("fuente", ""))
    resumen = f"<p>{escape(a['resumen'])}</p>" if a.get("resumen") else ""
    return f"""<article class="tarjeta">
  <div class="cuerpo-t">
    <span class="fecha">{ico('newspaper')} {escape(fuente)} · {fecha_larga(lang, a['fecha'])}</span>
    <h3 lang="es">{escape(a['titulo'])}</h3>{resumen.replace('<p>', '<p lang="es">', 1)}
    <div class="protege">{ico(ICONO_PROTEGE[clave])}<div><strong>{t['asi_protege']}</strong> {escape(t['protege'][clave])}</div></div>
    <a class="boton boton-suave" href="{escape(a['enlace'])}" rel="noopener" target="_blank">{ico('external-link')} {t['leer_en']} {escape(a.get('web', 'incibe.es'))}{t['en_castellano']}</a>
  </div>
</article>"""


def leer_avisos():
    f = AQUI / "datos" / "avisos.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def ajustar_enlaces(cuerpo, lang, raiz):
    """Lo que está en la raíz de la web (PDF y zona de aprendizaje), visto desde la carpeta del idioma."""
    return (cuerpo.replace('href="descargas/guia-tuescudo.pdf"', f'href="{raiz}descargas/{T[lang]["pdf"]}"')
                  .replace('href="aprendizaje.html"', f'href="{raiz}aprendizaje.html"'))


def escribir(lang, ruta, html):
    destino = WEB / sitio.prefijo(lang) / ruta
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(html, encoding="utf-8")


def construir_idioma(lang, avisos, idiomas):
    t = T[lang]
    raiz = "" if lang == "es" else "../"
    guias = guias_de(lang)
    pag = lambda titulo, desc, cuerpo, ruta, raiz_pag, activo="": sitio.pagina(
        titulo, desc, cuerpo, raiz=raiz_pag, activo=activo, lang=lang, ruta=ruta, idiomas=idiomas)

    # Portada
    cuerpo = pagina_fuente(lang, "portada.html").read_text(encoding="utf-8")
    cuerpo = cuerpo.replace("{{ENLACE_PASOS}}", primeros_pasos.PASOS[lang]["enlace"])
    cuerpo = cuerpo.replace("{{GUIAS}}", "\n".join(tarjeta_guia(lang, g) for g in guias))
    cuerpo = cuerpo.replace("{{AVISOS}}", "\n".join(tarjeta_aviso(lang, a) for a in avisos) or f"<p>{t['av_vacio']}</p>")
    escribir(lang, "index.html", pag(t["portada_tit"], t["portada_desc"], ajustar_enlaces(cuerpo, lang, raiz), "index.html", raiz))

    # Avisos
    tarjetas = "".join(tarjeta_aviso(lang, a) for a in avisos) or f"<p>{t['av_vacio']}</p>"
    cuerpo = f"""<section class="seccion">
  <div class="contenedor">
    <div class="titulo-centro">
      <div class="antetitulo">{ico('newspaper')} {t['av_ante']}</div>
      <h1>{t['av_tit']}</h1>
      <p>{t['av_intro']}</p>
    </div>
    <div class="tarjetas">{tarjetas}</div>
    {caja_ayuda(lang, [("INCIBE", "https://www.incibe.es/ciudadania/avisos"), ("Maldita.es", "https://maldita.es/timo/")])}
  </div>
</section>"""
    escribir(lang, "avisos.html", pag(f"{t['av_titulo_pag']} · TuEscudo", t["av_desc"], cuerpo, "avisos.html", raiz, "avisos"))

    # Índice de guías
    raiz2 = raiz + "../"
    cuerpo = f"""<section class="seccion">
  <div class="contenedor">
    <div class="titulo-centro">
      <div class="antetitulo">{t['gi_ante']}</div>
      <h1>{t['gi_tit']}</h1>
      <p>{t['gi_intro']}</p>
      <p><a class="boton boton-principal" href="{raiz2}descargas/{t['pdf']}" download>{ico('printer')} {t['gi_pdf']}</a></p>
    </div>
    <div class="tarjetas">{"".join(tarjeta_guia(lang, g, "../") for g in guias)}</div>
    <p style="text-align:center;margin-top:32px"><a class="boton boton-secundario" href="primeros-pasos.html">{ico('life-buoy')} {primeros_pasos.PASOS[lang]['titulo']}</a>
    <a class="boton boton-secundario" href="traer-contrasenas.html">{ico('key-round')} {traer_contrasenas.TRAER[lang]['titulo']}</a></p>
  </div>
</section>"""
    escribir(lang, "guias/index.html", pag(f"{t['gi_titulo_pag']} · TuEscudo", t["gi_desc"], cuerpo, "guias/index.html", raiz2, "guias"))

    # Cada guía
    lista = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
    for g in guias:
        otras = [o for o in guias if o["slug"] != g["slug"]][:3]
        cuerpo = f"""<section class="seccion">
  <div class="contenedor guia">
    <nav class="miga" aria-label="{t['g_estas']}"><a href="../index.html">{t['g_inicio']}</a> › <a href="index.html">{t['m_guias']}</a></nav>
    <span class="chip">{ico(ICONO_GUIA[g['slug']])} {escape(g['chip'])}</span>
    <h1 style="margin-top:12px">{escape(g['titulo'])}</h1>
    <p class="entradilla">{g['intro']}</p>
    <h2>{t['g_como']}</h2>
    <p>{g['como']}</p>
    <h2>{t['g_senales']}</h2>
    {lista(g['senales'])}
    <h2>{t['g_hacer']}</h2>
    {lista(g['hacer'])}
    <div class="caja-escudo">
      <h2><svg aria-hidden="true" style="width:40px;height:40px"><use href="#escudo"/></svg>{t['g_escudo']}</h2>
      {lista(g['escudo'])}
      <a class="boton boton-principal" href="../index.html#descargar">{ico('download')} {t['g_quiero']}</a>
    </div>
    {caja_ayuda(lang, g["fuentes"])}
  </div>
</section>
<section class="seccion seccion-suave">
  <div class="contenedor">
    <h2>{t['g_sigue']}</h2>
    <div class="tarjetas">{"".join(tarjeta_guia(lang, o, "../") for o in otras)}</div>
  </div>
</section>"""
        ruta = f"guias/{g['slug']}.html"
        escribir(lang, ruta, pag(f"{g['titulo']} · TuEscudo", g["resumen"], cuerpo, ruta, raiz2, "guias"))

    # Primeros pasos: ayuda del asistente (no es una guía de estafas, no sale en las tarjetas)
    pp = primeros_pasos.PASOS[lang]
    pasos = "".join(f"""<h2 style="display:flex;align-items:center;gap:12px"><span class="chip-ico">{ico(icono)}</span><span>{n}. {escape(tit)}</span></h2>
    <ul>
      <li><strong>{pp['que']}:</strong> {escape(que)}</li>
      <li><strong>{pp['por']}:</strong> {escape(por)}</li>
      <li><strong>{pp['tranq']}:</strong> {escape(tranq)}</li>
    </ul>""" for n, (icono, (tit, que, por, tranq)) in enumerate(zip(primeros_pasos.ICONOS, pp["pasos"]), 1))
    cuerpo = f"""<section class="seccion">
  <div class="contenedor guia">
    <nav class="miga" aria-label="{t['g_estas']}"><a href="../index.html">{t['g_inicio']}</a> › <a href="index.html">{t['m_guias']}</a></nav>
    <span class="chip">{ico('life-buoy')} {pp['chip']}</span>
    <h1 style="margin-top:12px">{pp['titulo']}</h1>
    <p class="entradilla">{pp['intro']}</p>
    <p>{pp['nota']}</p>
    {pasos}
    <div class="caja-escudo">
      <h2><svg aria-hidden="true" style="width:40px;height:40px"><use href="#escudo"/></svg>{pp['quitar_t']}</h2>
      {lista(pp['quitar'])}
    </div>
  </div>
</section>"""
    escribir(lang, "guias/primeros-pasos.html", pag(f"{pp['titulo']} · TuEscudo".replace("TuEscudo · TuEscudo", "TuEscudo"), pp["desc"], cuerpo, "guias/primeros-pasos.html", raiz2, "guias"))

    # Traer las contraseñas de Google a la libreta (enlazada desde la guía de contraseñas)
    tc = traer_contrasenas.TRAER[lang]
    ol = lambda xs: "<ol>" + "".join(f"<li>{x}</li>" for x in xs) + "</ol>"
    cuerpo = f"""<section class="seccion">
  <div class="contenedor guia">
    <nav class="miga" aria-label="{t['g_estas']}"><a href="../index.html">{t['g_inicio']}</a> › <a href="index.html">{t['m_guias']}</a></nav>
    <span class="chip">{ico('key-round')} {tc['chip']}</span>
    <h1 style="margin-top:12px">{tc['titulo']}</h1>
    <p class="entradilla">{tc['intro']}</p>
    <h2>{tc['a_t']}</h2>
    {ol(tc['a'])}
    <p>{tc['a_nota']}</p>
    <h2>{tc['b_t']}</h2>
    {ol(tc['b'])}
    <div class="caja-escudo">
      <h2><svg aria-hidden="true" style="width:40px;height:40px"><use href="#escudo"/></svg>{tc['seg_t']}</h2>
      {lista(tc['seg'])}
      <a class="boton boton-principal" href="../index.html#descargar">{ico('download')} {t['g_quiero']}</a>
    </div>
  </div>
</section>"""
    escribir(lang, "guias/traer-contrasenas.html", pag(f"{tc['titulo']} · TuEscudo", tc["desc"], cuerpo, "guias/traer-contrasenas.html", raiz2, "guias"))

    # Privacidad
    cuerpo = pagina_fuente(lang, "privacidad.html").read_text(encoding="utf-8")
    escribir(lang, "privacidad.html", pag(f"{t['priv_tit']} · TuEscudo", t["priv_desc"], cuerpo, "privacidad.html", raiz))
    return len(guias)


def main():
    avisos = leer_avisos()
    idiomas = idiomas_disponibles()
    for lang in idiomas:
        n = construir_idioma(lang, avisos, idiomas)
        print(f"{lang}: portada, {n} guías, {len(avisos)} avisos y privacidad")
    if construir_clases.CLAVE.exists() or not (WEB / "test" / "index.html").exists():
        construir_clases.main()
    else:  # sin la clave (por ejemplo en GitHub Actions) se conserva la zona de aprendizaje ya cifrada
        print("Zona de aprendizaje: sin clave, se deja la que había.")
    print("Web construida en: " + ", ".join(idiomas))


if __name__ == "__main__":
    main()
