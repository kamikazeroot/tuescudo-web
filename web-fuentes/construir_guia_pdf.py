#!/usr/bin/env python3
"""Guía imprimible de TuEscudo (A4), una por idioma → web/descargas/guia-tuescudo[-ca|-eu|-gl].pdf

Usa los mismos textos que las guías de la web (guias.py) y convierte el HTML a PDF con un navegador
Chromium instalado (Brave, Chrome o Edge) en modo sin ventana.
Uso: python construir_guia_pdf.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from construir_web import ICONO_GUIA, guias_de, idiomas_disponibles
from pdf_textos import P as PDF
from sitio import icono
from textos import T

AQUI = Path(__file__).resolve().parent
DESCARGAS = AQUI.parent / "web" / "descargas"

NAVEGADORES = [
    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    "/usr/bin/chromium", "/usr/bin/google-chrome",
]

ESCUDO = """<svg viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="gpdf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b82f6"/><stop offset=".55" stop-color="#1f5fbf"/><stop offset="1" stop-color="#143f85"/></linearGradient></defs><rect x="23" y="3" width="36" height="55" rx="9" fill="none" stroke="currentColor" stroke-width="4.5"/><circle cx="41" cy="10" r="2.2" fill="currentColor"/><path class="hueco" d="M24 16 5.5 22.5v13.2C5.5 48.4 13.6 56.9 24 61c10.4-4.1 18.5-12.6 18.5-25.3V22.5Z" fill="url(#gpdf)" stroke-width="5" stroke-linejoin="round"/><path d="M24 21.2 10.5 26v9.7c0 9.6 5.8 16 13.5 19.4" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2" stroke-linecap="round"/><path d="m16 38.5 5.6 5.6L33 32.6" fill="none" stroke="#fff" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/></svg>"""

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html { font-size: 14pt; }
.hueco { stroke: #fff; } svg { color: #0f2547; }
.ico { width: 1.1em; height: 1.1em; vertical-align: -.18em; color: #1f5fbf; }
.portada .ico { color: #a9c9ff; } .senales .ico { color: #7a4f00; } .hacer .ico { color: #1b7a45; }
.cabeza-guia .emo .ico { width: 32px; height: 32px; color: #1f5fbf; vertical-align: 0; }
.portada svg { color: #fff; } .portada .hueco { stroke: #16325e; }
.logo b { color: #7fb0ff; } .contra .logo-texto b { color: #1f5fbf; }
body { margin: 0; font-family: "Segoe UI", system-ui, Roboto, Arial, sans-serif; color: #14213a; line-height: 1.45; }
.hoja { page-break-after: always; break-after: page; position: relative; height: 297mm; overflow: hidden; padding: 15mm 17mm 20mm; }
.hoja:last-child { page-break-after: auto; break-after: auto; }
h1, h2, h3 { line-height: 1.15; margin: 0 0 .4em; }
p { margin: 0 0 .6em; }
ul { margin: 0 0 .6em; padding-left: 1.2em; }
li { margin-bottom: .3em; }
.pie-hoja { position: absolute; bottom: 9mm; left: 17mm; right: 17mm; display: flex; justify-content: space-between; font-size: 9pt; color: #6a7891; border-top: 1px solid #d5e0f0; padding-top: 4px; }

/* Portada */
.hoja-portada { padding: 0; }
.portada { background: linear-gradient(165deg, #1c2e4a, #0d1626); color: #fff; padding: 24mm 22mm 0; height: 297mm; display: flex; flex-direction: column; }
.portada .logo { display: flex; align-items: center; gap: 12px; font-size: 22pt; font-weight: 800; }
.portada .logo svg { width: 54px; height: 54px; }
.portada h1 { font-size: 34pt; margin-top: 16mm; max-width: 14ch; }
.portada .eslogan { font-size: 20pt; font-weight: 800; color: #a9c9ff; margin-top: 6mm; }
.portada .sub { font-size: 14pt; color: #c9d6ea; max-width: 34ch; margin-top: 8mm; }
.portada .indice { margin-top: auto; margin-bottom: 10mm; background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.18); border-radius: 16px; padding: 8mm 10mm; columns: 2; column-gap: 10mm; font-size: 11.5pt; }
.portada .indice div { break-inside: avoid; margin-bottom: 2.5mm; }
.portada .ayuda { margin-bottom: 18mm; display: flex; align-items: center; gap: 12px; font-size: 13pt; }
.portada .ayuda b { background: #c62828; color: #fff; border-radius: 12px; padding: 6px 14px; font-size: 18pt; }

/* Reglas de oro */
.titulo-hoja { font-size: 24pt; color: #1c2e4a; }
.antet { text-transform: uppercase; letter-spacing: .08em; font-weight: 800; color: #1f5fbf; font-size: 10pt; margin-bottom: 2mm; }
.reglas { list-style: none; padding: 0; counter-reset: r; margin-top: 6mm; }
.reglas li { counter-increment: r; display: flex; gap: 12px; align-items: flex-start; background: #f2f6fc; border: 1px solid #d5e0f0; border-radius: 14px; padding: 5.5mm 6mm; margin-bottom: 5mm; font-size: 14.5pt; }
.reglas li::before { content: counter(r); flex: none; width: 34px; height: 34px; border-radius: 50%; background: #1f5fbf; color: #fff; display: grid; place-items: center; font-weight: 800; }
.reglas b { display: block; font-size: 16pt; }

/* Guía */
.cabeza-guia { display: flex; align-items: center; gap: 12px; margin-bottom: 3mm; }
.cabeza-guia .emo { font-size: 30pt; width: 54px; height: 54px; border-radius: 14px; background: #e3ecf9; display: grid; place-items: center; flex: none; }
.cabeza-guia h2 { font-size: 21pt; margin: 0; color: #1c2e4a; }
.chip { display: inline-block; font-size: 8.5pt; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; color: #17468f; background: #e3ecf9; border-radius: 999px; padding: 2px 9px; margin-bottom: 1mm; }
.intro { font-size: 14pt; }
.dos { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 3mm; }
.caja { border-radius: 14px; padding: 4mm 5mm; }
.caja h3 { font-size: 14pt; margin-bottom: 2mm; }
.senales { background: #fff3d6; border: 1px solid #f0d58f; }
.senales h3 { color: #7a4f00; }
.hacer { background: #f2f6fc; border: 1px solid #d5e0f0; }
.hacer h3 { color: #17468f; }
.escudo { margin-top: 5mm; border: 2px solid #1f5fbf; background: #fff; border-radius: 16px; padding: 4mm 5mm; }
.escudo h3 { display: flex; align-items: center; gap: 8px; color: #1f5fbf; font-size: 14.5pt; }
.escudo h3 svg { width: 24px; height: 24px; }
.como { margin-top: 3mm; }
.como b { color: #1c2e4a; }

/* Teléfonos */
.tels { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; margin-top: 6mm; }
.tel { border: 1px solid #d5e0f0; border-radius: 14px; padding: 5mm; }
.tel .n { font-size: 24pt; font-weight: 800; color: #1c2e4a; }
.tel.rojo { background: #fde7e7; border-color: #f2b8b8; }
.tel.rojo .n { color: #b71c1c; }
.linea { border-bottom: 1.5px dashed #9aa9c2; height: 11mm; margin-top: 2mm; }
.apunta h3 { margin-top: 7mm; }

/* Contraportada */
.contra { text-align: center; padding-top: 30mm; }
.contra .logo svg { width: 90px; height: 90px; }
.contra h2 { font-size: 24pt; margin-top: 6mm; }
.contra .eslogan { font-size: 18pt; font-weight: 800; color: #1f5fbf; margin: 3mm 0 10mm; }
.lista-app { text-align: left; max-width: 150mm; margin: 0 auto; display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }
.lista-app div { background: #f2f6fc; border: 1px solid #d5e0f0; border-radius: 12px; padding: 3.5mm 4mm; font-size: 11.5pt; }
.lista-app b { display: block; }
.gratis { margin-top: 10mm; font-size: 13pt; color: #46546b; }
"""


def li(xs):
    return "".join(f"<li>{x}</li>" for x in xs)


def pie(n, P):
    return f'<div class="pie-hoja"><span>TuEscudo · {P["titulo"]}</span><span>{n}</span></div>'


def construir_html(lang="es"):
    P = PDF[lang]
    guias = guias_de(lang)
    # En el PDF, los enlaces entre guías llevan la dirección completa de la web.
    web = "https://tuescudo.es/" + ("" if lang == "es" else f"{lang}/") + "guias/"
    guias = [{**g, "escudo": [x.replace('href="traer-contrasenas.html"', f'href="{web}traer-contrasenas.html"') for x in g["escudo"]]} for g in guias]
    indice = "".join(f"<div>{icono(ICONO_GUIA[g['slug']])} {g['titulo']}</div>" for g in guias)
    hojas = [f"""<section class="hoja hoja-portada"><div class="portada">
  <div class="logo">{ESCUDO}<span>Tu<b>Escudo</b></span></div>
  <h1>{P["titulo"]}</h1>
  <div class="eslogan">{P["eslogan"]}</div>
  <p class="sub">{P["sub"]}</p>
  <div class="indice">{indice}<div>{icono('phone')} {P["tel_indice"]}</div></div>
  <div class="ayuda"><b>017</b> {P["ayuda"]}</div>
</div></section>"""]

    reglas = "".join(f"<li><div><b>{a}</b>{b}</div></li>" for a, b in P["reglas"])
    hojas.append(f"""<section class="hoja"><div class="contenido">
  <div class="antet">{P["r_antet"]}</div>
  <h1 class="titulo-hoja">{P["r_tit"]}</h1>
  <p class="intro">{P["r_intro"]}</p>
  <ol class="reglas">{reglas}</ol>
  </div>{pie(2, P)}
</section>""")

    n = 3
    for g in guias:
        hojas.append(f"""<section class="hoja"><div class="contenido">
  <span class="chip">{g['chip']}</span>
  <div class="cabeza-guia"><div class="emo">{icono(ICONO_GUIA[g['slug']])}</div><h2>{g['titulo']}</h2></div>
  <p class="intro">{g['intro']}</p>
  <p class="como"><b>{P["como"]}</b> {g['como']}</p>
  <div class="dos">
    <div class="caja senales"><h3>{icono('triangle-alert')} {P["senales"]}</h3><ul>{li(g['senales'])}</ul></div>
    <div class="caja hacer"><h3>{icono('circle-check')} {P["hacer"]}</h3><ul>{li(g['hacer'])}</ul></div>
  </div>
  <div class="escudo"><h3>{ESCUDO}{P["escudo"]}</h3><ul>{li(g['escudo'])}</ul></div>
  </div>{pie(n, P)}
</section>""")
        n += 1

    tels = "".join(f'<div class="tel{" rojo" if k == 0 else ""}"><div class="n">{num}</div><b>{nom}</b><br>{txt}</div>'
                   for k, (num, nom, txt) in enumerate(P["tels"]))
    hojas.append(f"""<section class="hoja"><div class="contenido">
  <div class="antet">{P["t_antet"]}</div>
  <h1 class="titulo-hoja">{P["tel_indice"]}</h1>
  <p class="intro">{P["t_intro"]}</p>
  <div class="tels">{tels}</div>
  <div class="apunta">
    <h3>{icono('phone')} {P["banco"]}</h3><div class="linea"></div>
    <h3>{icono('users')} {P["confianza"]}</h3><div class="linea"></div>
    <h3>{icono('phone')} {P["otro"]}</h3><div class="linea"></div>
  </div>
  </div>{pie(n, P)}
</section>""")

    app = "".join(f"<div><b>{icono(ic)} {nom}</b>{txt}</div>" for ic, nom, txt in P["app"])
    hojas.append(f"""<section class="hoja contra"><div class="contenido">
  <div class="logo">{ESCUDO}</div>
  <h2 class="logo-texto">Tu<b>Escudo</b></h2>
  <div class="eslogan">{P["eslogan"]}</div>
  <div class="lista-app">{app}</div>
  <p class="gratis">{P["gratis"]}</p>
</div></section>""")

    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>TuEscudo</title><style>{CSS}</style></head>
<body>{''.join(hojas)}
<script>
document.querySelectorAll(".hoja .contenido").forEach(function (c) {{
  var hoja = c.parentElement, est = getComputedStyle(hoja);
  var max = hoja.clientHeight - parseFloat(est.paddingTop) - parseFloat(est.paddingBottom);
  var z = 1;
  while (c.getBoundingClientRect().height > max && z > 0.7) {{ z -= 0.02; c.style.zoom = z; }}
  if (z < 1) hoja.dataset.ajuste = z.toFixed(2);
}});
</script></body></html>"""


def navegador():
    for ruta in NAVEGADORES:
        if Path(ruta).exists():
            return ruta
    for nombre in ("brave", "chrome", "msedge", "chromium"):
        if shutil.which(nombre):
            return shutil.which(nombre)
    sys.exit("No encuentro Brave, Chrome ni Edge para crear el PDF.")


def main():
    DESCARGAS.mkdir(parents=True, exist_ok=True)
    idiomas = idiomas_disponibles()
    puerto = "9334"
    with tempfile.TemporaryDirectory() as perfil:
        nav = subprocess.Popen([navegador(), "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                f"--user-data-dir={perfil}", f"--remote-debugging-port={puerto}", "about:blank"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(50):  # espera a que el navegador escuche
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{puerto}/json/version", timeout=1)
                    break
                except OSError:
                    time.sleep(0.2)
            for lang in idiomas:
                html = AQUI / f"guia-imprimible-{lang}.html"
                html.write_text(construir_html(lang), encoding="utf-8")
                salida = DESCARGAS / T[lang]["pdf"]
                subprocess.run(["node", str(AQUI / "pdf_cdp.mjs"), puerto, html.as_uri(), str(salida)], check=True, timeout=120)
                html.unlink()
                print(f"PDF creado: {salida.name} ({salida.stat().st_size // 1024} KB)")
        finally:
            nav.kill()
            nav.wait(timeout=10)


if __name__ == "__main__":
    main()
