# Web de TuEscudo

- `web/` es la web que se publica tal cual (GitHub Pages o cualquier alojamiento estático). **No se edita a mano**: se genera.
- `web-fuentes/` **no se publica**: aquí están los textos, el generador, el contenido sin cifrar de la zona de aprendizaje y su clave.

## Qué hay

| Archivo | Qué es |
|---|---|
| `paginas/portada.html` | Portada (móviles dibujados, funciones, 3 pasos, avisos, guías, familias, preguntas) |
| `guias.py` | Las guías de seguridad: texto, señales, qué hacer y «así te protege TuEscudo» |
| `avisos.py` | Descarga los últimos avisos del INCIBE a `datos/avisos.json` y los relaciona con la app |
| `paginas/privacidad.html` | Política de privacidad |
| `clases-contenido.html` + `paginas/clases.html` | Zona de aprendizaje (se cifra con usuario y contraseña) |
| `sitio.py` | Cabecera, menú y pie comunes |
| `construir_web.py` | Genera toda la web en `web/` |

## Idiomas

La web está en castellano (raíz), català (`/ca/`), euskara (`/eu/`) y galego (`/gl/`), con selector de banderas en el menú.
Textos de cada idioma: `paginas/<idioma>/portada.html`, `paginas/<idioma>/privacidad.html`, `guias_<idioma>.py`,
los textos de la interfaz en `textos.py` y los del PDF en `pdf_textos.py`. La zona de aprendizaje y las noticias
(INCIBE y Maldita.es) están solo en castellano. Las traducciones conviene que las revise alguien nativo, sobre todo el euskara.

## Actualizar la web

```
python avisos.py          # trae los últimos avisos del INCIBE
python construir_web.py   # regenera todas las páginas
python construir_guia_pdf.py  # regenera las guías en PDF (una por idioma, en web/descargas/)
```

La guía en PDF usa los mismos textos que las guías de la web (`guias.py`), así que si cambias una guía,
vuelve a generar el PDF. Necesita Brave, Chrome o Edge instalado (lo usa sin ventana para imprimir).

Para cambiar la clave de la zona de aprendizaje: `python construir_clases.py usuario contraseña` y después `python construir_web.py`.
La clave queda en `CLAVE-CLASES.txt`, que nunca debe subirse (está en `.gitignore`). Sin la clave el contenido no se puede leer
aunque la web sea pública (AES-256 con PBKDF2, 310 000 vueltas). Elige una contraseña larga.

Necesita Python con `qrcode` y Node 18 o más moderno.

## Avisos y noticias

`avisos.py` junta tres fuentes y deja las 12 más recientes de los últimos 8 meses:
avisos del INCIBE, consejos del INCIBE (su blog para la ciudadanía) y los timos de Maldita.es (solo los que hablan de estafas).

## Avisos y noticias

`avisos.py` junta tres fuentes y deja las 12 más recientes de los últimos 8 meses: avisos del INCIBE,
consejos del INCIBE (su blog para la ciudadanía) y los timos de Maldita.es (solo los que hablan de estafas).

## Más adelante, en GitHub

Está preparada la Action `github/workflows/actualizar-avisos.yml`: cópiala a `.github/workflows/` del repositorio y
actualizará los avisos cada 6 horas. Sin la clave, deja la zona de aprendizaje como estaba (ya cifrada).
**No subas** `CLAVE-CLASES.txt` ni `clases-contenido.html` (el contenido sin cifrar): están en `.gitignore`.

## Pendiente antes de publicar

- Rellenar en `paginas/privacidad.html` lo marcado en amarillo: responsable, NIF, dirección y correo de contacto.
- Cambiar «Próximamente en Google Play» por el enlace real cuando la app esté publicada.
- Cambiar los móviles dibujados por capturas reales cuando haya logo definitivo.

## Verla en el ordenador

```
python -m http.server 8765 --directory web
```

y abrir http://localhost:8765
