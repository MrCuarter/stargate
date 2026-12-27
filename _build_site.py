# -*- coding: utf-8 -*-
"""Genera el sitio STARGATE v2 — «templo» del profesorado (23-ago-2026).
Páginas: index (portada) · guia · cronologia · actividades · geniallys · registro · recursos.
Ejecutar desde web-stargate/:  python3 _build_site.py
Datos de cronología/vídeos/geniallys en _site_data.py."""
import os, sys, json, hashlib, subprocess, glob
from _site_data import (FEEDBACK_M1_AULAS, NOVEDADES_SESION, MISIONES_ESPECIALES, GOOGLE_CLIENT_ID, RUTA, SALA_JORAN, DIRECTO, ASEDIO, JUEGOS,
                        V, yt, CRONO, GENIALLYS, GENIALLY_CARPETA, foro_por_semana,
                        PROCESO, PROCESO_CIFRAS, CASTING, DIRECTOR, BRAZOS,
                        PLAYLIST, HERO_MP4, HERO_POSTER, TABLERO_API, PLANTILLA_EPORTFOLIO,
                        CROMOS, rarezas_cromos_texto, CROMO_SERIES, SERIES_ALBUM, MONEDA, RANGOS, NIVELES, XP_VIAJE, CREDITOS,
                        RECOMPENSAS, IMG_RECOMPENSA, SEMANAS_PER, SEMANAS_CANJE_EXTRA, SEMANA_ARSENAL, DIAS_APERTURA_ANTES,
                        VIA_RAPIDA, HERRAMIENTA_CLASE, CIERRE_CLASE_MIN, EXAMEN_RETOS, HEROES, HEROES_OCULTOS, AYUDA_RETOS, GANCHO_RETOS, EJEMPLOS_RETOS, ESCAPE_UNI, EVIDENCIA_RETOS, REFLEXION_RETOS, TOPE_RETOS_SEMANA, AVISO_RETOS_DIA, SESION_SECCIONES, ACTIVIDADES, EVALUACION, EVALUACION_EXAMEN, NOTA_FINAL, NOTA_FINAL_PUA, NOTA_EJEMPLO, EVALUACION_EXAMEN_PUA, RETOS_TIPO, RAMPA, CITAS_EPICAS, SESION_EMBARQUE, ASIGNATURA, BLOQUES_ASIGNATURA, TEMARIO, SESION_ACTIVIDAD, LECCIONES, LECCION_AULAS, HERRAMIENTAS_SESION, PRACTICA_EN_VIVO, MATRIZ_EN_VIVO, MATRIZ_PLANTILLA, INTELIGENCIAS, BLOOM, ORTOGRAFIA, CAPTURAS, IMG_RECOMPENSA, BONUS_PLANETA, BONUS_RACHA, BONUS_TUTORIAL, _AYUDA_DOC,
                        NOTA_MIN_PLANETAS, BONUS_SERIE, BONUS_ALBUM, BONUS_TRIPULACION, BONUS_PASE,
                        PASOS, ESCUADRONES, PER_DEMO, PER_ESCUELA, PER_ACADEMIA, ACADEMIA, ENLACES_EQUIPO, TICKET_URL, TICKET_TEMAS, TICKETS_API, TICKETS_HOJA, PANEL_MAESTRO, PANEL_MAESTRO_EDICION, DRIVE_EQUIPO,
                        ALIAS_SUGERIDOS, CAPITULOS, SORTEOS, COFRES,
                        HITOS_A_BORDO, CUBIERTAS_A_BORDO, HEROES_A_BORDO, CARTA_A_BORDO, BATALLA, SIN_PUA, TIENDA_RETIRADA, VOTACION,
                        PLANETA_FIN, TRIPULANTES,
                        PRIVACIDAD_V, PRIVACIDAD_FECHA, PRIVACIDAD_CONTACTO, CONSENTIMIENTO_TEXTO, CONSENTIMIENTO_PIEL,
                        INVESTIGACION_V, INVESTIGACION_TITULO, INVESTIGACION_TEXTO, INVESTIGACION_ACEPTO, INVESTIGACION_PIEL,
                        PRIVACIDAD_PIDE, IA_TRANSPARENCIA)
# Los logros de a bordo, tal y como los lee el navegador (un dato, un sitio: _site_data.py)
_A_BORDO = {
    "cubiertas": [{"clave": c[0], "nombre": c[1], "sub": c[2], "premio": c[3]} for c in CUBIERTAS_A_BORDO],
    "hitos": [{"clave": h[0], "cubierta": h[1], "icono": h[2], "titulo": h[3], "que": h[4], "donde": h[5]} for h in HITOS_A_BORDO],
    "heroes": [h[0] for h in HEROES_A_BORDO],
    "carta": {"clave": CARTA_A_BORDO[0], "nombre": CARTA_A_BORDO[1]},
}


# Un dato, un sitio: las semanas de desbloqueo que se citan en el texto salen del catálogo,
# no se escriben a mano (si no, cambiarlas en _site_data.py dejaría la web mintiendo).
_DESDE = {r[0]: r[4] for r in RECOMPENSAS}
_SEM_HEROE = _DESDE["Cápsula de rescate"]

_SERIE_TIT_WEB = {k: t for k, t, _ in CROMO_SERIES}
HERE = os.path.dirname(os.path.abspath(__file__))
# Las guardas de build comunes (8-oct): GamificaPro sdk/build/guardas.py (la carpeta de al lado, o GAMIFICAPRO_DIR: p. ej. un worktree)
GP = os.environ.get("GAMIFICAPRO_DIR") or os.path.join(os.path.dirname(os.path.dirname(HERE)), "gamificapro")
sys.path.insert(0, os.path.join(GP, "sdk", "build"))
import guardas as GB   # GamificaPro sdk/build/guardas.py
import _bitacora

# 🔴 27-sep · LOS JUEGOS, CON SU HUELLA. Lo de juegos/ no pasaba por _ver_assets: el CDN (y el navegador) guardan 7 días
# cada fichero pedido sin ?v=, y la sala nueva se quedó colgada pidiendo a un comun.js viejo «CLASE_SRV» (Norberto: «no
# se ven máquinas ni nada»). Ahora cada referencia relativa entre ficheros de juegos/ lleva ?v=JV (una huella de TODO
# juegos/ y de sus datos) y los enlaces de entrada (Nave, sesión, consola) la llevan en X.v. Cambia algo → cambia todo.
import re as _re_j
# 17-nov · CUÁNTAS REPETIDAS PIDE UN SOBRE (la nivelación del álbum, GamificaPro d4a1cdd4): el dato es del motor,
# `CAMBIO_CROMOS = { repetidas, nivelado }` de functions/mods/stargate.js (lo mismo que cobra `stargateCambiarRepes`). Se lee de
# allí en cada build y va a la Nave y a la sesión como window.SG_CAMBIO_CROMOS; SG.repesPorSobre (stargate.js) elige el de cada
# grupo: `nivelado` si tiene la novedad `cromosNivelados` (versión 3), `repetidas` si no. Sin el motor al lado, el build para.
def _cambio_cromos():
    ruta = os.path.join(GP, "functions", "mods", "stargate.js")
    m = _re_j.search(r"const CAMBIO_CROMOS\s*=\s*\{\s*repetidas:\s*(\d+),\s*nivelado:\s*(\d+)\s*\}", open(ruta, encoding="utf-8").read())
    assert m, "no encuentro CAMBIO_CROMOS en " + ruta
    c = {"repetidas": int(m.group(1)), "nivelado": int(m.group(2))}
    assert c["repetidas"] == 3, "los grupos en marcha piden 3 repetidas: el motor dice %d" % c["repetidas"]
    return c
CAMBIO_CROMOS = _cambio_cromos()
# 2-dic · VENDER Y FUNDIR REPETIDAS (GamificaPro `modRepes`, la pieza `repes`): lo que paga el Bazar por rareza y cuántas se funden
# en una cápsula son del motor (`REPES` de functions/mods/stargate.js). Se leen de allí y van con el dato de arriba (SG_REPES).
def _repes():
    ruta = os.path.join(GP, "functions", "mods", "stargate.js")
    m = _re_j.search(r"const REPES\s*=\s*\{\s*venta:\s*\{\s*common:\s*(\d+),\s*rare:\s*(\d+),\s*epic:\s*(\d+),\s*legendary:\s*(\d+)\s*\},\s*fundir:\s*(\d+)",
                     open(ruta, encoding="utf-8").read())
    assert m, "no encuentro REPES en " + ruta + " (¿un GamificaPro sin la venta de repetidas? GAMIFICAPRO_DIR)"
    v = [int(m.group(i)) for i in range(1, 6)]
    return {"venta": {"común": v[0], "rara": v[1], "épica": v[2], "legendaria": v[3]}, "fundir": v[4]}
REPES = _repes()
_CAMBIO_CROMOS_JS = "window.SG_CAMBIO_CROMOS=" + json.dumps(CAMBIO_CROMOS) + ";window.SG_REPES=" + json.dumps(REPES, ensure_ascii=False) + ";"
_J_REF = _re_j.compile(r"""(['"`(])((?:\.\.?/|(?![\w-]+/))[\w./-]*?\.(?:js|html|css|json))(\?[^'"`)\s]*)?(?=['"`)])""")
def _sin_v(txt): return _re_j.sub(r"[?&]v=[0-9a-f]{10}(?![0-9a-f])", "", txt)   # la huella va siempre la última
def _jfiles():
    out = []
    for raiz, _d, fs in os.walk(os.path.join(HERE, "juegos")):
        for f in fs:
            if f.endswith((".js", ".html", ".css")) and f != "datos.js": out.append(os.path.join(raiz, f))
    return sorted(out)
_jh = hashlib.md5()
for _f in _jfiles(): _jh.update(_sin_v(open(_f, encoding="utf-8").read()).encode())
# 🔴 13-nov · y lo que juegos/ pide de fuera (../../assets/js/mapaMundo.js en El Puente, Fragmento y Ashan): también va con ?v=JV, así
# que su contenido entra en la huella. Si no, al cambiar solo el globo, la CDN seguía sirviendo el viejo bajo la misma huella 7 días.
_J_FUERA = sorted({m for _f in _jfiles() for m in _re_j.findall(r"\.\./\.\./(assets/[\w./-]+?\.(?:js|css))", open(_f, encoding="utf-8").read())})
for _r in _J_FUERA:   # (si es una pieza de GamificaPro, la que se va a copiar más abajo: así la huella sale bien a la primera)
    _p = os.path.join(GP, "sdk", os.path.basename(_r))
    if not os.path.exists(_p): _p = os.path.join(HERE, _r)
    if os.path.exists(_p): _jh.update(_r.encode()); _jh.update(open(_p, "rb").read())
_jh.update(json.dumps([RUTA, SALA_JORAN, DIRECTO, ASEDIO], ensure_ascii=False, sort_keys=True).encode())
JV = _jh.hexdigest()[:10]
for _d in (RUTA, SALA_JORAN, DIRECTO, ASEDIO): _d["v"] = JV
def _versionar_juegos():
    def rep(m):
        q = (m.group(3) or "").lstrip("?")
        q = "&".join(x for x in q.split("&") if x and not x.startswith("v="))
        # 🔴 30-sep · una dirección A MEDIAS no se toca: la que acaba en «=» sigue concatenada ('recluta.html?per=' + PER:
        # con la huella en medio, el QR del directo perdía el grupo) y la que sigue con « + '?…'» lleva su consulta aparte
        # (le salían dos «?» y se perdía la segunda).
        if q.endswith("=") or _re_j.match(r"""['"`]\s*\+\s*['"`]\?""", m.string[m.end():]):
            return m.group(1) + m.group(2) + ("?" + q if q else "")
        return m.group(1) + m.group(2) + "?" + (q + "&" if q else "") + "v=" + JV
    n = 0
    for f in _jfiles() + [os.path.join(HERE, "juegos", d, "datos.js") for d in ("ruta", "joran", "directo", "asedio")]:
        if not os.path.exists(f): continue
        t = open(f, encoding="utf-8").read(); t2 = _J_REF.sub(rep, _sin_v(t))
        if t2 != t: open(f, "w", encoding="utf-8").write(t2); n += 1
    print("juegos/ con su huella ?v=" + JV + " (" + str(n) + " ficheros)")

# 🔴 23-sep · EL CATÁLOGO SE CONGELA LO PRIMERO. Varias piezas de más abajo (las actividades, las fichas de las insignias, la
# xp por tipo) leen motor/catalogo.json, y se regeneraba casi al final: al cambiar un reto en Datos.gs, la construcción
# leía el catálogo VIEJO y solo acertaba a la segunda. Pasó al pasar de 27 retos a 20.
import subprocess as _subp0
try:
    _subp0.run(["node", os.path.join(HERE, "motor", "catalogo.js")], check=True,
               stdout=open(os.path.join(HERE, "motor", "catalogo.json"), "w", encoding="utf-8"))
except Exception as _e0:
    print("⚠️  no he podido congelar motor/catalogo.json al empezar: %s" % _e0)
FAV = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%9B%B8%3C/text%3E%3C/svg%3E"

# 🔴 12-sep · FALTABAN LAS DOS ACCIONES QUE MÁS SE USAN. Norberto, mirando la web publicada: «No
# entiendo ahora el proceso de creación de grupos como profe referente, ¿cómo lo hago?». Y tenía
# toda la razón: `crear.html` y `consola.html` solo se alcanzaban desde las tarjetas de la PORTADA.
# En cuanto entrabas al material del profesorado —que es donde pasas el tiempo— desaparecían del
# mapa. El menú llevaba a siete documentos que se leen una vez y a ninguna de las dos cosas que se
# hacen de verdad: crear un grupo y gobernarlo.
# 29-sep (noche) · la Academia, en el menú de todo el profesorado. Norberto: «debería ser una página en el menú de arriba.
# Academia (para todos los docentes), así separamos docencia de aprendizaje». Su grupo ya no sale en «Mi nave».
# 🔴 7-oct · «AYUDA ▾». Norberto: «Las secciones de ayuda están creciendo mucho. En el menú superior del docente aparece
# Academia, En claro más el botón de soporte. ¿No es lioso? ¿Y si ponemos en el menú "Ayuda" y al pulsar o pasar el ratón se
# despliegan todas las opciones? Así el usuario sabe que todas ellas son AYUDA». Y luego: «En claro y Guía… quizá pudieran
# compartir una página en la que hubiera dos botones con fotos de personajes diferenciando la guía exhaustiva o la guía
# rápida». Así que arriba quedan las dos cosas que se HACEN (tu Nave y, al referente, Gestionar grupos) y todo lo que se
# CONSULTA cuelga de «Ayuda ▾»: la Academia, las Guías (guias.html: la rápida, «En claro», y la completa, la «Guía») y
# escribir al Mando (el buzón). El desplegable es del motor (GamificaPro sdk/menu.js → assets/js/menu.js): esta web lo
# viste (stargate.css) y le da sus opciones. (4-oct · «En claro» entró en el menú; hoy va dentro de «Guías».)
NAV = [("consola.html","Mi nave","cons"),("gestion.html","Gestionar grupos","gest","referente")]
# Cada opción: la página, su texto, la clave de `active` (la de head()), una línea y, si cuelgan de ella, las páginas que cubre
# con su clave (en ellas, la opción sale marcada); o, con `pulsa`, el botón de la página que abre.
# 🔴 9-oct · la Academia lleva `solo="academia"`: nace oculta y solo se enciende a quien Norberto ha autorizado (su ficha de
# formación, o quien la organiza: stargate.js, al saber quién eres). Norberto: «la ACADEMIA SOLO debe verse a docentes autorizados,
# NO debe verse jamás en el menú de nadie que no esté autorizado por mí» (un estudiante entró por aquí el 6-oct)
AYUDA_DOCENTE = [
    dict(href="academia.html", texto="Academia", clave="acad", sub="El curso del profesorado, a tu ritmo", solo="academia"),
    dict(href="guias.html", texto="Guías", clave="guias", sub="La rápida, sin historia, o la completa",
         cubre={"guia.html": "guia", "en-claro.html": "claro"}),
    dict(href="buzon.html?desde=menu", texto="Escribir al Mando", clave="buzon", sub="Una duda, una idea o algo que falla"),
]
# El alumnado, con SUS páginas (nunca las del profesorado). «Pregunta a NEBULA» pulsa el botón flotante de la Nave
# (#neb-ayuda-b): fuera de la Nave, o si su chat no está encendido, la opción no sale (lo decide sdk/menu.js al abrir).
AYUDA_RECLUTA = [
    dict(href="guia-recluta.html", texto="Guía del recluta", clave="guiarec", sub="Cómo funciona todo"),
    dict(href="ayuda.html", texto="Cómo comparto mi evidencia", clave="ayuda", sub="Que tu enlace abra lo tuyo"),
    dict(pulsa="#neb-ayuda-b", texto="Pregunta a NEBULA", sub="Te contesta al momento"),
    # 10-oct · «el cómo está hecho se puede añadir a su menú de ayuda»: para quien quiera saber más, sin ponérselo delante a nadie
    dict(href="comosehizo.html", texto="Cómo se hizo STARGATE", clave="comosehizo", sub="Por dentro, por si quieres montar el tuyo"),
]
def _menu_ayuda(opciones, active):
    """El desplegable «Ayuda ▾» con el marcado de GamificaPro sdk/menu.js (el mismo que da GP.menu.marcado). La opción de la
    página actual sale ya marcada (aria-current) y el grupo, encendido: sin esperar al JS."""
    def _actual(x): return bool(active) and (x.get("clave") == active or active in x.get("cubre", {}).values())
    def _o(x):
        dentro = x["texto"] + ('<span class="gpm-sub">' + x["sub"] + '</span>' if x.get("sub") else '')
        if x.get("pulsa"):
            return f'<button type="button" role="menuitem" tabindex="-1" data-gpm-pulsa="{x["pulsa"]}" hidden>{dentro}</button>'
        cubre = f' data-gpm-paginas="{" ".join(x["cubre"])}"' if x.get("cubre") else ''
        actual = ' aria-current="page"' if _actual(x) else ''
        solo = ' data-solo-academia hidden' if x.get("solo") == "academia" else ''
        return f'<a role="menuitem" tabindex="-1" href="{x["href"]}"{cubre}{actual}{solo}>{dentro}</a>'
    return (f'<div class="gpm gpm-derecha{" gpm-activo" if any(_actual(x) for x in opciones) else ""}" data-gpm id="nav-ayuda">'
            '<button type="button" class="gpm-boton" aria-haspopup="true" aria-expanded="false" aria-controls="nav-ayuda-lista">'
            'Ayuda <span class="gpm-flecha" aria-hidden="true">▾</span></button>'
            '<div class="gpm-lista" id="nav-ayuda-lista" role="menu" hidden>' + "".join(_o(x) for x in opciones) + '</div></div>')

# 7-oct · EL MENÚ DESPLEGABLE ES DEL MOTOR (GamificaPro sdk/menu.js): se copia aquí en cada build, antes de escribir ninguna
# página; no se edita en esta web. Desde un worktree de GamificaPro: GAMIFICAPRO_DIR=<ruta> python3 _build_site.py. Sin
# GamificaPro a mano (o si aún no la tiene), vale la copia que ya está en git.
def _traer_menu():
    GB.copiar_pieza(HERE, "menu.js", os.path.join(HERE, "assets", "js", "menu.js"), decir=print)
_traer_menu()
# 9-oct · LO QUE SE DESLIZA, QUE SE NOTE (GamificaPro sdk/desliza.js, la tanda de móviles): bordes difuminados en lo que se desliza
# de lado (tablas, carriles, el índice de las guías). Se copia igual que menu.js, y no se edita aquí. Con defer, en todas las páginas.
GB.copiar_pieza(HERE, "desliza.js", os.path.join(HERE, "assets", "js", "desliza.js"), decir=print)
# 9-oct · CAMBIAR EL CORREO CON EL QUE ENTRO (GamificaPro sdk/cuenta.js): la ventana y los pasos son del motor; se copia igual y se
# carga con defer en la Nave del recluta (recluta.html), que es donde está el botón (menú «···»).
GB.copiar_pieza(HERE, "cuenta.js", os.path.join(HERE, "assets", "js", "cuenta.js"), decir=print)
# 16-nov · ¿YA TE ALISTASTE Y NO VES TU CLASE? (GamificaPro sdk/otraCuenta.js, `GP.otraCuenta`; el servidor, `modPistaCuenta`): la línea
# fija y la ventana con la pista de la otra cuenta. Se copia igual; su piel, assets/js/otra-cuenta-sg.js. En la puerta, alistarse, la
# Nave y la sesión: donde se pide el código de clase o se dice «no te encuentro».
GB.copiar_pieza(HERE, "otraCuenta.js", os.path.join(HERE, "assets", "js", "otraCuenta.js"), decir=print)
# 22-dic · ANTES DE GASTAR (GamificaPro sdk/antesDeGastar.js, `GP.antesDeGastar`): la cuenta de «tus créditos también valen nota» en la
# ventana de canje. Se copia igual y NO se edita aquí; las palabras, en recluta.js → avisoDeNota y franjaDeNota.
GB.copiar_pieza(HERE, "antesDeGastar.js", os.path.join(HERE, "assets", "js", "antesDeGastar.js"), decir=print)
# 22-dic · LA RAMPA DE ENTRADA y CADA RETO, UN TROZO DE LA ENTREGA (GamificaPro sdk/rampa.js y sdk/trozos.js, `GP.rampa` y
# `GP.trozos`). Se copian igual y NO se editan aquí; los datos, RAMPA y ACTIVIDADES[].pua en _site_data.py; las palabras, recluta.js.
GB.copiar_pieza(HERE, "rampa.js", os.path.join(HERE, "assets", "js", "rampa.js"), decir=print)
GB.copiar_pieza(HERE, "trozos.js", os.path.join(HERE, "assets", "js", "trozos.js"), decir=print)
# 22-dic · TU CLASE EN TRES PASOS (GamificaPro sdk/hojaSemana.js, `GP.hojaSemana`): la hoja de la semana del docente, en la portada de la
# consola. Se copia igual y NO se edita aquí; las palabras, en consola.js → hojaDeLaSemana.
GB.copiar_pieza(HERE, "hojaSemana.js", os.path.join(HERE, "assets", "js", "hojaSemana.js"), decir=print)
# 22-dic · FICHAR VIENDO LA GRABACIÓN (GamificaPro sdk/diferido.js, `GP.diferido`, con la función modDiferido): la usan la portada de la
# consola (el docente pone la pregunta) y la Nave (quien no vino la contesta). NO se edita aquí; las palabras, en consola.js y recluta.js.
GB.copiar_pieza(HERE, "diferido.js", os.path.join(HERE, "assets", "js", "diferido.js"), decir=print)
# 11-oct · EL PARTE DEL TICKET, EN LÍNEAS (GamificaPro sdk/parte.js, `GP.parte`): la raya, la barra y las líneas de cada escuadrón son
# del motor (las mismas que DPG); tkcomun.js solo les pone la piel («tkp»). Se copia igual y se carga antes que tkcomun.js.
GB.copiar_pieza(HERE, "parte.js", os.path.join(HERE, "assets", "js", "parte.js"), decir=print)
# 17-oct · LAS RESPUESTAS QUE APORTAN (GamificaPro sdk/respuestasUtiles.js, `GP.respuestasUtiles`): «Lo que escribisteis» no enseña lo que
# no aporta («No.», «Ninguna», menos de 3 palabras). Se copia igual y se carga antes que tkcomun.js; NO se edita aquí.
GB.copiar_pieza(HERE, "respuestasUtiles.js", os.path.join(HERE, "assets", "js", "respuestasUtiles.js"), decir=print)
# 10-oct · LA INVESTIGACIÓN DEL TICKET, EN LA WEB (GamificaPro sdk/investigacion.js, `GP.investigacion`; aquí también `SG.INV`): hasta
# hoy era de esta web y DPG1 la necesita igual. Se copia tal cual y NO se edita aquí; lo de STARGATE, en _site_data.py → INVESTIGACION_PIEL
GB.copiar_pieza(HERE, "investigacion.js", os.path.join(HERE, "assets", "js", "investigacion.js"), decir=print)
# 10-oct · EL CONSENTIMIENTO GENERAL AL ENTRAR (GamificaPro sdk/consentimiento.js, `GP.consentimiento`): la ventana de NEBULA y el
# registro en privado/datos.consentimiento eran de recluta.js y DPG1 los necesita igual. Se copia tal cual y NO se edita aquí; lo de
# STARGATE, en _site_data.py → CONSENTIMIENTO_PIEL. En recluta.js queda a quién no se le pregunta y dónde se guarda.
GB.copiar_pieza(HERE, "consentimiento.js", os.path.join(HERE, "assets", "js", "consentimiento.js"), decir=print)
# 10-oct · ORDENAR ARRASTRANDO (GamificaPro sdk/ordena.js, `GP.ordena`): la rueda «Configurar las diapositivas» reordena las secciones
# y la sesión las proyecta en ese orden. Se copia igual y se carga con defer donde están la rueda y la sesión (consola y sesión).
GB.copiar_pieza(HERE, "ordena.js", os.path.join(HERE, "assets", "js", "ordena.js"), decir=print)
# 16-oct · LA CLASE EN DIRECTO, COMÚN CON DPG (GamificaPro sdk/directo.js, `GP.directo`): adónde va el recluta que sigue (el plan B),
# la emisión que falla («Sin señal» y se reintenta) y el latido del docente quieto en el panel. Se copia igual; la carga sesion.html.
GB.copiar_pieza(HERE, "directo.js", os.path.join(HERE, "assets", "js", "directo.js"), decir=print)
# 17-oct · LAS NOTAS DEL DOCENTE FUERA DE LO QUE SE PROYECTA (GamificaPro sdk/notas.js, `GP.notas`, común con DPG): «Notas en otra
# ventana» y «Notas en el móvil» (el QR a notas.html). La cargan sesion.html y notas.html; motor.js le pone la nube.
GB.copiar_pieza(HERE, "notas.js", os.path.join(HERE, "assets", "js", "notas.js"), decir=print)
# 17-oct · EL MODO PRESENTADOR (GamificaPro sdk/presentador.js, `GP.presentador`, común con DPG): la pregunta de una o dos pantallas al
# emitir en directo, la ayuda y el canal entre el mando y la presentación (sesion.js → presIniciar)
GB.copiar_pieza(HERE, "presentador.js", os.path.join(HERE, "assets", "js", "presentador.js"), decir=print)
# 19-oct · EL DIVISOR ARRASTRABLE (GamificaPro sdk/divisor.js, `GP.divisor`, común con DPG): en el mando del presentador, el asa entre
# la diapositiva y las notas para agrandarla o achicarla (sesion.js → presOn). La carga sesion.html.
GB.copiar_pieza(HERE, "divisor.js", os.path.join(HERE, "assets", "js", "divisor.js"), decir=print)
# 23-oct · UN ANUNCIO BREVE, UNA SOLA VEZ (GamificaPro sdk/anuncio.js, `GP.anuncio`): lo nuevo, al profesorado, en su consola
# (consola.js → quizaAnuncio). Se mete en consola.html más abajo, con su huella.
GB.copiar_pieza(HERE, "anuncio.js", os.path.join(HERE, "assets", "js", "anuncio.js"), decir=print)
# 26-nov · LA VENTANA DE RESPUESTAS NUEVAS (GamificaPro sdk/avisoRespuestas.js, `GP.avisoRespuestas`, común con DPG): la usa
# assets/js/aviso-buzon.js, que pone lo de STARGATE (qué hay sin leer, los textos y la piel sgav-…). Va en las mismas páginas (AVISO_EN).
GB.copiar_pieza(HERE, "avisoRespuestas.js", os.path.join(HERE, "assets", "js", "avisoRespuestas.js"), decir=print)
# 22-dic · LAS CAPTURAS AL CONTESTAR (GamificaPro sdk/capturas.js, `GP.capturas`): el selector de debajo de la caja de texto y las
# capturas de un mensaje, pintadas. Lo usan la ventana de respuestas, el buzón (buzon.js) y las dudas de la Nave (nebula-chat.js).
GB.copiar_pieza(HERE, "capturas.js", os.path.join(HERE, "assets", "js", "capturas.js"), decir=print)
# 19-oct · LAS NOTAS, EDITABLES EN LA RUEDA (GamificaPro sdk/mazo.js, `GP.mazo.notasRejilla`, común con DPG): en «Configurar las
# diapositivas» abierta desde la clase, las notas del presentador de cada diapositiva, con «Editar» y «Volver al texto original»
# (las de cada docente, en su perfil: GP.notas). La carga sesion.html.
GB.copiar_pieza(HERE, "mazo.js", os.path.join(HERE, "assets", "js", "mazo.js"), decir=print)
# 11-nov · LA LECCIÓN, EL BLOQUE CENTRAL SIN GENIALLY (GamificaPro sdk/leccion.js, `GP.leccion`): cada tipo de diapositiva (tarjetas,
# piezas, matriz, ejemplos, manos a la obra, galería, IA y lista) a partir del dato (LECCIONES) y quién la ve (LECCION_AULAS). Aquí solo
# el dato, la piel (stargate.css, «LA LECCIÓN») y la llamada (sesion.js → leccionDe, diasLeccion). La carga sesion.html.
GB.copiar_pieza(HERE, "leccion.js", os.path.join(HERE, "assets", "js", "leccion.js"), decir=print)
# 13-nov · LA LUPA DE LA CLASE (GamificaPro sdk/lupa.js, `GP.lupa`, común con DPG). Norberto: «estudiantes que decían que se veía muy
# pequeño y no se podía ampliar». Pulsar un bloque con texto lo abre grande; la lupa amplía la diapositiva donde se pulse; pellizco y
# Ctrl + rueda, también. En el mando, sale igual en la presentación (por el canal del presentador). La carga sesion.html.
GB.copiar_pieza(HERE, "lupa.js", os.path.join(HERE, "assets", "js", "lupa.js"), decir=print)
# 23-dic · EL PANEL LATERAL QUE SE ESCONDE SOLO (GamificaPro sdk/lateral.js, `GP.lateral`, común con DPG): las «Herramientas» del
# docente y las preguntas y votaciones del recluta, con su pestaña (sesion.js → ponerAula, ponerPanelAlumno)
GB.copiar_pieza(HERE, "lateral.js", os.path.join(HERE, "assets", "js", "lateral.js"), decir=print)
# 23-dic · LA BARRA QUE SE ESCONDE SOLA (GamificaPro sdk/barras.js, `GP.barras`, común con DPG): los pasos de la sesión, al presentar
# (sesion.js → barPoner)
GB.copiar_pieza(HERE, "barras.js", os.path.join(HERE, "assets", "js", "barras.js"), decir=print)
# 2-dic · EL ZOCO, ORDENADO (GamificaPro sdk/escaparate.js, `GP.escaparate`): buscar, filtrar, ordenar y agrupar una lista. Norberto
# (30-nov): «Hay mucho desorden! […] Permite filtrar o buscar de forma rápida. Filtrar por usuario, tipo, etc…». Aquí solo la
# configuración y la tarjeta (recluta.js → confZoco, consola.js → confZocoDocente). La cargan recluta.html y consola.html (más abajo).
GB.copiar_pieza(HERE, "escaparate.js", os.path.join(HERE, "assets", "js", "escaparate.js"), decir=print)
# y el guion de cada diapositiva (_guiones_sg.json: {clave: [líneas]}; la clave, la `k` de la diapositiva, o «s3:k» / «act1:k» / «pres:k»
# para una sesión concreta, que gana a la general). Solo lo ve el docente, en sus notas.
GUIONES_SG = json.load(open(os.path.join(HERE, "_guiones_sg.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "_guiones_sg.json")) else {}
for _k, _l in GUIONES_SG.items():
    assert isinstance(_l, list) and 1 <= len(_l) <= 8 and all(isinstance(x, str) and 0 < len(x) <= 400 for x in _l), "guion de «" + _k + "»: de 1 a 8 líneas"
    assert "genially" not in " ".join(_l).lower(), "guion de «" + _k + "»: nombra Genially"
print("· guiones de la sesión:", len(GUIONES_SG))
# 13-oct · LA PÁGINA «ESTADÍSTICAS» (GamificaPro sdk/estadisticas.js, `GP.estadisticas`): filtros, pestañas, gráficas, horarios de
# clase detectados y CSV, para todos los mods; las cifras, de `modEstadisticas`. Se copia igual y la carga solo estadisticas.html.
GB.copiar_pieza(HERE, "estadisticas.js", os.path.join(HERE, "assets", "js", "estadisticas.js"), decir=print)
# 11-nov · DE DÓNDE ES CADA CUAL Y EL GLOBO DE LA LLAMADA A FILAS (GamificaPro, pieza `origen`: sdk/origen.js con su lista de ciudades, y
# sdk/mapaMundo.js con su tierra). Norberto: «que cuando entren en directo ya aparezca el mapa y se les pregunte su ciudad y país». El
# globo, en la sesión (sesion.js → la Llamada a filas); la pregunta, al fichar (sesión y Nave) y la edad al entrar en la Nave (recluta.js).
for _p in ("origen.js", "ciudades.json", "mapaMundo.js", "mapaMundoTierra.js"):
    GB.copiar_pieza(HERE, _p, os.path.join(HERE, "assets", "js", _p), decir=print)
# 🔴 19-sep · «Mis grupos» es ahora la NAVE DEL COMANDANTE (se entra directo en tu grupo) y «Crear grupo» vive dentro de
# «Gestionar grupos», con todo lo que se hace una o dos veces por curso (Norberto: «simplicidad máxima en la página
# principal… no queremos info que se usará una o dos veces en todo el curso»). Solo el referente la ve.
# 🔴 DE DOCE ENTRADAS A TRES. Norberto, entrando como docente: «¡mucho tomate! Debemos simplificar…
# cuantas menos opciones tenga el docente mejor, debe ser claro y conciso».
#
# Lo que se fue, y a dónde:
#   · «Inicio» → lo hace el logo. Un enlace a inicio junto a un logo que ya lleva a inicio es una
#     entrada gastada en no hacer nada.
#   · Cronología, Actividades, Recursos, Geniallys, Registro, Cómo se hace → DENTRO de la Guía, que
#     es donde alguien los busca: son el método, no herramientas.
#   · «Grupos» y «Mi clase» → dentro de «Mis grupos» (desde el 19-sep, «Mi nave»), que es la casa del docente.
#   · «Crear grupo» (desde el 19-sep, «Gestionar grupos») lleva una cuarta columna, `referente`: solo sale a quien puede usarlo. Antes lo
#     veía cualquiera y cualquiera podía pulsarlo.
#
# Un docente entra y está en su grupo. Punto. Todo lo demás está a un clic desde ahí.

# `puerta=True` tapa la pagina hasta que el servidor confirma que esa cuenta lleva algun grupo
# (assets/js/puerta.js). Ya no hay PIN: la llave es la cuenta de Google del equipo docente.
# 🔴 Esconde el CAMINO, no el contenido: un fichero de assets/ se baja igual desde su URL.
# `publica=True` es la PORTADA: menu minimo y sin visita guiada. 🔴 Si la portada llevara el menu
# del profesorado, la bifurcacion seria mentira: un estudiante veria «Mi clase» y «Geniallys»
# antes que su propia Nave.
# La «G» de Google para el HTML que se escribe desde Python (el botón de la portada es un <a>, no
# un <button>, así que no pasa por el JS que la pinta en las demás puertas). Misma marca, un solo
# sitio en cada lenguaje. Ver `window.SG.LOGO_G` en stargate.js para el porqué.
LOGO_G = ('<svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true" focusable="false">'
  '<path fill="#4285F4" d="M45.1 24.5c0-1.6-.1-3.2-.4-4.7H24v8.9h11.8c-.5 2.7-2 5-4.3 6.6v5.5h7c4.1-3.8 6.6-9.4 6.6-16.3z"/>'
  '<path fill="#34A853" d="M24 46c5.8 0 10.7-1.9 14.3-5.2l-7-5.5c-1.9 1.3-4.4 2.1-7.3 2.1-5.6 0-10.4-3.8-12.1-8.9H4.7v5.6C8.3 41.4 15.6 46 24 46z"/>'
  '<path fill="#FBBC05" d="M11.9 28.5c-.4-1.3-.7-2.7-.7-4.5s.3-3.2.7-4.5v-5.6H4.7C3.2 17 2.4 20.4 2.4 24s.8 7 2.3 10.1l7.2-5.6z"/>'
  '<path fill="#EA4335" d="M24 9.5c3.2 0 6 1.1 8.2 3.2l6.2-6.2C34.7 3 29.8 1 24 1 15.6 1 8.3 5.6 4.7 13.9l7.2 5.6C13.6 14.4 18.4 9.5 24 9.5z"/>'
  '</svg>')

def head(title, desc, active, puerta=False, publica=False, alumno=False):
    def _lnk(h, t, k, solo=""):
        act = " active" if k == active else ""
        # 🔴 Las entradas marcadas `solo` se pintan APAGADAS y las enciende el motor si procede.
        # No se pueden generar en el servidor —esta web es estática y no sabe quién mira— así que
        # nacen ocultas: quien no deba verlas no las ve NUNCA, ni un parpadeo antes de esconderse.
        # Esconder después de enseñar es peor que no esconder: ya lo ha visto y ya sabe que existe.
        if solo:
            return f'<a class="lnk solo-{solo}{act}" href="{h}" hidden>{t}</a>'
        if k != "grp":
            return f'<a class="lnk{act}" href="{h}">{t}</a>'
        # «Grupos» despliega los PER activos (los pide stargate.js a la API; sin PIN)
        return (f'<div class="lnk drop{act}" id="nav-grupos"><button type="button" class="drop-btn" '
                f'aria-haspopup="true" aria-expanded="false">{t} <i>▾</i></button>'
                f'<div class="drop-menu" role="menu" hidden>'
                f'<a class="drop-all" href="{h}" role="menuitem">Ver todos los grupos →</a>'
                f'<div class="drop-list"><span class="drop-msg">Cargando grupos…</span></div></div></div>')
    # 🔴 12-sep · UNA PUERTA, NO DOS. La portada bifurcaba en «Soy estudiante» / «Soy docente», y
    # eso obliga a acertar ANTES de que el sistema sepa quién eres: quien elegía mal acababa en la
    # mitad equivocada de la web. Ahora se entra primero y el servidor reparte.
    # 7-oct · y la ayuda, en «Ayuda ▾» (la del alumnado, la suya; la portada pública no lleva ninguna)
    links = ('<a class="lnk" href="entrar.html">Entrar</a>') if publica else \
            ('<a class="lnk" href="entrar.html">Mi nave</a>' + _menu_ayuda(AYUDA_RECLUTA, active)) if alumno else \
            "".join(_lnk(e[0], e[1], e[2], e[3] if len(e) > 3 else "") for e in NAV) + _menu_ayuda(AYUDA_DOCENTE, active)
    _menu_js = '' if publica else '<script src="assets/js/menu.js" defer></script>\n'   # (el de «Ayuda ▾»)
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta name="theme-color" content="#080c14">
<link rel="icon" href="{FAV}">
<link rel="stylesheet" href="assets/css/stargate.css">
<script>window.SG_TABLERO_API="{TABLERO_API}";</script>
<script src="assets/js/stargate.js" defer></script>
<script src="assets/js/tour.js" defer></script>
{_menu_js}{('<script>document.documentElement.classList.add("cerrado")' + (';document.documentElement.setAttribute("data-puerta","sesion")' if puerta == "sesion" else '') + '</script><script src="assets/js/puerta.js" defer></script>') if puerta else ''}
</head><body>
<nav class="nav"><div class="wrap">
<a class="brand" href="index.html">◈ STARGATE {'' if publica else '<span class="modo recluta">Recluta<i> · alumnado</i></span>' if alumno else '<span class="modo docente">Comandante<i> · docentes</i></span>'}</a>
{links}
{'' if (publica or alumno) else '<button class="tour-start" type="button" title="Visita guiada con el Capitán" aria-label="Visita guiada">&#9654;<span> Visita guiada</span></button>'}
</div></nav>'''

# 🔴 23-sep · EL PIE, SEGÚN QUIÉN MIRA. Norberto: «la guía del profesorado está para todo el mundo en el pie de la página.
# No debería ser así. Debería aparecer solo al iniciar como docente. Del mismo modo, una guía del estudiante, que aparece
# al estudiante (y al docente para que la vea)». Las dos nacen OCULTAS (como `solo-referente` del menú: esconder después
# de enseñar es peor que no esconder) y las enciende `encenderSegunRol()` de stargate.js con las marcas del navegador:
# `sgEsDocente` (la pone el motor al ver que la cuenta lleva grupos) y `sgEsRecluta` (la pone la puerta o la Nave al ver
# su ficha). Y sin «Máster en…»: el pie sale también en la portada pública, que habla de STARGATE y de la UNIR, sin datos
# del máster (23-sep, Norberto).
FOOT = '''<footer><div class="wrap">
STARGATE · La Bitácora Estelar — un proyecto de gamificación educativa de la <b>UNIR</b>.<br>
<a href="index.html">Inicio</a><span class="solo-sesion" hidden> · <a href="guia-recluta.html">Guía del recluta</a></span><span class="solo-docente" hidden> · <a href="guia.html">Guía del profesorado</a></span> · <a href="comosehizo.html">Cómo se hizo</a> · <a href="privacidad.html">Privacidad</a>
</div></footer></body></html>'''

# ---------- galerías ----------
PERS=[("P1_bran","Bran Okafor","Relámpago · T1 · Fôrge","Lo imperfecto compartido"),
("P2_tomas","Tomás Reyer","Relámpago · T2 · Ecos","Tu voz cuando no estás"),
("P3_sylla","Sylla Bren","Relámpago · T3 · Sendara","No hay una sola ruta"),
("P4_amara","Amara Sol","Relámpago · T4 · Reliae","Compartir a tiempo"),
("P5_vera","Vera Khal","Relámpago · T5 · Umbral","Medir es cuidar"),
("P6_joran","Joran Pike","Relámpago · T6 · Ludo","El ensayo del miedo"),
("P7_mara","Mara Voss","Relámpago · T7 · Vínculo","Un porqué mueve personas"),
("P8_noa","Noa Lieth","Relámpago · T8 · Liminar","Enseñar futuros")]
ESP=[("E1_nebula","NEBULA","Preséntate a tu tripulación","La Bitácora viva que narra el viaje"),
("E2_capitan","El Capitán","Presentar la Act. 1","El Capitán de la Nave, al mando de La Constancia"),
("E3_vaeon","General Vaeon","El Escape UNI (reto secreto S7)","Señor de la Estática (villano)")]
RETO=[("R0_bitacora-en-marcha","La Bitácora en marcha","Reto principal · T1","Tu ePortfolio abierto con su primera experiencia"),
("R1_la-chispa","La chispa","Relámpago · T1","Del boceto a la imagen con IA (Act 1)"),
("R2_el-eco-que-ensena","El eco que enseña","Reto principal · T2","Tu videotutorial"),
("R3_la-matriz","El itinerario","Reto principal · T3","Itinerario con refuerzo y ampliación (Act 2)"),
("R4_entorno-de-aula","El entorno de aula","Reto principal · T4","Tu aula en Classroom o Sites"),
("R5_bitacora-medida","La Bitácora medida","Reto principal · T5","Web abierta con la rúbrica a la vista"),
("R6_el-juego","El juego","Reto principal · T6","Juego digital educativo (ABJ)"),
("R7_microgamificacion","La microgamificación","Reto principal · T7","Microgamificación"),
("R8_ultimo-umbral","El último umbral","Reto principal · T8","Tu Bitácora publicada")]
HITO=[("H1_reclutamiento","Reclutamiento","Aceptas la misión (Sem. 1)"),
("H2_primera-forja","Primera Forja","Entregas la Actividad 1"),
("H3_cartografo","Cartógrafo","Entregas la Actividad 2"),
("H4_tripulacion-cero","Tripulación Cero","Recuperas a los 8 personajes"),
("H5_la-liberacion","La Liberación","Completas y publicas la Bitácora"),
("H6_mano-rapida","Mano rápida","Cinco relámpagos de los ocho planetas"),
("H7_listo-para-la-batalla","Listo para la batalla","Superas el simulacro del examen (no existe en PUA)")]
# 24-sep · cuántas insignias y cuántos vídeos hay: se CUENTAN (decían «24» y «17» en varias páginas; hoy son más)
N_INSIGNIAS = len(PERS) + len(ESP) + len(RETO) + len(HITO)
CARDS=[c[0] for c in CROMOS]                       # el álbum manda: 26 cartas en 5 series
SERIE_DE={c[0]:c[2] for c in CROMOS}
NOMBRE_CROMO={c[0]:c[1] for c in CROMOS}
RAREZA={c[0]:c[3] for c in CROMOS}
# título largo de las cartas nuevas (las 11 antiguas lo sacan de BADGE_INFO)
CROMO_TITULO={
 "L1_lena":"Lena Reyer · La Alumna Infinita",
 "L2_kel":"Kel Bren · El Cartógrafo Tardío",
 "L3_copistas":"Los Copistas de Fôrge · Cuarenta manos",
 "L4_ilan":"Ilan Kesh · El Primer Nombre",
 "L5_ruta_azul":"Los Niños de la Ruta Azul · La partida que ya estaba ganada",
 "L6_oren":"Oren Vash · La Primera Voz de Ashan",
 "N1_recluta":"El Recluta · La última página",
 "S1_ander":"Ander Vaeon · El nombre que borró",
 "S2_estatica":"La Estática · El silencio que avanza",
 # El arco de Vaeon (serie V): su caída contada en seis cartas, de niño a general.
 "V1_nino":"Ander, el niño · El que preguntaba",
 "V2_aprendiz":"Ander, el aprendiz · La promesa",
 "V3_archivista":"Archivista Mayor · La cumbre",
 "V4_noche":"La noche de la Estática · Lo que no pudo guardar",
 "V5_relectura":"La relectura · Mil veces lo mismo",
 "V6_sello":"El primer sello · El nombre que borró",
}
PLANETAS=[("p1_forge","Fôrge","T1 · Contenido multimedia"),("p2_ecos","Ecos","T2 · El vídeo"),
("p3_sendara","Sendara","T3 · Interactivos"),("p4_reliae","Reliae","T4 · M-learning"),
("p5_umbral","Umbral","T5 · Evaluación"),("p6_ludo","Ludo","T6 · ABJ"),
("p7_vinculo","Vínculo","T7 · Gamificación"),("p8_liminar","Liminar","T8 · RA/RV")]

# ---------------------------------------------------------------- 15-sep · LOS RETOS SECRETOS (S7)
# «Trae la PALABRA que Vaeon borró». La palabra vive en UN sitio: PALABRA_HUEVO de Datos.gs (la que
# exigía el formulario del motor viejo). De ahí salen, al construir, su HUELLA (SHA-256 de la palabra
# en mayúsculas y sin tildes: es lo único que viaja a la web, lo compara assets/js/secreto.js) y la
# INSCRIPCIÓN cifrada del enigma (fragmento.html): la palabra desplazada tantas letras como el número
# del planeta Vínculo, que es la pista del telar. Cambiar la palabra en Datos.gs lo cambia todo.
import unicodedata as _ud, re as _reS
def _palabra_limpia(p):
    p = "".join(c for c in _ud.normalize("NFD", p) if _ud.category(c) != "Mn").upper()
    return _reS.sub(r"[^A-Z]", "", p)
# 🔴 15-sep (tarde) · S7 ES EL ESCAPE UNI (Norberto) y se registra con la LLAVE que lleva el botón del final del escape
# (validar.html?reto=S7&llave=…). La llave vive FUERA del repositorio —que es PÚBLICO en GitHub, y además
# assets/descargas/ publica una copia de Datos.gs—: en ~/.config/stargate-mando/llave_s7.txt, con las demás claves.
# A la web solo viaja su huella. (La palabra de antes, la del Fragmento, ya salía en las cartas de la caída de Vaeon.)
_LLAVE_S7_F = os.path.expanduser("~/.config/stargate-mando/llave_s7.txt")
if not os.path.exists(_LLAVE_S7_F):
    raise SystemExit("🔴 Falta la llave del reto secreto S7 (" + _LLAVE_S7_F + "): sin ella S7 no se podría registrar.")
_PALABRA_S7 = _palabra_limpia(open(_LLAVE_S7_F, encoding="utf-8").read())
SECRETOS = {"S7": hashlib.sha256(_PALABRA_S7.encode()).hexdigest()} if _PALABRA_S7 else {}
PASO_S7 = [k for k, *_ in PLANETAS].index("p7_vinculo") + 1

def badge(key,title,tag,sub,sm=False):
    c=" sm" if sm else ""
    return (f'<figure class="badge{c}" data-key="{key}" title="Ver detalle"><img loading="lazy" src="assets/img/insignias/{key}.webp" alt="{title}">'
            f'<figcaption><b>{title}</b><span class="tag">{tag}</span><em>{sub}</em></figcaption></figure>')
def hito(key,title,sub):
    return (f'<figure class="badge sm" data-key="{key}" title="Ver detalle"><img loading="lazy" src="assets/img/insignias/{key}.webp" alt="{title}">'
            f'<figcaption><b>{title}</b><em>{sub}</em></figcaption></figure>')
def cardt(key):
    return f'<div class="card-thumb" data-card="{key}" title="Ampliar tarjeta"><img loading="lazy" src="assets/img/tarjetas/{key}_carta.png" alt="Carta de {key}"></div>'
def ytbox(clave, nota=""):
    v = yt(clave)
    return (f'<div class="yt" data-id="{v["id"]}" role="button" tabindex="0" title="Reproducir">'
            f'<img loading="lazy" src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="{v["titulo"]}">'
            f'<span class="play">▶</span><div class="cap"><b>{v["titulo"]}</b>{("<em>"+nota+"</em>") if nota else ""}'
            f'<a href="{v["url"]}" target="_blank" rel="noopener" onclick="event.stopPropagation()">{v["url"]}</a></div></div>')
def planeta(key,nombre,tema):
    return f'<div class="planeta"><img loading="lazy" src="assets/img/planetas/{key}.png" alt="{nombre}"><b>{nombre}</b><em>{tema}</em></div>'

pers_html="\n".join(badge(*p) for p in PERS)
esp_html="\n".join(badge(*e) for e in ESP)
reto_html="\n".join(badge(*r) for r in RETO)
hito_html="\n".join(hito(*h) for h in HITO)
cards_html="\n".join(cardt(k) for k in CARDS)
def cards_por_series():
    out=[]
    for sk,titulo,sub in CROMO_SERIES:
        ks=[c[0] for c in CROMOS if c[2]==sk]
        out.append(f'<h4 class="serie-tit">{titulo} <em>· {sub}</em> <span class="tag">{len(ks)} cartas</span></h4>'
                   f'<div class="cards-row" style="margin-bottom:18px">' + "\n".join(cardt(k) for k in ks) + "</div>")
    return "\n".join(out)
cards_series_html=cards_por_series()

def _mil(n): return f"{n:,}".replace(",", ".")
def tabla_niveles():
    filas, prev = [], None
    for n, xp, r, tit in NIVELES:
        evo = ' <span class="tag">evoluciona</span>' if prev is not None and r != prev else ''
        prev = r
        pua = round(xp * XP_VIAJE["PUA"] / XP_VIAJE["REGULAR"] / 25) * 25
        filas.append(f'<tr><td><b>{n}</b></td><td class="pts">{_mil(xp)}</td><td class="small muted">{_mil(pua)}</td>'
                     f'<td>{tit}</td><td>{RANGOS[r-1]}{evo}</td></tr>')
    return "\n".join(filas)
def tabla_recompensas():
    filas = []
    for nombre, coste, mx, desc, desde, tipo in RECOMPENSAS:
        corta = desc.split(". ")[0].rstrip(".") + "."
        como = ("La aplica el profesorado" if tipo == "nota"
                else "<b>Automática</b>" + (" · repetible" if mx >= 99 else (f" · máx. {mx}" if mx > 1 else "")))
        filas.append(f'<tr><td><b>{nombre}</b><br><span class="small muted">{corta}</span></td>'
                     f'<td class="pts">{coste} {MONEDA}</td><td>Semana {desde}</td><td>{como}</td></tr>')
    return "\n".join(filas)
niveles_html = tabla_niveles()
recompensas_html = tabla_recompensas()
# 23-sep · el tripulante lo recupera ahora el relámpago de cada planeta (antes el Reto A, con los mismos 20 ◈)
CRED_VIAJE = {t: (CREDITOS["reclutamiento"] + 2*CREDITOS["actividad"] + 2*CREDITOS["derivada"] + 8*CREDITOS["relampago"]
                  + (8*CREDITOS["retoB"] + CREDITOS["final"] if t == "REGULAR" else 8*CREDITOS["retoB_pua"]))
              for t in ("REGULAR", "PUA")}
# 🔴 1-oct · LAS CIFRAS DE LA ECONOMÍA, DEL MOTOR (no a mano). Tras las cinco respuestas a Anita (29, 32, «20 retos» que eran 22),
# la guía decía «hitos 300» (Mano rápida da 150), «el viaje da 1000 ◈» (la cuenta de arriba se dejaba el alistamiento, «La hoja
# de ruta», el secreto y una insignia automática: son 1080), «Batalla final 100» (da 60) y «lo cosmético cuesta 280» (215). Ahora
# se calcula con el MISMO paquete que se siembra en cada grupo; la cuenta de arriba solo queda si el motor no responde.
_ECO_JS = r"""
const {catalogo}=require("./motor/catalogo.js"),P=require("./motor/paquete.js"),c=catalogo(),o={credViaje:{}};
const premio=(x,t)=>(x.rewards.find(r=>r.type===t)||{}).value||0;
for(const t of ["REGULAR","PUA"]){
  const pq=P.paquete({nombre:"x",tipo:t,inicio:"2026-01-05",pausas:[]},c),der=pq.campanas.filter(x=>/^derivada/.test(x.id)),m=id=>pq.misiones.find(x=>x.id===id)||{};
  o.credViaje[t]=pq.misiones.reduce((a,x)=>a+x.coinsReward,0)+der.reduce((a,x)=>a+premio(x,"coins"),0);
  if(t==="REGULAR"){
    o.xp={alta:m("H1").points,relampago:m("L1").points,principal:m("B1").points,actividad:m("X1").points,simulacro:m("XS").points};
    o.cr={alta:m("H1").coinsReward,relampago:m("L1").coinsReward,principal:m("B1").coinsReward,actividad:m("X1").coinsReward,simulacro:m("XS").coinsReward};
    o.xpHitos=[...new Set(der.map(x=>premio(x,"xp_extra")))].sort((a,b)=>a-b);o.crHitos=[...new Set(der.map(x=>premio(x,"coins")))].sort((a,b)=>a-b);
  }
}
console.log(JSON.stringify(o));
"""
try:
    _ECO = json.loads(subprocess.run(["node", "-e", _ECO_JS], cwd=HERE, capture_output=True, text=True, check=True).stdout)
    CRED_VIAJE = _ECO["credViaje"]
except Exception as _eE:
    print("🔴 no he podido calcular la economía con el motor (la guía usará la cuenta a mano):", _eE)
    _ECO = {"xp": {"alta": 100, "relampago": 100, "principal": 250, "actividad": 500, "simulacro": 300}, "xpHitos": [300],
            "cr": {"alta": CREDITOS["reclutamiento"], "relampago": CREDITOS["relampago"], "principal": CREDITOS["retoB"], "actividad": CREDITOS["actividad"], "simulacro": CREDITOS["simulacro"]},
            "crHitos": [CREDITOS["derivada"]]}
_o = lambda L: " o ".join(str(x) for x in L)
XP_LINEA = (f"relámpago {_ECO['xp']['relampago']} · reto principal {_ECO['xp']['principal']} · Actividad {_ECO['xp']['actividad']} · "
            f"simulacro {_ECO['xp']['simulacro']} · hitos {_o(_ECO['xpHitos'])}")
CR_LINEA = (f"relámpago {_ECO['cr']['relampago']} · reto principal {_ECO['cr']['principal']} · Actividad {_ECO['cr']['actividad']} · "
            f"simulacro {_ECO['cr']['simulacro']} · hitos {_o(_ECO['crHitos'])}")
COSMETICO = sum(r[1] * r[2] for r in RECOMPENSAS if r[5] in ("titulo", "fondo", "marco"))   # todo lo que se pone, una vez cada cosa
N_INSIGNIAS_MISION = len(PERS) + len(ESP) + len(RETO) + len(HITO)
planetas_html="\n".join(planeta(*p) for p in PLANETAS)

# ================= PORTADA (index.html) =================
tiles = [
 ("consola.html","<img class=ico src=assets/img/iconos/p/gente.png alt>","Mi nave","La Nave del Comandante: entras directo en tu grupo. Proyectar la clase, la llamada a filas, el aula, tu gente y la cola de nota."),
 ("guia.html","<img class=ico src=assets/img/iconos/p/brujula.png alt>","La guía","Narrativa, personajes, retos e insignias, cómo dinamizarlo en clase y las preguntas frecuentes."),
 ("cronologia.html","<img class=ico src=assets/img/iconos/p/calendario.png alt>","La cronología","Semana a semana: qué vídeo, qué reto, qué insignia y el mensaje para el foro de la plataforma de UNIR."),
 ("actividades.html","<img class=ico src=assets/img/iconos/p/diana.png alt>","Misiones y evaluación","Las dos actividades, el ePortfolio y el examen con los requisitos oficiales."),
 ("registro.html","<img class=ico src=assets/img/iconos/p/medalla.png alt>","El tablero y las insignias","Cómo se entrega una insignia, el ranking de cada grupo y los dos marcadores: xp y créditos."),
 ("recluta.html?per=demo-stargate&amp;demo=1","<img class=ico src=assets/img/iconos/p/cohete.png alt>","La Nave del Recluta","Así la ve tu alumnado: su ficha, la orden de la semana, los retos, el álbum y el Mercado. Ábrela en modo demostración."),
 ("tickets.html","<img class=ico src=assets/img/iconos/p/ticket.png alt>","Tickets de salida","Valoraciones y dudas del alumnado, sin nombre, por tema y por clase."),
 ("panel.html","<img class=ico src=assets/img/iconos/p/varios.png alt>","Panel de control","El mapa de los ocho planetas sobre el universo: cada uno lleva a la presentación de su tema."),
 ("recursos.html","<img class=ico src=assets/img/iconos/p/botin.png alt>","Sala de recursos",f"Las {N_INSIGNIAS} insignias, los cromos y los materiales."),
 ("crear.html","<img class=ico src=assets/img/iconos/p/estrella.png alt>","Crear un grupo","Solo referentes: siembra un grupo entero —retos, planetas, tienda y álbum— en un minuto."),
]
# 🔴 Las cifras del proceso se CUENTAN del disco, no se escriben a mano: si mañana hay tres planos
# mas, la web lo dice sola. Si la carpeta de produccion no esta a mano (se construye desde otro
# sitio, o se movio), se usa el ultimo recuento conocido y se AVISA — mejor un numero viejo
# senalado que un build roto o, peor, un cero silencioso en una pagina publica.
_VID = os.path.join(HERE, "..", "Videos Narrativa")
_ULTIMO = dict(piezas=42, masters=92, planos=587, voces=64)   # recuento del 11-sep-2026
def _cifras_proceso():
    try:
        piezas  = len([d for d in os.listdir(_VID) if d.startswith("stargarte-")])
        masters = len(glob.glob(os.path.join(_VID, "_shared", "*.png")))
        planos  = len(glob.glob(os.path.join(_VID, "stargarte-*", "assets", "*.png")))
        voces   = len(glob.glob(os.path.join(HERE, "..", "Audios Narrativa", "**", "*.mp3"), recursive=True))
        c = dict(piezas=piezas, masters=masters, planos=planos, voces=voces)
        if min(c.values()) == 0: raise ValueError("algun recuento sali\u00f3 a cero")
        return c
    except Exception as e:
        print("   \u26a0 no pude contar la produccion (%s): uso el recuento del 11-sep" % e)
        return dict(_ULTIMO)
CIFRAS = _cifras_proceso()

proceso_html = "\n".join(
  '<div class="paso"><div class="paso-n">{n}</div><div><h3>{t}</h3><p class="small">{x}</p></div></div>'.format(
     n=q["n"], t=q["t"], x=q["x"].format(**CIFRAS))
  for q in PROCESO)
cifras_html = "\n".join(
  '<div class="cifra"><b>{a}</b><span>{b}</span><em>{c}</em></div>'.format(
     a=a.format(**CIFRAS), b=b, c=c)
  for a, b, c in PROCESO_CIFRAS)

# 🔴 El director va aparte y ARRIBA, y los brazos salen de el. Ponerlos en fila como cuatro iguales
# contaba mal el proceso: las tres herramientas no se hablan entre ellas, hablan con el centro.
def _boton(h):
    return ('<a class="btn ghost peq" href="%s" target="_blank" rel="noopener">Probar %s ↗</a>'
            % (h["url"], h["titulo"])) if h.get("url") else ""

director_html = (
  '<div class="director">'
  '<div class="dir-cab"><span class="logo-app grande"><img src="assets/img/logos/{g}" alt="{t}" loading="lazy"></span>'
  '<div><div class="eyebrow teal">{p}</div><h3>{t}</h3><p class="dir-entra">{e}</p></div></div>'
  '<div class="dir-cuerpo">{cuerpo}'
  '<p class="dir-humano">{h}</p>{b}</div></div>'
).format(g=DIRECTOR["logo"], t=DIRECTOR["titulo"], p=DIRECTOR["papel"], e=DIRECTOR["entradilla"],
         cuerpo="".join('<p class="small">%s</p>' % x for x in DIRECTOR["parrafos"]),
         h=DIRECTOR["humano"], b=_boton(DIRECTOR))

# el conector: tres lineas que bajan del centro a cada brazo. Puro adorno con significado, y se
# esconde en movil, donde las tarjetas ya van una debajo de otra y la linea no aclararia nada.
conector_html = ('<div class="conector" aria-hidden="true"><span></span><span></span><span></span></div>')

brazos_html = "\n".join(
  '<div class="card comohizo"><div class="ch-top"><span class="logo-app"><img src="assets/img/logos/{g}" alt="{t}" loading="lazy"></span>'
  '<div><div class="eyebrow teal">{p}</div><h3>{t}</h3></div></div><p class="small">{x}</p>{b}</div>'.format(
     g=h["logo"], p=h["papel"], t=h["titulo"], x=h["texto"], b=_boton(h))
  for h in BRAZOS)

comohizo_html = director_html + conector_html + '<div class="grid cols-3 brazos">' + brazos_html + '</div>'

tiles_html="\n".join(f'<a class="tile" href="{h}"><span class="ic">{i}</span><b>{t}</b><em>{d}</em></a>' for h,i,t,d in tiles)

# 🔴 9-sep · LA PORTADA YA NO ES LA COCINA. Era «Puesto de mando del profesorado» y llevaba directo
# a la guia, la cronologia y los Geniallys — el material del equipo, abierto a quien pasara por ahi.
# Ahora es la ENTRADA al proyecto: que es STARGATE, y dos puertas. Sirve ademas para enseñarlo fuera
# (SIMO, redes, un compañero curioso) sin que nadie caiga en la trastienda.
# ================= 23-sep · LA PORTADA ES UN DOSSIER =================
# 🔴 Norberto: «en la página principal, sin iniciar sesión, solo un dossier, sencillo, visual, sobre STARGATE,
# mencionando la UNIR, pero sin datos del máster ni fechas concretas; quizá puedas mostrarlo en modo presentación».
# La portada vieja era un folleto largo (qué es, por dónde entras, la zona del profesorado, las voces, cómo se hizo).
# Ahora es una PRESENTACIÓN: doce diapositivas a pantalla completa que se pasan con las flechas, la rueda o el dedo
# (scroll-snap: en el móvil es deslizar), con puntos a la derecha y pantalla completa. Y a la vez es una página normal:
# sin JavaScript se lee de arriba abajo, y los buscadores ven todo el texto.
#
# Lo que NO lleva, a propósito: el nombre del máster, la asignatura, créditos, semanas o fechas (eso vive dentro, para
# quien ya ha entrado) ni la zona del profesorado (el docente entra y ya está en su Nave). Las herramientas, solo en
# la diapositiva «Cómo se hizo», con sus enlaces de afiliado (23-sep, Norberto: «recupera enlaces de afiliado»).
# Los datos que sí enseña —planetas, tripulantes, capturas— salen de los sitios de siempre: un dato, un sitio.
def _dz_cap(k, alt):
    f = os.path.join(HERE, "assets", "img", "capturas", k + ".webp")
    v = hashlib.md5(open(f, "rb").read()).hexdigest()[:8] if os.path.exists(f) else "0"
    return f'<img class="dz-cap" src="assets/img/capturas/{k}.webp?v={v}" alt="{alt}" loading="lazy">'
_dz_planetas = "".join(
    f'<div class="dz-pl"><img src="assets/img/planetas/{k}.png" alt="" loading="lazy"><b>{n}</b><em>{t.split(" · ", 1)[-1]}</em></div>'
    for k, n, t in PLANETAS)
_dz_tripu = "".join(
    f'<figure class="dz-carta" style="--i:{i}"><img src="assets/img/tarjetas/{k}_carta.webp" alt="{n}" loading="lazy"><figcaption>{n}</figcaption></figure>'
    for i, (k, n, *_r) in enumerate(PERS))
_DZ = [  # (ancla, rótulo del punto)
    ("inicio", "STARGATE"), ("premisa", "La premisa"), ("voces", "Las cuatro voces"), ("viaje", "El viaje"),
    ("tripulacion", "La Tripulación Cero"), ("nave", "La Nave"), ("juego", "Cómo se juega"), ("bitacora", "La Bitácora"),
    ("aula", "En el aula"), ("docente", "Para el docente"), ("comohizo", "Cómo se hizo"), ("embarca", "Embarca")]
_dz_puntos = "".join(f'<a href="#{a}" data-dz="{a}" title="{t}"><span>{t}</span></a>' for a, t in _DZ)
PORTADA = head("STARGATE · La Bitácora Estelar",
  "STARGATE, un proyecto de gamificación educativa de la UNIR: una asignatura convertida en una misión, con ocho planetas, una tripulación perdida y una Bitácora que lo vuelve a encender todo.","inicio",
  publica=True) + f'''
<main class="dossier" id="dossier">

<section class="dz dz-portada" id="inicio" data-dz-t="STARGATE">
<video autoplay muted loop playsinline preload="metadata" poster="{HERO_POSTER}"><source src="{HERO_MP4}" type="video/mp4"></video>
<div class="dz-velo"></div>
<div class="dz-in">
<div class="dz-k">Un proyecto de gamificación educativa · UNIR</div>
<h1 class="dz-marca">STARGATE</h1>
<div class="dz-lema">La Bitácora Estelar</div>
<p class="dz-lead">Una asignatura entera convertida en una misión: ocho planetas, una tripulación perdida y una
Bitácora que lo vuelve a encender todo.</p>
<div class="cta-row dz-cta">
<a class="btn primary grande btn-google" href="entrar.html" data-dz-entrar>{LOGO_G}<span>Iniciar sesión con Google</span></a>
<a class="btn grande btn-demo" href="recluta.html?per=demo-stargate&amp;demo=1"><img class=ico src=assets/img/iconos/p/video.png alt> Ver la demo</a>
</div>
<p class="dz-pie">Estudiante o docente: entras con tu cuenta y el sistema te lleva a tu sitio.</p>
</div>
<a class="dz-baja" href="#premisa" aria-label="Ver el dossier">Desliza o pulsa → para ver el dossier <i aria-hidden="true">↓</i></a>
</section>

<section class="dz dz-foto" id="premisa" style="--fondo:url(../img/nave/portal_stargate.jpg)">
<div class="dz-in dz-dos">
<div>
<div class="dz-k">La premisa</div>
<h2>Una galaxia se apaga</h2>
<p class="dz-lead">Al otro lado de una puerta estelar, la <b>Estática</b> lo va silenciando todo: un apagón que hace que la
gente deje de <b>crear, registrar y compartir</b>. Contra ella no sirven las armas.</p>
<p class="dz-lead">Sirve <b>dejar constancia</b>.</p>
</div>
<div>{ytbox("trailer", "El tráiler, en un minuto")}</div>
</div>
</section>

<section class="dz" id="voces">
<div class="dz-in">
<div class="dz-k">La historia</div>
<h2>Cuatro voces</h2>
<div class="dz-voces">
<figure><img src="assets/img/personajes/nebula.png" alt="NEBULA" loading="lazy"><figcaption><b>NEBULA</b>La IA de la nave. Narra el viaje, lanza los retos y guarda un secreto que se revela poco a poco.</figcaption></figure>
<figure><img src="assets/img/capitan/brazos.png" alt="El Capitán de la Nave" loading="lazy"><figcaption><b>El Capitán de la Nave</b>El veterano al mando de La Constancia: da las órdenes de cada misión en los vídeos.</figcaption></figure>
<figure><img src="assets/img/personajes/comandante_cintura.webp" alt="Un Comandante STARGATE" loading="lazy"><figcaption><b>El Comandante STARGATE</b>El docente de cada grupo, con el comandante que elige: abre cada clase, firma los mensajes y reconoce los logros.</figcaption></figure>
<figure><img src="assets/img/personajes/vaeon.png" alt="El General Vaeon" loading="lazy"><figcaption><b>Vaeon</b>El que silencia. La personificación de los errores que apagan un aula.</figcaption></figure>
</div>
</div>
</section>

<section class="dz" id="viaje">
<div class="dz-in">
<div class="dz-k">El viaje</div>
<h2>Ocho planetas, ocho temas</h2>
<p class="dz-lead">Cada tema de la asignatura es un mundo. El alumnado lo cruza como un <b>recluta</b> del equipo de rescate,
y la nave avanza sola con el calendario: cada semana se abre algo nuevo.</p>
<div class="dz-planetas">{_dz_planetas}</div>
</div>
</section>

<section class="dz" id="tripulacion">
<div class="dz-in">
<div class="dz-k">Lo que se recupera</div>
<h2>La Tripulación Cero</h2>
<p class="dz-lead">El primer equipo que cruzó la puerta no volvió. En cada planeta espera uno de sus ocho tripulantes, y
<b>se recupera haciendo su reto</b>: con él llegan su insignia, su carta y su fragmento de la historia.</p>
<div class="dz-cartas">{_dz_tripu}</div>
</div>
</section>

<section class="dz" id="nave">
<div class="dz-in dz-dos">
<div>
<div class="dz-k">Para el alumnado</div>
<h2>Cada recluta tiene su Nave</h2>
<ul class="dz-lista">
<li><b>Su personaje</b>, que evoluciona al subir de nivel.</li>
<li><b>La orden de la semana</b>: el capítulo, el mensaje y los retos.</li>
<li><b>Sus retos</b>, explicados paso a paso y con ejemplos.</li>
<li><b>Su botín</b>: insignias, cromos, héroes y logros de a bordo.</li>
<li><b>NEBULA a mano</b>: le pregunta sus dudas y le contesta al momento.</li>
</ul>
</div>
{_dz_cap("nave", "La Nave de un recluta: su personaje, su nivel, sus cifras y su carrera")}
</div>
</section>

<section class="dz" id="juego">
<div class="dz-in">
<div class="dz-k">Cómo se juega</div>
<h2>Lo que se hace, se registra. Lo que se registra, cuenta.</h2>
<div class="dz-mecanicas">
<div><img src="assets/img/nave/iconos/retos.png" alt="" loading="lazy"><b>Retos</b><p>Prácticos y con su enlace: el relámpago, en clase, recupera a un tripulante; el principal, en casa, es una pieza de la Bitácora.</p></div>
<div><img src="assets/img/nave/iconos/botin.png" alt="" loading="lazy"><b>Dos monedas</b><p>La <b>experiencia</b> solo sube y marca el nivel. Los <b>créditos</b> se gastan. Separar progreso y moneda es una lección de gamificación en sí misma.</p></div>
<div><img src="assets/img/nave/iconos/mercado.png" alt="" loading="lazy"><b>El Mercado</b><p>En el <b>Bazar</b> se gastan los créditos (sobres de cromos, cápsulas de héroes, adornos); en el <b>Zoco</b>, el trueque entre reclutas, con ofertas y contraofertas.</p></div>
<div><img src="assets/img/nave/iconos/envivo.png" alt="" loading="lazy"><b>Los juegos</b><p>La <b>Ruta de la Estática</b> (una misión de nave con preguntas al cerrar cada tema), la <b>sala de Joran</b> para repasar y el juego <b>en directo</b> del final de cada clase. Ninguno da nota.</p></div>
<div><img src="assets/img/nave/iconos/rankings.png" alt="" loading="lazy"><b>Rankings y escuadrones</b><p>Varias clasificaciones, siempre por alias. Cada docente lleva su escuadrón, con su nombre y su emblema.</p></div>
<div><img src="assets/img/nave/iconos/archivo.png" alt="" loading="lazy"><b>El Archivo</b><p>La historia, capítulo a capítulo (los fragmentos de la Tripulación Cero no se ven: se ganan), y las sesiones de clase para verlas en diferido.</p></div>
</div>
</div>
</section>

<section class="dz dz-foto" id="bitacora" style="--fondo:url(../img/nave/canonica_espacio.jpg)">
<div class="dz-in">
<div class="dz-k">El arma</div>
<h2>La Bitácora</h2>
<p class="dz-lead">El ePortfolio de cada recluta. Todo el viaje termina en ella, y cada página sigue el mismo patrón:</p>
<ol class="dz-cadena"><li>La evidencia</li><li>El contexto</li><li>La reflexión</li><li>La autoevaluación</li></ol>
<p class="dz-cita">«Una obra que no se documenta, no existe.»</p>
</div>
</section>

<section class="dz" id="aula">
<div class="dz-in dz-dos">
<div>
<div class="dz-k">En el aula</div>
<h2>La clase se proyecta</h2>
<ul class="dz-lista">
<li><b>Una sesión montada para cada semana</b>: el capítulo, los retos, los rankings y lo que dijo la clase.</li>
<li><b>Llamada a filas</b>: se ficha desde el móvil con un botón.</li>
<li><b>Herramientas de aula</b>: al azar, preguntas, votaciones, premios y el cronómetro.</li>
<li><b>En directo</b>: el juego del final de la clase, cada recluta desde su móvil y con su personaje.</li>
<li><b>La Ruta de la Estática</b>: al cerrar cada tema, una misión de nave con preguntas del temario.</li>
<li><b>En diferido</b>: quien no pudo venir ve la misma sesión desde su Nave, a su ritmo.</li>
</ul>
</div>
{_dz_cap("sesion", "La sesión de la semana, proyectada")}
</div>
</section>

<section class="dz" id="docente">
<div class="dz-in">
<div class="dz-k">Para el docente</div>
<h2>El trabajo de siempre, con otra piel</h2>
<div class="dz-tres">
<div><b>No añade tareas</b><p>Renombra y da sentido a lo que la asignatura ya pedía: las actividades, el ePortfolio y los temas.</p></div>
<div><b>Se lleva solo</b><p>El alumnado registra lo que hace con su enlace; los niveles, las insignias y los rankings se calculan solos.</p></div>
<div><b>Todo en un sitio</b><p>La Nave del Comandante: empezar la clase, ver a cada recluta, premiar y seguir el grupo. La primera vez que usa algo, NEBULA le señala qué pulsar.</p></div>
</div>
</div>
</section>

<!-- 🔴 23-sep · «Recupera enlaces de afiliado» (Norberto): el «cómo se hizo» vuelve a la portada, como una diapositiva
     más del dossier, con los botones de afiliado y el aviso de que lo son. Es la única que nombra herramientas. -->
<section id="comohizo" class="dz dz-comohizo">
<div class="dz-in">
<div class="dz-k">Cómo se hizo</div><h2>Esto lo ha montado un profesor</h2>
<p class="dz-lead">Sin estudio, sin productora y sin equipo: un docente, un ordenador y cuatro
herramientas. Lo cuento porque la pregunta que más me hacen al enseñarlo es
«¿y esto cuánto cuesta encargarlo?» — y la respuesta es que no se encargó.</p>
<div>{comohizo_html}</div>
<!-- 🔴 Decirlo. Son de afiliado y ocultarlo seria justo lo contrario del proyecto, que va de dejar
     constancia. Ademas la peticion se sostiene mejor dicha en voz alta que disimulada. -->
<p class="small muted">Los botones son <b>enlaces de afiliado</b>, y se
dice para que lo sepas. Donde la herramienta lo ofrece, <b>quien entra por ahí se lleva un descuento
o un crédito de bienvenida</b>; y en todos los casos este proyecto recibe créditos que se reinvierten
en seguir ampliando la aventura.</p>
<p><a class="btn primary" href="comosehizo.html"><img class=ico src=assets/img/iconos/p/libro.png alt> Cómo se hizo, con todo el detalle →</a></p>
</div>
</section>

<section class="dz dz-cierre" id="embarca">
<div class="dz-velo"></div>
<div class="dz-in">
<div class="dz-k">STARGATE · UNIR</div>
<h2 class="dz-marca">Embarca</h2>
<p class="dz-lead">Si ya estás en un grupo, entra con tu cuenta. Si solo quieres curiosear, la demo te enseña la Nave de un
recluta por dentro, sin cuenta y sin que se guarde nada.</p>
<div class="cta-row dz-cta">
<a class="btn primary grande btn-google" href="entrar.html" data-dz-entrar>{LOGO_G}<span>Iniciar sesión con Google</span></a>
<a class="btn grande btn-demo" href="recluta.html?per=demo-stargate&amp;demo=1"><img class=ico src=assets/img/iconos/p/video.png alt> Ver la demo</a>
<a class="btn ghost" href="{PLAYLIST}" target="_blank" rel="noopener">La serie en YouTube ↗</a>
</div>
</div>
</section>

</main>
<nav class="dz-puntos" aria-label="Diapositivas del dossier">{_dz_puntos}</nav>
<div class="dz-mandos"><span class="dz-cuenta" id="dz-cuenta">1 / {len(_DZ)}</span><button type="button" class="btn min" id="dz-pantalla">Pantalla completa</button></div>
<script src="assets/js/dossier.js" defer></script>
''' + FOOT

# ================= GUÍA (guia.html) =================
FAQ = [
 ("¿Tengo que cambiar mi programación para usar STARGATE?", "No. STARGATE no añade trabajo: <b>renombra y da sentido</b> al que ya existe (2 actividades + ePortfolio con 3 retos + tests). Sigue la programación oficial; la capa narrativa va encima."),
 ("¿Cómo entro? ¿Necesito algún PIN?", "No hay PIN. Entras con la <b>cuenta de Google</b> que tu profe referente puso en el equipo docente del grupo, desde la portada (<b>«Iniciar sesión con Google»</b>). El sistema te reconoce y te deja en tu <a href='consola.html'>Nave del Comandante</a>, ya dentro de tu grupo. Si te dice que esa cuenta no lleva ningún grupo, pide a tu referente que te añada con <b>ese mismo correo</b>."),
 ("¿Cómo invito a mi clase?", "Las tres primeras semanas, el <b>Puente</b> de <a href='consola.html'>tu Nave</a> enseña el <b>código de clase</b> (tapado hasta que lo pulsas: esa pantalla se proyecta) y el botón <b>«Copiar invitación»</b>, que copia solo el enlace para alistarse (lleva dentro el código de clase), listo para pegar en el foro de la plataforma de UNIR o en el chat. Después, los dos siguen en <b>Reclutas</b>. Y en las semanas 1 y 2 la sesión en directo trae la diapositiva <b>«Únete a la clase»</b>: el código en grande y «Copiar el enlace para alistarse». Tu alumnado entra con Google, escribe el código y se alista solo."),
 ("¿Dónde practico sin romper nada?", "En la <a href='ensayo.html'>consola de ensayo</a>: tu Nave del Comandante de verdad con un grupo de mentira de 30 reclutas, que vive solo en tu navegador (no llega a nadie y <b>Empezar de cero</b> lo deja como estaba). Y si prefieres que te lo enseñen, la <a href='academia.html'>Academia de la Cero</a>: planeta a planeta, sin calendario, con misiones en esa consola y las preguntas dentro de los minijuegos."),
 ("¿Qué uso durante la clase en directo?", "Tres botones en el <b>Puente</b> de tu Nave, en su orden: <b>1 · Empezar la clase</b> (la sesión de la semana montada: planeta, vídeos, retos e insignias; pasa con las flechas), <b>2 · Llamada a filas</b> (el pase de lista: tu alumnado pulsa «Presente» en su Nave y se lleva créditos y un sobre de cromos) y <b>3 · El aula</b> (quién ha fichado, a quién felicitar, el ranking y, en Mando manual, los premios a mano). La sesión termina, todas las semanas, con <b>En directo</b>: el juego del final, tres minutos con toda la clase desde el móvil (detrás del ticket, cuando lo hay). Y <b>la primera vez que usas algo</b> —el juego, la llamada, las Herramientas, Proyectar, el relámpago, el Asedio— NEBULA te señala paso a paso qué pulsar; el botón con su cara, arriba, lo repite. Si tu referente te ha dado el <b>Genially de clase</b>, ya los lleva dentro: al abrirlo entras con tu cuenta y eliges el grupo. Si montas el tuyo, copia su código en tu Nave → <b>Enlaces</b> → «&lt;/&gt; Código» (en Mando manual; en Genially: Insertar → Otros → Código)."),
 ("Un estudiante ha marcado retos que no ha hecho. ¿Qué hago?", "En tu Nave → <b>Reclutas</b>, pulsa su fila y <b>anula</b> el reto (con <b>Mando manual</b>; en Piloto automático lo hace tu referente): se le descuentan los xp y los créditos que dio, y queda anotado. Si ya se había gastado los créditos, lo cosmético que compró se queda (el aviso te dice qué no se ha podido retirar), pero <b>la nota está a salvo</b>: ninguna subida de nota se aplica sin que la apruebes en la <b>Cola de nota</b>. Con el enlace obligatorio, y el aviso que te da NEBULA en el Puente si alguien registra " + str(AVISO_RETOS_DIA) + " retos o más en un solo día, una trampa así se ve enseguida."),
 ("¿Puedo dar un premio que se reclame desde una presentación?", "Sí: en tu Nave, con <b>Mando manual</b>, <b>Premios</b> → <b>Premios por enlace</b>. Eliges qué da (xp, créditos, un sobre de cromos, un héroe…), cuántas veces (en total, por escuadrón o por persona) y te llevas un enlace para pegar en cualquier web o presentación. Por ejemplo: «los 5 primeros de cada escuadrón que lo pulsen, un sobre». Quien llega tarde lee que ya se ha agotado."),
 ("¿Dónde veo las dudas y valoraciones de mi alumnado?", "En los <a href='tickets.html'>tickets de salida</a>: al final de cada clase el alumnado valora la sesión y deja dudas <b>sin su nombre</b> («Contacta con NEBULA»), y tú las ves por tema y fecha, y marcas las resueltas."),
 ("Un estudiante dice que no puede entrar", "Casi siempre es la cuenta: tiene que entrar con la <b>misma cuenta de Google</b> con la que se alistó (en un ordenador compartido, la pantalla «¿Eres tú?» le deja cambiar de cuenta). Si nunca se alistó, que escriba el <b>código de clase</b> al entrar. En <b>Reclutas</b> ves el correo con el que se alistó cada uno."),
 ("¿Qué hago exactamente en la primera sesión?", "Antes de clase, en principio nada: la sesión trae la diapositiva <b>«Únete a la clase»</b>, con el <b>código de clase</b> en grande, y se alistan en el momento. Si quieres adelantarte, en el <b>Puente</b> de <a href='consola.html'>tu Nave</a> pulsa <b>«Copiar invitación»</b> y pégala en el foro de la plataforma de UNIR. En clase: pon el vídeo de <b>Sinopsis</b>, después el de <b>La Bitácora</b> (ePortfolio), preséntate como su <b>Comandante</b> y deja que se alisten en el momento: al hacerlo se llevan la insignia de <b>Reclutamiento</b>, que merece su minuto de ceremonia. Deja una pregunta en el aire: «¿por qué se apagan los mundos?»."),
 ("¿Cuándo pongo cada vídeo?", "La <a href='cronologia.html'>cronología</a> lo dice semana a semana: la <b>intro</b> del planeta al abrir el tema, el <b>cierre</b> al terminar el bloque y el <b>fragmento</b> del tripulante justo después, como recompensa. Las misiones (Bitácora, Act. 1, Act. 2) al lanzar cada una."),
 ("Los vídeos están en «oculto» en YouTube, ¿funcionan?", "Sí. Un vídeo oculto se ve con el enlace y se puede insertar en Genially o en el aula virtual. Van pasando a públicos solos según el calendario de redes del canal; tú no tienes que tocar nada."),
 ("¿Los retos puntúan?", f"<b>Para nota, no</b> — y es a propósito: son el motor de motivación. El <b>relámpago</b> (en clase) da <b>100 xp</b> y <b>{CREDITOS['relampago']} ◈</b>, y su recompensa real es recuperar al tripulante (fragmento + insignia). El <b>reto principal</b> da 250 xp y es la experiencia del portfolio del tema: una pieza de la Bitácora, que sí se evalúa dentro de las Actividades."),
 ("¿Cómo y cuándo entrego las insignias?", "En público y con ceremonia: celébralo en clase o en el foro de la plataforma de UNIR y nombra el logro con la frase del personaje. No hay que anotar nada: la registra el propio estudiante desde su Nave y tú la ves en <b>Reclutas</b>. Qué insignia toca cada semana está en la <a href='cronologia.html'>cronología</a>."),
 ("¿Dónde están los enunciados y rúbricas oficiales?", "En <a href='actividades.html#docs'>Actividades → Documentos oficiales</a> (enunciados de la Act. 1 y 2, pautas del ePortfolio, instrucciones de uso de IA, rúbricas y planificación semanal)."),
 ("¿Qué pasa con el temario (PDF de los temas)?", "Los PDF de temas disponibles son de la programación anterior y con nombres cambiados; <b>no se publican aquí</b> hasta recibir el temario actualizado. Los vídeos de la serie ya siguen el orden nuevo (T6 ABJ → T7 Gamificación)."),
 ("Mi grupo es PUA (condensado). ¿Cómo lo adapto?", "Agrupa los mensajes para el foro de la plataforma de UNIR por bloque (dos semanas en un mensaje) y lanza los dos retos del tema juntos (el relámpago y el principal). La cronología sirve igual: son 15 semanas de contenido que tú compactas."),
 ("¿Cuál es la diferencia entre Ludo (T6) y Vínculo (T7)?", "En <b>Ludo se juega</b>: el juego ES la actividad (ABJ). En <b>Vínculo no se juega</b>: se toman elementos del juego (puntos, insignias, niveles, narrativa) y se ponen sobre una tarea que no es un juego (gamificación). Es el error conceptual más común: apóyate en Joran y Mara."),
 ("¿Cómo funciona el examen dentro de la historia?", "La batalla final ES el examen. En la semana 15 el vídeo <b>Plan de Ataque</b> lo presenta (caso, plataforma en directo, tablero de retos, reglas). Los tests de cada tema son el entrenamiento; la última semana hay repaso y simulacro."),
 # 28-sep · el reparto de la nota final (NOTA_FINAL y EVALUACION: un dato, un sitio)
 ("¿Cómo se calcula la nota final?", f"Igual que siempre: STARGATE no la toca. El <b>{NOTA_FINAL['continua']} %</b> es la <b>evaluación continua</b>, puntuada sobre 10 ("
  + " + ".join(f"{e[0]} {e[1]}" for e in EVALUACION) + f"), y el <b>{NOTA_FINAL['examen']} %</b>, el <b>examen final</b>. En los grupos <b>PUA no hay examen</b>: la evaluación continua es el <b>{NOTA_FINAL_PUA['continua']} %</b> de la nota. Los xp, los créditos, las insignias y los juegos no suman nota; lo único del juego que la toca son las subidas del Arsenal, y ninguna se aplica sin que la apruebes en la <b>Cola de nota</b>. Detalle en <a href='actividades.html'>Actividades</a>."),
 ("¿Quién contesta las dudas de mi alumnado?", "Primero <b>NEBULA</b>: en su Nave, el botón <b>«Pregunta a NEBULA»</b> le contesta al momento con una batería de preguntas típicas (cómo se registra un reto, cómo se compra, fechas, el examen, la nota) y le lleva a donde se hace. No es una IA, no da soluciones de retos ni de tests y no destripa la historia. Si no lo sabe, el recluta pulsa <b>«Enviar mi duda»</b>: llega al buzón del Mando y la respuesta le sale en su chat en menos de 24 horas. A ti no te llega nada; lo que decides tú (un plazo, una nota, un reto anulado) te lo remiten."),
 ("¿Qué son la Ruta, la sala de Joran, En directo y el Asedio?", f"Los juegos del viaje; <b>ninguno da nota</b>. <b>La Ruta de la Estática</b>: al cerrar cada tema, una misión de nave de unos 5 minutos, con una decena de preguntas del tema, hasta el planeta siguiente (sale en la sesión de cierre y en Retos → La Ruta); las medallas bronce, plata y oro dan xp y créditos una vez. <b>La sala de Joran</b> (Retos → Simulador de Joran, desde la semana {[c for c in CAPITULOS if c['clave'] == 'c11'][0]['semanas']['REGULAR']}): {len([m for m in SALA_JORAN['maquinas'] if m[0] != 'vuelo'])} máquinas arcade con hitos que dan créditos (no xp), el Simulador de vuelo para repasar, rankings y la Galería de juegos; tú la tienes en tu sección Simulador, en modo ensayo. <b>En directo</b>: el juego del final de cada clase, desde el móvil. <b>El Asedio</b>: en la semana {ASEDIO['semana']}, escuadrón contra escuadrón, de lunes a lunes, desde la Nave (en PUA no hay); la sesión lo presenta y la siguiente da el resultado."),
 ("¿Puedo mencionar Genially o la asignatura en público?", "En comunicación pública (redes, web abierta) el proyecto se nombra siempre «Proyecto Gamificado del Máster en Tecnología Educativa de la UNIR», sin la asignatura y sin citar herramientas. Dentro del aula y en esta web del profesorado, sin problema."),
 ("¿Cómo registran los alumnos sus retos e insignias?", "Solos, desde su <b>Nave</b>: abren el reto, lo hacen y pulsan <b>«Lo he hecho»</b>. Todos los retos son prácticos y <b>piden el enlace</b> (o la captura) de lo que se ha hecho: sin él no se registra. No hay tope: quien quiera repasar al final, puede; pero si alguien registra <b>" + str(AVISO_RETOS_DIA) + " o más en un solo día</b>, NEBULA te avisa en el Puente para que revises sus enlaces. Los xp, el nivel, los créditos, las insignias y el <b>avatar que evoluciona</b> se calculan solos. Tú ves cada enlace en <b>Reclutas</b> (pulsa la fila) y un aviso «<img class=ico src=assets/img/iconos/p/aviso.png alt> sin enlace» donde falte."),
 ("¿Qué es la Nave del Recluta?", "La web del alumnado, en <b>seis pestañas</b>: <b>Mi nave</b> (su personaje con rango y la orden de la semana) · <b>Retos</b> (los retos, La Ruta y el Simulador de Joran) · <b>Botín</b> (insignias, cromos y héroes) · <b>Mercado</b> (Bazar y Zoco) · <b>Archivo</b> (la narrativa y los vídeos, y las sesiones de clase en diferido) · <b>Rankings</b>. Todas se ven desde el primer día; las que aún no se han abierto, apagadas y con candado: al pulsarlas dicen qué son y en qué semana llegan. <b>En vivo</b> solo aparece mientras emites la clase. Y un botón, <b>Pregunta a NEBULA</b>, para sus dudas. Entran por la <b>misma puerta que tú</b>, la portada, con «Iniciar sesión con Google»: si ya están alistados van directos a su Nave, y si no, escriben el <b>código de clase</b> y se alistan en un minuto. La primera vez NEBULA les enseña cada rincón. Para <b>enseñarla sin cuenta</b> (en una charla, a un compañero) está el botón <b>«Ver la demo»</b> de la portada."),
 ("¿Qué es el panel de control de los planetas?", "El <a href='panel.html'>mapa de la galaxia</a>: los ocho planetas sobre el universo, cada uno enlazando a la presentación de su tema. Con <code>?per=</code> los planetas se <b>desbloquean solos</b> según el calendario del grupo. Sirve como página o incrustado en Genially. El <b>referente</b> pone el panel oficial del grupo en <b>Gestionar grupos → Ajustes del grupo</b>, y cada docente puede poner su copia en su Nave, con Mando manual: <b>Tu panel de control</b> → «Cambiar el enlace»."),
 ("¿Qué son los xp, los niveles y los créditos?", f"Son <b>dos marcadores distintos</b>. Los <b>xp</b> ({XP_LINEA}) miden el viaje, <b>nunca bajan</b> y dan el <b>nivel del 1 al 10</b>: el personaje <b>evoluciona</b> al entrar en los niveles 3 (Cadete), 5 (Oficial), 8 (Comandante) y 10 (<b>Leyenda</b>, el viaje completo). Los <b>créditos ◈</b> (relámpago {CREDITOS['relampago']} · reto principal {CREDITOS['retoB']} · Actividad {CREDITOS['actividad']} · hitos {CREDITOS['derivada']}) son la moneda: es lo único que se descuenta al canjear recompensas. Comprar cromos no baja de nivel a nadie. Todo automático; tabla completa en <a href='registro.html#economia'>El tablero → Dos marcadores</a>."),
 ("¿Cómo abro un grupo nuevo?", "Lo hace el <b>profesor/a referente</b> en <b>Gestionar grupos</b> → <a href='crear.html'>«+ Crear un grupo»</a>, con su cuenta de Google: nombre, tipo REGULAR/PUA, primer día de la semana 1, el <b>equipo docente por su correo</b> y los enlaces de la clase (el padlet, el panel). En un minuto el grupo queda sembrado entero —los retos con sus insignias, los 8 planetas, la tienda, los escuadrones y el álbum— y sale un <b>código de clase</b> para repartir. Sin hojas de cálculo ni PIN. <span class='small muted'>Cómo era antes, en <a href='legacy.html'>el archivo</a>.</span>"),
 ("¿Qué hago si un alumno falta el día del relámpago?", f"Nada: lo hace esa misma semana, en diferido, desde su Nave. Si no lo hace, el tripulante sigue «sin recuperar» y esos 100 xp y {CREDITOS['relampago']} ◈ se quedan sin ganar (su fragmento se abre igual para todos dos semanas después): usa la narrativa como invitación, no como castigo."),
]
faq_html="\n".join(f'<details class="faq"><summary>{q}</summary><div>{a}</div></details>' for q,a in FAQ)

# ---------------------------------------------------------------- 15-sep · LAS AVERÍAS CONOCIDAS
# El buzón del Mando (buzon.html) responde AL INSTANTE mientras el docente escribe: busca entre estas
# y las preguntas frecuentes de arriba. Son lo que más va a pasar, dicho con los botones de verdad.
# [id, título, claves (sin tildes, en minúsculas), respuesta]. Si la web cambia un botón de sitio,
# se cambia aquí: la batería 75 comprueba que cada una tiene claves, texto y enlaces que existen.
AVERIAS = [
 ("lista", "No puedo pasar lista, o el alumnado no ve «Presente»",
  ["pasar lista", "llamada", "presente", "fichar", "asistencia", "lista"],
  "La llamada se toca desde el Puente de <a href='consola.html'>tu Nave</a> → <b>«2 · Llamada a filas»</b> (o en su diapositiva, al empezar "
  "la sesión). Es para <b>tu escuadrón</b>: quien es de otro Comandante no la ve. Si alguien no ve «<img class=ico src=assets/img/iconos/p/gente.png alt> Presente»: 1) que recargue su Nave; "
  "2) mira en <b>Reclutas</b> que es de tu escuadrón; 3) la llamada no ha caducado (sale la cuenta atrás); 4) cada estudiante ficha "
  "<b>una vez al día</b>. Si tu llamada no se abre, recarga la página y vuelve a tocarla."),
 ("genially", "He cambiado el Genially y sigue saliendo el viejo",
  ["genially", "panel", "viejo", "antiguo", "no se actualiza", "no cambia", "sigue saliendo", "presentacion", "cambiado"],
  "Depende de qué hayas cambiado. <b>Otro Genially (enlace nuevo)</b>: ponlo en tu Nave → <b>Tu panel de control</b> → «Cambiar el enlace» (con Mando manual) o, si es el del grupo, en "
  "<b>Gestionar grupos → Ajustes del grupo → Panel de control</b>; manda el tuyo, luego el del grupo y, si no hay ninguno, el maestro. <b>El mismo Genially, "
  "editado</b>: lo sirve Genially; recarga la presentación. <b>Lo ves viejo en la sesión o en la Nave</b>: recarga la página con "
  "<b>Ctrl + Mayús + R</b> (<b>⌘ + Mayús + R</b> en Mac), porque el navegador guarda una copia unas horas."),
 ("entrar", "Un estudiante no puede entrar o no aparece en Reclutas",
  ["no puede entrar", "no entra", "no aparece", "no le deja", "alistar", "alistarse", "cuenta", "codigo"],
  "Casi siempre es la cuenta: tiene que entrar con la <b>misma cuenta de Google</b> con la que se alistó (en un ordenador compartido, "
  "«¿Eres tú?» le deja cambiar). Si nunca se alistó, que use la invitación o el <b>código de clase</b> de tu grupo. Si en <b>Reclutas</b> "
  "sale con <img class=ico src=assets/img/iconos/p/hielo.png alt>, su referente le ha congelado la cuenta: puede mirar, pero no hacer nada."),
 ("retos", "A un estudiante no le suman los retos o los créditos",
  ["no suma", "no le suma", "creditos", "xp", "no cuenta", "lo he hecho", "no registra", "no se registra", "reto"],
  "Dos cosas lo explican casi siempre: 1) casi todos piden el <b>enlace</b> de lo que se ha hecho "
  "(el secreto se registra al salir del Escape UNI): sin lo que piden, no se registran; 2) lo que toca la nota espera en la <b>Cola de nota</b> "
  "(en <b>Reclutas</b>, que brilla con un número cuando hay algo) hasta que lo apruebas. Si aun así falta algo que viste en clase, puedes "
  "<b>otorgarlo a mano</b> (con Mando manual): Reclutas → pulsa su fila → en su ficha, pulsa el reto."),
 ("logros", "A un estudiante no le sale un logro de a bordo (o su premio)",
  ["logro", "logros", "a bordo", "cubierta", "contramaestre", "dias seguidos", "racha de dias", "premio de la cubierta"],
  "Los <b>logros de a bordo</b> se presentan en la <b>semana 9</b> (en PUA, la 7; capítulo de NEBULA): antes se apuntan en silencio y ninguna cubierta se paga; "
  "ese día llega todo junto. Se apuntan al <b>entrar en la Nave</b> y al hacer algo (registrar, comprar, comentar, vestirse, el Zoco): si falta "
  "uno, que recargue su Nave. Tres detalles: «Otra cara» pide ponerse un héroe <b>suyo</b>; los días cuentan <b>una visita al día</b>, en su zona "
  "horaria; y una compra hecha antes del 16-sep que ya abrió no deja rastro: cuenta la próxima. Los ves en su ficha (Reclutas → su fila). "
  "Nadie los apunta a mano, ni el profesorado: son del servidor."),
 ("embed", "La sesión (o la llamada) no se ve dentro del Genially",
  ["embed", "incrustar", "insertar", "iframe", "dentro del genially", "no se ve", "codigo"],
  "En Genially se inserta el <b>código</b>, no la dirección: <a href='consola.html'>tu Nave</a> → <b>Enlaces</b> → «&lt;/&gt; Código» de lo que quieras (con Mando manual) "
  "(o Gestionar grupos → Ajustes del grupo → «Para los Geniallys») → en Genially, <b>Insertar → Otros → Código</b>, y pegar. Dentro pedirá tu cuenta de "
  "Google y, si llevas varios grupos, «¿En qué grupo estamos?». Si la ventana de Google no aparece, permite las ventanas emergentes."),
 ("vieja", "La sesión o el ranking enseñan datos viejos",
  ["datos viejos", "no se actualiza el ranking", "ranking", "no sale", "no aparece en la sesion", "desactualizado"],
  "La sesión pide los datos frescos al abrirse; lo que acaba de pasar (alguien que se alista o ficha) puede tardar <b>unos 30 segundos</b> "
  "en llegar. Recarga la página con <b>Ctrl + Mayús + R</b> (<b>⌘ + Mayús + R</b> en Mac)."),
 ("premiar", "Quiero dar un premio en clase",
  ["premio", "premiar", "regalar", "sobre", "recompensa", "dar puntos"],
  "En directo, con Mando manual, <b>El aula → Premiar</b>: tocas una o varias caras y eliges (xp, créditos, un sobre, un héroe, participaciones del sorteo…). "
  "Para esconder un premio en una presentación, tu Nave → <b>Premios → Premios por enlace</b> (también con Mando manual)."),
 ("congelar", "Un estudiante hace trampas o hay que darle de baja",
  ["trampa", "trampas", "tramposo", "congelar", "bloquear", "dar de baja", "baja", "eliminar"],
  "Si ha marcado retos que no ha hecho, <b>Reclutas → su fila → anular</b> el reto (con Mando manual; se le descuenta lo que dio). Para bloquear la cuenta "
  "o darle de baja: <b>Gestionar grupos → Alumnado → su ficha → «Solo el referente»</b>: <img class=ico src=assets/img/iconos/p/hielo.png alt> Congelar (mira, pero no hace nada) o Dar de baja. Lo hace el referente."),
 ("equipo", "Quiero añadir a un docente al grupo",
  ["anadir docente", "nuevo docente", "equipo docente", "companero", "profesor nuevo", "referente"],
  "Lo hace el referente: <b>Gestionar grupos</b> → su grupo → <b>Equipo docente</b> → «<img class=ico src=assets/img/iconos/p/anadir.png alt> Añadir a alguien al equipo»: nombre, <b>su correo de Google</b> (el de la cuenta con la que "
  "entrará) y el rol. Cada persona del equipo tiene su tarjeta con lo demás: hacerla referente o docente, pasar su alumnado a otro y quitarla del equipo."),
 ("calendario", "Hay una semana de vacaciones y el calendario sigue",
  ["vacaciones", "navidad", "semana santa", "festivo", "calendario", "congelar semana", "retrasar"],
  "El referente la marca en <b>Gestionar grupos</b> → su grupo → <b>Calendario</b> (en la Nave, el calendario solo se consulta): pulsa esa semana (solo las que aún no han llegado) para que sea <b>no lectiva</b> y «Guardar el calendario». "
  "Las de detrás se renumeran y se mueven solas, con los planetas y el Mercado; antes de guardar se ve a qué día va cada una. Navidad y Semana Santa ya vienen marcadas."),
]


# 24-sep · LA CERO, CON CARA. Las insignias de personaje son dibujos; los ocho tienen además su retrato de cine (el del
# casting, KIT de la serie: assets/img/tripulacion), que es la cara que ven en la página del tripulante de la sesión.
# Aquí, en una tira, encima de sus insignias: nombre, oficio y planeta. Los datos, de TRIPULANTES y PLANETAS.
_CERO_ROSTROS = "".join(
    f'<figure><img loading="lazy" src="assets/img/tripulacion/{k}.webp" alt="{v[0]}">'
    f'<figcaption><b>{v[0]}</b><span>{v[1]} · {PLANETAS[int(k[1]) - 1][1]}</span></figcaption></figure>'
    for k, v in TRIPULANTES.items())
GUIA = head("STARGATE · Guía para el profesorado",
  "La gamificación STARGATE: narrativa, personajes, retos e insignias, la Bitácora y cómo dinamizarla en clase.","guia", puerta=True) + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/puente.webp')" aria-hidden="true"></div><div class="kicker">Guía para el profesorado</div>
<h1>La guía</h1>
<p>La capa narrativa que convierte la asignatura en una misión: cruzar ocho planetas y construir una
<b>Bitácora</b> —el ePortfolio— tan viva que reencienda lo que la Estática apaga.</p>
<p style="margin-top:18px"><span class="pill">8 planetas = 8 temas</span><span class="pill">{N_INSIGNIAS} insignias</span><span class="pill">{len(CROMOS)} cromos coleccionables</span><span class="pill">2 actividades + ePortfolio</span></p>
</header>

<!-- 🔴 SUBMENÚ DE LA GUÍA. Petición de Norberto: «al abrir la guía añade un submenú con secciones
     para ir rápido». La guía es larga a propósito —es el método entero— y sin índice se navega a
     rueda de ratón. Se pega arriba al hacer scroll: el índice de un documento largo que desaparece
     al bajar no es un índice, es una portada. -->
<nav class="guia-sub" aria-label="Secciones de la guía"><div class="wrap">
  <a href="#presentacion">En una presentación</a>
  <a href="#aprender">Aprenderlo haciendo</a>
  <a href="#que">Visión general</a>
  <a href="cronologia.html">Cronología</a>
  <a href="actividades.html">Actividades</a>
  <a href="#pers">Personajes</a>
  <!-- 🔴 «La Bitácora» faltaba en el índice teniendo su propia sección (#bit), y no es una sección
       menor: es el ePortfolio, o sea lo que de verdad se evalúa. Un índice que se salta el capítulo
       principal enseña a no fiarse del índice. -->
  <a href="#bit">La Bitácora</a>
  <a href="#retos">Retos e insignias</a>
  <a href="#din">Una clase en directo</a>
  <a href="#enlaces">Recursos</a>
  <a href="#faq">Dudas</a>
  <a href="guia-recluta.html">La guía de tu alumnado →</a>
</div></nav>

<!-- 🔴 24-sep · LA PRESENTACIÓN, AQUÍ, COMO RESUMEN. Norberto: «esa presentación también debe estar disponible para ellos
     (por si la quieren volver a revisar) en algún sitio de su nave (no en la primera página), quizá embebida en la página
     de Guía a modo de resumen». Es la misma que se proyecta en la reunión de arranque (prestreno.html), en su ventana
     limpia (?embed=1): se pasa con las flechas sin salir de la Guía, y el botón la abre a pantalla completa. -->
<section id="presentacion" class="guia-pres"><div class="wrap">
<div class="eyebrow">El curso en una presentación</div><h2>Veinte minutos para tenerlo entero</h2>
<p class="lead">La presentación de la reunión de arranque: la historia, el material, un reto de principio a fin, cómo se
gana, qué hacéis vosotros y —sobre todo— lo que no. Para verla otra vez, o para enseñársela a quien llegue tarde.</p>
<div class="gpres-marco"><iframe src="prestreno.html?embed=1" title="La presentación de STARGATE" loading="lazy" allow="fullscreen"></iframe></div>
<p class="gpres-pie"><a class="btn" href="prestreno.html?embed=1" target="_blank" rel="noopener">Abrirla en su ventana &#8599;</a>
<span class="small muted">Pasa con <b>←</b> y <b>→</b> (pulsa antes dentro) · la barra de abajo salta a cualquier diapositiva</span></p>
</div></section>

<!-- 🔴 30-sep · APRENDERLO HACIENDO. Norberto: «la guía debería mencionar la Academia y la consola de ensayo». Son las dos
     puertas para aprender la herramienta sin riesgo: la Academia enseña (planeta a planeta, sin calendario) y la consola
     de ensayo deja pulsarlo todo (la de verdad, con un grupo de mentira que vive en el navegador). -->
<section id="aprender"><div class="wrap">
<div class="eyebrow teal">Para empezar sin miedo</div><h2>Aprenderlo haciendo</h2>
<p class="lead">Dos sitios para aprender la herramienta sin tocar un grupo de verdad. Ninguno sigue el calendario de
un curso: se entra cuando se quiere.</p>
<div class="grid cols-2">
<div class="card" data-solo-academia hidden><h3><img class=ico src=assets/img/iconos/p/medalla.png alt> La Academia de la Cero</h3>
<p>El curso del profesorado, <b>planeta a planeta</b>: un prólogo y ocho sesiones de 10-20 minutos. En cada una, su
tripulante, una o dos piezas de la herramienta, <b>una misión en la consola de ensayo</b> que se corrige sola y
<b>cinco preguntas dentro de un minijuego</b> (la que se falla vuelve a salir). Acaba con tu primera pieza de
gamificación. Tus dudas, con «Pregunta a NEBULA»: llegan al mismo buzón y se contestan en menos de 24 horas.</p>
<p style="margin-top:12px"><a class="btn primary" href="academia.html">Ir a la Academia</a></p></div>
<div class="card"><h3><img class=ico src=assets/img/iconos/p/gente.png alt> La consola de ensayo</h3>
<p><b>Tu Nave del Comandante de verdad</b>, botón a botón, con un grupo de mentira: 30 reclutas, el curso entero,
entregas que revisar (una, a propósito, sin permisos), dos subidas de nota esperando y un selector de semanas. Lo
que pulses se queda <b>en tu navegador</b>: no llega a nadie y <b>Empezar de cero</b> lo deja como estaba.</p>
<p style="margin-top:12px"><a class="btn primary" href="ensayo.html">Abrir la consola de ensayo</a></p></div>
</div>
</div></section>

<section id="que"><div class="wrap">
<div class="eyebrow">La premisa</div><h2>Qué es STARGATE</h2>
<p class="lead">Es la <b>capa narrativa</b> que envuelve toda la asignatura. No añade trabajo: <b>renombra y da
sentido</b> al que ya existe (dos actividades + un ePortfolio con tres retos). En vez de "entregar tareas", el
alumnado <b>construye una Bitácora que le sobrevive</b>. Y de paso vive por dentro una gamificación profunda:
aprende gamificación <b>experimentándola</b>.</p>
<div class="grid cols-2">
<div class="card"><h3>El conflicto</h3><p>La galaxia se apaga por <b>la Estática</b>: un silencio que hace que la
gente deje de <b>crear, registrar y compartir</b>. Contra ella no sirven las armas: sirve <b>dejar constancia</b>.</p></div>
<div class="card"><h3>La misión del recluta</h3><p>El alumnado es un <b>recluta</b> del equipo de rescate. Cruza
<b>ocho planetas</b> (los ocho temas) y trae una <b>Bitácora</b> que reenciende lo perdido. Esa Bitácora <b>es su ePortfolio</b>.</p></div>
</div>
<h3 style="margin-top:1.6em">Los ocho mundos = los ocho temas</h3>
<div class="planetas">{planetas_html}</div>
</div></section>

<section id="pers"><div class="wrap">
<div class="eyebrow">La narrativa</div><h2>Las voces del viaje</h2>
<div class="two">
<div><p class="lead"><b>NEBULA</b> es la IA de la nave y la narradora: cálida, clara. Su secreto —que se revela poco a
poco— es que es la <b>Bitácora de la Tripulación Cero</b>, el primer equipo que no regresó. Cada planeta
documentado <b>recupera un fragmento</b> de quién fue. El <b>Capitán de la Nave</b> es el veterano al mando: da las órdenes de cada misión en los vídeos. Y el
<b>Comandante STARGATE</b> eres <b>tú, docente</b>: el mando de tu grupo, con tu avatar y tu nombre, que reconoce los logros y sostiene la moral.</p></div>
<div class="trio"><img src="assets/img/personajes/nebula.png" alt="NEBULA"><img src="assets/img/capitan/tablet.png" alt="El Capitán"></div>
</div>
<h3 style="margin-top:1.2em">La Tripulación Cero — 8 personajes que se recuperan</h3>
<p class="lead">Cada tripulante encarna la <b>lección</b> de su tema. Al hacer el <b>relámpago</b> del planeta (en clase) se
desbloquea su fragmento-vídeo y su <b>insignia de personaje</b>. Pulsa cada insignia para ver el reto.</p>
<div class="cero-rostros">{_CERO_ROSTROS}</div>
<div class="badges">{pers_html}</div>
<h3 style="margin-top:1.8em">Personajes especiales</h3>
<div class="badges">{esp_html}</div>
<div class="card villain" style="margin-top:22px"><div class="two"><div><div class="eyebrow">El antagonista</div>
<h3>La Estática y el General Vaeon</h3>
<p>La Estática no destruye: <b>silencia</b>. El General <b>Vaeon</b> es la personificación de los <b>errores de
diseño educativo</b> —contenido que no se entiende, recursos que no llegan, aprendizaje sin evaluación, saber
acaparado—. Su debilidad, y la lección del curso: <b>una Bitácora abierta, documentada y compartida no se puede
silenciar</b>. Es un villano con motivo: fue archivista y perdió su mundo; hoy cree que olvidar es misericordia.
Aparece en el <b>Tema 5</b> y guarda el reto secreto del tema 7: el <b>Escape UNI</b>.</p></div>
<div class="trio"><img src="assets/img/personajes/vaeon.png" alt="General Vaeon"></div></div></div>
<h3 id="ecos" style="margin-top:1.8em">Los Ecos — seis vidas que la Cero cambió</h3>
<p class="lead">La Tripulación Cero no salvó mundos en abstracto: cambió a <b>personas concretas</b>. Los
<b>Ecos</b> son esas personas, y cada uno remata la lección de un tripulante desde el otro lado —el de quien
recibe—. No se ganan con retos: <b>solo salen en los sobres de cromos</b>, y son la razón narrativa para
seguir abriendo sobres cuando ya tienes a los ocho de la Cero.</p>
<div class="grid cols-2" style="gap:14px">
<div class="card"><h3>Lena Reyer · La Alumna Infinita</h3><p class="small">La hija de <b>Tomás</b>. Creció con
los videomensajes que él grababa a cientos de años luz. Hoy es maestra y los pone en su clase: cada curso,
treinta alumnos más aprenden de un hombre que no conocieron. <em>Un buen vídeo no tiene última reproducción</em>
— el argumento del aula invertida, contado por quien la vivió.</p></div>
<div class="card"><h3>Kel Bren · El Cartógrafo Tardío</h3><p class="small">El hermano gemelo de <b>Sylla</b>,
el que «no servía para estudiar». Tardó nueve años en descubrir que el problema no era él, sino que solo le
habían ofrecido un camino. Hoy dibuja los mapas de Sendara. Es la <b>atención a la diversidad</b> con cara y
nombre.</p></div>
<div class="card"><h3>Los Copistas de Fôrge · Cuarenta manos</h3><p class="small">Los cuarenta anónimos que
copiaron a mano el boceto sin terminar de <b>Bran</b> y lo pasaron de tienda en tienda. El original se perdió
esa noche; las copias, no. La carta que explica por qué compartir en bruto y con licencia abierta gana a
guardar la obra perfecta.</p></div>
<div class="card"><h3>Ilan Kesh · El Primer Nombre</h3><p class="small">El primer niño que <b>Vera</b> anotó
en su historia clínica de mundos. No escribió «sujeto 1»: escribió su nombre y qué le gustaba. Esa manía
convirtió una tabla de datos en la primera Bitácora. La <b>evaluación como cuidado</b>, resumida en una
carta.</p></div>
<div class="card"><h3>Los Niños de la Ruta Azul</h3><p class="small">Los diecinueve críos del refugio de
<b>Ludo</b> que jugaron cien veces al juego de Joran sin saber que ensayaban su evacuación. La noche real
salieron riéndose por una línea azul del suelo. El <b>ABJ</b> visto desde quien aprendió jugando.</p></div>
<div class="card"><h3>Oren Vash · La Primera Voz de Ashan</h3><p class="small">El anciano que volvió a
escribir cuando Ashan llevaba once años en silencio: un cuaderno de tapas rotas con cómo se hace el pan y por
qué su madre lloraba con cierta canción. <b>Ese cuaderno es la página uno de NEBULA</b> — el eslabón que faltaba
entre la Cero y la IA que narra el viaje.</p></div>
</div>
<h3 style="margin-top:1.8em">…y tres cartas que cierran el mapa</h3>
<div class="grid cols-3" style="gap:14px">
<div class="card"><h3>El Recluta</h3><p class="small">Eres <b>tú</b>. Sin poderes, sin destino escrito: solo
la costumbre de dejar constancia. Es la única carta del álbum que todavía se está escribiendo.</p></div>
<div class="card"><h3>Ander Vaeon · <span class="tag">1 %</span></h3><p class="small"><b>La carta más difícil
del álbum</b> y la única que revela la <b>identidad</b> del villano: antes del general hubo un Archivista Mayor
con un libro en los brazos y un nombre de pila. Cuando la Estática se llevó a los suyos, <b>el primer archivo
que selló bajo llave fue el suyo</b>; hoy solo le queda el apellido y un rango. Sale <b>1 de cada 100</b> sobres
— la mitad de veces que el propio Vaeon: <em>el hombre es más raro que el monstruo</em>.</p></div>
<div class="card"><h3>La Estática</h3><p class="small">El enemigo <b>de verdad</b>, y es más aburrido que un
general: una costumbre que se contagia. Donde entra, nadie crea, registra ni comparte, y en dos generaciones un
mundo olvida lo que sabía hacer.</p></div>
</div>
<h3 style="margin-top:1.8em">El álbum completo — {len(CROMOS)} cartas en {len(set(c[2] for c in CROMOS))} series</h3>
<p class="lead">Cada carta trae retrato, historia breve, clase, atributos y cita. Regla de oro, y conviene
decirla en clase: <b>la insignia se gana, el cromo se compra</b>. El relámpago da la <b>insignia</b> del
tripulante; las <b>{len(CROMOS)} cartas del álbum salen únicamente de los sobres</b> ({[r[1] for r in RECOMPENSAS if r[5] == 'cromo' and r[1] > 0][0]} ◈, desde la semana 2), al azar
y con rarezas. {rarezas_cromos_texto(True)} En el álbum, la rareza va escrita debajo de cada carta.
Pulsa cualquiera para ampliar.</p>
{cards_series_html}
</div></section>

<section id="bit" class="con-fondo-sec"><div class="sec-fondo" style="background-image:url('assets/img/pres/sala_bitacora.webp')" aria-hidden="true"></div><div class="wrap">
<div class="eyebrow">El corazón del sistema</div><h2>La Bitácora = el ePortfolio</h2>
<p class="lead">Todo converge en la Bitácora. Se presenta en la <b>semana 1</b> (vídeo «La Bitácora»), se enseña formalmente
en el <b>Tema 5</b> y se va llenando durante todo el viaje. Cada página se escribe con el mismo pulso:</p>
<div class="flow" style="margin:0 0 1.4em">
<span class="node">Evidencia</span><span class="ar">→</span><span class="node">Contexto</span><span class="ar">→</span>
<span class="node">Reflexión</span><span class="ar">→</span><span class="node">Autoevaluación</span></div>
<div class="grid cols-2">
<div>{ytbox("bitacora","Semana 1 · presenta el ePortfolio al alumnado")}</div>
<div class="card"><h3>Qué recoge</h3><p><b>Actividad 1</b> (imagen con IA) · <b>Actividad 2</b> (paisaje de aprendizaje) · <b>tres retos</b> con evidencia + reflexión
(videotutorial, microgamificación y uno libre). Con la IA, verdad por delante: lo que la máquina aporta se cita; lo que uno decide, se defiende.</p>
<p><a href="actividades.html"><b>Requisitos oficiales y evaluación →</b></a></p></div>
</div>
</div></section>

<section id="retos"><div class="wrap">
<div class="eyebrow">Retos e insignias</div><h2>Dos retos por tema, los dos prácticos</h2>
<p class="lead">Para docentes en activo, con su trabajo, su familia y otras cuatro asignaturas a la vez: <b>20 retos</b> en
todo el curso y nunca más de uno para casa por semana. La reflexión no es un reto: cada clase abre con su pregunta del
calendario oficial y la resuelves tú en directo.</p>
<div class="grid cols-2">
<div class="card"><h3>Relámpago — en clase <img class=ico src=assets/img/iconos/p/rayo.png alt></h3><p>Una práctica de 10–15 minutos que nace de la
pregunta de su clase: crear, diseñar o encontrar algo. Se hace <b>en directo</b>, con el cronómetro del aula, y quien
no pudo venir la hace esa semana. <b>Recupera al tripulante</b> (fragmento + insignia) y deja un trozo que sirve para la
actividad. Es el motor de <b>motivación e identidad</b>.</p></div>
<div class="card"><h3>Reto principal — en casa <img class=ico src=assets/img/iconos/p/fuego.png alt></h3><p>La <b>experiencia del portfolio</b> que marca el
calendario oficial para el tema: una evidencia real de la Bitácora y, a menudo, un trozo de la siguiente actividad
grande. Su recompensa es la <b>insignia de reto</b>. Es el motor de <b>producción</b>.</p></div>
</div>
<p class="small muted">Fôrge lleva un relámpago más («La hoja de ruta», en la clase 2). Y tres extras: la presentación
(semana 1), el simulacro del examen (clase 20) y el Escape UNI, secreto.</p>
<div class="card" style="margin-top:22px"><div class="eyebrow amber">La decisión de diseño que más se nota</div>
<h3>Dos marcadores: xp para el nivel, créditos ◈ para el bolsillo</h3>
<p>Un error clásico al gamificar es usar <b>un solo contador</b> para medir el progreso y para pagar las
recompensas: en cuanto el alumno compra algo, «retrocede» — y castigar la compra mata la tienda. Aquí van
separados, y conviene explicarlo en clase porque <b>es el contenido del Tema 7 en vivo</b>:</p>
<div class="grid cols-2" style="gap:14px">
<div class="card"><h3><img class=ico src=assets/img/iconos/p/estrella.png alt> xp — el viaje</h3><p class="small">Solo suben, <b>nunca se gastan</b>. Dan el
<b>nivel</b> (1 a 10), el puesto en el ranking y hacen <b>evolucionar al personaje</b> (5 versiones de arte,
en los niveles 3, 5, 8 y 10). {XP_LINEA[0].upper() + XP_LINEA[1:]}.</p></div>
<div class="card"><h3>◈ créditos — el bolsillo</h3><p class="small">Se ganan con el mismo trabajo
({CR_LINEA}) y son <b>lo único que se descuenta</b> en el canje.
El viaje completo da <b>{CRED_VIAJE['REGULAR']} ◈</b> y todo lo cosmético cuesta {COSMETICO}: <b>hay que elegir</b>.</p></div>
</div>
<p class="small muted" style="margin-top:10px">Tabla completa de niveles y precios en
<a href="registro.html#economia">Registro → Dos marcadores</a>.</p></div>

<h3 style="margin-top:1.8em">Las {len(RETO)} insignias de reto</h3>
<p class="lead">Solo imagen, sin texto. Su icono refleja la tarea. Pulsa para ver qué hay que hacer.</p>
<div class="badges">{reto_html}</div>
<h3 style="margin-top:1.8em">Las {len(HITO)} insignias de hito</h3>
<div class="badges sm5">{hito_html}</div>
<table style="margin-top:1.4em"><thead><tr><th>Tema</th><th>El reto principal produce…</th><th>…que es un trozo de</th></tr></thead><tbody>
<tr><td>T1 Fôrge</td><td>La Bitácora abierta, con su primera experiencia (lo creado con IA)</td><td>La página de la <b>Actividad 1</b></td></tr>
<tr><td>T2 Ecos</td><td>Un videotutorial con sus preguntas dentro (Edpuzzle)</td><td>Bitácora (reto videotutorial)</td></tr>
<tr><td>T3 Sendara</td><td>Un itinerario en Genially con refuerzo y ampliación</td><td><b>Actividad 2</b> (el esqueleto del paisaje)</td></tr>
<tr><td>T4 Reliae</td><td>Un entorno de aula (Classroom o Sites) funcionando</td><td>Bitácora (evidencia)</td></tr>
<tr><td>T5 Umbral</td><td>Una web abierta con tres recursos y su rúbrica (+ cierre Act 1)</td><td><b>Consolida la Bitácora</b></td></tr>
<tr><td>T6 Ludo</td><td>Un juego digital educativo</td><td>Bitácora (reto juego)</td></tr>
<tr><td>T7 Vínculo</td><td>Una microgamificación</td><td>Bitácora (reto microgamificación)</td></tr>
<tr><td>T8 Liminar</td><td>Experiencia RA/RV + <b>publicar la Bitácora</b> (+ cierre Act 2)</td><td><b>Cierra la Bitácora</b></td></tr>
</tbody></table>
</div></section>

<section id="din"><div class="wrap">
<div class="eyebrow">Lo práctico</div><h2>Una clase en directo, paso a paso</h2>
<!-- 🔴 REORIENTADO. Norberto sobre «¿Cómo se hace?»: «es un poco raro, creo que deberíamos
     cambiarlo por cómo sería una clase en directo. Enseñar a lanzar el panel, lo que muestra el
     panel, la importancia de celebrar logros de estudiantes y darles visibilidad». Tenía razón:
     lo que había mezclaba la instalación del referente con la rutina de quien da clase, y quien
     busca esto está a diez minutos de entrar al aula. -->
<p class="lead">Lo que haces de verdad los cuarenta minutos que empiezan cuando se sientan. Cuatro
pasos, y los tres primeros suman menos de cinco minutos.</p>
<div class="grid cols-2 clase-viva">
<div class="card"><span class="cv-n">1</span><h3>Proyecta la sesión</h3>
<p>Abre <b>Empezar la clase</b> desde tus grupos. Trae en orden: dónde estáis, <b>a quién
felicitar esta semana</b> —con nombre—, el ranking, la misión más hecha, lo que os dijeron en el
ticket y una invitación concreta. En medio va tu Genially (la teoría) y, al final, los retos, el
cierre del planeta y <b>En directo</b>, el juego con toda la clase; al cerrar un tema, antes, <b>la Ruta</b> y el
ticket de salida. La primera vez que toques algo, NEBULA te señala qué pulsar.</p>
<p class="small muted">También se incrusta en tu Genially: el mismo enlace vale para todos tus
grupos, porque sabe quién eres.</p></div>

<div class="card"><span class="cv-n">2</span><h3>Toca llamada a filas</h3>
<p>Un botón. Se abre el fichaje y en la Nave de tu gente aparece <b><img class=ico src=assets/img/iconos/p/gente.png alt> Presente</b>: unos créditos
por estar, y tú ves quién llega en directo desde <b>el aula</b>.</p>
<p class="small muted">No es un control de asistencia fiable y no pretende serlo — quien está puede
avisar a quien no. Ábrelo con la clase empezada y déjalo poco rato.</p></div>

<div class="card"><span class="cv-n">3</span><h3>Nombra a quien ha hecho algo</h3>
<p><b>Esto es lo único que no hace el sistema por ti, y es lo que más cambia una clase.</b> Los
puntos los da el motor; la ceremonia la haces tú. Di el alias en voz alta, enseña la insignia que
acaba de caer, pregunta cómo lo hizo. Treinta segundos.</p>
<p class="small muted">En <b>Premiar</b> puedes dar xp o créditos a mano, regalar un cromo o sacar
un estudiante al azar.</p></div>

<div class="card"><span class="cv-n">4</span><h3>Ponte en su lugar una vez</h3>
<p>Antes de la primera sesión, abre la Nave como si fueras alumno. Diez minutos entendiendo lo que
ven ellos ahorran media hora de dudas en clase.</p>
<p style="margin-top:12px"><a class="btn primary" href="recluta.html?per={PER_DEMO}&amp;demo=1" target="_blank" rel="noopener"><img class=ico src=assets/img/iconos/p/cohete.png alt> Probar la Nave como estudiante ↗</a></p>
<p class="small muted">Es un recluta de mentira en un grupo de pruebas: toca lo que quieras, no se
guarda nada.</p></div>
</div>

<h3 style="margin-top:34px">Y el resto de la rutina</h3>
<div class="tips">
<div class="tip"><b>Empieza con el gancho, no con el temario.</b> Primera sesión: vídeo de sinopsis, preséntate como su <b>Comandante</b>, reparte la insignia de <b>Reclutamiento</b> y deja una pregunta en el aire.</div>
<div class="tip"><b>Un mensaje por semana para el foro de la plataforma de UNIR</b> (ya redactados, en la <a href="cronologia.html">cronología</a>): introducen el tema con la narrativa y cierran con la "Bitácora de esta semana". Solo pon tu nombre y el enlace de la herramienta del momento.</div>
<div class="tip"><b>Separa los dos retos en tu discurso.</b> El <b><img class=ico src=assets/img/iconos/p/rayo.png alt> relámpago</b> como lo que es: <i>quince minutos, aquí y ahora, en clase</i>, que recuperan a un tripulante ("recupera a Bran"); y el <b>reto principal</b> como <i>encargo</i> con criterios, para casa.</div>
<div class="tip"><b>Entrega las insignias en público.</b> El refuerzo funciona cuando se ve: publica el medallón y nombra el logro con la frase del personaje. Un tablero con las {N_INSIGNIAS_MISION} hace visible el avance.</div>
<div class="tip"><b>Vincula siempre reto → Bitácora.</b> Cada reto principal <i>ya es</i> una página del ePortfolio (y a veces media actividad grande resuelta). Así no acumulan tareas: construyen.</div>
<div class="tip"><b>Usa la distinción Ludo/Vínculo como momento estrella.</b> En T6 <b>se juega</b> (el juego ES la actividad); en T7 <b>no</b> (se toman elementos del juego). Apóyate en Joran y Mara.</div>
<div class="tip"><b>Reserva a Vaeon para subir la tensión.</b> Haz que la Estática aparezca en T5: justo cuando saben medir, surge el enemigo que silencia.</div>
<div class="tip"><b>Deja que acaben jugando.</b> <b>En directo</b> cierra cada clase: elige un atajo («Clásico» para empezar) y pulsa Lanzar. Entran desde su Nave o con el QR, también tarde, y durante la partida tu panel <b>Mando</b> ajusta el tiempo y la dificultad o les echa una mano.</div>
<div class="tip"><b>Cierra con La Liberación.</b> En el repaso final, la Bitácora completa vence a la Estática y abre la puerta a la Tierra. Celebra las Bitácoras publicadas.</div>
<div class="tip"><b>Lo atemporal en los vídeos, lo actual en el foro.</b> Los vídeos hablan solo de conceptos (no nombran apps); las herramientas concretas viven en el foro de la plataforma de UNIR.</div>
</div>
<blockquote>Errores a evitar: convertir los retos en nota · dar insignias sin ceremonia · meter nombres de apps en los vídeos · pedir solo entregables sin la capa narrativa · confundir ABJ y Gamificación delante del alumnado.</blockquote>
</div></section>

<!-- 🔴 LOS ENLACES DE INTERÉS, en la guía. «En la guía deben aparecer los enlaces de interés,
     RECURSOS audiovisuales y carpeta de Geniallys» (Norberto). Antes estaban repartidos entre una
     página de Recursos y otra de Geniallys —esta última ya eliminada por enseñar ocho huecos
     vacíos—. Aquí es donde alguien los busca: en el documento que explica el método. -->
<section id="enlaces"><div class="wrap">
<div class="eyebrow teal">Material</div><h2>Los enlaces de interés</h2>
<p class="lead">Todo lo que no vive en esta web. Si alguno te pide permiso, pídeselo a tu profe
referente: son carpetas compartidas con el equipo docente, no públicas.</p>
<div class="grid cols-3">
<a class="card enl" href="{GENIALLY_CARPETA}" target="_blank" rel="noopener">
  <span class="enl-ico"><img class=ico src=assets/img/iconos/p/varios.png alt></span><h3>Carpeta de Geniallys</h3>
  <p>Los Geniallys de los ocho planetas y el panel de control. Usa los estándar tal cual; si quieres
  el tuyo, duplica uno y pégalo en tu Nave → <b>Tu panel de control</b> (con Mando manual).</p></a>
<a class="card enl" href="recursos.html">
  <span class="enl-ico"><img class=ico src=assets/img/iconos/p/botin.png alt></span><h3>Recursos audiovisuales</h3>
  <p>Los {len(V)} vídeos de la serie, las {N_INSIGNIAS} insignias, los cromos y las láminas. Para proyectar, para el
  aula virtual o para tus propios materiales.</p></a>
<a class="card enl" href="cronologia.html">
  <span class="enl-ico"><img class=ico src=assets/img/iconos/p/calendario.png alt></span><h3>La cronología</h3>
  <p>Semana a semana: qué vídeo toca, qué reto se lanza, qué insignia se entrega y el mensaje del
  foro ya escrito.</p></a>
<!-- 🔴 `pasos.html` se quedó huérfana al sacarla del menú: nadie la enlazaba y una página que no
     enlaza nadie no existe. Aquí es donde tiene sentido — es material de consulta, no una sección
     del menú diario. -->
<a class="card enl" href="pasos.html">
  <span class="enl-ico"><img class=ico src=assets/img/iconos/p/brujula.png alt></span><h3>Montarlo paso a paso</h3>
  <p>El recorrido completo con capturas: crear un grupo, repartir el enlace, la primera sesión.
  Se consulta una vez y casi no se vuelve.</p></a>
</div>
</div></section>

<section id="faq"><div class="wrap">
<div class="eyebrow teal">Dudas de docentes (nuevos y veteranos)</div><h2>Preguntas frecuentes</h2>
<p class="ec-desde-guia">¿Sin la historia y en orden? <a href="en-claro.html">STARGATE en claro</a>: las preguntas de verdad, cada una con el botón que abre la pantalla.</p>
{faq_html}
</div></section>
''' + FOOT

# ================= ACTIVIDADES Y EVALUACIÓN =================
DOCS = [
 ("Actividad_1_imagen_IA.docx","Enunciado · Actividad 1","Actividad didáctica a partir de una imagen generada con IA"),
 ("Actividad_2_paisaje_de_aprendizaje.docx","Enunciado · Actividad 2","Planifica y crea un paisaje de aprendizaje"),
 ("Pautas_ePortfolio.docx","Pautas del ePortfolio","Cómo recoger evidencias y reflexión (5 pasos, estructura por página)"),
 ("Instrucciones_uso_IA.docx","Instrucciones de uso de la IA","Rúbrica de 6 criterios, hasta el 20 % de la nota"),
 ("Rubrica_Actividad_1.xlsx","Rúbrica · Actividad 1","7 criterios con niveles y feedback"),
 ("Rubrica_Actividad_2_ePortfolio.xlsx","Rúbrica · Actividad 2 + ePortfolio","Contextualización, matriz, actividades, paisaje, ePortfolio"),
 ("Planificacion_semanal.pdf","Planificación semanal oficial","16 semanas (las fechas del PDF son un marcador; manda la semana)"),
 ("Plantilla_Creacion_de_Contenidos.docx","Plantilla de entrega","Plantilla oficial para las entregas en PDF"),
 ("Ejemplo_de_examen.pdf","Ejemplo de examen","Para preparar el simulacro de la semana 15"),
 ("Ejemplo_ePortfolio_alumnado.pdf","Ejemplo de ePortfolio","Informe real de un grupo, como referencia de nivel (16 MB)"),
]
# 🔴 9-sep · TRES DOCUMENTOS RESERVADOS. El ejemplo de examen y las dos rubricas viven en una
# subcarpeta con nombre derivado del contenido (`_docs_reservados.txt`, lo genera el propio build):
# su URL deja de ser adivinable y los buscadores no la alcanzan. NO es proteccion de verdad —quien
# tenga el enlace se lo baja igual— pero suma a que la pagina ya pide PIN. Lo unico que reserva un
# documento de verdad es no tenerlo en un servidor publico.
_RESERVADOS = {"Ejemplo_de_examen.pdf", "Rubrica_Actividad_1.xlsx", "Rubrica_Actividad_2_ePortfolio.xlsx"}
_SUB = open(os.path.join(HERE, "_docs_reservados.txt")).read().strip()
def doc_url(f): return "assets/docs/%s%s" % ((_SUB + "/") if f in _RESERVADOS else "", f)
docs_html="\n".join(f'<a class="doc" href="{doc_url(f)}" download><span class="ext">{f.rsplit(".",1)[1].upper()}</span><b>{t}</b><em>{d}</em></a>' for f,t,d in DOCS)

# ───────── 21-sep · LAS DOS MISIONES MAYORES, DESDE EL DATO (_site_data.ACTIVIDADES) ─────────
# 🔴 Estaban escritas a mano aquí abajo, en el HTML, y esta página era el ÚNICO sitio donde vivía el enunciado: ni la
# sesión que se proyecta en clase ni la guía del profesorado podían contarlo sin copiarlo (y una copia, tarde o
# temprano, miente). Ahora las tres beben del mismo dato — y de él sale también lo que Norberto pidió el 21-sep: qué
# reto construye qué trozo de cada actividad.
def _negrita(t):
    """**así** → <b>así</b>. La marca vive en el dato porque lo pinta también la sesión (que además escapa el resto)."""
    return _reS.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
try:
    _CAT_RETOS = {r["id"]: r.get("titulo", "") for r in
                  json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))
                      .get("retos", {}).get("REGULAR", [])}
except Exception as _eA:
    _CAT_RETOS = {}
    print("🔴 no he podido leer el catálogo para nombrar los retos de las actividades:", _eA)
def _nombre_reto(rid):
    """El nombre del reto se lee del catálogo: en ACTIVIDADES solo va el id, para no tener dos veces el mismo título."""
    n = _CAT_RETOS.get(rid, "")
    if not n:
        raise SystemExit("🔴 ACTIVIDADES cita el reto %s y el catálogo no lo tiene: o se renombró, o se borró." % rid)
    return n
def _seccion_actividad(a):
    pasos = "\n".join(
        '<div class="step"><b>%s</b>%s<br>%s</div>'
        % (t, (' <span class="tag-req">%s</span>' % et) if et else "", _negrita(x))
        for t, et, x in a["pasos"])
    retos = "\n".join('<li><div class="ar-t"><b>%s</b></div><p>%s</p></li>'
                      % (_nombre_reto(rid), _negrita(linea)) for rid, linea in a["retos"])
    # 🔴 el ancla es act1/act2 (no la clave a1/a2): la citan las insignias, la ayuda y la guía desde hace semanas
    return ('<section id="act%(n)d"><div class="wrap">\n'
            '<div class="eyebrow amber">Misión mayor %(orden)s · Planeta %(planeta)s · semana %(sem)d '
            '(se entrega el último día de la %(entrega)d y se resuelve en la %(resuelve)d)</div>'
            '<h2>Actividad %(n)d — %(titulo)s</h2>\n'
            '<p class="lead"><i>«%(lema)s.»</i> %(resumen)s <span class="pill amber">%(puntos)s puntos</span></p>\n'
            '<div class="yt-full">%(video)s</div>\n'
            '<h3>El enunciado, paso a paso (lo que entrega el alumnado)</h3>\n'
            '<div class="steps">\n%(pasos)s\n</div>\n%(plantilla)s'
            '<h3>Los retos que la construyen</h3>\n'
            '<p class="lead">Los retos <b>no puntúan</b>; la actividad, <b>sí</b> — %(puntos)s de los 10 puntos. '
            'Pero cada uno de estos retos deja hecho un trozo de la entrega: quien los hace no empieza de cero.</p>\n'
            '<ul class="act-retos">\n%(retos)s\n</ul>\n'
            '</div></section>'
            % dict(a, video=ytbox(a["video"], "El enunciado narrativo: ponlo al lanzar la actividad"),
                   pasos=pasos, retos=retos,
                   # 25-sep · Norberto: «añade un enlace "Plantilla Portfolio" en las actividades que lo mencionen directamente»
                   plantilla=('<p><a class="btn primary" href="%s" target="_blank" rel="noopener">Plantilla Portfolio ↗</a></p>\n' % PLANTILLA_EPORTFOLIO)
                             if PLANTILLA_EPORTFOLIO and any("portfolio" in (t + et + x).lower() for t, et, x in a["pasos"]) else ""))
actividades_html = "\n\n".join(_seccion_actividad(a) for a in ACTIVIDADES)
# 23-sep · cómo se evalúa, del dato (EVALUACION): lo cuenta también la sesión de la semana 1, y no puede decir otra cosa
_suma = sum(float(x[1].replace(",", ".")) for x in EVALUACION)
evaluacion_html = ('<div class="grid cols-4 eval-partes" style="margin-top:14px">'
    + "".join('<div class="card"><h3>%s</h3><p><span class="pts">%s</span></p><p class="small">%s</p></div>' % (n, pts, como)
              for n, pts, como in EVALUACION) + '</div>'
    + '<div class="official"><img class=ico src=assets/img/iconos/p/notas.png alt> Oficial · %s = <b>%s puntos</b> de evaluación continua. '
      'La Actividad 3 de programaciones anteriores <b>ya no existe</b>.</div>'
    % (" + ".join(x[1] for x in EVALUACION), ("%g" % _suma).replace(".", ",")))

# ================= 23-sep · LA GUÍA DEL RECLUTA (guia-recluta.html) =================
# 🔴 Norberto: «igual está bien una guía del estudiante, que aparece al estudiante (y al docente para que la vea)». La
# guía del profesorado explica el sistema a quien lo dirige; esta se lo explica a quien lo juega, con SU vocabulario
# (tu Nave, tus retos, tu nota) y con capturas de la Nave de verdad, hechas desde el lado del estudiante en la Nave
# Escuela (pruebas/capturas_recluta.cjs → assets/img/capturas/*.webp).
#
# 🔴 NI UN NÚMERO A MANO: niveles, precios, créditos, xp de cada tipo de reto, capítulos, evaluación y tope semanal salen
# de `_site_data.py` y de `motor/catalogo.json`. Si mañana cambia un precio, la guía lo dice bien sin que nadie la toque.
# La puerta es `puerta="sesion"` (puerta.js): la abren la marca de recluta o la de docente; los demás, a entrar.
_CAT_GR = json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))
_XP_ID = {r["id"]: r["xp"] for r in _CAT_GR["retos"]["REGULAR"]}
_XP_TIPO = {}
for _r in _CAT_GR["retos"]["REGULAR"]:
    _XP_TIPO.setdefault(_r["id"][0], _r["xp"])
def _gr_v(k):
    f = os.path.join(HERE, "assets", "img", "capturas", k + ".webp")
    return hashlib.md5(open(f, "rb").read()).hexdigest()[:8] if os.path.exists(f) else "0"
def _gr_img(k, alt, pie="", clase=""):
    return (f'<figure class="gr-cap{(" " + clase) if clase else ""}"><img src="assets/img/capturas/{k}.webp?v={_gr_v(k)}" alt="{alt}" loading="lazy">'
            + (f'<figcaption>{pie}</figcaption>' if pie else '') + '</figure>')
_GR_TABS = [
    ("nave", "Mi nave", "Tu ficha (personaje, nivel, xp, créditos y <b>tu Bitácora a un clic</b>), lo que NEBULA te dice hoy, tu carrera con quien va justo delante y justo detrás, <b>la orden de la semana</b> (con su sesión de clase) y, cuando toca, la entrega que viene y el ticket de salida."),
    ("retos", "Retos", "Tres secciones: <b>Retos</b> (el mapa de los ocho planetas y todos los retos, explicados paso a paso: <b>aquí se registran</b>), <b>La Ruta</b> (las misiones de nave) y, desde Ludo, el <b>Simulador de Joran</b> (cinco máquinas arcade, el Simulador de vuelo para repasar, récords y la Galería)."),
    ("botin", "Botín", "Tres botones grandes: <b>Insignias</b> (por tema, y los logros de a bordo), <b>Cromos</b> (tu álbum) y <b>Héroes</b> (tu vestuario y tus adornos)."),
    ("archivo", "El Archivo", "Dos secciones: <b>Narrativa y vídeos</b> (la historia en orden y los fragmentos de la Tripulación Cero que vas ganando) y <b>Sesiones de clase</b> (la presentación de la asignatura, cada semana y cada actividad, sin salir de tu Nave)."),
    ("mercado", "Mercado", "Dos secciones: el <b>Bazar</b>, donde gastas tus créditos (sobres, cápsulas, adornos para tu ficha y, al final del viaje, las subidas de nota), y el <b>Zoco</b>, el trueque con tu tripulación (pones cromos, héroes o participaciones y te ofrecen créditos u otras piezas)."),
    ("rankings", "Rankings", "El tablero de tu grupo: varias clasificaciones distintas, siempre por alias."),
    ("envivo", "En vivo", "Solo aparece mientras tu docente emite la clase: el juego del final, desde tu móvil y con tu personaje."),
    ("pregunta", "Pregunta a NEBULA", "El botón redondo de abajo a la derecha: te contesta al momento (cómo se registra un reto, cómo se compra, la nota, las fechas, el examen). Si no lo sabe, pulsa «Enviar mi duda»: llega al Mando y la respuesta te sale en ese chat en menos de 24 horas."),
    ("mas", "El botón «···»", "Esta guía (con «¿Mi enlace abre lo mío?»), el sonido de las celebraciones y «No soy yo / salir»."),
]
_GR_ABRE = {"nave": "Mi nave", "retos": "los Retos", "botin": "el Botín", "archivo": "El Archivo", "mercado": "el Bazar",
            "rankings": "los Rankings", "simulador": "el Simulador de Joran", "heroes": "los héroes y las cápsulas", "adornos": "los adornos de tu ficha",
            "ofertas": "la oferta de la semana", "sorteo": "el Gran Sorteo", "zoco": "el Zoco", "logros": "los logros de a bordo",
            "simulador": "la sala de Joran", "arsenal": "las subidas de nota"}
_gr_caps = "".join(
    '<tr><td class="num">%d</td><td><b>%s</b></td><td>%s</td></tr>' % (c["semana"], c["titulo"],
        (", ".join(_GR_ABRE.get(a, a) for a in c.get("abre", [])) or "—").capitalize())
    for c in sorted(CAPITULOS, key=lambda c: c["semana"]))
_gr_niveles = "".join('<tr><td class="num">%d</td><td><b>%s</b> <span class="muted">· %s</span></td><td class="num">%s xp</td></tr>'
                      % (n, nom, RANGOS[r - 1], f"{xp:,}".replace(",", ".")) for n, xp, r, nom in NIVELES)
_gr_tienda = "".join('<tr><td><b>%s</b></td><td class="num">%s</td><td class="num">%s</td></tr>'
                     % (r[0], ("%d %s" % (r[1], MONEDA)) if r[1] else "sin coste", r[4])
                     for r in RECOMPENSAS if r[5] != "nota")
_gr_notas = "".join('<li><b>%s</b> · %d %s</li>' % (r[0], r[1], MONEDA) for r in RECOMPENSAS if r[5] == "nota")
_gr_act = "".join(
    '<div class="card"><h3>Actividad %d · %s</h3><p class="small">Se lanza en la <b>semana %d</b> y se resuelve en la <b>%d</b> · <b>%s puntos</b>.</p>'
    '<p class="small">La preparan: %s.</p></div>'
    % (a["n"], a["titulo"], a["sem"], a["resuelve"], a["puntos"], ", ".join(_nombre_reto(rid) for rid, _ in a["retos"]))
    for a in ACTIVIDADES)
_gr_eval = ('<div class="grid cols-4 eval-partes" style="margin-top:14px">'
    + "".join('<div class="card"><h3>%s</h3><p><span class="pts">%s</span></p><p class="small">%s</p></div>' % (n, pts, como)
              for n, pts, como in EVALUACION) + '</div>')
_gr_reflex = ", ".join(sorted(REFLEXION_RETOS.keys()))
# 23-sep · con los 20 retos ninguno se responde por escrito: sin retos con reflexión, la línea ni sale (no «En algunos retos ()»)
_gr_reflex_li = (f'<li>En algunos retos ({_gr_reflex}) se escribe además <b>una reflexión</b> en el propio reto. La lee tu tripulación y\n'
                 'puede salir en clase, <b>siempre con tu alias, nunca con tu nombre</b>.</li>\n') if REFLEXION_RETOS else ""
GUIA_RECLUTA = head("STARGATE · Guía del recluta",
  "Cómo funciona tu Nave de STARGATE: alistarte, los retos, la Bitácora, tu nota, los niveles, el Mercado y el Zoco, paso a paso.",
  "guiarec", puerta="sesion", alumno=True) + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/perfil_en_vuelo.webp')" aria-hidden="true"></div><div class="kicker">Guía del recluta</div>
<h1>Cómo funciona tu Nave</h1>
<p>Todo lo que necesitas para el viaje, en el orden en que lo vas a necesitar: cómo se entra, qué hay en cada
pestaña, cómo se registra un reto, qué cuenta para tu nota y en qué se gastan los créditos.</p>
<p style="margin-top:18px"><span class="pill">8 planetas = 8 temas</span><span class="pill">{len(NIVELES)} niveles</span><span class="pill">{sum(1 for c in CROMOS)} cromos</span>{('<span class="pill">' + str(TOPE_RETOS_SEMANA) + ' retos por semana, como mucho</span>') if TOPE_RETOS_SEMANA else ''}</p>
</header>

<nav class="guia-sub" aria-label="Secciones de la guía del recluta"><div class="wrap">
  <a href="#empezar">Primer día</a><a href="#nave">Tu Nave</a><a href="#semana">Cada semana</a><a href="#retos">Los retos</a>
  <a href="#nota">Tu nota</a><a href="#docs">Enunciados y rúbricas</a><a href="#bitacora">La Bitácora</a><a href="#progreso">Niveles y créditos</a>
  <a href="#botin">Tu botín</a><a href="#mercado">Mercado y Zoco</a><a href="#archivo">La historia</a><a href="#enlace">¿Mi enlace abre lo mío?</a><a href="#dudas">Dudas</a>
</div></nav>

<section id="empezar"><div class="wrap">
<div class="eyebrow teal">Primer día</div><h2>Te alistas una vez, y ya está</h2>
<div class="gr-dos">
<div>
<ol class="gr-pasos">
<li><b>Entra con tu cuenta de Google</b> en la portada. Usa siempre la misma: es tu llave, no hay contraseñas nuevas.</li>
<li><b>Escribe el código de clase</b> que te da tu docente (o abre su invitación). Es lo único que se teclea en toda la web.</li>
<li><b>Rellena tu ficha</b>: tu <b>nombre real</b> (solo lo ve el profesorado, para ponerte la nota), tu <b>alias</b> (lo que ve la
clase; no se puede repetir en el grupo), <b>tu Comandante</b> (quien te da clase: te lleva a su escuadrón), tu <b>personaje</b>
y, si ya la tienes, el enlace de tu <b>Bitácora</b>.</li>
<li><b>Embarca.</b> Te llevas la insignia de Reclutamiento, tus primeros xp y créditos, y entras en tu Nave.</li>
</ol>
<p class="small muted">A partir de ahí, cada vez que entres con tu cuenta vas directo a tu Nave.</p>
</div>
{_gr_img("alistarse", "El alistamiento: quién eres, tu Comandante, tu personaje y tu Bitácora", "El alistamiento, tal como lo vas a ver.", "alta")}
</div>
</div></section>

<section id="nave"><div class="wrap">
<div class="eyebrow">Tu Nave</div><h2>Lo que hay en cada pestaña</h2>
{_gr_img("nave", "La ficha del recluta: personaje, nivel, cifras, NEBULA y tu carrera", "Arriba del todo, tu ficha: tu personaje, tu nivel, tus cifras, lo que NEBULA te dice hoy y tu carrera.")}
<div class="gr-tabs">{"".join(f'<div class="gr-tab"><img src="assets/img/nave/iconos/{k}.png" alt="" loading="lazy"><div><b>{t}</b><p>{d}</p></div></div>' for k, t, d in _GR_TABS)}</div>
<h3>No todo está desde el primer día</h3>
<p class="lead small">La Nave se abre por capítulos. Cada semana llega algo nuevo y <b>NEBULA te lo presenta al entrar</b>;
lo que aún no toca se ve <b>apagado y con candado</b>: al pulsarlo te dice qué es y en qué semana llega. Si te saltas un capítulo, lo recuperas en «Capítulos de NEBULA», arriba a la derecha.</p>
<div class="tabla-scroll"><table class="gr-tabla"><thead><tr><th>Semana</th><th>Capítulo</th><th>Lo que se abre</th></tr></thead><tbody>{_gr_caps}</tbody></table></div>
</div></section>

<section id="semana"><div class="wrap">
<div class="eyebrow teal">Cada semana</div><h2>Una semana a bordo</h2>
<div class="grid cols-3">
<div class="card"><h3>1 · La orden de la semana</h3><p>En tu Nave, la carta de tu Comandante: el vídeo del capítulo, el mensaje y los
retos que se lanzan. Léela primero: es el mapa de la semana.</p></div>
<div class="card"><h3>2 · La clase en directo</h3><p>Tu docente proyecta la sesión. Al empezar toca <b>llamada a filas</b>: en tu Nave aparece
el botón <b>Presente</b>. Púlsalo y te llevas xp y créditos; si vienes a varias clases seguidas, la racha suma un extra.
¿No pudiste venir? <b>La sesión está en tu Nave</b> («Ver la sesión de la semana» y El Archivo): empieza por el índice de semanas y la ves a tu ritmo.</p></div>
<div class="card"><h3>3 · Los retos</h3><p>Dos por tema: el <b>relámpago</b>, que haces en clase en quince minutos (o después, cuando tú quieras), y el <b>reto principal</b>, en casa.
Los registras en la pestaña <b>Retos</b> {('(como mucho <b>' + str(TOPE_RETOS_SEMANA) + '</b> por semana; los relámpagos no cuentan)') if TOPE_RETOS_SEMANA else '(sin tope: a tu ritmo)'}. Al acabar cada tema, el <b>ticket de salida</b>: sin tu nombre, para decir algo positivo que te llevas y algo a mejorar (una duda, un problema, una sugerencia) (si no estás en clase, te sale en tu Nave). Lleva un seudónimo solo si participas en la investigación, que es voluntaria.</p></div>
</div>
<div class="gr-dos" style="margin-top:18px">
{_gr_img("orden", "La orden de la semana, con el vídeo y la firma de tu Comandante", "La orden de la semana.")}
{_gr_img("presente", "El aviso de la llamada a filas con el botón Presente", "La llamada a filas: tienes el tiempo que marca el reloj.")}
</div>
</div></section>

<section id="retos"><div class="wrap">
<div class="eyebrow amber">Los retos</div><h2>Qué hay que hacer, y cómo se registra</h2>
<div class="grid cols-4">
<div class="card"><h3>Relámpago</h3><p class="small">Quince minutos, <b>en clase</b>: creas, diseñas o encuentras algo, y recuperas al tripulante del planeta (su insignia y su fragmento). <b>100 xp</b> y <b>{CREDITOS["relampago"]} {MONEDA}</b>.</p></div>
<div class="card"><h3>Reto principal</h3><p class="small">En casa: la experiencia del portfolio del tema, una pieza de tu Bitácora. <b>{_XP_TIPO.get("B", 0)} xp</b> y <b>{CREDITOS["retoB"]} {MONEDA}</b>.</p></div>
<div class="card"><h3>Fôrge, uno más</h3><p class="small">El primer tema trae dos relámpagos: «La hoja de ruta» (tu programación, en la clase 2) y el que recupera a Bran.</p></div>
<div class="card"><h3>Y además</h3><p class="small">Las dos <b>Actividades</b> (se marcan al ENVIARLAS), tu <b>presentación</b> de la semana 1, un <b>reto secreto</b> que nadie anuncia y el <b>simulacro</b> del examen.</p></div>
</div>
<div class="gr-dos" style="margin-top:18px">
{_gr_img("reto", "Un reto abierto: los pasos, el ejemplo, el enlace y Lo he hecho", "Un reto abierto por «Cómo se hace, paso a paso».")}
<div>
<h3>Para registrarlo</h3>
<ol class="gr-pasos">
<li>Abre el reto en la pestaña <b>Retos</b> y pulsa <b>«Cómo se hace, paso a paso»</b>. Muchos traen un ejemplo de otra persona.</li>
<li>Hazlo, publícalo y <b>pega el enlace</b> de lo que has hecho (el «+» añade un segundo). Sin enlace no se registra.
Antes, compruébalo en <a href="ayuda.html">¿Mi enlace abre lo mío?</a>: que se abra en una ventana de incógnito.</li>
{_gr_reflex_li}<li>Pulsa <b>«Lo he hecho»</b>: se abre <b>«¡Misión cumplida!»</b> con todo lo que te llevas (la insignia, tus xp subiendo, los créditos, las cartas o el fragmento) y un botón para ir a verlo o a gastarlo.</li>
</ol>
<p class="small muted">Tu docente ve cada enlace. Si registras algo que no has hecho, lo anula y se van los xp y los créditos.</p>
</div></div>
</div></section>

<section id="nota"><div class="wrap">
<div class="eyebrow amber">Tu nota</div><h2>Lo que cuenta, y lo que no</h2>
<p class="lead">La nota final: <b>{NOTA_FINAL["continua"]} % evaluación continua</b> y <b>{NOTA_FINAL["examen"]} % examen</b>. En un grupo <b>PUA no hay examen</b>: la evaluación continua es el <b>{NOTA_FINAL_PUA["continua"]} %</b>.
<b>Los retos no puntúan</b>: son el entrenamiento. La evaluación continua, sobre 10, es esto:</p>
{_gr_eval}
<p class="small">{EVALUACION_EXAMEN}</p>
<h3>Pero los retos te dejan media Actividad hecha</h3>
<div class="grid cols-2">{_gr_act}</div>
<p class="small">En tu Nave los ves como <b>retos relacionados</b>: en la tarjeta de la entrega (con su <b>cuenta atrás</b>, las semanas antes de entregar) y en la de la Actividad en «Retos», marcados como hechos o pendientes.</p>
<p class="small"><b>Cada actividad tiene su sesión</b> en tu Nave (El Archivo) desde la semana en que se lanza: qué se entrega, paso a paso con un ejemplo resuelto, lo que hace falta para el 10 y las fechas. Y <b>haz capturas</b> de cada paso: son la prueba de que lo hiciste a tiempo y te salvan si un enlace sale privado.</p>
</div></section>

<!-- 23-oct · mensaje qtxPlgpGPXywCww687hV: a los reclutas se les daba actividades.html, que es de la zona del profesorado
     (pide la cuenta del equipo docente). Los mismos documentos oficiales (docs_html), aquí, donde entra el recluta. -->
<section id="docs"><div class="wrap">
<div class="eyebrow amber">Documentos oficiales</div><h2>Enunciados, rúbricas y pautas</h2>
<p class="lead">Los enunciados de las dos Actividades, sus rúbricas, las pautas del ePortfolio y la plantilla de entrega. Son los mismos que en el aula virtual de la UNIR; se entregan siempre por la plataforma de la UNIR.</p>
<div class="docs">{docs_html}</div>
</div></section>

<section id="bitacora"><div class="wrap">
<div class="eyebrow teal">La Bitácora</div><h2>Tu ePortfolio es el arma</h2>
<div class="gr-dos">
<div>
<p class="lead">En la historia, la Estática apaga lo que nadie documenta. Tu <b>Bitácora</b> —tu ePortfolio— es lo que lo vuelve a
encender: el curso entero termina en ella, y además <b>vale el 20 % de cada Actividad</b>.</p>
<p>Cada página sigue el mismo patrón: <b>la evidencia</b> (lo que has hecho) → <b>el contexto</b> (para quién y para qué) →
<b>la reflexión</b> (qué has aprendido) → <b>la autoevaluación</b>. El reto principal del Tema 1 («La Bitácora en marcha», semana 2) es abrirla y publicar tu primera experiencia.</p>
<p><a class="btn primary" href="bitacora.html" target="_blank" rel="noopener">Qué lleva, con un ejemplo terminado ↗</a>
<a class="btn" href="{PLANTILLA_EPORTFOLIO}" target="_blank" rel="noopener">La plantilla de la Bitácora ↗</a></p>
<p class="small muted">Pega su enlace al alistarte o después, en tu Nave: el botón <b>«Añadir mi Bitácora»</b>, junto a tus créditos. Así tu docente la encuentra y tú la tienes a un clic.</p>
</div>
<div class="trio"><img src="assets/img/personajes/nebula.png" alt="NEBULA" loading="lazy"></div>
</div>
</div></section>

<section id="progreso"><div class="wrap">
<div class="eyebrow">Niveles y créditos</div><h2>Dos monedas, y solo una se gasta</h2>
<div class="tabla-scroll"><table class="gr-tabla"><thead><tr><th></th><th>xp (experiencia)</th><th>{MONEDA} créditos</th></tr></thead><tbody>
<tr><td>Qué son</td><td>El viaje recorrido</td><td>El bolsillo</td></tr>
<tr><td>¿Bajan?</td><td><b>Nunca</b></td><td>Al gastarlos</td></tr>
<tr><td>Para qué</td><td>Tu <b>nivel</b> y la evolución de tu personaje</td><td>El Mercado Estelar y el Zoco</td></tr>
</tbody></table></div>
<p class="small">Cada reto da las dos a la vez. Canjear algo <b>solo gasta créditos</b>: tu nivel no se mueve.</p>
<h3>Los niveles</h3>
<p class="lead small">Tu personaje cambia de aspecto al subir de rango. El viaje entero son unos <b>{f"{XP_VIAJE['REGULAR']:,}".replace(",", ".")} xp</b>.</p>
<div class="tabla-scroll"><table class="gr-tabla"><thead><tr><th>Nivel</th><th>Nombre · rango</th><th>Desde</th></tr></thead><tbody>{_gr_niveles}</tbody></table></div>
</div></section>

<section id="botin"><div class="wrap">
<div class="eyebrow amber">Tu botín</div><h2>Insignias, cromos, héroes y logros</h2>
<div class="gr-dos">
<div>
<p><b>Insignias.</b> El relámpago y el reto principal de cada tema tienen la suya, ordenadas por planeta. Las apagadas son las que te faltan: púlsalas para ver cómo se ganan.</p>
<p><b>Cromos.</b> {sum(1 for c in CROMOS)} cartas en series: salen de los sobres del Mercado, y las repetidas se venden al Bazar, se funden en una cápsula o se truecan en el Zoco.</p>
<p><b>Héroes.</b> Salen de las cápsulas y visten tu ficha; los más raros son muy difíciles de conseguir. Para cambiarte, <b>pulsa tu personaje</b> en Mi nave: se abre tu vestuario con todo lo que tienes.</p>
<p class="small muted">En Mi botín cada cosa tiene su botón grande arriba: Insignias, Cromos y Héroes. Al abrir cartas, «Ver mi álbum» te lleva directo a los cromos.</p>
<p><b>Logros de a bordo.</b> La Nave apunta la primera vez que haces cada cosa y los días que vienes. {len(HITOS_A_BORDO)} logros en {len(CUBIERTAS_A_BORDO)} cubiertas;
cada cubierta completa trae su premio, y con todas llega el <b>Contramaestre de la Nave</b>, que no se compra, no se regala y no se cambia.</p>
</div>
{_gr_img("logros", "Los logros de a bordo, por cubiertas", "Botín → Logros de a bordo.")}
</div>
{_gr_img("botin", "Mi botín: las insignias por planeta", "Mi botín: tus insignias, planeta a planeta.")}
</div></section>

<section id="mercado"><div class="wrap">
<div class="eyebrow">Mercado y Zoco</div><h2>En qué se gastan los créditos</h2>
{_gr_img("mercado", "El Mercado Estelar con la oferta de la semana", "El Mercado Estelar, con la oferta de la semana arriba.")}
<div class="tabla-scroll"><table class="gr-tabla"><thead><tr><th>En el Mercado</th><th>Precio</th><th>Desde la semana</th></tr></thead><tbody>{_gr_tienda}</tbody></table></div>
<h3>Las subidas de nota</h3>
<p>Desde la semana <b>{SEMANA_ARSENAL}</b> («El Arsenal de batalla»), el Mercado ofrece también:</p>
<ul class="gr-lista">{_gr_notas}</ul>
<p class="small"><b>No se conceden solas.</b> Al pedir una, tus créditos quedan <b>apartados</b> y tu docente decide; si la deniega, vuelven a tu bolsillo.</p>
<h3>El Zoco: el trueque</h3>
<div class="gr-dos">
<p>Pones en el Zoco lo que te sobra (cromos, héroes, participaciones del sorteo) y tu tripulación te ofrece lo suyo: créditos, cartas o héroes.
Lo ofrecido queda apartado hasta que se responde, y cada trato se cierra en pocos pasos. Nada de esto se ve fuera de tu grupo.</p>
{_gr_img("zoco", "El Zoco Estelar con lo que ofrece la tripulación", "El Zoco Estelar.")}
</div>
</div></section>

<section id="archivo"><div class="wrap">
<div class="eyebrow teal">La historia</div><h2>El Archivo, los juegos y los rankings</h2>
<div class="gr-dos">
<div>
<p><b>El Archivo.</b> Dos secciones: <b>Narrativa y vídeos</b> y <b>Sesiones de clase</b> (la presentación de la asignatura, cada semana
tal como se vio en clase y la sesión de cada actividad, sin salir de tu Nave). Todos los vídeos de la historia, en orden. Los <b>fragmentos</b> —el vídeo de cada tripulante de la
Tripulación Cero— <b>se ganan</b>: aparecen al completar el relámpago de su tema, y solo para quien lo completa: la historia se colecciona ganándola.</p>
<p><b>La Ruta de la Estática.</b> Al cerrar cada tema, una misión de nave de unos 5 minutos, con una decena de preguntas del tema, hasta el planeta siguiente: las preguntas se
contestan pilotando. <b>Bronce</b> por llegar; <b>plata</b> y <b>oro</b>, por saber y por pilotar (dan xp y créditos una vez).</p>
<p><b>La sala de Joran.</b> Desde Ludo, en <b>Retos → Simulador de Joran</b>: cinco máquinas arcade y el <b>Simulador de vuelo</b> para repasar. Sus hitos dan créditos
una vez; hay Cuaderno de vuelo, ranking de la clase, Salón de la fama y la Galería con los juegos de la tripulación.</p>
<p><b>En directo y el Asedio.</b> Al final de clase, tras el ticket, se juega todos juntos desde el móvil. Y en la semana 11, tu
escuadrón contra los demás: el Asedio, de lunes a lunes.</p>
<p><b>Los rankings.</b> Seis clasificaciones (más xp, esta semana, constancia, coleccionistas, el Simulador y escuadrones), del grupo entero o de tu escuadrón, <b>siempre por alias</b>: tu nombre real no sale nunca.</p>
</div>
{_gr_img("rankings", "El tablero de la tripulación", "Rankings.")}
</div>
<div class="gr-dos" style="margin-top:18px">
{_gr_img("simulador", "La sala de Joran dentro de tu Nave: Retos → Simulador de Joran", "Retos → Simulador de Joran.")}
</div>
<div class="gr-dos" style="margin-top:18px">
{_gr_img("archivo", "El Archivo: la historia fragmento a fragmento", "El Archivo.")}
</div>
</div></section>

<section id="enlace"><div class="wrap">
<div class="eyebrow">Antes de entregar</div><h2>¿Mi enlace abre lo mío?</h2>
<p>Cada reto se registra con un <b>enlace</b> a lo que has hecho. Si ese enlace solo lo abres tú, tu Comandante verá una pantalla de
«solicitar acceso» y el reto no se puede validar. Antes de registrar, <b>ábrelo en una ventana de incógnito</b>: si ves tu trabajo, está bien.</p>
<p>En Google Drive, Docs o Canva: <b>Compartir → Cualquier persona con el enlace → Lector</b>. En Genially, publícalo y copia el enlace
público. <a href="ayuda.html">La guía completa, paso a paso para cada herramienta →</a></p>
</div></section>

<section id="dudas"><div class="wrap">
<div class="eyebrow">Dudas</div><h2>Cuando algo no sale</h2>
<div class="gr-dos">
<div><p><b>Pregunta a NEBULA.</b> En tu Nave, abajo a la derecha: te contesta al momento cómo funciona STARGATE, tu Nave y la
asignatura (fechas, entregas, el examen, la nota). Si no lo sabe, pulsa <b>«Enviar mi duda»</b>: se lo consulta a tu Comandante
y la respuesta te sale en el mismo chat (en menos de 24 horas). No da soluciones de retos ni destripa la historia.</p></div>
{_gr_img("nebula", "El chat de NEBULA en la Nave", "Pregunta a NEBULA.")}
</div>
<details class="faq"><summary>No puedo entrar, o entro y no veo mi Nave</summary><div>Casi siempre es la cuenta: entra con la <b>misma cuenta de Google con la que te alistaste</b>. En el menú «···» de tu Nave está «No soy yo / salir» para cambiarla. Si nunca te alistaste, te pedirá el código de clase.</div></details>
<details class="faq"><summary>«Ese alias ya existe»</summary><div>Los alias no se repiten dentro de un grupo. Elige otro, o pulsa «Sugiéreme uno».</div></details>
<details class="faq"><summary>No me sale el botón «Presente»</summary><div>La llamada es de <b>tu Comandante</b> (la de otro docente no te sale) y dura lo que marca su reloj. Si ya la ha abierto, recarga la Nave.</div></details>
<details class="faq"><summary>Me he equivocado al registrar un reto</summary><div>Díselo a tu docente: puede anularlo desde tu ficha, con su porqué.</div></details>
<details class="faq"><summary>¿Quién ve mi nombre real?</summary><div><b>Solo el profesorado.</b> Tu clase te ve por tu alias: en los rankings, en las reflexiones y en el Zoco.</div></details>
<details class="faq"><summary>¿Puedo perder xp?</summary><div>No. Los xp solo suben. Lo que se gasta son los créditos.</div></details>
<details class="faq"><summary>Tengo una duda de la asignatura</summary><div>Pregúntala en clase o en el foro de la plataforma de UNIR. Y para repasar lo visto: <b>El Archivo → Sesiones de clase</b>, con la presentación, cada semana y cada actividad.</div></details>
<p class="small muted" style="margin-top:18px">Qué datos se guardan y quién los ve: <a href="privacidad.html">privacidad</a>.</p>
</div></section>
''' + FOOT

ACT = head("STARGATE · Actividades y evaluación",
  "Las misiones (actividades), el ePortfolio, la evaluación, el examen y los documentos oficiales de la asignatura con su marco narrativo STARGATE.","act", puerta=True) + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/mesa_plan.webp')" aria-hidden="true"></div><div class="kicker">Documentos oficiales</div>
<h1>Misiones y evaluación</h1>
<p>Las dos actividades mayores, el ePortfolio (la Bitácora), cómo se evalúa la asignatura y el examen —con su
marco narrativo STARGATE—. Los requisitos provienen de los enunciados y la guía oficiales (programación nueva).</p>
</header>

<section><div class="wrap">
<div class="eyebrow">Cómo se evalúa</div><h2>La evaluación continua (sobre 10)</h2>
<p class="lead">La nota final: <b>{NOTA_FINAL["continua"]} % evaluación continua</b> (lo de abajo, sobre 10) y <b>{NOTA_FINAL["examen"]} % examen final</b>. En los grupos <b>PUA no hay examen</b>: la evaluación continua es el <b>{NOTA_FINAL_PUA["continua"]} %</b> de la nota.</p>
{evaluacion_html}
<blockquote>En STARGATE cada elemento tiene su nombre: las actividades son <b>misiones mayores</b>, los tests son
<b>controles de sistemas</b>, las clases en directo son <b>sesiones de mando</b> y las experiencias del portfolio
son <b>páginas de la Bitácora</b>. La nota mide tu avance; la Bitácora es lo que te llevas a casa.</blockquote>
</div></section>

{actividades_html}

<section id="eportfolio"><div class="wrap">
<div class="eyebrow teal">La Bitácora</div><h2>El ePortfolio, página a página</h2>
<p class="lead">El ePortfolio es la Bitácora: recoge, con el patrón <b>evidencia → contexto → reflexión →
autoevaluación</b>, las dos actividades y tres retos (videotutorial, microgamificación y uno libre). Plataforma libre; un único enlace de acceso en cada entrega. Estas son las
<b>experiencias del portfolio</b> que propone la programación oficial, tema a tema:</p>
<table><thead><tr><th>Tema</th><th>Experiencia en el portfolio (oficial)</th><th>En STARGATE</th></tr></thead><tbody>
<tr><td>T1 · Fôrge</td><td>Recursos multimedia didácticos generados con ayuda de la IA</td><td>Reto principal «La Bitácora en marcha» (con la imagen del relámpago)</td></tr>
<tr><td>T2 · Ecos</td><td>Tu videotutorial, enriquecido con sus preguntas en Edpuzzle</td><td>Reto principal «El eco que enseña» (el vídeo) y relámpago «El vídeo que pregunta» (las preguntas)</td></tr>
<tr><td>T3 · Sendara</td><td>Genially para crear un itinerario o paisaje de aprendizaje</td><td>Reto principal «El itinerario»</td></tr>
<tr><td>T4 · Reliae</td><td>Google Sites o Classroom: un entorno digital para el aula</td><td>Reto principal «El entorno de aula»</td></tr>
<tr><td>T5 · Umbral</td><td>Google Forms para registrar el progreso</td><td>Relámpago «Mide con método» (rúbrica + formulario)</td></tr>
<tr><td>T6 · Ludo</td><td>Cualquier herramienta de diseño de juego digital educativo</td><td>Reto principal «El juego»</td></tr>
<tr><td>T7 · Vínculo</td><td>Recursos de gamificación: cartas de recompensa, insignias o narrativas</td><td>Relámpago «Un porqué» y reto principal «La microgamificación»</td></tr>
</tbody></table>
<div class="official" style="margin-top:14px"><img class=ico src=assets/img/iconos/p/estrella.png alt> La experiencia del <b>Tema 7</b> es, literalmente, crear <b>cartas, insignias o narrativas</b>: STARGATE es el ejemplo vivo de esa entrega.</div>
</div></section>

<section id="examen"><div class="wrap">
<div class="eyebrow">El salto final</div><h2>El examen: la batalla ES el examen</h2>
<p class="lead"><b>Solo en los grupos REGULAR</b>: en un PUA no hay examen y la evaluación continua es el {NOTA_FINAL_PUA["continua"]} % de la nota. El <b>examen final</b> es el <b>{NOTA_FINAL["examen"]} % de la nota</b> (el otro {NOTA_FINAL["continua"]} %, la evaluación continua), en la semana de exámenes. En STARGATE
es <b>la batalla final contra la Estática</b>: el Capitán la presenta en el vídeo <b>Plan de Ataque</b> (semana 15): un caso único,
plataforma en directo, tablero de retos, reglas de ortografía, enlaces públicos, capturas y tiempo. NEBULA no puede entrar: el recluta va solo.</p>
<div class="yt-full">{ytbox("plan","Semana 15 · antes del simulacro")}</div>
<div class="grid cols-3">
<div class="card"><h3>Preparación</h3><p>Los <b>tests de cada tema</b> fijan los conceptos y entrenan para el examen.</p></div>
<div class="card"><h3>Repaso + simulacro</h3><p>Semana 15: <b>repaso</b> y <b>simulacro</b> (hay un <a href="{doc_url('Ejemplo_de_examen.pdf')}">ejemplo de examen</a>).</p></div>
<div class="card"><h3>Examen final</h3><p>Semana 16 (semana de exámenes). Formato y fechas exactas: aula virtual.</p></div>
</div>
</div></section>

<section id="docs"><div class="wrap">
<div class="eyebrow amber">Descargas</div><h2>Documentos oficiales (programación nueva)</h2>
<p class="lead">Los enunciados, pautas y rúbricas vigentes. Descárgalos desde aquí; son los mismos que en el aula virtual.</p>
<div class="docs">{docs_html}</div>
<div class="official" style="margin-top:16px"><img class=ico src=assets/img/iconos/p/libro.png alt> <b>Temario (PDF de los temas):</b> los disponibles son de la programación anterior y con nombres bailados; no se publican hasta recibir el temario actualizado.</div>
</div></section>
''' + FOOT

# ================= SALA DE RECURSOS (tablero + ranking + materiales) =================
if PLANTILLA_EPORTFOLIO:
    plantilla_ep_html = (f'<span class="chip ok">Disponible</span>'
        f'<p>Plantilla lista para que el alumnado la <b>reutilice</b> como base de su Bitácora: estructura por página '
        f'(evidencia → contexto → reflexión → autoevaluación) con la estética STARGATE.</p>'
        f'<div class="responsive-embed"><iframe src="{PLANTILLA_EPORTFOLIO}" allowfullscreen scrolling="no" loading="lazy"></iframe></div>'
        f'<a class="btn" href="{PLANTILLA_EPORTFOLIO}" target="_blank" rel="noopener">Abrir la plantilla en Genially ↗</a>')
else:
    plantilla_ep_html = ('<span class="chip wip">Pendiente de enlace</span>'
        '<p>Plantilla de Genially para que el alumnado la reutilice como base de su Bitácora. '
        'El enlace se añadirá aquí en cuanto esté publicado.</p>')

REC = head("STARGATE · Sala de recursos",
  f"Tablero de las {N_INSIGNIAS} insignias, ranking de reclutas y materiales del proyecto STARGATE.","rec", puerta=True) + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/material_fondos.webp')" aria-hidden="true"></div><div class="kicker">Sala de recursos</div>
<h1>Sala de recursos</h1>
<p>El tablero de las {N_INSIGNIAS} insignias, las cartas y los materiales gráficos. Los vídeos viven en la
<a href="cronologia.html">cronología</a>.</p>
</header>

<section><div class="wrap">
<div class="eyebrow teal">Colección</div><h2>Tablero de insignias</h2>
<p class="lead">Las {N_INSIGNIAS} insignias que se pueden desbloquear. Pulsa cualquiera para ver cómo se gana.</p>
<h3>Personajes de la Tripulación Cero</h3><div class="badges">{pers_html}</div>
<h3 style="margin-top:1.6em">Especiales</h3><div class="badges">{esp_html}</div>
<h3 style="margin-top:1.6em">Retos</h3><div class="badges">{reto_html}</div>
<h3 style="margin-top:1.6em">Hitos</h3><div class="badges sm5">{hito_html}</div>
<h3 style="margin-top:1.6em">Cartas</h3><div class="cards-row">{cards_html}</div>
</div></section>

<section><div class="wrap">
<div class="eyebrow amber">Clasificación</div><h2>Ranking de reclutas (xp)</h2>
<p class="lead">El marcador de la misión vive en el <b>tablero de cada grupo</b>: se alimenta solo de lo que cada
recluta marca en su Nave (insignias, xp, rangos y avatares). Tu alumnado lo ve en su Nave, pestaña <b>Rankings</b>;
para proyectarlo, tu Nave → <b>Rankings</b> (o, con Mando manual, <b>Enlaces</b> → «El tablero, para proyectar»).</p>
<div class="cta-row"><a class="btn primary" href="registro.html#tablero">Cómo funciona el tablero →</a><a class="btn" href="consola.html">Ir a mi nave</a></div>
</div></section>

<section id="plantilla-eportfolio"><div class="wrap">
<div class="eyebrow teal">La Bitácora</div><h2>Plantilla del ePortfolio</h2>
<div class="grid cols-2">
<div class="card"><h3><img class=ico src=assets/img/iconos/p/varios.png alt> Plantilla Genially de la Bitácora</h3>{plantilla_ep_html}</div>
<div class="card"><h3><img class=ico src=assets/img/iconos/p/libro.png alt> Pautas oficiales</h3><p>Cómo se recoge cada evidencia y su reflexión (5 pasos, estructura por página):
<a href="assets/docs/Pautas_ePortfolio.docx" download><b>Pautas del ePortfolio (DOCX)</b></a>.
Como referencia de nivel, el <a href="assets/docs/Ejemplo_ePortfolio_alumnado.pdf">ejemplo real de un grupo (PDF)</a>.
El resto de documentos oficiales están en <a href="actividades.html#docs">Actividades → Descargas</a>.</p></div>
</div>
</div></section>

<section><div class="wrap">
<div class="eyebrow">Materiales</div><h2>Dónde está el material gráfico</h2>
<div class="grid cols-2">
<div class="card"><h3>Para montar Geniallys</h3><p>Fondos por planeta, clips de ambiente, personajes recortados, HUD, botones e iconos ya recortados, insignias y cartas: todo está en el paquete del equipo en Drive (carpeta <a href="{DRIVE_EQUIPO}" target="_blank" rel="noopener"><b>DRIVE_EQUIPO_STARGATE</b> ↗</a>, clasificado por tipo, con el documento «Qué va en cada Genially»). Novedades del paquete: los <b>planetas girando</b> en GIF/WebP sin fondo, sus <b>auras para el efecto latido</b>, el <b>fondo de universo en bucle</b> y un <b>pack de audio</b> (música ambiental + efectos de interfaz).</p></div>
<div class="card"><h3>Vídeos</h3><p>Los 33 vídeos de la serie en la playlist de YouTube: <a href="{PLAYLIST}" target="_blank" rel="noopener">STARGATE · La Bitácora Estelar ↗</a>. Cuándo usar cada uno: <a href="cronologia.html">cronología</a>.</p></div>
</div>
</div></section>
''' + FOOT

# ================= CRONOLOGÍA =================
FORO = foro_por_semana()
BADGE_NAME = {k:t for k,t,*_ in PERS+ESP+RETO+HITO}
# 🔴 Las 24 insignias EN ORDEN. Vivia mucho mas abajo, junto a la Nave, porque solo la Nave las
# pintaba. Ahora la ficha del alumno en la sala del docente enseña el catalogo COMPLETO —lo que
# tiene iluminado y lo que le falta apagado— y necesita la lista antes de generar clase.html.
NAVE_BADGES = [k for k,*_ in PERS]+[k for k,*_ in ESP]+[k for k,*_ in RETO]+[k for k,*_ in HITO]

def mini_badges(keys):
    if not keys: return '<span class="muted">— ninguna esta semana —</span>'
    return "".join(f'<figure class="mini badge" data-key="{k}" title="{BADGE_NAME.get(k,k)}"><img loading="lazy" src="assets/img/insignias/{k}.webp" alt="{BADGE_NAME.get(k,k)}"><figcaption>{BADGE_NAME.get(k,k)}</figcaption></figure>' for k in keys)

def _fondo_semana(s):
    """24-sep · el mismo criterio que `SG.fondoSemana` (stargate.js): la superficie del planeta; la nave aterrizada, la
    primera semana del tema; sin tema, las flotas. En Python porque la Cronología se escribe entera en el build."""
    m = _reS.search(r"Tema (\d)", s["tema"])
    if not m: return "assets/img/pres/flotas.webp"
    n = int(m.group(1)); i = CRONO.index(s); ant = CRONO[i - 1] if i else None
    primera = not ant or f"Tema {n}" not in ant["tema"]
    return f"assets/img/fondos/{PLANETAS[n - 1][0]}{'_llegada' if primera else ''}.webp"

def semana_card(s):
    sem = s["sem"]
    vids = "".join(f'<div class="yt-item">{ytbox(c, cuando)}</div>' for c, cuando in s["videos"])
    lanza = "".join(f"<li>{x}</li>" for x in s["lanza"]) or "<li class='muted'>— no se lanza nada nuevo: se cierran los retos abiertos —</li>"
    foro = FORO.get(sem, "")
    cap = f'<span class="pill amber">Nuevo capítulo: {s["capitulo"]}</span>' if s.get("capitulo") else ""
    return f'''<details class="semana" id="sem{sem}">
<summary><img class="sem-fondo" src="{_fondo_semana(s)}" alt="" loading="lazy" aria-hidden="true"><span class="num">Semana {sem}</span><span class="ttl"><b>{s["tema"]}</b><em>{s["sub"]}</em></span><span class="meta">{s["clases"]}</span></summary>
<div class="sem-body">
{cap}
<div class="sem-grid">
<div class="col">
<h4><img class=ico src=assets/img/iconos/p/video.png alt> Vídeos que se proyectan</h4>
<div class="yt-list">{vids}</div>
</div>
<div class="col">
<h4><img class=ico src=assets/img/iconos/p/llave.png alt> Retos que se lanzan</h4><ul>{lanza}</ul>
<h4><img class=ico src=assets/img/iconos/p/medalla.png alt> Insignias que se entregan</h4><div class="minis">{mini_badges(s["insignias"])}</div>
<h4><img class=ico src=assets/img/iconos/p/diana.png alt> Hitos de la semana</h4><p>{s["hito"]}</p>
<div class="consejo"><img src="assets/img/capitan/senala.png" alt=""><div><b>Consejo del Capitán</b><br>{s["consejo"]}</div></div>
</div>
</div>
<details class="foro"><summary><img class=ico src=assets/img/iconos/p/mensaje.png alt> Mensaje del foro dinamizador (listo para copiar)</summary>
<div class="foro-box"><button class="copy" type="button" data-copy="foro{sem}">Copiar texto</button><pre id="foro{sem}">{foro}</pre>
<small>Firma «— Tu Comandante»: en tu Nave del Comandante y en la sesión ya sale con tu nombre. Revisa las herramientas citadas (son ejemplos, cambian cada curso) y, donde aparezca el enlace del tablero, usa el de tu PER.</small></div>
</details>
</div></details>'''

semanas_html = "\n".join(semana_card(s) for s in CRONO)

# tabla-mapa global
SHORT = {"sinopsis":"Sinopsis","bitacora":"Misión Bitácora","act1":"Misión Act. 1","act2":"Misión Act. 2",
 "plan":"Plan de Ataque","finale":"FINALE","f9":"F9 Vaeon (epílogo)"}
for _i in range(1,9):
    SHORT[f"t{_i}i"]=f"T{_i} intro"; SHORT[f"t{_i}c"]=f"T{_i} cierre"
for _i,_n in enumerate(["Bran","Tomás","Sylla","Amara","Vera","Joran","Mara","Noa"],1):
    SHORT[f"f{_i}"]=f"F{_i} {_n}"
def fila_mapa(s):
    vids = " · ".join(SHORT.get(c, V[c][1]) for c,_ in s["videos"])
    ins = " ".join(f'<img class="dot" src="assets/img/insignias/{k}.webp" title="{BADGE_NAME.get(k,k)}" alt="">' for k in s["insignias"]) or "—"
    return f'<tr><td><a href="#sem{s["sem"]}"><b>S{s["sem"]}</b></a></td><td>{s["tema"]}<br><small>{s["sub"]}</small></td><td>{vids}</td><td>{ins}</td><td>{s["hito"]}</td></tr>'
mapa_html = "\n".join(fila_mapa(s) for s in CRONO)

CRONOLOGIA = head("STARGATE · Cronología semana a semana",
  "Qué vídeo proyectar, qué reto lanzar, qué insignia entregar y el mensaje del foro de cada semana del curso STARGATE.","crono", puerta=True) + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/galaxia_saber.webp')" aria-hidden="true"></div><div class="kicker">Carta de navegación</div>
<h1>Cronología</h1>
<p>Las <b>15 semanas</b> del curso, sin fechas (cambian cada convocatoria): qué vídeo se proyecta, qué reto se lanza, qué
insignia se entrega, el hito de evaluación y el mensaje para el foro de la plataforma de UNIR, listo para copiar. Después viene la semana 16: el examen.</p>
<p style="margin-top:14px"><span class="pill">Antes de empezar: los tráilers son promoción, no aula</span><span class="pill">El Opening puede abrir cada clase</span></p>
</header>

<section id="mapa"><div class="wrap">
<div class="eyebrow teal">Visión global</div><h2>El mapa del viaje</h2>
<div class="tablewrap"><table class="mapa"><thead><tr><th>Sem</th><th>Tema · planeta</th><th>Vídeos</th><th>Insignias</th><th>Hito</th></tr></thead>
<tbody>{mapa_html}</tbody></table></div>
<p class="lead" style="margin-top:12px">Regla de oro: la <b>intro</b> del planeta al abrir el tema · el <b>cierre</b> al terminar el bloque · el <b>fragmento</b> justo después, como recompensa · las <b>misiones</b> al lanzar cada actividad.</p>
</div></section>

<section id="antes"><div class="wrap">
<div class="eyebrow amber">Antes de la semana 1</div><h2>Piezas de arranque</h2>
<div class="yt-list three">
<div class="yt-item">{ytbox("trailer","Promoción: compártelo en el aula virtual antes de empezar")}</div>
<div class="yt-item">{ytbox("teaser","Teaser corto de la Bitácora")}</div>
<div class="yt-item">{ytbox("opening","Cabecera de 1 minuto, sin voz: para abrir cada clase")}</div>
</div>
</div></section>

<section id="semanas"><div class="wrap">
<div class="eyebrow">Semana a semana</div><h2>La orden del día</h2>
<p class="lead">Despliega cada semana. Los vídeos se reproducen aquí mismo; el enlace de cada uno sirve para insertarlo en Genially o en el aula virtual.
¿Solo quieres los mensajes del foro? Están <a href="foro.html?todos=1"><b>todos juntos en una página</b></a>, listos para copiar.</p>
<div class="semanas">{semanas_html}</div>
</div></section>
''' + FOOT

# ================= GENIALLYS (sección preparada) =================
def gen_slot(i, g):
    if g["view"]:
        emb = f'<div class="responsive-embed"><iframe src="{g["view"]}" allowfullscreen scrolling="no" loading="lazy"></iframe></div><a class="btn" href="{g["view"]}" target="_blank" rel="noopener">Abrir en Genially ↗</a>'
        chip = '<span class="chip ok">Publicado</span>'
    else:
        emb = ''
        chip = '<span class="chip wip">Pendiente de enlace</span>'
    return f'''<div class="gen" id="gen{i}"><img class="halo" src="assets/img/planetas/{PLANETAS[i-1][0]}.png" alt="">
<div class="gen-body"><div class="n">Tema {i}</div><h3>{g["nombre"]}</h3>{chip}
<p class="small">Vídeos del tema: <a href="cronologia.html#sem{ {1:1,2:3,3:5,4:7,5:9,6:10,7:11,8:13}[i] }">ver en la cronología</a></p>
{emb}</div></div>'''
gen_html = "\n".join(gen_slot(i, g) for i, g in GENIALLYS.items())

GENPAGE = head("STARGATE · Los Geniallys",
  "Los Geniallys de cada planeta del proyecto STARGATE: carpeta del equipo y enlaces por tema.","gen", puerta=True) + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/ocho_mundos.webp')" aria-hidden="true"></div><div class="kicker">Un Genially por planeta</div>
<h1>Los Geniallys</h1>
<p>La carpeta de Genially está <b>compartida con todo el profesorado</b>. Entra, busca la carpeta de tu
<b>perfil</b> y ahí tienes los <b>Geniallys estándar</b> de los ocho temas, listos para usar tal cual.</p>
<div class="cta-row"><a class="btn primary" href="{GENIALLY_CARPETA}" target="_blank" rel="noopener">Entrar en la carpeta compartida de Genially ↗</a></div>
<p class="small muted">Si no ves la carpeta, pide acceso al equipo. Los enlaces públicos de cada tema irán apareciendo abajo.</p>
</header>

<section><div class="wrap">
<div class="eyebrow amber">Antes de tocar nada</div><h2>Cómo usar la carpeta</h2>
<div class="grid cols-3">
<div class="card"><h3>1 · Entra y localiza tu perfil</h3><p>Dentro de la carpeta compartida hay una carpeta por <b>perfil</b>. En la tuya están los <b>Geniallys estándar</b> de los 8 planetas: puedes usarlos directamente en tus clases, sin montar nada.</p></div>
<div class="card"><h3>2 · ¿Quieres personalizarlo? Haz una copia</h3><p>Si quieres modificar un Genially, <b>duplícalo primero</b> y trabaja sobre tu copia. <b>No edites los estándar.</b></p></div>
<div class="card"><h3>3 · Ojo con el panel de control</h3><p>El <a href="panel.html"><b>panel de control</b></a> (el mapa de planetas que abre cada presentación) apunta a los <b>Geniallys estándar</b>. Si tu PER usa copias modificadas, el referente pone los suyos en <b>Gestionar grupos → Ajustes del grupo</b> (y cada docente puede poner su copia en su Nave → <b>Tu panel de control</b>).</p></div>
</div>
</div></section>

<section id="lista"><div class="wrap">
<div class="eyebrow teal">Por planeta</div><h2>Los ocho Geniallys</h2>
<div class="gens">{gen_html}</div>
<div class="official" style="margin-top:18px"><img class=ico src=assets/img/iconos/p/anadir.png alt> <b>Cómo se añade un Genially a esta página:</b> en Genially, <i>Compartir → Insertar</i> (o el enlace público de vista). Se pega en
<code>_site_data.py → GENIALLYS[n]["view"]</code> y se regenera la web; el hueco del tema pasa a «Publicado» con el Genially incrustado.</div>
</div></section>

<section><div class="wrap">
<div class="eyebrow amber">Para el equipo que los monta</div><h2>Qué lleva cada Genially</h2>
<div class="grid cols-2">
<div class="card"><h3>Estructura sugerida</h3><p>Portada con el fondo de espacio y el planeta-halo → el código <b>«El inicio»</b> de la sesión (trae los vídeos del tema) → contenido del tema sobre los fondos de superficie → los <b>retos</b> (el <img class=ico src=assets/img/iconos/p/rayo.png alt> relámpago de la clase y el reto principal) → el código <b>«El cierre»</b>. El <b>fragmento</b> del tripulante no se inserta: cada recluta lo gana en su Nave con su relámpago.</p></div>
<div class="card"><h3>Material</h3><p>Todo está en el paquete <a href="{DRIVE_EQUIPO}" target="_blank" rel="noopener"><b>DRIVE_EQUIPO_STARGATE</b> ↗</a> (Drive): una carpeta por tema con fondos, clips, insignias, carta, retos y enlaces, más el documento «Qué va en cada Genially» con la miniatura de cada recurso. Los vídeos se insertan desde YouTube con el enlace de la <a href="cronologia.html">cronología</a>.</p></div>
</div>
</div></section>
''' + FOOT

# ================= REGISTRO DE INSIGNIAS =================
orden_html = "".join(f'<tr><td>S{s["sem"]}</td><td>{s["tema"]}</td><td><div class="minis">{mini_badges(s["insignias"])}</div></td></tr>' for s in CRONO if s["insignias"])

REGPAGE = head("STARGATE · Registro y tablero en vivo",
  "El sistema de autoregistro de STARGATE: el alumnado registra sus insignias, el tablero se actualiza solo y el profesorado anima y da la ceremonia.","reg", puerta=True) + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/sala_bitacora.webp')" aria-hidden="true"></div><div class="kicker">Registro y tablero en vivo</div>
<h1>Registro de insignias</h1>
<p>El registro es <b>automático</b>: cada estudiante marca sus propios retos desde <a href="recluta.html?per=demo-stargate&amp;demo=1">su Nave</a>
y los xp, los rangos y el <b>tablero</b> se calculan solos. Tu papel como docente no es apuntar nada:
es <b>animar</b> — entregar cada insignia en público, con ceremonia, y enseñar el tablero para que el avance se vea.</p>
<div class="cta-row"><a class="btn primary" href="#tablero">Ver el tablero en vivo</a><a class="btn" href="recursos.html">Ver las {N_INSIGNIAS} insignias</a></div>
</header>

<section id="registro"><div class="wrap">
<div class="eyebrow teal">Tu papel: la ceremonia</div><h2>Cómo se entrega una insignia</h2>
<p class="lead">Una insignia que se otorga en silencio no motiva. La constancia queda sola (la registra el estudiante);
lo que no puede faltar es tu ceremonia:</p>
<div class="grid cols-3">
<div class="card"><h3>1 · En público</h3><p>Anuncia el medallón en clase o en el foro de la plataforma de UNIR en cuanto el recluta supera el reto. El refuerzo funciona cuando se ve.</p></div>
<div class="card"><h3>2 · Con su frase</h3><p>Nombra el logro con la frase del personaje («una imagen no tiene que ser perfecta, tiene que llegar a tiempo»). Pulsa cualquier insignia en la sala de recursos: la frase está en su ficha.</p></div>
<div class="card"><h3>3 · Y recuérdales registrarla</h3><p>El estudiante pulsa «Lo he hecho» en el reto, desde su Nave, y el tablero se actualiza al momento. Invítales a mirarlo: una obra que no se documenta, no existe.</p></div>
</div>
</div></section>

<section id="alumnado"><div class="wrap">
<div class="eyebrow amber">Cómo funciona para tu alumnado</div><h2>Así registran los estudiantes</h2>
<div class="grid cols-3">
<div class="card"><h3>1 · Su alistamiento</h3><p>Se hace <b>una sola vez</b>, con su cuenta de Google: nombre real, alias, Comandante, personaje y el enlace de su ePortfolio. A partir de ahí no vuelven a rellenar nada — marcan cada reto desde <a href="recluta.html">su Nave</a>.</p></div>
<div class="card"><h3>2 · Todo se calcula solo</h3><p>Los xp, las insignias, el planeta actual y el <b>avatar con rango</b> aparecen en el <a href="#tablero">tablero del grupo</a> al momento. Las insignias de hito (Tripulación Cero, La Liberación) se otorgan solas. Donde hay algo que entregar, el reto pide el <b>enlace</b> de la evidencia (y tú lo ves en «Reclutas»), y si alguien registra muchos de golpe (" + str(AVISO_RETOS_DIA) + " o más en un día), NEBULA te avisa.</p></div>
<div class="card"><h3>3 · Dónde lo ven</h3><p>En la <a href="recluta.html?per=demo-stargate&amp;demo=1"><b>Nave del Recluta</b></a> (el hub del alumnado, con su ficha, la orden semanal y las recompensas) y en el tablero, que se incrusta en el Genially del PER (o se comparte por enlace/QR desde el <a href="embed.html">generador de embeds</a>). Enséñalos en clase al entregar insignias.</p></div>
</div>
</div></section>

<section id="profe-herramientas"><div class="wrap">
<div class="eyebrow">También desde tu puesto</div><h2>Lo que usas cada semana</h2>
<div class="grid cols-2">
<div class="card"><h3><img class=ico src=assets/img/iconos/p/envivo.png alt> El aula, dentro de tu Genially</h3><p>Tu puesto de mando <b>sin salir de la presentación</b>: tocas <b>llamada a filas</b> y ves quién ficha en directo, miras a quién felicitar por lo que ha hecho esta semana y a quién dar la bienvenida, consultas el ranking y, con Mando manual, repartes premios a mano — experiencia, créditos o una carta de regalo, incluso eligiendo a alguien al azar. Ábrelo con el botón <b>«3 · El aula»</b> del Puente de <a href="consola.html">tu Nave</a>, o ábrelo desde el <b>Genially de clase</b> que te da tu referente: pide tu cuenta y te pregunta el grupo.</p>
<p class="small muted"><img class=ico src=assets/img/iconos/p/aviso.png alt> Ese enlace <b>no lleva el grupo dentro</b>: se deduce de tu cuenta. Se monta una vez en todos tus Geniallys y no se toca más, ni al crear un grupo nuevo ni el curso que viene.</p></div>
<div class="card"><h3><img class=ico src=assets/img/iconos/p/clase.png alt> Llamada a filas</h3><p>El pase de lista. Lo tocas tú —y solo tú: quien no sea Comandante recibe un aviso que se lo explica— y se abre el fichaje <b>solo para tu escuadrón</b>, los minutos que elijas. En la Nave de tu gente aparece el botón <b><img class=ico src=assets/img/iconos/p/gente.png alt> Presente</b> con su cuenta atrás, y al pulsarlo cobran. <a href="llamada.html">llamada.html</a>, también universal.</p>
<p class="small muted">No hay palabra que dictar: lo que no se puede adivinar es <b>cuándo</b> la vas a tocar.</p></div>
<div class="card"><h3><img class=ico src=assets/img/iconos/p/ticket.png alt> Ticket de salida «Contacta con NEBULA»</h3><p>El alumnado valora la clase y deja dudas <b>sin su nombre</b> (presentación / tema / actividad / repaso, indicando quién imparte). Tú lo explotas en el <a href="tickets.html">panel visual de tickets</a>: valoraciones 1–5 por sección y dudas que puedes marcar como resueltas cuando las trates en clase.</p></div>
<div class="card"><h3><img class=ico src=assets/img/iconos/p/premios.png alt> El Mercado Estelar</h3><p>Los xp no se gastan nunca: lo que se canjea son los <b>créditos ◈</b>, en el Mercado de la Nave, sin formularios (sobres de cromos, héroes, adornos…). Las recompensas que tocan la <b>nota</b> no se conceden solas: esperan en la <b>Cola de nota</b> de tu grupo (<a href="consola.html">tu Nave</a> → Reclutas, que brilla cuando hay alguna) hasta que las apruebas.</p></div>
</div>
</div></section>

<section id="roles"><div class="wrap">
<div class="eyebrow teal">Dos papeles, un sistema</div><h2>¿Quién hace qué?</h2>
<div class="grid cols-2">
<div class="card"><h3><img class=ico src=assets/img/iconos/p/envivo.png alt> Profesorado referente <span class="pill">gestiona el PER</span></h3>
<p><b>Crea el grupo</b> desde <a href="gestion.html">Gestionar grupos</a> → «+ Crear un grupo» (con la fecha de la semana 1, que marca el ritmo de todo el sistema), <b>pone el equipo docente</b> —quien esté en esa lista entra con su propia cuenta, sin PIN que repartir—, <b>monta y actualiza el Genially del grupo</b> y lleva desde ahí lo que se hace una o dos veces por curso: el equipo, los escuadrones, los traspasos de alumnado, los ajustes, el calendario y el cierre del curso. El día a día, en <a href="consola.html">su Nave</a>, como cualquier docente. La chuleta completa está en <a href="pasos.html?camino=referente">Cómo se hace</a>.</p></div>
<div class="card"><h3><img class=ico src=assets/img/iconos/p/medalla.png alt> Profesorado que imparte <span class="pill">dinamiza el aula</span></h3>
<p>No toca ninguna hoja: sigue la <a href="cronologia.html">cronología</a>, publica el mensaje de la semana en el foro de la plataforma de UNIR, entrega las insignias <b>con ceremonia</b> y usa <a href="consola.html">su Nave</a> (proyectar la clase, la llamada a filas, el aula, su gente) y los <a href="tickets.html">tickets</a>, todo con su propia cuenta de Google. Si quiere un <b>panel de control Genially propio</b>, lo pega él mismo en su Nave → <b>Tu panel de control</b> (con Mando manual).</p></div>
</div>
<p class="small muted" style="margin-top:10px">En la mayoría de los PER el referente <b>también imparte</b>: entonces te tocan las dos columnas. El botón <b>▶ Visita guiada</b> de arriba te lo enseña, y en tu Nave el Capitán te explica cada botón la primera vez.</p>
</div></section>

<section id="orden"><div class="wrap">
<div class="eyebrow amber">Calendario de entrega</div><h2>Qué insignia toca cada semana</h2>
<div class="tablewrap"><table><thead><tr><th>Sem</th><th>Tema</th><th>Se entregan</th></tr></thead><tbody>{orden_html}</tbody></table></div>
<p class="lead" style="margin-top:10px">Las de <b>personaje</b> (P) llegan con el relámpago de cada tema; las de <b>reto</b> (R) con el reto principal; las <b>especiales</b> y de <b>hito</b> en sus momentos (reclutamiento, Act. 1, Act. 2, Cero completa, Liberación).</p>
</div></section>

<section id="tablero"><div class="wrap">
<div class="eyebrow">Tablero en vivo</div><h2>Ranking e insignias de cada PER</h2>
<p class="lead">Se alimenta solo de lo que registra cada recluta en su Nave. Para <b>proyectarlo</b> en clase: tu Nave → <b>Rankings</b> o, con Mando manual, <b>Enlaces</b> → «El tablero, para proyectar». Tu alumnado lo ve en su Nave, pestaña <b>Rankings</b>.</p>
<div id="tablero-app"></div>
<script>window.SG_TABLERO_API="{TABLERO_API}";window.SG_BADGE_NAMES={json.dumps(BADGE_NAME, ensure_ascii=False)};window.SG_CROMOS={json.dumps([list(c) for c in CROMOS], ensure_ascii=False)};</script>
<script src="assets/js/tablero.js" defer></script>
</div></section>

<section id="instalacion"><div class="wrap">
<div class="eyebrow amber">Cómo funciona por dentro · para el profesorado referente</div><h2>El sistema de autoregistro</h2>
<div class="grid cols-3">
<div class="card"><h3>1 · El alumno registra</h3><p>Sin formularios. Cada estudiante se alista <b>una vez</b> con su cuenta de Google —nombre real, alias, Comandante y personaje— y a partir de ahí todo lo hace desde <a href="recluta.html">su Nave</a>: ve los retos de la semana con su paso a paso, pulsa <b>«Lo he hecho»</b> y los puntos suben en el momento. El <b>ticket de salida «Contacta con NEBULA»</b> sigue siendo anónimo y aparte, y el <b>canje</b> ocurre dentro de la Nave: los créditos se descuentan solos y a ti solo te llega lo que tiene que aprobar una persona.</p>
</div>
<div class="card"><h3>2 · Nadie hace nada</h3><p>Los xp, los créditos, las insignias, el planeta actual y el nivel los calcula el sistema con cada reto que se marca, y el tablero cambia al momento. Las insignias de hito <b>Tripulación Cero</b> y <b>La Liberación</b> se otorgan solas. Si hay un registro falso, el docente lo anula desde <a href="consola.html">su Nave</a> → Reclutas (pulsa la fila, con Mando manual) y se descuenta lo que dio, con su asiento en el libro. Todo queda guardado para análisis e investigación.</p>
<p class="small muted">Hasta septiembre de 2026 esto vivía en una hoja de cálculo con formularios: está contado en <a href="legacy.html">el archivo</a>.</p></div>
<div class="card"><h3>3 · Un grupo nuevo, un minuto</h3><p>Antes, dos minutos en padlet.com: crea el <b>padlet del grupo</b> en formato <b>«Muro con secciones»</b> con cuatro secciones — <b>Preséntate · La chispa · Ensaya jugando · Mi insignia</b> — y deja que los visitantes escriban. Después, en <b>Gestionar grupos</b> → <a href="crear.html">«+ Crear un grupo»</a> (con tu cuenta de Google): nombre, tipo REGULAR/PUA, primer día de la semana 1, el <b>equipo docente por su correo</b> y el enlace del padlet. Sale un <b>código de clase</b>, y «Copiar invitación» lo convierte en un mensaje listo para el foro de la plataforma de UNIR.</p></div>
</div>
<h3 style="margin-top:1.6em">Avatares</h3>
<div><p class="lead">Cada recluta elige su personaje al alistarse: uno de los <b>siete</b>, en versión ella/él. Cada personaje tiene <b>cinco versiones de arte</b> — Recluta → Cadete → Oficial → Comandante → <b>Leyenda</b> — que se <b>desbloquean por nivel</b> (3, 5, 8 y 10; ver <a href="#economia">la tabla de niveles</a>). Al desbloquear una nueva se pone sola, pero desde ese momento son <b>skins</b>: el recluta elige cuál lleva desde su Nave, cuando quiera y gratis.</p><img src="assets/img/avatares/lamina_personajes.jpg" alt="Personajes que evolucionan" style="border-radius:14px;border:1px solid var(--line);margin-bottom:12px">
<div class="official" style="display:block"><img class=ico src=assets/img/iconos/p/escudo.png alt> <b>El vestuario de héroes.</b> Además de las skins, hay <b>héroes de la Rebelión</b>: figuras únicas que salen <b>al azar</b> con la recompensa del mismo nombre (60 ◈, desde la semana {_SEM_HEROE}) y que se <b>acumulan</b>. Se ponen y se quitan gratis desde la Nave. Los que aún no tienes salen en <b>sombra</b>, y los <b>LEGENDARIOS</b> no se dejan ver hasta que caen. Poner tu propia imagen y comprar un personaje suelto <b>se han retirado</b>: el vestuario los sustituye.</div></div>
</div>
<h3 id="economia" style="margin-top:1.6em">Dos marcadores: xp y créditos ◈</h3>
<p class="lead">Es la decisión de diseño más importante del sistema, y de paso el ejemplo vivo de una
distinción que el alumnado va a estudiar en el <b>Tema 7</b>: <b>puntos de progreso</b> y <b>moneda
canjeable</b> no son lo mismo y no deben compartir marcador.</p>
<div class="grid cols-2">
<div class="card"><h3><img class=ico src=assets/img/iconos/p/estrella.png alt> Los xp — el viaje</h3><p class="small"><b>Solo suben. No se gastan nunca.</b>
Miden lo que el recluta ha recorrido: marcan su <b>nivel</b> (del 1 al 10), su puesto en el ranking y hacen
<b>evolucionar a su personaje</b>. Comprar cromos no le baja de nivel: lo que ha aprendido no se devuelve.</p>
<p class="small">Reclutamiento {_ECO["xp"]["alta"]} · {XP_LINEA}. Viaje completo = <b>{_mil(XP_VIAJE["REGULAR"])} xp</b> (PUA: un reto por semana, los de su programación,
{_mil(XP_VIAJE["PUA"])} xp). Los xp <b>no son nota</b>.</p></div>
<div class="card"><h3>◈ Los créditos — el bolsillo</h3><p class="small"><b>Es lo único que se descuenta.</b>
Se ganan con el mismo trabajo que da xp, pero en otra escala, y se gastan en el canje. Cuando un recluta
compra un sobre de cromos pierde créditos, no progreso.</p>
<p class="small">Reclutamiento {_ECO["cr"]["alta"]} ◈ · {CR_LINEA} (en PUA no hay simulacro ni batalla final).
Un viaje completo da <b>{CRED_VIAJE["REGULAR"]} ◈</b> (PUA: {CRED_VIAJE["PUA"]} ◈). Todo lo cosmético del catálogo
cuesta {COSMETICO} ◈: <b>hay que elegir</b>, y esa elección es la mitad de la gracia.</p></div>
</div>
<h4 style="margin-top:1.4em">Los 10 niveles (y cuándo evoluciona el personaje)</h4>
<p class="lead">El personaje tiene <b>cinco versiones de arte</b> y cambia al entrar en los niveles 3, 5, 8 y 10.
En PUA los umbrales se escalan solos, para que el camino se sienta igual de largo.</p>
<div class="tablewrap"><table><thead><tr><th>Nivel</th><th>xp (REGULAR)</th><th>xp (PUA)</th><th>Título</th><th>Personaje</th></tr></thead><tbody>
{niveles_html}
</tbody></table></div>
<h4 style="margin-top:1.4em">Las recompensas y cuándo se desbloquean</h4>
<p class="lead">Todas se pagan en <b>créditos ◈</b>. La semana indicada es la de un PER REGULAR de 15 semanas;
en PUA se escala sola. Las automáticas se aplican en el momento de canjear en la Nave; las de nota esperan en
la <b>Cola de nota</b> hasta que el docente las aprueba.</p>
<div class="tablewrap"><table><thead><tr><th>Recompensa</th><th>Coste</th><th>Desde</th><th>Cómo se aplica</th></tr></thead><tbody>
{recompensas_html}
</tbody></table></div>
<p class="small muted" style="margin-top:8px">Además, sin canje: la <b>corona semanal</b> <img class=ico src=assets/img/iconos/p/corona.png alt> aparece sola en el tablero junto al recluta que más xp ganó en los últimos 7 días.</p>
<p class="small muted">Las cosméticas se aplican solas (el avatar cambia en el tablero al instante). Las de nota quedan <b>pendientes</b> en la Cola de nota hasta que el docente las aprueba, y los créditos no se mueven hasta entonces. En PUA las semanas se escalan solas. En la Nave, las que aún no tocan aparecen como «recompensa clasificada».</p>
<p class="small muted" style="margin-top:18px">¿Buscas cómo se instalaba el sistema antiguo, con la hoja de cálculo y los formularios? Está en <a href="legacy.html">el archivo</a>.</p>
</div></section>
''' + FOOT

# ================= DATOS DE LOS MODALES (insignias) =================
# tipo · como (cómo se consigue) · cuando · tarea (qué hay que hacer)
BADGE_INFO = {
 # Personajes de la Tripulación Cero (el relámpago de cada tema; 23-sep)
 "P1_bran":{"nombre":"Bran Okafor · El Forjador","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 1: «Del boceto a la forja» (en clase).","cuando":"Tema 1 · Planeta Fôrge","tarea":"Publica en el foro de la plataforma de UNIR un borrador en bruto de algo que estés creando y una frase sobre qué te daba reparo enseñarlo sin pulir. No se corrige: el único criterio es compartirlo antes de terminarlo. Al hacerlo se recupera el fragmento de Bran."},
 "P2_tomas":{"nombre":"Tomás Reyer · El Cronista","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 2: «El vídeo que pregunta» (en clase).","cuando":"Tema 2 · Planeta Ecos","tarea":"Graba un clip corto (máx. 60 s) explicando un concepto como si se lo contaras a un alumno que hoy no vino a clase. Debe entenderse solo, sin ti delante."},
 "P3_sylla":{"nombre":"Sylla Bren · La Rastreadora","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 3: «Dos senderos» (en clase).","cuando":"Tema 3 · Planeta Sendara","tarea":"Toma un objetivo de aprendizaje y describe dos rutas completamente distintas para alcanzarlo, pensadas para dos alumnos diferentes. Que las dos lleguen a la misma cima."},
 "P4_amara":{"nombre":"Amara Sol · La Operadora","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 4: «Abre el canal» (en clase).","cuando":"Tema 4 · Planeta Reliae","tarea":"Publica en tus redes una reflexión o un recurso del curso con el hashtag #mutecdstargate, en abierto. A tiempo por encima de perfecto: se publica hoy, se pule mañana.","cita":"Llegué tarde por querer llegar perfecta. Nunca más."},
 "P5_vera":{"nombre":"Vera Khal · La Médica","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 5: «Mide con método» (en clase).","cuando":"Tema 5 · Planeta Umbral","tarea":"Define un indicador observable que vayas a seguir de verdad del aprendizaje de tus alumnos, acompañado de la pregunta que lo convierte en cuidado: «¿qué haré mañana mejor que hoy?»."},
 "P6_joran":{"nombre":"Joran Pike · El Ingeniero-jugador","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 6: «Encuentra el juego» (en clase).","cuando":"Tema 6 · Planeta Ludo","tarea":"Enfréntate a RUTA AZUL, el simulador de entrenamiento de Joran, desde el botón del reto en tu Nave: preguntas de los temas 1 al 5, con imágenes y esquemas. Aciertas y golpeas; fallas y pierdes tiempo, no escudo. Se registra solo al ganar, y el simulador se queda en tu Nave para repasar cuando quieras. Si pierdes, cada derrota lo cansa: la próxima vez ataca más despacio.","cita":"Esta ya la hemos ganado cien veces. Ruta azul."},
 "P7_mara":{"nombre":"Mara Voss · El Mando","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 7: «Un porqué» (en clase).","cuando":"Tema 7 · Planeta Vínculo","tarea":"Toma una tarea rutinaria y escribe el «porqué» / la narrativa que la convierte en una causa. Diseña una insignia con sentido: memoria de un acto significativo, no premio por obedecer."},
 "P8_noa":{"nombre":"Noa Lieth · La Arquitecta de capas","tipo":"Insignia de personaje","como":"Completando el relámpago del Tema 8: «El QR» (en clase).","cuando":"Tema 8 · Planeta Liminar","tarea":"Describe una «capa» sobre tu aula real: cómo sería si aprendiera a hablar de sí misma. Y elige un compromiso concreto que te llevas de todo el viaje. Con esto la Tripulación Cero queda completa."},
 # Especiales
 "E1_nebula":{"nombre":"NEBULA · La Bitácora viva","tipo":"Insignia de personaje (especial)","como":"Completando el reto «Preséntate a tu tripulación»: un vídeo de 60 segundos en el padlet de la clase.","cuando":"Semana 1","tarea":"NEBULA es la IA de la nave y tu narradora constante. Te da su insignia cuando compartes tu cara con la tripulación: preséntate en un vídeo de un minuto y publícalo en el padlet. Lo que se comparte no se apaga."},
 "E2_capitan":{"nombre":"El Capitán · El Mando de la misión","tipo":"Insignia de personaje (especial)","como":"Se obtiene al presentar la Actividad 1.","cuando":"Temas 1–2","tarea":"El Capitán de la Nave es el veterano al mando de La Constancia, el que da las órdenes de cada misión en los vídeos. Su insignia reconoce que has asumido tu primera misión mayor: la actividad didáctica con imagen de IA."},
 "E3_vaeon":{"nombre":"General Vaeon · Señor de la Estática","tipo":"Insignia de villano","como":"Saliendo del Escape UNI, el reto secreto (S7): el botón del final del escape registra el reto. Su puerta está en la Nave, y también escondida en la presentación del planeta Vínculo.","cuando":"Tema 7 · Vínculo","tarea":"Vaeon es el antagonista: personifica los errores del diseño educativo (contenido que no se entiende, recursos que no llegan, saber no compartido). Su insignia no se anuncia: se encuentra. Coleccionar su carta es el trofeo de haber entendido al enemigo."},
 # Retos (el reto principal de cada tema; 23-sep)
 "R1_la-chispa":{"nombre":"La chispa","tipo":"Insignia de reto","como":"Completando el relámpago del Tema 1: «Del boceto a la forja» (con la de Bran).","cuando":"Tema 1 · Fôrge","tarea":"Genera con una IA una imagen con finalidad didáctica: prompt estructurado (contexto + tipo de imagen + finalidad), al menos una iteración, selección final con tu criterio docente y evidencia del proceso. Es el núcleo de la Actividad 1."},
 "R2_el-eco-que-ensena":{"nombre":"El eco que enseña","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 2.","cuando":"Tema 2 · Ecos","tarea":"Graba tu videotutorial (guion, grabación y edición) sobre un procedimiento de tu área, que se entienda sin ti delante, y llévalo a tu Bitácora."},
 "R3_la-matriz":{"nombre":"El itinerario","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 3.","cuando":"Tema 3 · Sendara","tarea":"Construye la matriz de programación 8×6 (8 inteligencias múltiples × 6 niveles de Bloom = 48 casillas) y rellena al menos 6 cruces variados, con una actividad en cada uno. Es el núcleo de planificación de la Actividad 2."},
 "R4_entorno-de-aula":{"nombre":"El entorno de aula","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 4.","cuando":"Tema 4 · Reliae","tarea":"Monta un espacio digital de aula organizado (tipo Classroom, Sites, Moodle…) donde compartas materiales y puedas dar feedback y comunicarte en diferido y en directo. Deja enlace/captura + reflexión en la Bitácora."},
 "R5_bitacora-medida":{"nombre":"La Bitácora medida","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 5.","cuando":"Tema 5 · Umbral","tarea":"Diseña una rúbrica digital sencilla y estructura formalmente tu ePortfolio (una sección por evidencia, con el patrón evidencia → contexto → reflexión → autoevaluación). Esta semana además se cierra la Actividad 1."},
 "R6_el-juego":{"nombre":"El juego","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 6.","cuando":"Tema 6 · Ludo","tarea":"Adapta o crea un juego digital educativo para un objetivo concreto de tu aula. En Aprendizaje Basado en el Juego el juego ES la actividad: cada mecánica debe servir a un aprendizaje. Sube el juego + reflexión."},
 "R7_microgamificacion":{"nombre":"La microgamificación","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 7.","cuando":"Tema 7 · Vínculo","tarea":"Diseña una microgamificación de calidad: un toque de juego sobre una tarea que NO es un juego (una insignia, una barra de progreso, un tablero, un reto con narrativa). Aquí no se juega: se toman elementos del juego para enganchar."},
 "R8_ultimo-umbral":{"nombre":"El último umbral","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 8.","cuando":"Tema 8 · Liminar","tarea":"Crea una experiencia de Realidad Aumentada o Virtual para tu materia y termina y publica la Bitácora (paisaje como imagen interactiva + las 5 páginas completas + enlace único). Resuelve la Actividad 2."},
 # Hitos
 "H1_reclutamiento":{"nombre":"Reclutamiento","tipo":"Insignia de hito","como":"Se entrega en la primera sesión, cuando el recluta se presenta ante el mando.","cuando":"Semana 1","tarea":"Aceptas la misión: te alistas en el equipo de rescate de STARGATE y abres tu Bitácora Estelar."},
 "H2_primera-forja":{"nombre":"Primera Forja","tipo":"Insignia de hito","como":"Se entrega con la Actividad 1.","cuando":"Temas 1–2","tarea":"Tu primera obra queda registrada en la Bitácora: la actividad didáctica creada a partir de una imagen con IA."},
 "H3_cartografo":{"nombre":"Cartógrafo","tipo":"Insignia de hito","como":"Se entrega con la Actividad 2.","cuando":"Tema 3 (se resuelve en el 8)","tarea":"Dibujas un territorio, no un camino: entregas el paisaje de aprendizaje con su matriz de programación."},
 "H4_tripulacion-cero":{"nombre":"Tripulación Cero","tipo":"Insignia de hito","como":"Se otorga sola al desbloquear a los 8 personajes de la Cero.","cuando":"A lo largo del viaje","tarea":"Recuperas a Bran, Tomás, Sylla, Amara, Vera, Joran, Mara y Noa. NEBULA vuelve a estar completa."},
 "H5_la-liberacion":{"nombre":"La Liberación","tipo":"Insignia de hito","como":"Se otorga sola al completar y publicar la Bitácora.","cuando":"Repaso final","tarea":"Una Bitácora abierta, copiada y compartida no se puede apagar: la Estática retrocede y la puerta a la Tierra se abre. Tu ePortfolio es el camino a casa."},
 # 🔴 1-oct · las tres que entraron el 23-sep (27 retos → 20) se ganaban pero no tenían ficha: la Nave no las explicaba y el
 # motor sembraba en GamificaPro la misión B1 y el simulacro sin descripción y la campaña «H6_mano-rapida» con su clave por título.
 # La «tarea» de R0 la pone el bucle de abajo (el enunciado de B1).
 "R0_bitacora-en-marcha":{"nombre":"La Bitácora en marcha","tipo":"Insignia de reto","como":"Completando el reto principal del Tema 1.","cuando":"Tema 1 · Fôrge","tarea":""},
 "H6_mano-rapida":{"nombre":"Mano rápida","tipo":"Insignia de hito","como":"Se otorga sola al completar cinco de los ocho relámpagos de los planetas (del Tema 1 al 8).","cuando":"A lo largo del viaje","tarea":"Los relámpagos se hacen en clase, en quince minutos. Cinco de los ocho bastan: quien no pudo venir a una clase hace el suyo esa misma semana."},
 "H7_listo-para-la-batalla":{"nombre":"Listo para la batalla","tipo":"Insignia de hito","como":"Completando el reto «El simulacro del examen» (en PUA no existe).","cuando":"Clase de repaso (la última semana)","tarea":"Noventa minutos de reloj para resolver un caso como el del examen: una plataforma con su portada, su logo, dos módulos y tres productos digitales, y la lista de comprobación repasada delante de todos."},
}
# 🔴 15-sep · «QUÉ HAY QUE HACER» DE LAS INSIGNIAS DE RETO = EL ENUNCIADO DEL RETO. Estaba escrito a mano aquí, una
# segunda copia de cada reto, y ya discrepaba (la de Vera pedía «un indicador observable» cuando el reto pedía otra cosa).
# Ahora sale del documento maestro (o de AYUDA_RETOS para los que no están en él): un dato, un sitio.
try:
    _catB = json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))
    for _rB in _catB.get("retos", {}).get("REGULAR", []):
        _mB = _reS.search(r"«([^»]+)»", _rB.get("titulo", ""))
        _tB = AYUDA_RETOS.get(_rB["id"]) or (_AYUDA_DOC.get(_mB.group(1)) if _mB else "")
        for _kB in _rB.get("insignias", []):
            if _tB and _kB in BADGE_INFO and _kB[0] in "PR": BADGE_INFO[_kB]["tarea"] = _tB
except Exception as _eB:
    print("🔴 las fichas de insignia no se han podido poner al día:", _eB)
# Frase del personaje (se muestra en el modal de las insignias de personaje)
CITAS = {
 "P1_bran":"Copiadlo. Copiadlo todos.",
 "P2_tomas":"Si ves esto, es que hoy no llegué a contártelo yo.",
 "P3_sylla":"Mi hermano no se perdió. Lo perdió el mapa.",
 "P4_amara":"Llegué tarde por querer llegar perfecta. Nunca más.",
 "P5_vera":"Medir es mirar con método a alguien que te importa.",
 "P6_joran":"Esta ya la hemos ganado cien veces. Ruta azul.",
 "P7_mara":"Una orden mueve cuerpos. Un porqué mueve personas.",
 "P8_noa":"Que conste que nadie nos obligó. Elegimos.",
 "E1_nebula":"Lo que se comparte no se apaga.",
 "E2_capitan":"Una obra que no se documenta, no existe.",
 "E3_vaeon":"Si recordar duele, olvidar es misericordia.",
}
# 🔴 24-sep · LA PRESENTACIÓN PARA LOS COMANDANTES (prestreno.js): todo lo que enseña sale de aquí, calculado de los datos de
# siempre (un dato, un sitio): cuántos vídeos, héroes, cartas e insignias hay, los precios del Mercado, el Arsenal, el sorteo
# y el reto de muestra (L1, con su enunciado del documento maestro y su ejemplo).
def _presenta():
    import glob as _g
    rec = {r[0]: r for r in RECOMPENSAS}
    notas = [(r[0], r[1]) for r in RECOMPENSAS if len(r) > 5 and r[5] == "nota"]
    kit = os.path.join(HERE, "..", "KIT_STARGATE", "fondos")
    fondos = len(_g.glob(os.path.join(kit, "T*", "*.jpg"))) or 48
    sor = SORTEOS[0] if SORTEOS else None
    ej = EJEMPLOS_RETOS.get("L1", {})
    import re as _r3
    _d = os.path.join(HERE, "assets/img/avatares/comandantes/retrato")   # (el mismo criterio que _comandantes_genericos, que va más abajo)
    cmds = sorted([f[:-4] for f in os.listdir(_d) if _r3.match(r"^c\d+\.jpg$", f)], key=lambda k: int(k[1:]))
    return {
        "comandantes": cmds,
        "heroes": [[h[0], h[1], h[2]] for h in HEROES],
        "cifras": {"videos": len(V), "fondos": fondos, "heroes": len(HEROES), "cartas": len(CROMOS),
                   "insignias": len(NAVE_BADGES), "comandantes": len(cmds), "ejemplos": len(EJEMPLOS_RETOS)},
        "precios": {"sobre": (rec.get("Sobre de cromos") or [0, 0])[1], "capsula": (rec.get("Cápsula de rescate") or [0, 0])[1],
                    "nota": notas},
        "arsenal": SEMANA_ARSENAL,
        "sorteo": {"premio": (sor[1] if sor else ""), "semana": SEMANAS_PER["REGULAR"] + SEMANAS_CANJE_EXTRA},
        "reto": {"id": "L1", "nombre": "Del boceto a la forja", "ayuda": _AYUDA_NAVE.get("L1", "") or AYUDA_RETOS.get("L1", ""), "xp": 100,
                 "creditos": CREDITOS.get("relampago", 0), "insignias": ["P1_bran", "R1_la-chispa"], "ejemplo": ej.get("imagen", "")},
        "retos": _retos_presenta(),
    }
def _retos_presenta():
    """24-sep · Norberto: «para referentes deben estar todos los retos explicados uno a uno por tema». Cada reto del catálogo
    con lo que hay que hacer (el documento maestro, `_AYUDA_NAVE`), su semana, dónde se hace, su premio y a quién recupera.
    Los créditos, con el mismo criterio que `creditosDe` de motor/paquete.js."""
    import re
    cat = json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))
    C, sem = cat["creditos"], _sem_de_reto(RETOS_REGULAR)
    def creditos(i):
        if i == "XS": return C["simulacro"]
        return {"X": C["actividad"], "L": C["relampago"], "B": C["retoB"]}.get(i[0], C["retoA"])
    def clase(i):
        return {"L": "relampago", "B": "principal", "X": "actividad", "S": "secreto"}.get(i[0], "extra") if i != "XS" else "simulacro"
    out = []
    for x in cat["retos"]["REGULAR"]:
        i, t = x["id"], x["titulo"]
        m = re.search(r"«([^»]+)»", t); nombre = m.group(1) if m else re.sub(r"\s*\([^)]*\)\s*$", "", t).strip()
        m2 = re.search(r"\(([^)]*)\)\s*$", t); sub = m2.group(1) if m2 else ""
        tri = [v[0] for k, v in TRIPULANTES.items() if k.startswith("P" + i[1:] + "_")] if clase(i) == "relampago" and i != "L0" else []
        out.append({"id": i, "clase": clase(i), "nombre": nombre, "sub": "" if sub.lower().startswith("recupera") else sub,
                    "tema": x.get("tema") or 0, "semana": sem.get(i) or 0, "xp": x.get("xp") or 0, "creditos": creditos(i),
                    "insignias": x.get("insignias") or [], "tripulante": tri[0] if tri else "",
                    "ayuda": _AYUDA_NAVE.get(i, "") or AYUDA_RETOS.get(i, "")})
    return out
# 24-sep · la página del tripulante en la sesión: quién es, su historia, su lección, su cita y su carta
_TRIPUL_JSON = json.dumps({k: {"nombre": v[0], "rol": v[1], "historia": v[2], "leccion": v[3], "cita": CITAS.get(k, ""),
                              "carta": "assets/img/tarjetas/" + k + "_carta.webp"} for k, v in TRIPULANTES.items()}, ensure_ascii=False)
# Enlace a la actividad mayor / ePortfolio del que forma parte el reto
# 23-oct · a la guía del recluta, no a actividades.html (zona del profesorado: al recluta no le abre)
LINKS = {
 "R1_la-chispa":{"text":"Actividad 1 — imagen con IA","href":"guia-recluta.html#docs"},
 "R2_el-eco-que-ensena":{"text":"el ePortfolio (reto videotutorial)","href":"guia-recluta.html#bitacora"},
 "R3_la-matriz":{"text":"Actividad 2 — paisaje de aprendizaje","href":"guia-recluta.html#docs"},
 "R4_entorno-de-aula":{"text":"el ePortfolio (tu aula virtual)","href":"guia-recluta.html#bitacora"},
 "R5_bitacora-medida":{"text":"el ePortfolio (tu web de recursos) y la Actividad 1","href":"guia-recluta.html#bitacora"},
 "R6_el-juego":{"text":"el ePortfolio (reto juego digital)","href":"guia-recluta.html#bitacora"},
 "R7_microgamificacion":{"text":"el ePortfolio (reto microgamificación)","href":"guia-recluta.html#bitacora"},
 "R8_ultimo-umbral":{"text":"la Actividad 2 y la Bitácora","href":"guia-recluta.html#docs"},
 "H2_primera-forja":{"text":"Actividad 1","href":"guia-recluta.html#docs"},
 "H3_cartografo":{"text":"Actividad 2","href":"guia-recluta.html#docs"},
}
for _k,_v in CITAS.items(): BADGE_INFO[_k]["cita"]=_v
for _k,_v in LINKS.items(): BADGE_INFO[_k]["link"]=_v

CARD_TITLES = {k: (BADGE_INFO[k]["nombre"] if k in BADGE_INFO else CROMO_TITULO[k]) for k in CARDS}


JS_TEMPLATE = r"""// STARGATE — modales, vídeos y utilidades (autogenerado por _build_site.py)
(function(){
  var BADGE=__BADGE__, CARDT=__CARDS__;
  // v3.60 · la ficha completa de cada insignia (nombre, cómo se gana, la cita) vivía encerrada
  // en este modal. La sala de sesión la necesita para proyectarla en clase, y copiarla habría
  // sido tener el mismo dato en dos sitios: se expone y punto.
  window.SG = window.SG || {}; window.SG.BADGE = BADGE; window.SG.CARDT = CARDT;

  /**
   * 🔴 20-sep · EN QUÉ SEMANA SE MIRA LA NAVE ESCUELA. El grupo para que el profesorado trastee lleva el curso
   * entero sembrado y se puede ver en cualquiera de sus semanas. La elegida vive en el NAVEGADOR de quien mira,
   * no en el grupo: explorar no escribe nada y dos personas pueden estar en semanas distintas a la vez.
   *
   * Se lee aquí, lo primero de todo, porque `motor/tablero.js` la consulta al calcular «hoy» y el tablero se
   * arma en cuanto llegan los datos. De la dirección (`?semana=5`, que se puede pegar en un mensaje) o de la
   * última que se eligió. A un grupo normal no le afecta: el tablero solo la mira si el grupo es escuela.
   */
  try {
    var _qs = location.search.match(/[?&]semana=(\d{1,2})/);
    var _sem = _qs ? Number(_qs[1]) : Number(localStorage.getItem('sgSemanaEscuela') || 0);
    if (_sem > 0 && _sem <= 20) {
      window.SG_SEMANA_ESCUELA = _sem;
      if (_qs) localStorage.setItem('sgSemanaEscuela', String(_sem));
    }
  } catch (e) {}

  /**
   * ENCENDER LO QUE SOLO VE EL PROFE REFERENTE.
   *
   * 🔴 Las entradas `solo-referente` del menú nacen OCULTAS en el HTML, y es deliberado: esta web
   * es estática y no sabe quién mira, así que si nacieran visibles habría un parpadeo en el que
   * cualquier docente vería «Gestionar grupos» antes de que se escondiera. Esconder después de enseñar
   * es peor que no esconder: ya lo ha visto y ya sabe que existe.
   *
   * Vive aquí —y no en `puerta.js`— porque el menú es el mismo en TODAS las páginas y la puerta solo
   * se carga en diez. Sin esto, en la consola y en crear el botón no aparecía nunca.
   *
   * Se escucha `sg:rol` porque el menú se pinta mucho antes de que el servidor diga quién eres: sin
   * el aviso, el referente no veía el botón hasta recargar — y nadie recarga para ver si aparece
   * algo que no sabe que existe.
   */
  /**
   * 15-sep · EL «MODO DOCENTE» DEL REFERENTE. Norberto: «que cuando un profe referente inicie sesión tenga la opción
   * de simplificar su panel a modo profe raso: un botón en la parte superior que le oculte las opciones propias de
   * referente (así evitamos distractores, o cuando está en clase en directo ve lo mismo que un profe)». Se guarda en
   * este navegador (sgModoDocente) y avisa con `sg:modo` a quien pinte cosas de referente (la consola).
   */
  function modoDocente(){ try{ return localStorage.getItem('sgModoDocente')==='1'; }catch(e){ return false; } }
  window.SG_MODO_DOCENTE = modoDocente;
  function encenderSegunRol(){
    var ref=false; try{ ref = localStorage.getItem('sgEsReferente')==='1'; }catch(e){}
    var md = ref && modoDocente();
    Array.prototype.forEach.call(document.querySelectorAll('.lnk.solo-referente'),function(a){ a.hidden = !ref || md; });
    // 23-sep · el pie: la guía del profesorado solo al docente; la del recluta, a quien haya entrado (alumno o docente)
    var doc=false, rec=false; try{ doc = localStorage.getItem('sgEsDocente')==='1'; rec = localStorage.getItem('sgEsRecluta')==='1'; }catch(e){}
    Array.prototype.forEach.call(document.querySelectorAll('.solo-docente'),function(a){ a.hidden = !doc; });
    Array.prototype.forEach.call(document.querySelectorAll('.solo-sesion'),function(a){ a.hidden = !(doc || rec); });
    // 🔴 9-oct · la Academia, solo a quien Norberto ha autorizado (abajo, al saber quién eres: su ficha de formación o quien la
    // organiza). Nace oculta en el HTML, como lo del referente: si naciera visible, un estudiante la vería antes de esconderse.
    var aca=false; try{ aca = localStorage.getItem('sgEnAcademia')==='1'; }catch(e){}
    Array.prototype.forEach.call(document.querySelectorAll('[data-solo-academia]'),function(a){ a.hidden = !aca; });
    var b = document.getElementById('sg-modo'), wrap = document.querySelector('.nav .wrap');
    if(!ref || !wrap || (document.body && document.body.classList.contains('embed'))){ if(b) b.remove(); return; }
    if(!b){
      b=document.createElement('button'); b.id='sg-modo'; b.type='button'; b.className='sg-modo';
      b.onclick=function(){ try{ localStorage.setItem('sgModoDocente', modoDocente()?'0':'1'); }catch(e){}
        encenderSegunRol(); try{ document.dispatchEvent(new CustomEvent('sg:modo')); }catch(e){} };
      wrap.insertBefore(b, wrap.querySelector('.tour-start'));
    }
    b.textContent = md ? '★ Modo referente' : 'Modo docente';
    b.title = md ? 'Volver a ver todo lo de referente' : 'Ocultar lo de referente (para clase): ves lo mismo que un profe';
    b.setAttribute('aria-pressed', md ? 'true' : 'false');
    b.classList.toggle('on', md);
  }
  encenderSegunRol();
  document.addEventListener('sg:rol', encenderSegunRol);
  /**
   * 🔴 9-oct · «ACADEMIA», SOLO A QUIEN NORBERTO HA AUTORIZADO. Norberto: «la ACADEMIA SOLO debe verse a docentes autorizados, NO
   * debe verse jamás en el menú de nadie que no esté autorizado por mí». Un estudiante del PER 16450 la vio en «Ayuda ▾», entró
   * con Google y quedó registrado como docente (6-oct). Al saber quién eres (`sg:sesion`, del motor): quien la organiza, o con su
   * ficha de formación bendecida (que solo hace el servidor con su invitación: GamificaPro `modFormacion`, `alta: 'invitacion'`), sí; los
   * demás (y sin sesión), no. Lo de las páginas (`[data-solo-academia]`) nace oculto y lo enciende encenderSegunRol.
   */
  document.addEventListener('sg:sesion', function(e){
    var yo = e && e.detail, org = String(window.SG_ACADEMIA_ORGANIZA || '').toLowerCase();
    var poner = function(si){ try{ localStorage.setItem('sgEnAcademia', si ? '1' : '0'); }catch(x){} encenderSegunRol(); };
    if(!yo || !yo.uid) return poner(false);
    if(yo.correo && String(yo.correo).toLowerCase() === org) return poner(true);
    var M = window.SG && window.SG.MOTOR;
    if(!M || !M.academiaMia) return poner(false);
    // (con su ficha Y la bendición del Comandante: quien espera no ve la Academia en el menú)
    M.academiaMia().then(function(d){ poner(!!(d && d.bendicion)); }, function(){ poner(false); });
  });
  // 23-sep · la altura de la barra de arriba, para lo que se pega justo debajo (el índice de las guías)
  function altoNav(){ var n=document.querySelector('.nav'); if(n) document.documentElement.style.setProperty('--nav-h', Math.round(n.getBoundingClientRect().height)+'px'); }
  altoNav(); window.addEventListener('resize', altoNav);
  var back=document.createElement('div');
  back.className='modal-backdrop'; back.setAttribute('role','dialog'); back.setAttribute('aria-modal','true');
  document.body.appendChild(back);
  function esc(s){return (s==null?'':String(s)).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function close(){back.classList.remove('open'); back.innerHTML=''; document.body.style.overflow='';}
  function afterOpen(){back.classList.add('open'); document.body.style.overflow='hidden';
    var b=back.querySelector('.modal-close'); if(b){b.addEventListener('click',close); b.focus();}}
  function openBadge(key){var d=BADGE[key]; if(!d) return;
    back.innerHTML='<div class="modal modal-badge"><button class="modal-close" aria-label="Cerrar">✕</button>'
      +'<div class="fig"><img src="assets/img/insignias/'+key+'.webp" alt="'+esc(d.nombre)+'"></div>'
      +'<div class="body"><div class="type">'+esc(d.tipo)+'</div><h3>'+esc(d.nombre)+'</h3>'
      +'<dl><dt>Cómo se consigue</dt><dd>'+esc(d.como)+'</dd>'
      +'<dt>Cuándo</dt><dd>'+esc(d.cuando)+'</dd>'
      +'<dt>La tarea (tal como la recibe el alumnado)</dt><dd>'+esc(d.tarea)+'</dd></dl>'
      +(d.cita?('<blockquote class="mquote">«'+esc(d.cita)+'»</blockquote>'):'')
      +(d.link?('<a class="mlink" href="'+esc(d.link.href)+'">Forma parte de: '+esc(d.link.text)+' →</a>'):'')
      // 🔴 UN HUECO PARA QUIEN SEPA MÁS QUE ESTE MODAL. Esta ficha de insignia se usa en media web
      // —recursos, registro, la sala— y no sabe nada de quién la está mirando. Pero en la Nave sí
      // se sabe: hay una persona identificada y se sabe si ese reto le falta. En vez de meter aquí
      // lógica de alumnado, se deja un hueco que la Nave rellena si quiere. Las demás páginas no
      // definen la función y no pasa nada.
      +(window.SG_BADGE_EXTRA?window.SG_BADGE_EXTRA(key):'')
      +'</div></div>';
    afterOpen();
    if(window.SG_BADGE_WIRE) window.SG_BADGE_WIRE(key, back, close);}
  function openCard(key){
    back.innerHTML='<div class="modal-card"><button class="modal-close" aria-label="Cerrar">✕</button>'
      +'<img src="assets/img/tarjetas/'+key+'_carta.png?v=__CARDV__" alt="Carta de '+esc(CARDT[key]||key)+'"></div>';
    afterOpen();}
  back.addEventListener('click',function(e){if(e.target===back) close();});
  document.addEventListener('keydown',function(e){if(e.key==='Escape') close();});
  function wire(sel,attr,fn){Array.prototype.forEach.call(document.querySelectorAll(sel),function(el){
    el.tabIndex=0; el.setAttribute('role','button');
    el.addEventListener('click',function(){fn(el.getAttribute(attr));});
    el.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();fn(el.getAttribute(attr));}});});}
  wire('.badge[data-key]','data-key',openBadge);
  // v3.40 · el modal tambien para contenido que se pinta DESPUES (la coleccion de la Nave)
  window.SG_OPEN_BADGE=openBadge;
  wire('.card-thumb[data-card]','data-card',openCard);
  // vídeos de YouTube: miniatura -> iframe al pulsar
  function playYT(el){var id=el.getAttribute('data-id'); if(!id||el.classList.contains('on')) return;
    var f=document.createElement('iframe'); f.src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&rel=0';
    f.allow='accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture'; f.allowFullscreen=true;
    var img=el.querySelector('img'); el.insertBefore(f,img); el.classList.add('on');}
  Array.prototype.forEach.call(document.querySelectorAll('.yt'),function(el){
    el.addEventListener('click',function(){playYT(el);});
    el.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();playYT(el);}});});
  // 23-sep · los vídeos de dentro de un mensaje (SG.ytInline) llegan cuando la página ya está pintada: por delegación
  document.addEventListener('click',function(e){ var el=e.target&&e.target.closest&&e.target.closest('.yt-foro'); if(el) playYT(el); });
  document.addEventListener('keydown',function(e){ var el=e.target&&e.target.closest&&e.target.closest('.yt-foro');
    if(el&&(e.key==='Enter'||e.key===' ')){ e.preventDefault(); playYT(el); } });
  /**
   * 🔴 20-sep · EL VISOR: los vídeos se ven AQUÍ. Norberto: «haz que los vídeos se reproduzcan en la propia web, un
   * visor de vídeos; no hagas que lleve a YouTube (si es posible)». Se abre encima, con el título y el botón de cerrar
   * (✕, Escape o pulsando fuera). El reproductor sigue siendo el de YouTube —sin cookies, sin vídeos relacionados y con
   * su marca al mínimo—, que es la única forma de ver lo que está alojado allí, pero ya no hay ningún enlace que saque
   * a nadie de la Nave.
   */
  function visorAbrir(id, titulo){
    if(!id) return;
    var limpio=function(t){ return String(t||'').replace(/[&<>"]/g,''); };
    var v=document.getElementById('sg-visor');
    if(!v){
      v=document.createElement('div'); v.id='sg-visor'; v.className='sg-visor';
      v.setAttribute('role','dialog'); v.setAttribute('aria-modal','true'); v.setAttribute('aria-label','Reproductor de vídeo');
      document.body.appendChild(v);
      v.addEventListener('click',function(e){ if(e.target===v||(e.target.closest&&e.target.closest('[data-visor-x]'))) visorCerrar(); });
      document.addEventListener('keydown',function(e){ if(e.key==='Escape') visorCerrar(); });
    }
    v.innerHTML='<div class="sgv-caja"><div class="sgv-cab"><b>'+limpio(titulo)+'</b>'
      +'<button type="button" class="sgv-x" data-visor-x aria-label="Cerrar el vídeo">✕</button></div>'
      +'<div class="sgv-pant"><iframe src="https://www.youtube-nocookie.com/embed/'+encodeURIComponent(id)+'?autoplay=1&rel=0&modestbranding=1&playsinline=1&color=white" '
      +'title="'+limpio(titulo||'Vídeo')+'" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div></div>';
    v.classList.add('abierto'); document.body.classList.add('con-visor');
  }
  function visorCerrar(){
    var v=document.getElementById('sg-visor'); if(!v||!v.classList.contains('abierto')) return;
    v.classList.remove('abierto'); v.innerHTML=''; document.body.classList.remove('con-visor');
  }
  window.SG.VISOR={ abrir: visorAbrir, cerrar: visorCerrar };
  // cualquier cosa con data-video (la pinte quien la pinte, ahora o después) abre el visor
  document.addEventListener('click',function(e){
    var b=e.target&&e.target.closest&&e.target.closest('[data-video]');
    if(!b) return;
    e.preventDefault();
    visorAbrir(b.getAttribute('data-video'), b.getAttribute('data-video-t')||'');
  });
  // copiar mensajes del foro
  Array.prototype.forEach.call(document.querySelectorAll('button.copy[data-copy]'),function(b){
    b.addEventListener('click',function(){var t=document.getElementById(b.getAttribute('data-copy')); if(!t) return;
      var txt=t.innerText; function ok(){b.textContent='¡Copiado!'; setTimeout(function(){b.textContent='Copiar texto';},1800);}
      if(navigator.clipboard){navigator.clipboard.writeText(txt).then(ok);} else {var ta=document.createElement('textarea'); ta.value=txt; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); ok();}});});
  // abrir la semana indicada en el hash
  if(location.hash && /^#sem\d+$/.test(location.hash)){var d=document.querySelector(location.hash); if(d&&d.tagName==='DETAILS'){d.open=true;}}
})();

// ---- avatares: SOLO personajes que evolucionan (v3.8: fuera la galería clásica) + URL propia por canje ----
window.SG = window.SG || {};

/**
 * LA «G» DE GOOGLE, EN UN SOLO SITIO. Tal cual la publica su guía de marca.
 *
 * 🔴 Norberto lo pidió al primer vistazo: «aquí no aparece el inicio de Google, debe quedar claro.
 * Podrías usar el logo de Google también, da más confianza». Un botón que solo dice «entrar» no
 * promete nada — quien lo pulsa no sabe si le van a pedir una contraseña nueva o inventarse un
 * usuario. La marca dice, sin leer una palabra, que la contraseña se teclea en Google y no aquí.
 *
 * Va aquí y no copiada en cada puerta porque las puertas son cinco (la del material docente, la
 * consola, la sala, crear y alistarse) y un logo repetido cinco veces es un logo que el día que
 * cambie se quedará viejo en cuatro. Y va en SVG DENTRO de la página, no cargado del servidor de
 * Google: el día que ese enlace cambie, el botón se quedaría mudo justo en la pantalla que pide
 * confianza.
 */
window.SG.LOGO_G = '<svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true" focusable="false">'
  + '<path fill="#4285F4" d="M45.1 24.5c0-1.6-.1-3.2-.4-4.7H24v8.9h11.8c-.5 2.7-2 5-4.3 6.6v5.5h7c4.1-3.8 6.6-9.4 6.6-16.3z"/>'
  + '<path fill="#34A853" d="M24 46c5.8 0 10.7-1.9 14.3-5.2l-7-5.5c-1.9 1.3-4.4 2.1-7.3 2.1-5.6 0-10.4-3.8-12.1-8.9H4.7v5.6C8.3 41.4 15.6 46 24 46z"/>'
  + '<path fill="#FBBC05" d="M11.9 28.5c-.4-1.3-.7-2.7-.7-4.5s.3-3.2.7-4.5v-5.6H4.7C3.2 17 2.4 20.4 2.4 24s.8 7 2.3 10.1l7.2-5.6z"/>'
  + '<path fill="#EA4335" d="M24 9.5c3.2 0 6 1.1 8.2 3.2l6.2-6.2C34.7 3 29.8 1 24 1 15.6 1 8.3 5.6 4.7 13.9l7.2 5.6C13.6 14.4 18.4 9.5 24 9.5z"/>'
  + '</svg>';
// Niveles y rangos (v3.7). Los XP SOLO SUBEN: dan nivel, y el avatar evoluciona al entrar en
// los niveles marcados. Lo gastable son los CRÉDITOS, que viajan aparte en la ficha del recluta.
window.SG.MONEDA = __MONEDA__;
window.SG.RANGOS = __RANGOS__;
window.SG.NIVELES = __NIVELES__;            // [nivel, xp REGULAR, rango 1-5, título]
window.SG.XP_VIAJE = __XPVIAJE__;
window.SG.escalaXp = function(tipoPer){ var r=window.SG.XP_VIAJE.REGULAR||1; return (window.SG.XP_VIAJE[tipoPer]||r)/r; };
window.SG.nivel = function(xp, tipoPer){ var k=window.SG.escalaXp(tipoPer), n=1, L=window.SG.NIVELES;
  for(var i=0;i<L.length;i++) if((xp||0) >= L[i][1]*k) n=L[i][0];
  return n; };
window.SG.nivelInfo = function(xp, tipoPer){ var L=window.SG.NIVELES, k=window.SG.escalaXp(tipoPer);
  var n=window.SG.nivel(xp,tipoPer), f=L[n-1];
  var desde=Math.round(f[1]*k), sig=n<L.length?Math.round(L[n][1]*k):null;
  var pct=sig?Math.min(100,Math.max(0,Math.round(((xp||0)-desde)/(sig-desde)*100))):100;
  // ¿en qué nivel toca la próxima evolución del avatar?
  var evo=null; for(var j=n;j<L.length;j++) if(L[j][2]>f[2]){ evo={nivel:L[j][0], xp:Math.round(L[j][1]*k), rango:window.SG.RANGOS[L[j][2]-1]}; break; }
  return { nivel:n, rango:f[2], rangoNombre:window.SG.RANGOS[f[2]-1], titulo:f[3],
           desde:desde, siguiente:sig, faltan: sig===null?0:Math.max(0,sig-(xp||0)), pct:pct, evo:evo }; };
window.SG.rango = function(xp, tipoPer){ return window.SG.NIVELES[window.SG.nivel(xp,tipoPer)-1][2]; };
window.SG.avatarSrc = function(av, alias, xp, tipoPer){
  av = av || {}; var h=0; for(var i=0;i<(alias||'').length;i++) h=(h*31+alias.charCodeAt(i))>>>0;
  var n = av.n; if(!(n>=1&&n<=7)) n=(h%7)+1;      // sin personaje válido, uno estable por alias
  var v = av.v || ((h>>3)%2 ? 'm' : 'f');
  var r = window.SG.rango(xp||0, tipoPer);
  // v3.16 · manda lo que lleva PUESTO. Un héroe es una imagen suya; una skin es el tramo de arte
  // que ha elegido. Si no ha elegido nada, la más alta que tenga (que es lo de siempre).
  if (av.heroe) return { src:'assets/img/heroes/'+av.heroe+'.jpg', fallback:'assets/img/heroes/'+av.heroe+'.jpg',
                         rango: window.SG.RANGOS[r-1], r: r, evo:false, heroe: av.heroe };
  if (av.skin >= 1 && av.skin <= 5) r = av.skin;
  var fallback = 'assets/img/avatares/evo/p'+n+v+'_r'+r+'.jpg';
  var u = av.url ? String(av.url).trim() : '';
  if(u){ var m = u.match(/drive\.google\.com\/(?:file\/d\/|open\?id=|uc\?id=)([A-Za-z0-9_-]{10,})/); if(m) u = 'https://drive.google.com/thumbnail?id='+m[1]+'&sz=w400';
         // 🔴 15-sep · una dirección con comillas, < >, espacios o barras invertidas no es una imagen: es
         // un intento de colar código en la Nave de los demás (se pinta dentro de src="…", y el alumno
         // escribe su propia dirección). Se descarta. Los paréntesis, codificados (por los url() del CSS).
         if(!/^https?:\/\//i.test(u) || /["'<>`\\\s]/.test(u)) u=''; else u=u.replace(/\(/g,'%28').replace(/\)/g,'%29'); }
  return { src: u || fallback, fallback: fallback, rango: window.SG.RANGOS[r-1], r: r, evo: !u };
};
/**
 * 🔴 20-sep · EL MENSAJE DEL FORO, EN PÁRRAFOS DE VERDAD. El texto viene del calendario con saltos de línea puestos a
 * mano (para que quepa en una caja estrecha), y eso, dentro de una caja ancha, se ve «cortado». Aquí se deshacen esos
 * saltos: línea en blanco = párrafo nuevo, y dentro de un párrafo el texto fluye. Lo usan la sesión y la Nave.
 */
/**
 * EL MENSAJE DEL FORO, EN BLOQUES. Un mensaje de estos no es una tirada de párrafos: es un comunicado, y tiene
 * partes —lo que pasa, las órdenes de la semana y la firma—. Aquí se reconocen, para que la carta de la Nave y la
 * transmisión que se proyecta puedan pintarlas como lo que son en vez de aplastarlo todo a párrafos.
 *
 * Lo que se reconoce, y por qué así: el texto se escribe en `FORO_DINAMIZADOR_STARGARTE.md` y tiene que seguir
 * leyéndose bien PEGADO EN CRUDO en el foro de UNIR, que es lo que hace el docente. Por eso las marcas son las que
 * cualquiera usaría escribiendo a mano:
 *   · una línea que empieza por «·» es un punto de una lista;
 *   · una línea corta EN MAYÚSCULAS, sola, es un encabezado;
 *   · un bloque que empieza por «—» es la firma.
 * Todo lo demás es un párrafo, con sus saltos de línea unidos.
 *
 * `op.proyectar`: para la sesión en clase. Quita los enlaces (en una proyección no se pulsan) y el «(Clase 10)» del
 * final, que ahí sobra.
 */
/**
 * 🔴 23-sep · UN ENLACE DE YOUTUBE ES UN VÍDEO. Norberto: «siempre que haya un enlace de YouTube, es para que lo embebas
 * dentro del mensaje». Fuera de la proyección, cada enlace de YouTube se convierte en un bloque `{t:'yt', id, x}` —con
 * `x` = lo que lo presentaba, si era una línea corta tipo «Mensaje de bienvenida:»— y lo pinta `SG.ytInline`: la
 * carátula y, al pulsar, el vídeo AHÍ, sin salir de la página. En la proyección no: el vídeo ya tiene su diapositiva
 * justo detrás del mensaje.
 */
window.SG.ytId = function (u) {
  var m = String(u || '').match(/(?:youtu\.be\/|youtube(?:-nocookie)?\.com\/(?:watch\?(?:[^#\s]*&)?v=|embed\/|shorts\/|live\/))([\w-]{11})/);
  return m ? m[1] : '';
};
window.SG.ytInline = function (id, cap) {
  var e = function (x) { return String(x == null ? '' : x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  return '<div class="yt yt-foro" data-id="' + e(id) + '" role="button" tabindex="0" aria-label="Ver el vídeo' + (cap ? ': ' + e(cap) : '') + '">'
    + '<img loading="lazy" src="https://i.ytimg.com/vi/' + e(id) + '/hqdefault.jpg" alt=""><span class="play">▶</span>'
    + (cap ? '<div class="cap"><b>' + e(cap) + '</b></div>' : '') + '</div>';
};
window.SG.foroParrafos = function (t, op) {
  op = op || {};
  var txt = String(t || '').split('{id-del-PER}').join('');
  var MARCA = '\u0001';
  if (!op.proyectar) txt = txt.replace(/https?:\/\/\S+/g, function (u) { var id = window.SG.ytId(u); return id ? MARCA + id + MARCA : u; });
  if (op.proyectar) txt = txt.replace(/:?[ \t]*https?:\/\/\S+/g, '§');
  var limpia = function (x) {
    x = x.replace(/\s+([.,;:])/g, '$1').trim();
    if (op.proyectar) x = x.replace(/\s*§\s*$/, '.').replace(/\s*§\s*/g, ' ').replace(/\s*·?\s*\(Clases?\s*[^)]*\)\s*$/i, '').trim();
    return x;
  };
  var esItem = function (l) { return /^\s*[·•-]\s+/.test(l); };
  var esTitulo = function (l) { return l.length <= 46 && /[A-ZÁÉÍÓÚÑ]/.test(l) && l === l.toUpperCase() && !/[.:!?]$/.test(l); };
  var out = [];
  txt.split(/\n\s*\n/).forEach(function (trozo) {
    var lineas = trozo.split('\n').map(function (x) { return x.trim(); }).filter(Boolean);
    if (!lineas.length) return;
    if (/^—/.test(lineas[0])) { var f = limpia(lineas.join(' ')); if (f) out.push({ t: 'firma', x: f }); return; }
    if (lineas.some(esItem)) {
      var cab = [], items = [];
      lineas.forEach(function (l) {
        if (esItem(l)) items.push(limpia(l.replace(/^\s*[·•-]\s+/, '')));
        else if (!items.length) cab.push(l);
      });
      var titulo = cab.join(' ').trim();
      if (titulo && esTitulo(titulo)) out.push({ t: 'h', x: titulo });
      else if (titulo) out.push({ t: 'p', x: limpia(titulo) });
      items = items.filter(Boolean);
      if (items.length) out.push({ t: 'ul', items: items });
      return;
    }
    var junto = lineas.join(' ');
    if (junto.indexOf(MARCA) >= 0) {
      var ids = [], resto = junto.replace(new RegExp(MARCA + '([\\w-]{11})' + MARCA, 'g'), function (_, id) { ids.push(id); return ' '; });
      resto = limpia(resto).replace(/[:·.\s]+$/, '');
      // una línea corta que solo presentaba el vídeo («Mensaje de bienvenida:») pasa a ser su rótulo
      var rotulo = ids.length === 1 && resto.length <= 60 ? resto : '';
      if (resto && !rotulo) out.push({ t: 'p', x: resto });
      ids.forEach(function (id) { out.push({ t: 'yt', id: id, x: rotulo }); });
      return;
    }
    var uno = limpia(junto);
    if (!uno || uno === '.') return;
    out.push({ t: esTitulo(uno) ? 'h' : 'p', x: uno });
  });
  return out;
};
/**
 * 🔴 23-sep · «CONFIGURAR DIAPOSITIVAS», UNA SOLA VENTANA PARA LAS DOS PÁGINAS. Norberto: «en la Nave del Comandante, pulsar
 * en Ajustes solo hace que puedas escoger las diapositivas de la sesión en vivo o cambiar de avatar. Vamos a simplificar…
 * para escoger las diapositivas, mejor poner un botón en "Solo para ti / Antes de empezar" que ponga "Configurar
 * diapositivas"». Esa tira vive en la sesión (sesion.js), y la ventana vivía en la consola: para no tener dos copias de lo
 * mismo, la ventana baja aquí y la abren las dos (la rueda del banner del grupo y el botón de la tira).
 *
 *   abrir({ per, grupo, nombre, off, alGuardar(off) })
 *     per: el grupo · grupo: su nombre visible · nombre: tu nombre en su equipo docente (con él se guarda lo tuyo)
 *     off: las secciones que ya tienes quitadas · alGuardar: para que la página que la abre se ponga al día
 */
/**
 * 🔴 23-sep · EL RÓTULO DEL COMANDANTE. Norberto: «me gustaría que saliera el avatar del comandante recortado en la parte de
 * la izquierda con su título y escuadrón debajo (como cuando habla alguien en la tele y le ponen el banner debajo)». Eligió
 * la versión recortada del borrador. Uno solo para las tres cartas que firma: la diapositiva «El mensaje», la orden de la
 * semana del recluta y la carta del foro de la Nave del Comandante. Y UN emblema (antes salía el del escuadrón dos veces).
 *
 * El retrato es el recorte sin fondo de su comandante (🔴 23-sep · en alta: assets/img/avatares/comandantes/recorte_hd/<clave>.webp,
 * sacados de los originales de Magnific; los ocho primeros, ampliados). Carpeta nueva a propósito: el CDN guarda 7 días. La clave la guarda el grupo en `stargate.avatares[nombre]` —la ficha del docente solo la lee él,
 * y su alumnado también tiene que verle—.
 * 🔴 23-sep · Sin comandante elegido, el c1: el mismo que ve ese docente en su Nave del Comandante. NUNCA el Capitán:
 * Norberto, «Capitán de la Nave (es nuestro personaje), Comandante STARGATE (el docente de cada grupo)».
 *   o: { nombre, avatar (cN), escuadron, emblema, grupo, clase: '' | 'grande' | 'carta' }
 */
window.SG.avatarComandante = function (clave) {
  return window.SG.comandanteHd(clave);
};
/**
 * 🔴 25-sep · LA CLAVE DEL COMANDANTE DE UN DOCENTE, EN UN SITIO. Norberto: «en las sesiones de los estudiantes no se cambia
 * el avatar del docente si lo cambió en su nave». El grupo la guarda por NOMBRE (`avatares[nombre]`) y el alumnado la busca
 * con el nombre de su ficha (`profe`): si no coincidían letra a letra (mayúsculas, tildes, un espacio de más), salía el c1
 * aunque el docente hubiera elegido otro. Se busca exacto; después, sin mayúsculas ni tildes; y en un grupo donde solo un
 * docente ha elegido comandante (lo normal: un docente por grupo), ese. `d` es el grupo ya traducido (con `avatares`).
 */
window.SG.claveComandante = function (d, nombre) {
  var A = (d && d.avatares) || {}, n = String(nombre || '').trim();
  if (n && A[n]) return A[n];
  var norm = function (x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\s+/g, ' ').trim(); };
  var ks = Object.keys(A).filter(function (x) { return !!A[x]; });
  var igual = ks.filter(function (x) { return n && norm(x) === norm(n); })[0];
  if (igual) return A[igual];
  return ks.length === 1 ? A[ks[0]] : '';
};
/** 23-sep · el retrato CON fondo (la galería del lápiz, tu ficha, la Nave del Comandante): 480 px, carpeta nueva. */
window.SG.avatarRetrato = function (clave) {
  return 'assets/img/avatares/comandantes/retrato/' + (String(clave || '').replace(/[^\w-]/g, '') || 'c1') + '.jpg';
};
/**
 * 🔴 23-sep · LA FIRMA DE LOS MENSAJES, EN UN SITIO. Los del foro acaban en «— Tu Comandante» (antes «— Capitán», que
 * ahora es el personaje de la serie); quien los lee tiene delante a su docente, así que se firma con su nombre
 * («— Comandante Ana Ruiz»), sin duplicar el tratamiento si su nombre ya empieza por «Comandante». Lo usan la sesión,
 * la Nave del Comandante y la Nave del recluta.
 */
/**
 * 🔴 24-sep · «A BORDO ESTA SEMANA», al pie del mensaje de la semana. Norberto: felicitar dentro del propio mensaje, pero sin
 * repetir la diapositiva de las misiones: la bienvenida a quien se ha alistado esta semana y quien acaba de ser Contramaestre
 * de la Nave (el legendario de los logros de a bordo, que es el que lleva fecha; los de las cápsulas ya salen en
 * «Coleccionistas»). Solo aparece si hay algo que contar, con alias (nunca nombres) y, si se sabe, del escuadrón de ese
 * comandante. Devuelve texto con la forma del foro (un encabezado y líneas «·»): lo pintan igual la sesión, las dos Naves y
 * el texto que se copia al foro de UNIR.
 */
window.SG.foroAbordo = function (reclutas, comandante, ahora) {
  ahora = ahora || Date.now();
  var desde = ahora - 7 * 864e5, cmd = String(comandante || '').trim();
  var L = (reclutas || []).filter(function (r) { return r && r.alias && (!cmd || !r.profe || String(r.profe).trim() === cmd); });
  var lista = function (xs) {
    var n = xs.length, v = xs.slice(0, 8);
    if (n > 8) return v.join(', ') + ' y ' + (n - 8) + ' más';
    return v.length > 1 ? v.slice(0, -1).join(', ') + ' y ' + v[v.length - 1] : (v[0] || '');
  };
  var nuevos = L.filter(function (r) { return Number(r.alta) >= desde && Number(r.alta) <= ahora; }).map(function (r) { return r.alias; });
  var contra = L.filter(function (r) { var t = Number(((r.cubiertas || {}).todo) || 0); return t >= desde && t <= ahora; }).map(function (r) { return r.alias; });
  var lineas = [];
  if (nuevos.length) lineas.push('· ' + lista(nuevos) + (nuevos.length > 1 ? ' se han alistado' : ' se ha alistado') + ' esta semana: bienvenida a bordo de La Constancia.');
  if (contra.length) lineas.push('· ' + lista(contra) + (contra.length > 1 ? ' ya son' : ' ya es') + ' Contramaestre de la Nave: las cinco cubiertas completas y un héroe legendario a su lado.');
  return lineas.length ? 'A BORDO ESTA SEMANA\n' + lineas.join('\n') : '';
};
/** Mete el bloque de `SG.foroAbordo` en el mensaje, justo antes de la firma (o al final, si no la tiene). */
/**
 * 🔴 24-sep · EL FONDO DE UNA SEMANA, EN UN SITIO. Norberto: «tenemos muchísimas imágenes generadas y no las estamos
 * explotando… muchas se convirtieron en vídeo… (sin sobrecargar, solo cuando enriquezca)». La biblioteca es KIT_STARGATE:
 * seis fondos y tres clips por planeta. De ahí salen, comprimidos, `assets/img/fondos/<planeta>[_llegada].webp` (la
 * superficie; la nave aterrizada) y `assets/video/<planeta>_{llegada,espacio}.mp4` (la nave posándose; el planeta girando).
 * La primera semana de cada tema es la de la LLEGADA; las demás, la superficie. Sin planeta de tema (la 15, la Estática),
 * las flotas. Lo usan la sesión (portada, pregunta, retos), la Nave del recluta (la orden) y la del Comandante («Hoy toca»).
 */
window.SG.fondoSemana = function (clave, primera) {
  if (!clave || !/^p[1-8]_/.test(clave)) return { img: 'assets/img/pres/flotas.webp', clip: '' };
  return { img: 'assets/img/fondos/' + clave + (primera ? '_llegada' : '') + '.webp',
           clip: 'assets/video/' + clave + (primera ? '_llegada' : '_espacio') + '.mp4' };
};
/**
 * Los clips de fondo de la web (`video.fondo-pl-v`, la nave posándose en la orden de la semana): se cargan cuando
 * aparecen, se reproducen UNA vez por visita y se quedan en su último fotograma, que es la imagen de fondo. Sin
 * movimiento si el sistema lo pide. Con un observador, para no tener que acordarse de llamarlo en cada pintado.
 */
(function () {
  if (!window.MutationObserver || !document.body) return;
  var quieto = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  function arranca(v) {
    var src = v.getAttribute('data-src'); if (!src || v.getAttribute('src')) return;
    var k = 'sg-clip:' + src, visto = false;
    try { visto = !!sessionStorage.getItem(k); } catch (e) {}
    if (quieto || visto) { v.remove(); return; }
    v.addEventListener('playing', function () { v.classList.add('on'); try { sessionStorage.setItem(k, '1'); } catch (e) {} }, { once: true });
    v.setAttribute('src', src);
    var p = v.play(); if (p && p.catch) p.catch(function () { v.remove(); });
  }
  function barre(n) { if (n.querySelectorAll) Array.prototype.forEach.call(n.querySelectorAll('video.fondo-pl-v[data-src]'), arranca); }
  new MutationObserver(function (ms) { ms.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, function (n) { if (n.nodeType === 1) barre(n); }); }); })
    .observe(document.body, { childList: true, subtree: true });
  barre(document);
})();
window.SG.foroConAbordo = function (txt, bloque) {
  txt = String(txt == null ? '' : txt);
  if (!bloque) return txt;
  var m = txt.match(/\n\s*\*?—[^\n]*$/);
  return m ? txt.slice(0, m.index) + '\n\n' + bloque + '\n' + txt.slice(m.index) : txt + '\n\n' + bloque;
};
window.SG.firmaComandante = function (txt, nombre) {
  var n = String(nombre || '').trim(); txt = String(txt == null ? '' : txt);
  if (!n) return txt;
  return txt.replace(/—\s*(?:Tu\s+Comandante|Capit[áa]n)\b/g, '— ' + (/^comandante\b/i.test(n) ? n : 'Comandante ' + n));
};
/**
 * 🔴 23-sep · EL COMANDANTE DE CUERPO ENTERO. Norberto: «generar una imagen de cada comandante de cuerpo completo con 3
 * poses para usarlo de forma recurrente en las sesiones en vivo: una con cara de duda cuando lanzamos la pregunta, otra con
 * cara de desafío con los retos y otra saludando». Tres poses por comandante (Magnific, una lámina por comandante y cortada
 * en local): `duda` (la pregunta de la clase), `reto` (los retos de la semana) y `saludo` (la portada y la despedida).
 * Si una pose faltara, la imagen cae sola al retrato en alta (recorte_hd) con su `onerror`.
 */
window.SG.comandanteCuerpo = function (clave, pose) {
  var k = String(clave || '').replace(/[^\w-]/g, '') || 'c1';
  return 'assets/img/avatares/comandantes/cuerpo/' + k + '_' + String(pose || 'saludo').replace(/[^a-z]/g, '') + '.webp';
};
window.SG.comandanteHd = function (clave) {
  return 'assets/img/avatares/comandantes/recorte_hd/' + (String(clave || '').replace(/[^\w-]/g, '') || 'c1') + '.webp';
};
window.SG.rotulo = function (o) {
  o = o || {};
  var e = function (x) { return String(x == null ? '' : x).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var n = String(o.nombre || '').trim(); if (!n) return '';
  var titulo = /^comandante\b/i.test(n) ? n : 'Comandante ' + n;
  var esc7 = String(o.escuadron || '').trim();
  var linea = [esc7 ? (/^escuadr[oó]n\b/i.test(esc7) ? esc7 : 'Escuadrón ' + esc7) : '', String(o.grupo || '').trim()].filter(Boolean).join(' · ');
  return '<div class="rotulo' + (o.clase ? ' rotulo-' + e(o.clase) : '') + '">'
    + '<img class="rt-av" src="' + e(window.SG.avatarComandante(o.avatar)) + '" alt="" loading="lazy">'
    + '<div class="rt-barra"><b class="rt-nom">' + e(titulo) + '</b>'
    + (linea ? '<span class="rt-sub">' + (o.emblema ? '<img class="rt-emb" src="' + e(o.emblema) + '" alt="" loading="lazy">' : '') + e(linea) + '</span>' : '')
    + (o.cita ? '<em class="rt-cita">' + e(o.cita) + '</em>' : '')   // 28-sep · la cita que eligió en su bienvenida
    + '</div></div>';
};
/**
 * 🔴 29-sep · EL RASTRO DE LA ACADEMIA DE LA CERO (academia.html). Lo que un docente ensaya en la consola de ensayo
 * (consola.html?demo=1), en la clase del grupo DEMO, en la Nave en simulacro o en la sesión en diferido del grupo de la
 * Academia NO se escribe en ningún servidor: se apunta en ESTE navegador (localStorage `sgAcademia`) y la Academia lo lee para
 * marcar sus hitos al momento (mismo origen, misma memoria; y el evento `storage` la avisa si está abierta en otra pestaña).
 */
window.SG.rastroAcademia = function (campos) {
  try {
    var r = JSON.parse(localStorage.getItem('sgAcademia') || '{}') || {};
    Object.keys(campos || {}).forEach(function (k) { var v = campos[k];
      r[k] = (v && typeof v === 'object' && !Array.isArray(v)) ? Object.assign({}, r[k] || {}, v) : v; });
    localStorage.setItem('sgAcademia', JSON.stringify(r));
    return r;
  } catch (e) { return null; }
};
/**
 * 🔴 5-oct · LO QUE SALE DE SERIE (SESION_SECCIONES, 4.º campo). En la lista que guarda cada docente, «clave» = la quita siempre y
 * «+clave» = la enciende (una apagada de serie) o la quiere en todas las clases (una «solo al empezar tema»). Sin lista, los de serie.
 */
window.SG.seccionesApagadas = function (guardadas, empiezaTema) {
  guardadas = Array.isArray(guardadas) ? guardadas : [];
  // 🔴 11-dic · las de modo "siempre" (la misión especial) no se apagan nunca, aunque estén en la lista guardada
  var siempre = (window.SG_SECCIONES_SESION || []).filter(function (x) { return x[3] === "siempre"; }).map(function (x) { return x[0]; });
  var off = guardadas.filter(function (k) { return String(k).charAt(0) !== "+" && siempre.indexOf(String(k)) < 0; });
  (window.SG_SECCIONES_SESION || []).forEach(function (x) {
    var k = x[0], modo = x[3];
    if (modo === "siempre") return;
    if (!modo || off.indexOf(k) >= 0 || guardadas.indexOf("+" + k) >= 0) return;
    if (modo === "off" || (modo === "tema" && !empiezaTema)) off.push(k);
  });
  return off;
};
window.SG.CFGSESION = (function () {
  function e(x){ return String(x==null?'':x).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function ico(k, grande){ return '<img class="ico'+(grande?' grande':'')+'" src="assets/img/iconos/'+(grande?'':'p/')+k+'.png" alt="" width="20" height="20">'; }
  var SIN_CAPTURA = { pregunta: ["pregunta", "Sale en las clases que tienen pregunta en el calendario oficial"], tripulante: ["gente", "Sale la semana del relámpago que recupera a un tripulante"], simulador: ["diana", "Sale cuando alguien ha jugado al Simulador"], votacion: ["rayo", "Sale si hay una votación esta semana"],
                      oferta: ["monedas", "Sale si hay oferta en el Mercado"], directo: ["rayo", "Al final de cada clase, tras el ticket: el juego de todos desde el móvil"], asedio: ["escudo", "Semana 11: el Asedio entre escuadrones; semana 12, su resultado"], unete: ["gente", "Sale en las semanas 1 y 2: el código y la invitación"], misionespecial: ["premios", "Sale mientras haya una misión con recompensa"] };
  /**
   * 🔴 10-oct · Y SU ORDEN, ARRASTRANDO. Norberto: «además de que el docente pueda marcar las diapositivas que quiere ver, estaría
   * genial que las pudiera reorganizar de forma sencilla arrastrando». Eligió mover SECCIONES, con un orden para todas las semanas
   * y por docente, como lo de marcar. La pieza es del motor (GamificaPro sdk/ordena.js, `GP.ordena`); el orden, en
   * `stargate.modOrdenSesion` (por nombre, como `sesiones`); sin tocar nada, la clase sale exactamente como antes. No se mueven
   * la portada (la primera) ni «En directo» (con el ticket de salida y «Hasta pronto», lo último).
   */
  var FIJAS = { portada: "Va siempre la primera", directo: "Va siempre al final, con el ticket de salida y «Hasta pronto»" };
  function base() { return (window.SG_SECCIONES_SESION || []).map(function (x) { return x[0]; }); }
  function enOrden(orden) {
    var S = window.SG_SECCIONES_SESION || [], de = {}, O = window.GP && window.GP.ordena;
    S.forEach(function (x) { de[x[0]] = x; });
    var medio = (O ? O.fusionar(orden || [], base()) : base()).filter(function (k) { return !FIJAS[k]; });
    return S.filter(function (x) { return x[0] === "portada"; }).concat(medio.map(function (k) { return de[k]; }), S.filter(function (x) { return x[0] === "directo"; }));
  }
  function casillas(off, orden, asas, vivo) {
    var hay = window.SG_CAPTURAS_SESION || [];
    return '<div class="m-secciones' + (asas ? ' m-ordena' : '') + '">' + enOrden(orden).map(function (x) {
      var k = x[0], modo = x[3] || "", sc = SIN_CAPTURA[k] || ["video", "Sale cuando esa semana tiene algo que enseñar"], L = off || [];
      var marcada = modo === "siempre" || (modo === "off" ? L.indexOf("+" + k) >= 0 : L.indexOf(k) < 0);
      // (las de serie, con su nota; y las «al empezar tema», con su casilla para tenerlas en todas las clases)
      var nota = modo === "siempre" ? '<i class="m-sec-def">Va siempre en todas las clases mientras haya una misión: no se puede apagar</i>'
               : modo === "off" ? '<i class="m-sec-def">Apagada de serie: márcala si la quieres</i>'
               : modo === "tema" ? '<i class="m-sec-def">De serie, solo en la primera clase de cada tema · <span class="m-sec-todas"><input type="checkbox" data-todas="' + e(k) + '"' + (L.indexOf("+" + k) >= 0 ? " checked" : "") + '> en todas</span></i>' : "";
      var etiqueta = '<label class="m-sec"><input type="checkbox" data-sec="' + e(k) + '" data-modo="' + e(modo) + '"' + (marcada ? " checked" : "") + (modo === "siempre" ? " disabled" : "") + '>' +
        // 29-nov · abierta desde la sesión: la diapositiva DE VERDAD de esa sección en la clase que se prepara (vivo); si no, la captura
        (vivo ? '<span class="m-sec-img vivo" data-mini-sec="' + e(k) + '"></span>'
         : hay.indexOf(k) >= 0 ? '<img class="m-sec-img" src="assets/img/sesion/' + e(k) + '.jpg" alt="" loading="lazy" width="480" height="270">'
                             : '<span class="m-sec-img sin">' + ico(sc[0]) + '<small>' + e(sc[1]) + '</small></span>') +
        '<span><b>' + e(x[1]) + '</b><em>' + e(x[2]) + '</em>' + nota + '</span></label>';
      if (!asas) return etiqueta;
      return FIJAS[k] ? '<div class="m-sec-fila fija" data-fija="' + e(k) + '"><span class="m-sec-asa" title="' + e(FIJAS[k]) + '">' + ico("candado") + '</span>' + etiqueta + '</div>'
        : '<div class="m-sec-fila" data-ordena="' + e(k) + '"><button type="button" class="m-sec-asa" data-ordena-asa title="Arrástrala para cambiar su orden" aria-label="Mover «' + e(x[1]) + '»: arrástrala o usa las flechas">⠿</button>' + etiqueta + '</div>';
    }).join("") + '</div>';
  }
  function bloque(off, orden, asas, vivo) {
    return '<div class="card m-sesion"><h3>Tu sesión en directo</h3>' +
      '<p class="small muted">Marca lo que quieres en tu presentación. De serie sale lo esencial: la Nave de ejemplo y el mensaje de la semana van apagados, y el ranking, quién hizo los retos y la oferta salen en la primera clase de cada tema. Lo que quites tampoco lo ve tu alumnado cuando te sigue. ' +
      'Cada semana solo aparece lo que ese día tiene algo que enseñar.' +
      (asas ? ' <b>Para cambiar el orden, arrastra cada sección por ⠿</b> (o usa las flechas del teclado): vale para todas las semanas, y tu alumnado te sigue en ese orden. La portada y «En directo» no se mueven.' : '') +
      '</p>' + casillas(off, orden, asas, vivo) +
      '<p class="small m-sec-msg" id="m-sec-msg" aria-live="polite"></p></div>';
  }
  /** Lo tuyo dentro del mapa `stargate.sesiones` del grupo, leído y escrito al momento (otro docente puede haber tocado lo suyo). */
  async function guardar(per, nombre, off) {
    var M = window.SG && window.SG.MOTOR; nombre = String(nombre || "").trim();
    if (!M || !per || !nombre) throw new Error("No sé quién eres en este grupo.");
    var ref = M.doc(M.db, "projects", per), pd = await M.getDoc(ref);
    var m = Object.assign({}, ((((pd.exists() ? pd.data() : {}) || {}).stargate) || {}).sesiones || {});
    if (off && off.length) m[nombre] = off; else delete m[nombre];
    await M.updateDoc(ref, { "stargate.sesiones": m });
  }
  /** Tu orden dentro de `stargate.modOrdenSesion`, igual: leído y escrito al momento. Vacío = el de serie (se quita tu entrada). */
  async function guardarOrden(per, nombre, orden) {
    var M = window.SG && window.SG.MOTOR; nombre = String(nombre || "").trim();
    if (!M || !per || !nombre) throw new Error("No sé quién eres en este grupo.");
    var ref = M.doc(M.db, "projects", per), pd = await M.getDoc(ref);
    var m = Object.assign({}, ((((pd.exists() ? pd.data() : {}) || {}).stargate) || {}).modOrdenSesion || {});
    if (orden && orden.length) m[nombre] = orden; else delete m[nombre];
    await M.updateDoc(ref, { "stargate.modOrdenSesion": m });
  }
  function abrir(o) {
    o = o || {};
    var ASAS = !!(window.GP && window.GP.ordena && o.nombre);
    // 29-nov · desde la sesión, las diapositivas de verdad de la clase que se prepara, cada una con su ojo (GamificaPro GP.mazo.vistaPrevia)
    var D = o.diapos && window.GP && window.GP.mazo && window.GP.mazo.vistaPrevia ? o.diapos : null;
    var vista = D ? '<div class="card m-vista"><div class="m-vista-cab"><h3>Así saldrá tu clase</h3>' +
        ((D.semanas || []).length > 1 ? '<label class="m-vista-sem"><span>Preparar</span><select data-cfg-sem>' + D.semanas.map(function (x) {
          return '<option value="' + e(x.v) + '"' + (x.v === D.valor() ? " selected" : "") + '>' + e(x.t) + '</option>'; }).join("") + '</select></label>'
          : '<b class="m-vista-t">' + e(D.titulo()) + '</b>') + '</div>' +
        '<p class="small muted">Las diapositivas de verdad de esta clase, en su orden. <b>Pulsa el ojo</b> de cualquiera para ocultarla: no saldrá cuando des esta clase en directo, ni a quien te sigue. <b>Solo cambia para ti</b>: el resto del equipo docente la sigue viendo. Pulsa una miniatura para verla en grande y leer o editar sus notas.</p>' +
        '<div class="m-vista-r"></div></div>' : '';
    // 7-dic · el bloque central de la clase: el Genially de los planetas (de serie, el de todo el equipo) o las Lecciones STARGATE
    var P = o.presentacion && typeof o.presentacion.cambiar === "function" ? o.presentacion : null;
    var opPres = function (v, t, d) {
      return '<label class="m-pres-op"><input type="radio" name="cfg-pres" value="' + v + '"' + (P.valor() === v ? " checked" : "") + '>' +
        '<span><b>' + t + '</b><em>' + d + '</em></span></label>';
    };
    var pres = P ? '<div class="card m-pres"><h3>' + ico("nave") + ' El bloque central de tu clase</h3>' +
        '<p class="small muted">Lo demás (los vídeos, la llamada a filas, las misiones, el ticket…) es igual con las dos. Vale para todos tus grupos y lo ve también quien te sigue en directo.</p>' +
        '<div class="m-pres-ops">' + opPres("genially", "Genially", "El Genially con los planetas, como el resto del equipo docente: en clase eliges el tema que toca.") +
        opPres("leccion", "Lecciones STARGATE", "Las diapositivas de cada tema hechas en la web: lo mínimo, ejemplos, manos a la obra con cronómetro y la galería.") + '</div>' +
        '<p class="small m-pres-msg" aria-live="polite"></p></div>' : '';
    var capa = document.createElement("div");
    capa.className = "cfg-capa"; capa.setAttribute("role", "dialog"); capa.setAttribute("aria-modal", "true");
    capa.innerHTML = '<div class="cfg-caja">' +
      '<div class="cfg-cab">' + ico("ajustes", true) + '<div><b>Configurar las diapositivas</b><span>' + e(o.grupo || o.per || "") + '</span></div>' +
        '<button type="button" class="btn min" data-cfg-x>Cerrar</button></div>' +
      pres + vista +
      (o.nombre ? bloque(o.off || [], o.orden || [], ASAS, !!(D && D.miniSeccion)) + '<p class="cfg-pie"><button type="button" class="btn min" data-cfg-todo>Marcar todo</button>' +
                  (ASAS ? ' <button type="button" class="btn min" data-cfg-orden>Orden de serie</button>' : '') +
                  (o.verSesion === false ? '' : ' <a class="btn min" href="sesion.html?per=' + encodeURIComponent(o.per || "") + '" target="_blank" rel="noopener">Ver la sesión ↗</a>') + '</p>'
                : '<p class="muted">No te encuentro en el equipo docente de este grupo.</p>') +
      // 19-oct · las notas del presentador de cada diapositiva de ESTA clase (abierta desde la sesión), editables: GP.mazo.notasRejilla
      (o.notas && window.GP && window.GP.mazo && window.GP.mazo.notasRejilla ? '<div class="card m-notas"><h3>Tus notas de esta clase</h3>' +
        '<p class="small muted">Las notas del presentador de cada diapositiva. Pulsa una para leerla entera, editarla o volver al texto original. Se guardan en tu perfil y valen para todos tus grupos.</p>' +
        '<div class="m-notas-r"></div></div>' : '') +
      '</div>';
    document.body.appendChild(capa);
    var notas = capa.querySelector(".m-notas-r") ? window.GP.mazo.notasRejilla(capa.querySelector(".m-notas-r"), { items: o.notas.items, notas: o.notas }) : null;
    if (o.notas) o.notas.rejilla = notas;
    var vp = D ? window.GP.mazo.vistaPrevia(capa.querySelector(".m-vista-r"), { items: D.items(), miniatura: D.miniatura, ojo: D.ojo, notas: D.notas,
      vacio: "Esta clase no tiene diapositivas." }) : null;
    if (D) D.rejilla = vp;
    // (la miniatura de cada sección: la suya en esta clase o, si esta semana no sale, por qué)
    var minisSec = function () {
      if (!D || !D.miniSeccion) return;
      Array.prototype.forEach.call(capa.querySelectorAll("[data-mini-sec]"), function (c) {
        var k = c.getAttribute("data-mini-sec"), sc = SIN_CAPTURA[k] || ["video", "Sale cuando esa semana tiene algo que enseñar"], hay = false;
        c.innerHTML = ""; c.classList.remove("sin");
        try { hay = D.miniSeccion(k, c); } catch (err) { hay = false; }
        if (!hay) { c.classList.add("sin"); c.innerHTML = ico(sc[0]) + '<small><b>No sale en esta clase.</b> ' + e(sc[1]) + '</small>'; }
      });
    };
    var alDiaVista = function () { if (vp) vp.pintar(D.items()); };
    minisSec();
    var sel = capa.querySelector("[data-cfg-sem]");
    if (sel) sel.onchange = function () { D.cambiar(sel.value); alDiaVista(); minisSec(); };
    if (P) capa.querySelector(".m-pres-ops").addEventListener("change", function (ev) {
      var r = ev.target, msg = capa.querySelector(".m-pres-msg"); if (!r || r.name !== "cfg-pres") return;
      var radios = capa.querySelectorAll('input[name="cfg-pres"]');
      Array.prototype.forEach.call(radios, function (x) { x.disabled = true; });
      msg.textContent = "Guardando…";
      Promise.resolve(P.cambiar(r.value)).then(function () {
        msg.textContent = r.value === "leccion" ? "Guardado: tus clases llevan las Lecciones STARGATE." : "Guardado: tus clases llevan el Genially de los planetas.";
        alDiaVista(); minisSec();
      }).catch(function (err) {
        msg.textContent = "No se ha podido guardar: " + ((err && err.message) || "inténtalo otra vez") + ".";
        Array.prototype.forEach.call(radios, function (x) { x.checked = x.value === P.valor(); });
      }).then(function () { Array.prototype.forEach.call(radios, function (x) { x.disabled = false; }); });
    });
    var cerrar = function () { if (notas) notas.quitar(); if (o.notas) o.notas.rejilla = null; if (vp) vp.quitar(); if (D) D.rejilla = null;
      capa.remove(); document.removeEventListener("keydown", tecla); if (typeof o.alCerrar === "function") o.alCerrar(); };
    var tecla = function (ev) { if (ev.key === "Escape") cerrar(); };
    document.addEventListener("keydown", tecla);
    capa.addEventListener("click", function (ev) { if (ev.target === capa || ev.target.closest("[data-cfg-x]")) cerrar(); });
    var cajas = function () { return Array.prototype.slice.call(capa.querySelectorAll(".m-sec input[data-sec]")); };
    var guarda = async function (revertir) {
      // la lista: «clave» la quita; «+clave» enciende una apagada de serie, o pone en todas las clases una «al empezar tema»
      var off = [];
      cajas().forEach(function (x) { var k = x.getAttribute("data-sec"), modo = x.getAttribute("data-modo");
        if (modo === "off") { if (x.checked) off.push("+" + k); return; }
        if (!x.checked) { off.push(k); return; }
        var t = capa.querySelector('[data-todas="' + k + '"]'); if (modo === "tema" && t && t.checked) off.push("+" + k); });
      var msg = capa.querySelector("#m-sec-msg"); msg.textContent = "Guardando…";
      // 29-sep · en la consola de ensayo no se escribe nada: se apunta para la Academia (su hito «Quita una diapositiva»)
      if (o.demo) { if (off.length && window.SG.rastroAcademia) window.SG.rastroAcademia({ rueda: true });
        msg.textContent = off.length ? "✓ Anotado. En la consola de ensayo no se guarda: en tu grupo, esto quitaría " + (off.length === 1 ? "esa sección" : off.length + " secciones") + " de tu clase." : "✓ Sale todo."; return; }
      try {
        await guardar(o.per, o.nombre, off);
        if (typeof o.alGuardar === "function") o.alGuardar(off);
        alDiaVista();   // (29-nov · lo que sale en «Así saldrá tu clase», con esa sección puesta o quitada)
        if (window.SG_ENSAYO === 1 && off.length && window.SG.rastroAcademia) window.SG.rastroAcademia({ rueda: true });   // (la consola de ensayo SÍ guarda)
        var quitas = off.filter(function (k) { return k.charAt(0) !== "+"; }).length;
        msg.textContent = "✓ Guardado" + (quitas ? " · quitas " + quitas + (quitas === 1 ? " sección" : " secciones") : "");
      } catch (err) { if (revertir) revertir(); msg.textContent = "No se ha podido guardar: " + (err.message || err); }
    };
    cajas().forEach(function (c) { c.onchange = function () { guarda(function () { c.checked = !c.checked; }); }; });
    Array.prototype.forEach.call(capa.querySelectorAll("[data-todas]"), function (c) {
      c.onclick = function (ev) { ev.stopPropagation(); };   // (dentro de la etiqueta de la sección: no la marca ni la desmarca)
      c.onchange = function () { guarda(function () { c.checked = !c.checked; }); }; });
    var todo = capa.querySelector("[data-cfg-todo]");
    if (todo) todo.onclick = function () { cajas().forEach(function (c) { c.checked = true; }); guarda(); };
    // 10-oct · el orden: al soltar se guarda solo (y lo dice); el de serie no se guarda (se quita lo tuyo)
    var rej = capa.querySelector(".m-secciones.m-ordena");
    var deSerie = base().filter(function (k) { return !FIJAS[k]; }).join("\n");
    var ordena = async function (orden) {
      var msg = capa.querySelector("#m-sec-msg"), suyo = orden.join("\n") === deSerie ? [] : orden;
      msg.textContent = "Guardando el orden…";
      if (o.demo) { msg.textContent = "✓ Anotado. En la consola de ensayo no se guarda: en tu grupo, tu clase saldría en este orden."; return; }
      try {
        await guardarOrden(o.per, o.nombre, suyo);
        if (typeof o.alOrdenar === "function") o.alOrdenar(suyo);
        alDiaVista();
        msg.textContent = suyo.length ? "✓ Guardado el orden: tu clase sale así" : "✓ Guardado: el orden de serie";
      } catch (err) { msg.textContent = "No se ha podido guardar el orden: " + (err.message || err); }
    };
    if (ASAS && rej) {
      window.GP.ordena.lista(rej, { alCambiar: ordena });
      var serie = capa.querySelector("[data-cfg-orden]");
      if (serie) serie.onclick = function () {
        var fin = rej.querySelector('[data-fija="directo"]');
        base().forEach(function (k) { var f = rej.querySelector('[data-ordena="' + k + '"]'); if (f) rej.insertBefore(f, fin); });
        ordena([]);
      };
    }
    var primera = capa.querySelector("[data-cfg-sem]") || capa.querySelector(".m-sec input"); if (primera) primera.focus({ preventScroll: true });
    return capa;
  }
  return { casillas: casillas, bloque: bloque, guardar: guardar, guardarOrden: guardarOrden, abrir: abrir };
})();
window.SG.avatarImg = function(av, alias, cls, xp, tipoPer){ var r = window.SG.avatarSrc(av, alias, xp, tipoPer);
  var ea = function(x){ return String(x==null?'':x).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];}); };
  return '<img class="av '+ea(cls||'')+' r'+r.r+'" src="'+ea(r.src)+'" data-fb="'+ea(r.fallback)+'" alt="" title="'+ea(r.rango)+'" loading="lazy" referrerpolicy="no-referrer" onerror="var f=this.dataset.fb; if(this.src.indexOf(f)<0){this.src=f;} else if(!this.dataset.rt){this.dataset.rt=1; this.src=f+(f.indexOf(String.fromCharCode(63))<0?\'?rt=1\':\'&amp;rt=1\');}">'; };

// ---------- lista de PERs (grupos): caché de 12 h + revalidación en segundo plano ----------
// La usa el desplegable «Grupos» del menú y grupos.html. doGet ?per=all NO pide PIN y solo
// devuelve id/nombre/tipo/estado/inicio de los PER no archivados.
/**
 * La lista de grupos: alimenta el desplegable «Grupos» del menu y la pagina de grupos.
 *
 * 12-sep · Preguntaba SOLO al Apps Script, asi que los grupos creados con el motor nuevo no
 * aparecian en ninguno de los dos sitios. Un referente creaba un grupo desde la consola y no lo veia
 * en el menu de su propia web, sin ningun error que lo explicara.
 *
 * Ahora se juntan las dos listas. La del motor nuevo solo llega si hay sesion (Firestore no contesta
 * a quien no ha entrado) y si esa pagina carga la fuente, asi que esto ANADE y nunca quita: en una
 * pagina publica sigue saliendo exactamente lo de siempre.
 */
window.SG.pers = function(cb){
  var API=(window.SG_TABLERO_API||'').trim(), K='sgPers_v1';
  // 🔴 El motor se decide por la URL o por el ajuste, NO por si `SG.FUENTE` ya existe. Los scripts
  // van con `defer` y esta funcion la llaman paginas que arrancan antes de que la fuente este
  // cargada: mirando el objeto, `nuevo` salia falso, se cacheaba la lista sin los grupos del motor
  // nuevo, y no volvian a aparecer hasta vaciar la cache a mano.
  var q = new URLSearchParams(location.search);
  var nuevo = ((q.get('motor')||window.SG_MOTOR||'apps')+'').toLowerCase() === 'firestore';
  function juntar(a,b){ var v={}, out=[];
    (a||[]).concat(b||[]).forEach(function(p){ if(!p||!p.id||v[p.id])return; v[p.id]=true; out.push(p); });
    return out; }
  /** Espera a que la fuente exista (llega con defer), pero sin colgarse si nunca llega. */
  function fuente(){
    return new Promise(function(ok){
      var t0=Date.now();
      (function mira(){
        var F=window.SG && window.SG.FUENTE;
        if(F && F.nombre==='firestore') return ok(F);
        if(Date.now()-t0 > 6000) return ok(null);
        setTimeout(mira, 80);
      })();
    });
  }
  function delMotorNuevo(){
    if(!nuevo) return Promise.resolve([]);
    return fuente().then(function(F){
      if(!F) return [];
      return F.lista().then(function(r){ return (r&&r.pers)||[]; }).catch(function(){ return []; });
    }); }
  if(!API){
    delMotorNuevo().then(function(n){ cb(n, n.length?'red':'sin-api'); });
    return; }
  var cache=null; try{ cache=JSON.parse(localStorage.getItem(K)||'null'); }catch(e){}
  var fresco = cache && (Date.now()-cache.ts) < 12*3600*1000;
  if(cache) cb(cache.pers, fresco?'cache':'viejo');
  if(fresco && !nuevo) return;   // con el motor nuevo se refresca igual: la cache no lo conoce
  Promise.all([
    fetch(API+'?per=all',{redirect:'follow'}).then(function(r){return r.json();})
      .then(function(d){ return (d&&d.pers)||[]; }).catch(function(){ return null; }),
    delMotorNuevo()
  ]).then(function(res){
    var viejos=res[0], nuevos=res[1];
    if(viejos===null && !nuevos.length){ if(!cache) cb([], 'error'); return; }
    var pers=juntar(viejos||[], nuevos);
    try{ localStorage.setItem(K, JSON.stringify({ts:Date.now(), pers:pers})); }catch(e){}
    cb(pers, 'red');
  });
};

// ---------- desplegable «Grupos» del menú ----------
(function(){
  var box=document.getElementById('nav-grupos'); if(!box) return;
  var btn=box.querySelector('.drop-btn'), menu=box.querySelector('.drop-menu'), lista=box.querySelector('.drop-list');
  function esc2(t){return (t==null?'':String(t)).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function abrir(v){ menu.hidden=!v; box.classList.toggle('open',v); btn.setAttribute('aria-expanded',v?'true':'false'); }
  btn.addEventListener('click',function(e){ e.stopPropagation(); abrir(menu.hidden); });
  document.addEventListener('click',function(e){ if(!box.contains(e.target)) abrir(false); });
  document.addEventListener('keydown',function(e){ if(e.key==='Escape') abrir(false); });
  var pintado=false;
  window.SG.pers(function(pers,origen){
    if(pintado && origen!=='red') return;
    pintado=true;
    if(!pers.length){ lista.innerHTML='<span class="drop-msg">'+(origen==='sin-api'
      ? 'El tablero aún no está conectado.' : 'Todavía no hay grupos activos.')+'</span>'; return; }
    lista.innerHTML=pers.map(function(p){
      return '<a href="grupos.html?per='+encodeURIComponent(p.id)+'" role="menuitem"><b>'+esc2(p.nombre)+'</b>'
        +'<em>'+esc2(p.tipo||'')+(p.estado?' · '+esc2(p.estado):'')+'</em></a>';}).join('');
  });
})();

/**
 * 🔴 21-dic · UNA ACTIVIDAD, EN SU TIPO DE GRUPO. En un PUA, la Actividad 1 se presenta en la semana 2 y se entrega el lunes de
 * la 4; la 2, en la 5 y el lunes de la 6 (la programación oficial del PER 19054): son las de `pua` en ACTIVIDADES
 * (_site_data.py), que se ponen encima. La Nave, la consola y la sesión piden la actividad con esto, nunca SG_ACTIVIDADES a pelo.
 */
window.SG.actividadDe = function (a, tipo) {
  return (a && tipo === "PUA" && a.pua) ? Object.assign({}, a, a.pua) : a;
};
window.SG.actividadesDe = function (tipo) {
  return (window.SG_ACTIVIDADES || []).map(function (a) { return window.SG.actividadDe(a, tipo); });
};
/**
 * 🔴 21-dic · LOS TEXTOS DE UN RETO, EN SU TIPO DE GRUPO (RETOS_TIPO de _site_data.py, encima de SG_AYUDA_RETOS y
 * SG_GANCHO_RETOS). La Nave y la consola la llamaban desde el 28-sep, pero no existía: un PUA veía los textos de REGULAR. Guarda
 * los de REGULAR la primera vez, así que se puede llamar con un tipo y luego con otro.
 */
window.SG.textosPorTipo = function (tipo) {
  var A = window.SG_AYUDA_RETOS, G = window.SG_GANCHO_RETOS, T = (window.SG_RETOS_TIPO || {})[tipo] || {};
  var base = window.SG._textosRegular || (window.SG._textosRegular = { a: Object.assign({}, A || {}), g: Object.assign({}, G || {}) });
  [[A, base.a], [G, base.g]].forEach(function (p) {
    if (!p[0]) return;
    Object.keys(p[0]).forEach(function (k) { delete p[0][k]; });
    Object.assign(p[0], p[1]);
  });
  Object.keys(T).forEach(function (id) {
    if (A && T[id].ayuda) A[id] = T[id].ayuda;
    if (G && T[id].gancho) G[id] = T[id].gancho;
  });
};
/**
 * 🔴 25-sep · CUÁNDO SE ENTREGA UNA ACTIVIDAD. Norberto: «la actividad 1 se entrega siempre el último día de la semana 5 y la
 * actividad 2 el último día de la semana 9» (con el grupo del 5-oct: viernes 6-nov y viernes 4-dic, como la programación
 * oficial). El último día lectivo (el quinto) de esa semana DEL GRUPO, con sus pausas, a las 23:59. Un sitio para la Nave,
 * la consola y la sesión: `a` es una de SG_ACTIVIDADES; `hoy` (opcional) para contar los días que quedan.
 */
window.SG.entregaDe = function (a, inicio, pausas, hoy) {
  var S = window.SGSEMANAS; if (!a || !a.entrega || !inicio || !S) return null;
  // 21-dic · `dia`: días desde el lunes (en un PUA, el domingo: 6, como la programación oficial); sin él, el viernes
  var d = S.fecha(S.inicioDeSemana(inicio, a.entrega, pausas || [])); d.setDate(d.getDate() + (a.dia != null ? Number(a.dia) : 4)); d.setHours(23, 59, 0, 0);
  var DS = ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"],
      MS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
  var h = hoy ? new Date(hoy) : new Date(); h.setHours(0, 0, 0, 0);
  var dia = new Date(d); dia.setHours(0, 0, 0, 0);
  return { fecha: d, dia: DS[d.getDay()], texto: DS[d.getDay()] + " " + d.getDate() + " de " + MS[d.getMonth()],
           corto: d.getDate() + " " + MS[d.getMonth()].slice(0, 3), faltan: Math.round((dia - h) / 864e5) };
};
/**
 * 🔴 26-sep · LA CUENTA ATRÁS DE UNA ENTREGA (la tarjeta de la Nave y la diapositiva de la sesión). Días, horas y minutos;
 * los segundos, solo el último día (Norberto aprobó el borrador: un segundero toda la semana agobia más de lo que empuja).
 * `fin` en milisegundos. Devuelve las casillas; quien la usa la repinta cada segundo.
 */
window.SG.relojHtml = function (fin) {
  var s = Math.max(0, Math.floor((fin - Date.now()) / 1000)), c = function (n, t) { return '<span class="rr-c"><b>' + n + '</b><small>' + t + '</small></span>'; };
  if (s <= 0) return '<span class="rr-fin">Plazo cerrado</span>';
  var d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60);
  return s < 86400 ? c(h, h === 1 ? 'hora' : 'horas') + c(m, 'min') + c(s % 60, 'seg') : c(d, d === 1 ? 'día' : 'días') + c(h, h === 1 ? 'hora' : 'horas') + c(m, 'min');
};
/**
 * EL PASO A PASO DE UN RETO: su explicación (SG_AYUDA_RETOS, del documento maestro), partida en frases. La usan la Nave
 * del recluta («Cómo se hace, paso a paso») y, desde el 24-sep, la pestaña «Retos» de la consola del docente.
 */
window.SG.pasosReto = function(txt){
  // 🔴 NADA DE LOOKBEHIND. `split(/(?<=\.)\s+/)` era lo natural, pero el lookbehind es ES2018 y
  // Safari no lo entendió hasta la 16.4: en un iPhone de hace tres años esto NO es un bucle que
  // falla, es un error de SINTAXIS que tumba el fichero entero — la Nave no cargaría. Y la Nave la
  // abren doscientos móviles cualesquiera. Se parte a mano, que funciona en todas partes.
  // 🔴 13-sep · «Graba un clip corto (máx. 60 s)…» salía partido en dos pasos: «(máx.» y «60 s)…».
  // No se corta dentro de un paréntesis, tras una abreviatura, ni si lo que sigue va en minúscula o
  // es un número (eso no es una frase nueva). Visto en la Nave con una cuenta real.
  var ABREV=/(?:^|[\s(])(máx|mín|aprox|ej|p\.\s?ej|pág|págs|núm|etc|vs|sr|sra|dr|dra|ud|uds|cap|fig|min|seg)\.$/i;
  var texto=String(txt||''), fr=[], act='', hondo=0;
  for(var i=0;i<texto.length;i++){
    var ch=texto[i]; act+=ch;
    if(ch==='(') hondo++; else if(ch===')'&&hondo>0) hondo--;
    if(ch==='.' && (i+1>=texto.length || /\s/.test(texto[i+1]))){
      var j=i+1; while(j<texto.length && /\s/.test(texto[j])) j++;
      var sig=texto[j]||'';
      var sigue=sig && (/[a-záéíóúñü0-9]/.test(sig));
      if(hondo>0 || sigue || ABREV.test(act)) continue;
      fr.push(act.trim()); act='';
    }
  }
  if(act.trim()) fr.push(act.trim());
  fr=fr.filter(Boolean);
  var out=[];
  fr.forEach(function(f){
    if(out.length && f.length<42) out[out.length-1]+=' '+f; else out.push(f);
  });
  return out;
};
/**
 * 🔴 17-sep · PREGUNTAR CON LA CARA DE STARGATE, NO CON LA DEL NAVEGADOR. Norberto, anulando un reto en la consola:
 * «ese aviso no guarda la estética de STARGATE, hay que mejorarlo». El `confirm()` de siempre dice
 * «stargate.mistercuarter.es dice», congela la página y no deja escribir un porqué. Este sustituye a `confirm`,
 * `prompt` y `alert` en la web del profesorado.
 *
 * Dos sitios donde aparecer:
 *   · en su VENTANA, encima de todo (lo normal);
 *   · DESPLEGADO debajo de lo que se ha pulsado (`aqui`), para cuando ya se está dentro de una ventana —la ficha de un
 *     recluta—: Norberto lo pidió así, «un desplegable debajo de la misión», y se lee mejor que ventana sobre ventana.
 *
 *   SG.preguntar({ titulo, texto, html, si, no, peligro, aqui, marca (lo que se resalta mientras pregunta; si no, `aqui`),
 *                  campo: { etiqueta, ayuda, valor, marcador, max, filas, obligatorio, igualA, validar(v), soloLectura,
 *                           rapidos: ["texto" o ["botón", "texto que escribe"], …] } })
 *   → promesa: null si se cancela; { texto } si se acepta (texto = lo escrito, o "").
 *
 * Se cancela con «Cancelar», con Escape o pulsando fuera. El primer foco va a lo que NO hace nada (o al campo, si hay
 * que escribir): un Intro por inercia no borra a nadie.
 */
window.SG.preguntar = function (o) {
  o = o || {};
  var e = function (t) { return (t == null ? "" : String(t)).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  return new Promise(function (resolve) {
    var enLinea = !!(o.aqui && o.aqui.parentNode), previo = document.activeElement, F = o.campo || null, marca = o.marca || o.aqui;
    // Uno desplegado a la vez: abrir otro cierra el anterior (como cancelado)
    if (enLinea) {
      var viejo = document.querySelector(".sgp-caja.en-linea");
      if (viejo && viejo.__cerrar) viejo.__cerrar(null);
    }
    var caja = document.createElement("div");
    caja.className = "sgp-caja" + (o.peligro ? " peligro" : "") + (enLinea ? " en-linea" : "") + (o.clase ? " " + o.clase : "");   // (24-sep · `clase`: p. ej. «sgp-ancha»)
    caja.setAttribute("role", enLinea ? "group" : "dialog");
    if (!enLinea) caja.setAttribute("aria-modal", "true");
    var idT = "sgp-t-" + Date.now();
    caja.setAttribute("aria-labelledby", idT);
    var parrafos = String(o.texto || "").split(/\n{2,}/).filter(Boolean).map(function (p) { return "<p>" + e(p).replace(/\n/g, "<br>") + "</p>"; }).join("");
    var campo = "";
    if (F) {
      var larga = (F.filas || 1) > 1;
      campo = '<div class="sgp-campo">' + (F.etiqueta ? '<label for="' + idT + '-c">' + e(F.etiqueta) + (F.ayuda ? " <span>" + e(F.ayuda) + "</span>" : "") + "</label>" : "") +
        (F.rapidos && F.rapidos.length ? '<div class="sgp-rapidos">' + F.rapidos.map(function (r) { r = [].concat(r); return '<button type="button" data-sgp-rapido="' + e(r[1] || r[0]) + '">' + e(r[0]) + "</button>"; }).join("") + "</div>" : "") +
        (larga ? '<textarea id="' + idT + '-c" rows="' + F.filas + '"' : '<input id="' + idT + '-c" type="text" autocomplete="off"') +
        (F.max ? ' maxlength="' + F.max + '"' : "") + (F.marcador ? ' placeholder="' + e(F.marcador) + '"' : "") + (F.soloLectura ? " readonly" : "") +
        (larga ? ">" + e(F.valor || "") + "</textarea>" : ' value="' + e(F.valor || "") + '">') +
        '<p class="sgp-err" hidden></p></div>';
    }
    caja.innerHTML = '<p class="sgp-quien">' + (o.peligro ? "<img class=ico src=assets/img/iconos/p/aviso.png alt> " : "<img class=ico src=assets/img/iconos/p/envivo.png alt> ") + e(o.quien || "Puesto de mando") + "</p>" +
      '<h3 id="' + idT + '">' + e(o.titulo || "") + "</h3>" +
      (parrafos || o.html ? '<div class="sgp-txt">' + parrafos + (o.html || "") + "</div>" : "") + campo +
      '<div class="sgp-bot">' + (o.no === "" ? "" : '<button type="button" class="btn min" data-sgp-no>' + e(o.no || "Cancelar") + "</button>") +
      '<button type="button" class="btn min ' + (o.peligro ? "peligro" : "primary") + '" data-sgp-si>' + e(o.si || "Aceptar") + "</button></div>";
    var capa = null;
    if (enLinea) {
      o.aqui.parentNode.insertBefore(caja, o.aqui.nextSibling);
    } else {
      capa = document.createElement("div"); capa.className = "sgp-capa";
      capa.appendChild(caja); (document.fullscreenElement || document.body).appendChild(capa);   // (en pantalla completa, dentro: si no, no se ve)
      capa.addEventListener("mousedown", function (ev) { if (ev.target === capa) cerrar(null); });
    }
    var bSi = caja.querySelector("[data-sgp-si]"), bNo = caja.querySelector("[data-sgp-no]"),
        inp = caja.querySelector("input, textarea"), err = caja.querySelector(".sgp-err");
    var valido = function () {
      if (!F || !inp) return "";
      var v = inp.value.trim();
      if (F.obligatorio && !v) return " ";
      if (F.igualA != null && v !== String(F.igualA)) return " ";
      return typeof F.validar === "function" ? (F.validar(v) || "") : "";
    };
    var repasar = function () { var m = valido(); bSi.disabled = !!m; if (err) { err.textContent = m.trim(); err.hidden = !m.trim(); } };
    if (inp) { inp.addEventListener("input", repasar); repasar(); }
    Array.prototype.forEach.call(caja.querySelectorAll("[data-sgp-rapido]"), function (r) {
      r.onclick = function () { inp.value = r.getAttribute("data-sgp-rapido"); repasar(); inp.focus(); };
    });
    function tecla(ev) {
      if (ev.key === "Escape") { ev.preventDefault(); ev.stopImmediatePropagation(); cerrar(null); return; }
      if (ev.key === "Enter" && inp && inp.tagName === "INPUT" && document.activeElement === inp && !bSi.disabled) { ev.preventDefault(); aceptar(); return; }
      if (enLinea || ev.key !== "Tab") return;
      // en su ventana, el foco no se escapa a la página de detrás
      var fs = [].slice.call(caja.querySelectorAll("button:not([disabled]), input, textarea"));
      var i = fs.indexOf(document.activeElement); ev.preventDefault();
      fs[(i + (ev.shiftKey ? -1 : 1) + fs.length) % fs.length].focus();
    }
    function cerrar(v) {
      if (caja.__cerrado) return; caja.__cerrado = true;
      window.removeEventListener("keydown", tecla, true);
      var fuera = capa || caja;
      fuera.classList.add("cerrando");
      setTimeout(function () { if (fuera.parentNode) fuera.parentNode.removeChild(fuera); }, enLinea ? 0 : 130);
      if (marca && marca.classList) marca.classList.remove("sgp-pregunta");
      if (!enLinea && previo && previo.focus) { try { previo.focus({ preventScroll: true }); } catch (x) {} }
      resolve(v);
    }
    function aceptar() { if (valido()) return; cerrar({ texto: inp ? inp.value.trim() : "" }); }
    caja.__cerrar = cerrar;
    bSi.onclick = aceptar;
    if (bNo) bNo.onclick = function () { cerrar(null); };
    window.addEventListener("keydown", tecla, true);
    if (enLinea && marca && marca.classList) marca.classList.add("sgp-pregunta");
    setTimeout(function () {
      var f = (inp && !F.soloLectura) ? inp : (bNo || bSi);
      try { f.focus({ preventScroll: true }); } catch (x) {}
      if (inp && F.soloLectura) inp.select();
      if (enLinea && caja.scrollIntoView) caja.scrollIntoView({ block: "nearest", behavior: "smooth" });
    }, 30);
  });
};
/** El `alert()` de la casa: un aviso con un solo botón. */
window.SG.avisar = function (titulo, texto, peligro) {
  return window.SG.preguntar({ titulo: titulo, texto: texto, si: "Entendido", no: "", peligro: !!peligro });
};

/**
 * 🔴 17-sep · NADA DE MENÚS GRISES. Norberto, al abrir la lista de héroes de un premio: «revisa, no queremos menús grises
 * en ningún sitio». La lista que abre un <select> la pinta el sistema operativo (gris, con su letra) y no se puede
 * vestir. Así que cada <select> de la web se cambia solo por uno de la casa: el <select> sigue debajo, escondido, y es el
 * que manda —su valor, su «change»—; esto solo lo enseña y lo elige. Vale para los que ya están y para los que se
 * pintan después. Uno se queda nativo con `data-nativo`.
 */
(function () {
  var ABIERTA = null;
  function montar(sel) {
    if (sel.__sgsel || sel.multiple || sel.size > 1 || sel.hasAttribute("data-nativo") || !sel.parentNode) return;
    sel.__sgsel = true;
    // ¿ocupaba todo el ancho? (si no está a la vista, lo dice su sitio: un campo de formulario)
    var ancho = sel.offsetWidth ? sel.offsetWidth >= (sel.parentElement.clientWidth - 6)
                                : !!(sel.closest && sel.closest(".h-campo, .campo, fieldset, .form-fila"));
    var caja = document.createElement("span"); caja.className = "sgsel" + (ancho ? " ancho" : "");
    var b = document.createElement("button"); b.type = "button"; b.className = "sgsel-b";
    b.setAttribute("aria-haspopup", "listbox"); b.setAttribute("aria-expanded", "false");
    var t = document.createElement("span"); t.className = "sgsel-t";
    var f = document.createElement("span"); f.className = "sgsel-f"; f.setAttribute("aria-hidden", "true"); f.textContent = "▾";
    b.appendChild(t); b.appendChild(f);
    sel.parentNode.insertBefore(caja, sel); caja.appendChild(sel); caja.appendChild(b);
    sel.classList.add("sgsel-nativo"); sel.tabIndex = -1; sel.setAttribute("aria-hidden", "true");
    var etiqueta = sel.getAttribute("aria-label") || (sel.labels && sel.labels[0] ? sel.labels[0].textContent.trim() : "");
    var pintar = function () {
      var o = sel.options[sel.selectedIndex];
      t.textContent = o ? o.textContent : "";
      b.disabled = sel.disabled;
      if (etiqueta) b.setAttribute("aria-label", etiqueta + ": " + t.textContent);
    };
    pintar();
    sel.addEventListener("change", pintar);
    sel.addEventListener("focus", function () { b.focus(); });
    new MutationObserver(pintar).observe(sel, { childList: true, subtree: true, attributes: true, attributeFilter: ["disabled"] });
    b.addEventListener("click", function () { if (ABIERTA && ABIERTA.b === b) cerrar(); else abrir(sel, b, pintar); });
    b.addEventListener("keydown", function (e) { if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); abrir(sel, b, pintar); } });
  }
  function abrir(sel, b, pintar) {
    cerrar();
    var lista = document.createElement("div"); lista.className = "sgsel-lista"; lista.setAttribute("role", "listbox");
    var opcion = function (o) {
      var i = Array.prototype.indexOf.call(sel.options, o);
      if (o.hidden || i < 0) return;
      var x = document.createElement("button"); x.type = "button"; x.className = "sgsel-o" + (i === sel.selectedIndex ? " on" : "");
      x.setAttribute("role", "option"); x.setAttribute("aria-selected", String(i === sel.selectedIndex));
      x.disabled = o.disabled; x.textContent = o.textContent;
      x.onclick = function () {
        if (sel.selectedIndex !== i) { sel.selectedIndex = i; sel.dispatchEvent(new Event("input", { bubbles: true })); sel.dispatchEvent(new Event("change", { bubbles: true })); }
        pintar(); cerrar(); b.focus();
      };
      lista.appendChild(x);
    };
    // (con sus apartados, si los tiene: «Sobres y cápsulas», «Un héroe concreto»…)
    Array.prototype.forEach.call(sel.children, function (n) {
      if (n.tagName === "OPTGROUP") {
        var g = document.createElement("div"); g.className = "sgsel-g"; g.setAttribute("role", "presentation"); g.textContent = n.label;
        lista.appendChild(g); Array.prototype.forEach.call(n.children, opcion);
      } else if (n.tagName === "OPTION") opcion(n);
    });
    (document.fullscreenElement || document.body).appendChild(lista);
    var r = b.getBoundingClientRect(), H = window.innerHeight, abajo = H - r.bottom - 10, arriba = r.top - 10;
    lista.style.minWidth = Math.max(160, r.width) + "px";
    lista.style.left = Math.max(8, Math.min(r.left, window.innerWidth - lista.offsetWidth - 8)) + "px";
    if (abajo >= Math.min(lista.scrollHeight, 220) || abajo >= arriba) { lista.style.top = (r.bottom + 4) + "px"; lista.style.maxHeight = Math.max(140, abajo) + "px"; }
    else { lista.style.bottom = (H - r.top + 4) + "px"; lista.style.maxHeight = Math.max(140, arriba) + "px"; }
    b.setAttribute("aria-expanded", "true");
    ABIERTA = { lista: lista, b: b };
    var on = lista.querySelector(".sgsel-o.on") || lista.querySelector(".sgsel-o:not([disabled])");
    if (on) { try { on.focus({ preventScroll: true }); } catch (e) {} on.scrollIntoView({ block: "nearest" }); }
    lista.addEventListener("keydown", function (e) {
      var os = [].slice.call(lista.querySelectorAll(".sgsel-o:not([disabled])")), i = os.indexOf(document.activeElement);
      if (e.key === "ArrowDown") { e.preventDefault(); (os[i + 1] || os[0]).focus(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); (os[i - 1] || os[os.length - 1]).focus(); }
      else if (e.key === "Home") { e.preventDefault(); os[0].focus(); }
      else if (e.key === "End") { e.preventDefault(); os[os.length - 1].focus(); }
      else if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); cerrar(); b.focus(); }
      else if (e.key === "Tab") { cerrar(); }
      else if (e.key.length === 1 && /\S/.test(e.key)) {
        var k = e.key.toLowerCase(), empieza = function (o) { return o.textContent.trim().toLowerCase().indexOf(k) === 0; };
        var j = -1; for (var n = i + 1; n < os.length; n++) if (empieza(os[n])) { j = n; break; }
        if (j < 0) for (n = 0; n < os.length; n++) if (empieza(os[n])) { j = n; break; }
        if (j >= 0) os[j].focus();
      }
    });
  }
  function cerrar() {
    if (!ABIERTA) return;
    ABIERTA.lista.remove(); ABIERTA.b.setAttribute("aria-expanded", "false"); ABIERTA = null;
  }
  document.addEventListener("mousedown", function (e) {
    if (ABIERTA && !ABIERTA.lista.contains(e.target) && !ABIERTA.b.contains(e.target)) cerrar();
  }, true);
  window.addEventListener("resize", cerrar);
  window.addEventListener("scroll", function (e) { if (ABIERTA && !(e.target && e.target.nodeType === 1 && ABIERTA.lista.contains(e.target))) cerrar(); }, true);
  function barrer(n) {
    if (n.tagName === "SELECT") montar(n);
    else if (n.querySelectorAll) Array.prototype.forEach.call(n.querySelectorAll("select"), montar);
  }
  function empezar() {
    barrer(document.body);
    new MutationObserver(function (ms) {
      ms.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, function (n) { if (n.nodeType === 1) barrer(n); }); });
    }).observe(document.body, { childList: true, subtree: true });
  }
  if (document.body) empezar(); else document.addEventListener("DOMContentLoaded", empezar);
  window.SG.mejorarSelect = montar;
})();

/**
 * 17-nov-2026 · CUÁNTAS REPETIDAS PIDE UN SOBRE, EN CADA GRUPO (la nivelación del álbum, GamificaPro d4a1cdd4).
 * En el PER 16450, 13 reclutas tenían el álbum de 26 completo en la semana 7 de 15: 3 repetidas daban un sobre de 3 cartas, así
 * que una repetida no se perdía nunca y el álbum salía siempre con 28 cartas. Los grupos que nacen en la versión 3 del motor
 * (novedad `cromosNivelados`) piden 5 por el mismo sobre; los de antes (per-16450, versión 1; per-16457, versión 2), 3, como
 * siempre. Los dos números son del motor (`CAMBIO_CROMOS` de functions/mods/stargate.js): el build los lee de allí y los pone
 * en la Nave y en la sesión (`window.SG_CAMBIO_CROMOS`). Nada aquí los escribe a mano; sin ese dato, 3, lo de siempre.
 *
 *   SG.repesPorSobre(proyecto)  el número de ese grupo (`projects/{id}` o su tarjeta): nunca lanza
 *   SG.repesActual()            el del grupo que se está viendo (3 hasta saberlo)
 *   SG.fijarRepes(n)            lo apunta (el grupo leído, o `repetidasPorSobre` de la respuesta del servidor) → ¿ha cambiado?
 *   SG.repesDelGrupo(per)       lee el grupo (la tarjeta, si eres recluta) y lo apunta → promesa: ¿ha cambiado? (null: aún sin motor)
 *   SG.conRepes(texto)          el texto con el número del grupo. Con 3 devuelve EL MISMO texto, sin tocarlo: los grupos
 *                               en marcha ven exactamente lo de antes (batería 161)
 */
(function () {
  window.SG = window.SG || {};
  var PALABRA = { 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez" };
  var entero = function (n) { return typeof n === "number" && isFinite(n) && n >= 1 && Math.floor(n) === n; };
  var cfg = function () { var c = window.SG_CAMBIO_CROMOS; return c && typeof c === "object" ? c : {}; };
  var base = function () { var c = cfg(); return entero(c.repetidas) ? c.repetidas : 3; };
  function repesPorSobre(proyecto) {
    try {
      var c = cfg(), S = window.GP_SDK;
      if (proyecto && entero(c.nivelado) && S && S.sitio && S.sitio.tiene(proyecto, "cromosNivelados")) return c.nivelado;
    } catch (e) {}
    return base();
  }
  var actual = null;
  function repesActual() { return actual == null ? base() : actual; }
  function fijarRepes(n) {
    if (!entero(n)) return false;
    var antes = repesActual(); actual = n;
    return n !== antes;
  }
  function repesDelGrupo(per) {
    var M = window.SG && window.SG.MOTOR;
    if (!per || !M || typeof M.leerGrupo !== "function") return Promise.resolve(null);
    try {
      return Promise.resolve(M.leerGrupo(per)).then(function (d) {
        return fijarRepes(repesPorSobre(d && d.exists && d.exists() ? d.data() : null));
      }, function () { return false; });
    } catch (e) { return Promise.resolve(false); }
  }
  function conRepes(t, n) {
    n = entero(n) ? n : repesActual();
    if (n === 3 || typeof t !== "string" || !t) return t;
    var pal = PALABRA[n] || String(n), Pal = pal.charAt(0).toUpperCase() + pal.slice(1);
    return t.replace(/\b3(\s+(?:cartas\s+)?repetid)/g, n + "$1")
      .replace(/\btres(\s+(?:cartas\s+)?repetid)/g, pal + "$1")
      .replace(/\bTres(\s+(?:cartas\s+)?repetid)/g, Pal + "$1")
      .replace(/\b(llegas a|[Cc]on) 3\b(?!\s*◈)/g, "$1 " + n);
  }
  window.SG.repesPorSobre = repesPorSobre;
  window.SG.repesActual = repesActual;
  window.SG.fijarRepes = fijarRepes;
  window.SG.repesDelGrupo = repesDelGrupo;
  window.SG.conRepes = conRepes;
})();

/*
 * 2-dic · EL REGALO DE LA LLAMADA A FILAS (stargate/ECONOMIA_CROMOS_2026-12.md). Norberto: «Una recompensa aleatoria sería mejor, un
 * cofre o cápsula… no siempre cromos. A veces es solo dinero». La sesión guarda `stargateRegalo`: 'capsula' (lo que viene marcado:
 * GamificaPro la abre al fichar con functions/modCapsula.js), 'sobre' (el sobre de cromos de siempre) o '' (sin regalo). Lo usan la
 * llamada suelta (llamada.js) y la de la sesión (sesion.js): un solo selector, el mismo texto en los dos sitios. Lo vigila
 * pruebas/prueba164_capsula_y_repes.js.
 */
(function () {
  window.SG = window.SG || {};
  var OPCIONES = [
    { v: "capsula", t: "Cápsula al azar", d: "Casi siempre créditos; a veces un sobre y, rara vez, uno raro, uno épico o una participación del sorteo. Quien va por detrás tiene más suerte." },
    { v: "sobre", t: "Sobre de cromos", d: "Tres cartas al azar a cada recluta, como hasta ahora." },
    { v: "", t: "Sin regalo", d: "Solo los xp y los créditos de fichar." }
  ];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (x) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[x]; }); };
  function html(pre, marcado) {
    var m = marcado == null ? "capsula" : marcado, p = esc(pre || "ll");
    return '<fieldset class="ll-regalos" data-regalos="' + p + '"><legend>Regalo a quien fiche</legend>'
      + OPCIONES.map(function (o) {
        var on = o.v === m;
        return '<label class="ll-reg' + (on ? " on" : "") + '"><input type="radio" name="' + p + '-regalo" value="' + o.v + '"' + (on ? " checked" : "") + '>'
          + '<span><b>' + o.t + '</b><small>' + o.d + '</small></span></label>';
      }).join("")
      + '<p class="ll-nota small muted">No toca los xp ni el ranking: es un regalo por venir.</p></fieldset>';
  }
  function leer(root) {
    var r = (root && root.querySelector) ? root.querySelector(".ll-regalos input[type=radio]:checked") : null;
    return r ? r.value : "capsula";
  }
  if (typeof document !== "undefined" && document.addEventListener) {
    document.addEventListener("change", function (e) {
      var t = e.target;
      if (!t || t.type !== "radio" || !t.closest || !t.closest(".ll-regalos")) return;
      Array.prototype.forEach.call(t.closest(".ll-regalos").querySelectorAll(".ll-reg"), function (l) {
        var i = l.querySelector("input"); l.classList.toggle("on", !!(i && i.checked));
      });
    });
  }
  window.SG.regaloLlamada = { html: html, leer: leer, OPCIONES: OPCIONES };
})();
"""

TOUR_JS = r"""// STARGATE — visita guiada con el Capitán (autogenerado por _build_site.py: editar TOUR_JS, no este fichero)
// Empieza en la Nave del Comandante; si la cuenta es de referente (ve «Gestionar grupos»), suma los pasos de crear grupo.
(function(){
  var KEYR='sgTourRol';
  /**
   * 🔴 13-sep · LA VISITA, REHECHA CON LA WEB DE HOY. Empezaba en la portada pública («esta web es tu
   * puesto de mando»), pasaba por el «Registro» de la hoja de cálculo y acababa mandando al «panel
   * del profesorado con el PIN que te dará tu referente». Tres paradas en sitios que ya no existen.
   *
   * 🔴 20-sep · Y OTRA VEZ, porque la Nave del Comandante se rehízo entera. La visita señalaba
   * `.cn-hero`, una clase que ya no existe: el paso 1 se quedaba sin objetivo y, con él, la visita
   * dejaba de detectar al referente —esa comprobación cuelga del paso 1—, así que a un referente NUNCA
   * le salían sus dos pasos. Y contaba «la llamada a filas» (retirada), «Mi gente» (hoy «Reclutas») y
   * «tus notas» (borradas). Ahora recorre lo que hay: la ficha con su desplegable de grupos, el banner
   * con «Empezar la clase», los aros y NEBULA, «Hoy toca» con los retos aún cerrados, la carta del
   * foro firmada, los tickets de salida, el panel embebido y las secciones. Después, el método.
   *
   * Lo del referente no se pregunta: se VE. Si en la barra de arriba está «Gestionar grupos» (solo lo
   * ve el referente), la visita suma sus pasos; si no, no los enseña.
   *
   * Tres claves en cada paso: `espera` (la consola pinta los grupos cuando llega la sesión, así que el
   * paso aguarda a que su objetivo exista), `si` (si el objetivo no aparece —un grupo sin tickets, una
   * cuenta sin panel—, el paso se salta en vez de señalar al vacío) y `rol` (el paso que mira si eres
   * referente). 🔴 El paso con `rol` tiene que señalar algo que EXISTA SIEMPRE en la Nave.
   */
  var BASE=[
   {p:'consola.html',sel:'.cn-ficha',listo:'.cn-secs',espera:1,rol:1,pose:'saluda',t:'Bienvenido a tu Nave',x:'Recluta… perdón: <b>Comandante</b>. Esta es tu <b>Nave del Comandante</b>: tu comandante, tus cifras y, si llevas más de un grupo, el <b>desplegable</b> para saltar de uno a otro. Pulsa el <b>lápiz de tu avatar</b> para elegir tu comandante y el nombre con el que te ve tu alumnado. Te lo enseño en dos minutos.'},
   {p:'consola.html',sel:'.gr-banner',listo:'.cn-secs',espera:1,si:1,pose:'tablet',t:'Cada clase empieza aquí',x:'El banner de tu grupo, con <b>Empezar la clase</b>: la sesión de la semana ya montada (la rueda de al lado dice qué diapositivas salen). Dentro tienes las <b>herramientas de clase</b> —pasar lista, a quién pregunto, premiar, una pregunta, una votación y el tiempo—. Todo lo de este grupo va debajo de este banner.'},
   {p:'consola.html',sel:'.cn-secs',listo:'.cn-secs',espera:1,pose:'senala',t:'Las secciones de tu grupo',x:'<b>Reclutas</b>: tu alumnado, la ficha de cada uno con lo que ha entregado (y, si hace falta, para anular un reto), y el <b>código de clase</b> para quien falte; si alguien pide una subida de nota, brilla la <b>Cola de nota</b>. Después <b>Rankings</b>, el <b>Calendario</b> y, en mando manual, <b>El Zoco</b>, <b>Premios</b> y <b>Enlaces</b>. La última es <b>Contacto</b>: si algo falla, por ahí me llega.'},
   {p:'consola.html',sel:'.pt-panel',listo:'.cn-secs',espera:1,si:1,pose:'tablet',t:'Tu panel de control',x:'El Genially que abre tu alumnado desde su Nave, <b>aquí dentro</b>: lo compruebas sin abrir otra pestaña. Y si prefieres usar el tuyo, <b>Cambiar el enlace</b> y tus reclutas verán ese.'},
   {p:'consola.html',sel:'.c-resumen',listo:'.cn-secs',espera:1,si:1,pose:'brazos',t:'Cómo va tu grupo',x:'Los <b>aros</b> se llenan con el porcentaje; pasa el ratón por encima y te dan la cuenta exacta. Al lado, <b>NEBULA</b>: púlsala y se abre con lo que conviene hacer esta semana. Debajo, <b>quién destaca</b>, con su cara y qué ha hecho — listo para nombrarlos en voz alta.'},
   {p:'consola.html',sel:'.pt-hoy',listo:'.cn-secs',espera:1,si:1,pose:'senala',t:'Hoy toca',x:'Lo de esta semana: el planeta, el calendario con las entregas, los vídeos (se ven aquí mismo, sin salir a YouTube) y <b>todos los retos del tema</b> — los que todavía no están abiertos salen en gris, diciendo en qué semana se desbloquean.'},
   {p:'consola.html',sel:'#ht-foro',listo:'.cn-secs',espera:1,si:1,pose:'pensativo',t:'El mensaje del foro, firmado por ti',x:'Una carta oficial, con la cabecera de STARGATE y, al pie, <b>tu avatar, tu nombre y tu sello</b>. A tu alumnado ya le sale solo en su Nave; si quieres dejarlo también en el foro de la plataforma de UNIR, <b>Copiar</b>. Con <b>Editar</b> escribes tu versión: se guarda en tu ficha, así que vale para todos tus grupos — también para los que crees más adelante.'},
   {p:'consola.html',sel:'.ht-retos',listo:'.cn-secs',espera:1,si:1,pose:'senala',t:'Los retos de este tema',x:'Aquí, <b>todos los retos del tema</b> con cuántos los han hecho: el <b>relámpago</b>, en clase y en quince minutos, recupera a un tripulante; el <b>reto principal</b> deja una evidencia en la Bitácora. Los que aún no se han abierto salen <b>en gris</b>, con su semana. Tu alumnado los registra solo; tú <b>no validas nada</b>: si dudas de una entrega, abres su enlace desde la ficha del recluta y la anulas con un motivo.'},
   {p:'consola.html',sel:'.pt-tk',listo:'.cn-secs',espera:1,si:1,pose:'tablet',t:'Los tickets de salida',x:'Lo que escribió tu escuadrón al cerrar el tema: cada pregunta con su reparto de notas, y sus comentarios. Sale el <b>último tema cerrado</b>, y el desplegable abre los anteriores. Tú decides qué se lee en clase: lo que <b>fijes</b> sale seguro, lo que <b>ocultes</b> no sale, y del resto salen los que quepan en la diapositiva.'},
   {p:'consola.html',sel:'.lnk.solo-referente',listo:'.cn-secs',espera:1,si:1,soloRef:1,pose:'senala',t:'Como referente',x:'Crear un grupo, el equipo docente, los escuadrones, los ajustes y el calendario, mover reclutas, graduar y borrar: en <b>Gestionar grupos</b>, aquí arriba. Lo que se hace una o dos veces por curso, fuera de tu Nave.'},
   {p:'consola.html',sel:'#nav-ayuda .gpm-boton',listo:'.cn-secs',espera:1,pose:'brazos',t:'Ahora nos vamos a la Guía',x:'Hasta aquí, <b>tu Nave</b>: lo de tu grupo. Lo que viene está en la <b>Guía</b> (aquí arriba, en <b>Ayuda ▾ → Guías</b>, con la Academia y el buzón del Mando) y es <b>común a todos los grupos</b>: la base del proyecto —la historia, los retos, el calendario de las 15 semanas y la evaluación—. Pulsa <b>Siguiente</b> y te llevo; al acabar vuelves aquí solo.'},
   {p:'guia.html',sel:'#pers',pose:'brazos',t:'Las voces y la Tripulación Cero',x:'Ya estás en la <b>Guía</b>. <b>NEBULA</b> narra, <b>yo</b> doy las órdenes de cada misión, <b>tú</b> eres el Comandante de tu grupo y <b>Vaeon</b> silencia. Ocho tripulantes esperan a que tu alumnado los recupere, uno por tema. Pulsa cualquier insignia: verás su reto y su frase. Quien hace el relámpago de un tripulante <b>desbloquea su fragmento de vídeo</b> antes que nadie: se coleccionan en <b>El Archivo</b> de su Nave.'},
   {p:'guia.html',sel:'#retos',pose:'tablet',t:'Dos retos por tema',x:'Los dos prácticos. El <b>relámpago</b>, en clase, recupera al tripulante y da su <b>insignia</b>: no cuenta para nota, aunque da 100 xp y __CRED_A__ ◈. El <b>reto principal</b>, en casa, es la experiencia del portfolio del tema (250 xp y __CRED_B__ ◈) y <b>pide su enlace</b>. Los <b>xp</b> suben de nivel y nunca se gastan; los <b>créditos ◈</b> son lo que se canjea. __TOPE_FRASE__'},
   {p:'cronologia.html',sel:'#mapa',pose:'senala',t:'Tu carta de navegación',x:'El mapa de las <b>15 semanas</b>: qué vídeo proyectar, qué reto lanzar, qué insignia entregar y el hito de evaluación. Sin fechas: semanas, como tu aula.'},
   {p:'cronologia.html',sel:'#sem1',pose:'pensativo',t:'La orden del día',x:'Despliega una semana y tendrás la orden completa, con los vídeos reproducibles aquí mismo y el <b>mensaje para el foro de la plataforma de UNIR</b> (aquí va sin firmar; el tuyo, firmado, está en tu Nave). Tu alumnado ya ve su parte solo, en su Nave.'},
   {p:'actividades.html',sel:'#act1',pose:'pensativo',t:'Misiones y evaluación',x:'Las dos misiones mayores, el ePortfolio y el examen con los <b>requisitos oficiales</b>, más los documentos para descargar.'}
  ];
  var REF=[
   {p:'crear.html',sel:'',pose:'tablet',t:'Referente: crear un grupo',x:'Los grupos se crean <b>aquí</b>, con tu cuenta de Google: nombre, tipo REGULAR/PUA, primer día de la semana 1, los enlaces de la clase y el equipo docente. En un minuto queda sembrado entero —los retos, los 8 planetas, la tienda, los escuadrones y el álbum— y sale su <b>código de clase</b>.'},
   {p:'crear.html',sel:'',pose:'senala',t:'Referente: el equipo y la fecha',x:'No hay PIN que repartir. Pones a cada docente con <b>su correo</b> en el equipo y con eso entra en su Nave iniciando sesión con Google; si alguien se va, lo quitas del equipo y deja de entrar. Lo que sí tienes que poner bien es la <b>fecha de la semana 1</b>: marca el ritmo de todo, desde la orden de la semana hasta los desbloqueos de la Nave.'}
  ];
  var FINAL={p:'consola.html',sel:'.cn-ficha',listo:'.cn-secs',espera:1,pose:'pulgar',t:'Listo para el salto',x:'Eso es todo, Comandante. Cuando quieras repasarlo, <b>▶ Visita guiada</b> en la barra de arriba; y las dudas de siempre, en las <a href="guia.html#faq">preguntas frecuentes</a>. Recuerda: <b>una obra que no se documenta, no existe</b>. Corto y cierro.'};
  // v3.35 · VISITAS DE UNA SOLA PÁGINA. La de arriba recorre toda la web; una página puede declarar
  // la suya con `window.SG_TOUR_LOCAL = {clave, pasos:[…]}` — es lo que hace la sala del docente para
  // explicar el ORDEN de lo que tiene que hacer el alumnado. No salta de página y lleva su propia
  // cuenta de «ya vista», para que una no borre a la otra.
  function local(){ return window.SG_TOUR_LOCAL || null; }
  var modo='global';
  function steps(){
    if(modo==='local'){ var L=local(); return (L&&L.pasos)||[]; }
    // lo del referente, solo a quien lo es: fuera de la lista (no «saltado»), para que el contador
    // «N / total» no se coma números por el camino
    var ref = localStorage.getItem(KEYR)==='ref';
    return (ref ? BASE.concat(REF) : BASE.filter(function(x){ return !x.soloRef; })).concat([FINAL]); }
  var KEY='sgTourStep';
  function clavePaso(){ return modo==='local' ? 'sgTour_'+(local().clave||'x')+'_paso' : KEY; }
  function claveHecha(){ return modo==='local' ? 'sgTour_'+(local().clave||'x')+'_hecha' : 'sgTourDone'; }
  // Un paso puede traer un objetivo de reserva: el enlace del que habla no siempre existe (un PER sin
  // formularios publicados todavía), y entonces se señala el bloque que lo contiene.
  function objetivo(s){ var t=document.querySelector(s.sel); return t || (s.sel2 ? document.querySelector(s.sel2) : null); }
  // (29-sep · la consola de ensayo es la consola: la visita no se va a la de verdad para enseñarla)
  function page(){var p=location.pathname.split('/').pop(); return p==='ensayo.html'?'consola.html':(p||'index.html');}
  function qs(){var m=location.search.match(/[?&]tour=(\d+)/); return m?parseInt(m[1],10):null;}
  var ov=null, recien=true, vigia=null, manual=false;
  // mousedown incluido: arrastrar la barra de scroll no dispara «wheel», y ahi tambien manda el usuario
  ['wheel','touchstart','keydown','mousedown'].forEach(function(ev){
    window.addEventListener(ev,function(){manual=true;},{passive:true});});
  function clearTarget(){Array.prototype.forEach.call(document.querySelectorAll('.tour-target'),function(e){e.classList.remove('tour-target');});}
  // v3.30 - EL SCROLL DE LA VISITA. scrollIntoView({block:'center'}) fallaba por dos motivos: al
  // llegar desde otra pagina se dispara mientras el navegador todavia esta colocando su propio
  // scroll, que lo cancela -por eso la visita se quedaba arriba del todo-; y con un objetivo mas
  // alto que la ventana, «centrar» deja el titulo fuera de plano. Ahora la posicion se calcula a
  // mano (debajo de la barra pegajosa y sin que el panel del Capitan tape lo señalado) y se
  // reintenta mientras la pagina siga creciendo, que las miniaturas de YouTube entran tarde.
  function altoBarra(){var n=document.querySelector('.nav'); if(!n) return 0;
    var p=getComputedStyle(n).position; return (p==='sticky'||p==='fixed')?n.getBoundingClientRect().height:0;}
  function donde(tg){
    var arriba=window.pageYOffset||document.documentElement.scrollTop||0;
    var r=tg.getBoundingClientRect(), y=r.top+arriba;
    var vh=document.documentElement.clientHeight, barra=altoBarra(), reserva=0;
    var caja=ov&&ov.querySelector('.tour-box');
    if(caja){var c=caja.getBoundingClientRect(); if(c.right>r.left&&c.left<r.right) reserva=c.height+24;}
    var libre=Math.max(140, vh-barra-reserva);
    var margen=(r.height>libre-32)?20:Math.max(20,(libre-r.height)/2);
    var tope=Math.max(0, document.documentElement.scrollHeight-vh);
    return Math.max(0, Math.min(tope, Math.round(y-barra-margen)));
  }
  function enfocar(tg,instante){
    if(vigia){clearInterval(vigia); vigia=null;}
    if(!tg) return;
    manual=false;
    // El CSS de la web pone html{scroll-behavior:smooth}, asi que hasta el ajuste mas pequeño se
    // convertia en una animacion; y mientras dura, lo que mide el guion no cuadra con lo que se ve
    // en pantalla, asi que el ajuste siguiente salia disparado (se iba 500 px de largo). Los
    // reajustes cortan en seco —y devuelven el CSS a su sitio— y solo el salto de paso es suave.
    function ir(suave){var y=donde(tg), arriba=window.pageYOffset||document.documentElement.scrollTop||0;
      if(Math.abs(y-arriba)<6) return;
      var raiz=document.documentElement, antes=raiz.style.scrollBehavior;
      if(!suave) raiz.style.scrollBehavior='auto';
      try{window.scrollTo({top:y,behavior:suave?'smooth':'auto'});}catch(e){window.scrollTo(0,y);}
      if(!suave) raiz.style.scrollBehavior=antes;}
    ir(!instante);
    // En la web de verdad la pagina sigue moviendose MUCHO despues de que el guion arranque: las
    // fotos entran sin medidas puestas y lo empujan todo. Asi que no basta con reintentar un par de
    // segundos: se insiste hasta que el objetivo lleve tres vueltas quieto y la pagina este cargada
    // del todo (con tope de 9 segundos), y se suelta el volante en cuanto el usuario toca la rueda.
    var t0 = new Date().getTime(), antes = null, quietas = 0;
    if (document.readyState !== 'complete')
      window.addEventListener('load', function(){ if(!manual) ir(false); });
    setTimeout(function(){
      if (manual) return;
      vigia = setInterval(function(){
        if (manual) { clearInterval(vigia); vigia=null; return; }
        var pos = Math.round(tg.getBoundingClientRect().top + (window.pageYOffset||document.documentElement.scrollTop||0));
        if (pos === antes) quietas++; else { quietas = 0; antes = pos; }
        ir(false);
        if ((document.readyState === 'complete' && quietas >= 3) || new Date().getTime()-t0 > 9000) {
          clearInterval(vigia); vigia = null;
        }
      }, 220);
    }, instante ? 120 : 700);
  }
  var esperando=null, sentido=1;
  function render(i, intento){
    var S=steps(); var s=S[i]; if(!s) return end();
    if(s.p&&s.p!==page()){localStorage.setItem(KEY,String(i)); location.href=s.p+'?tour='+i; return;}
    localStorage.setItem(clavePaso(),String(i));
    clearTarget();
    var tg=s.sel?objetivo(s):null;
    // la página aún no ha pintado lo que se señala (la Nave espera a la sesión): se aguarda, pero
    // solo mientras la página no esté lista (`listo`: sus grupos ya pintados). Lista y sin objetivo,
    // el objetivo no va a llegar: no se hace esperar a nadie.
    var lista = !s.listo || !!document.querySelector(s.listo);
    if(!tg && s.sel && s.espera && !lista && (intento||0) < 30){
      clearTimeout(esperando); esperando=setTimeout(function(){ render(i,(intento||0)+1); }, 250); return; }
    // si el paso depende de algo que en esta cuenta no existe (la zona del referente), se salta
    if(!tg && s.si){ var k=i+sentido; if(k>=0 && k<S.length) return render(k); }
    // y lo del referente se decide ANTES de pintar el contador, para que «1 / N» no cambie de N al paso 2
    if(s.rol && tg){ try{ localStorage.setItem(KEYR, document.querySelector('.lnk.solo-referente:not([hidden])') ? 'ref' : 'doc'); }catch(e){} S=steps(); }
    if(tg){tg.classList.add('tour-target'); if(tg.tagName==='DETAILS') tg.open=true;}
    if(!ov){ov=document.createElement('div'); ov.className='tour'; document.body.appendChild(ov);}
    var btns = s.ask
      ? '<button type="button" class="tour-rol primary" data-rol="ref"><img class=ico src=assets/img/iconos/p/envivo.png alt> Sí, soy referente</button>'
        +'<button type="button" class="tour-rol" data-rol="doc"><img class=ico src=assets/img/iconos/p/medalla.png alt> Imparto clases</button>'
        +'<button type="button" class="tour-exit">Salir</button>'
      : '<button type="button" class="tour-prev"'+(i===0?' disabled':'')+'>← Anterior</button>'
        +'<button type="button" class="tour-next primary">'+(i===S.length-1?'Terminar ✓':'Siguiente →')+'</button>'
        +'<button type="button" class="tour-exit">Salir</button>';
    ov.innerHTML='<div class="tour-box"><img class="tour-cap" src="assets/img/capitan/'+s.pose+'.png" alt="El Capitán">'
      +'<div class="tour-panel"><div class="tour-step">Visita guiada · '+(i+1)+' / '+S.length+'</div><h3>'+s.t+'</h3><p>'+s.x+'</p>'
      +'<div class="tour-btns">'+btns+'</div></div></div>';
    if(s.ask){ Array.prototype.forEach.call(ov.querySelectorAll('.tour-rol'),function(b){ b.onclick=function(){ localStorage.setItem(KEYR,b.getAttribute('data-rol')); render(i+1); }; }); }
    else { ov.querySelector('.tour-prev').onclick=function(){sentido=-1; render(i-1);};
           ov.querySelector('.tour-next').onclick=function(){sentido=1; if(i===S.length-1) end(); else render(i+1);}; }
    ov.querySelector('.tour-exit').onclick=end;
    ov.classList.add('open');
    enfocar(tg,recien); recien=false;   // el panel ya esta puesto: ahora se sabe cuanto tapa
  }
  function end(){localStorage.removeItem(clavePaso()); localStorage.setItem(claveHecha(),'1'); clearTarget();
    if(ov){ov.classList.remove('open'); ov.innerHTML='';}
    if(qs()!==null) history.replaceState(null,'',location.pathname);}
  document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.tour-start'); if(b){e.preventDefault();
    // El botón de la barra enseña LA VISITA DE ESTA PÁGINA si la hay y ya está pintada. Si todavía
    // no lo está —en la sala del docente hay que pasar el PIN antes—, no habría nada que señalar,
    // así que hace lo de siempre: la visita general de la web.
    var L=local();
    modo=(L&&L.pasos&&L.pasos.length&&document.querySelector(L.pasos[0].sel))?'local':'global';
    recien=true; render(0);}});
  // La página avisa cuando ya tiene algo que enseñar (ver clase.js). Se ofrece una sola vez.
  var ofrecida=false;
  window.sgTour={
    empezarLocal:function(){ var L=local(); if(!L)return; modo='local'; recien=true; render(0); },
    ofrecerLocal:function(){
      var L=local(); if(!L||ofrecida||localStorage.getItem('sgTour_'+(L.clave||'x')+'_hecha')) return;
      if(!document.querySelector(L.pasos[0].sel)) return;
      ofrecida=true;
      // una invitación cada vez: la de la visita general pudo quedarse abierta en la pantalla anterior
      Array.prototype.forEach.call(document.querySelectorAll('.tour-invite'),function(x){x.remove();});
      var inv=document.createElement('div'); inv.className='tour-invite';
      inv.innerHTML='<img src="assets/img/capitan/saluda.png" alt=""><div><b>'+(L.invita||'¿Te enseño esta sala?')+'</b><br>'
        +(L.invita2||'Sobre todo, el orden en que tu alumnado tiene que hacer las cosas.')+'</div>'
        +'<button type="button" class="tour-aqui">Empezar</button><button type="button" class="x" aria-label="Cerrar">✕</button>';
      document.body.appendChild(inv);
      inv.querySelector('.x').onclick=function(){inv.remove(); localStorage.setItem('sgTour_'+(L.clave||'x')+'_hecha','1');};
      inv.querySelector('.tour-aqui').onclick=function(){inv.remove(); window.sgTour.empezarLocal();};
    }};
  // al saltar de pagina en pagina, el navegador restaura SU scroll y se lleva por delante el nuestro
  var q=qs(); if(q!==null){ try{ if('scrollRestoration' in history) history.scrollRestoration='manual'; }catch(e){} render(q); }
  // 🔴 9-sep · LA INVITACION SE MUDA A LA GUIA. Vivia en index.html cuando index.html ERA el puesto
  // de mando. Desde que la portada es la puerta publica del proyecto, el globo del Capitan le
  // preguntaba «¿primera vez en el puesto de mando?» a cualquiera que pasara por ahi — a un
  // estudiante, a alguien de fuera. Ahora saluda en guia.html, la primera parada de quien lee el
  // metodo. 🔴 12-sep · «Soy docente» ya NO lleva a la guia sino a consola.html: quien pulsa eso
  // quiere ENTRAR, no leer, y la guia es un documento.
  // 🔴 13-sep · Y SALUDA SOBRE TODO EN «MIS GRUPOS», que es donde aterriza el docente al entrar: la
  // guía era la primera parada de quien leía el método, pero hoy la primera parada es su puesto de
  // mando. Allí espera a que estén pintados sus grupos (sin sesión no hay nada que enseñar) y no sale
  // dentro de un grupo abierto, que tiene su propia visita.
  function invitar(){
    if(localStorage.getItem('sgTourDone') || localStorage.getItem(KEY) || document.querySelector('.tour-invite')) return;
    var inv=document.createElement('div'); inv.className='tour-invite';
    inv.innerHTML='<img src="assets/img/capitan/saluda.png" alt=""><div><b>¿Primera vez en tu Nave del Comandante?</b><br>Te lo enseño en dos minutos.</div><button type="button" class="tour-start">Empezar</button><button type="button" class="x" aria-label="Cerrar">✕</button>';
    document.body.appendChild(inv);
    inv.querySelector('.x').onclick=function(){inv.remove(); localStorage.setItem('sgTourDone','1');};
    inv.querySelector('.tour-start').addEventListener('click',function(){inv.remove();});
  }
  if(q===null && page()==='guia.html') invitar();
  if(q===null && page()==='consola.html'){
    var vueltas=0, vigila=setInterval(function(){
      if(document.querySelector('.cn-secs')){ clearInterval(vigila); invitar(); }   // (19-sep · la Nave del Comandante ya está pintada)
      else if(++vueltas>60) clearInterval(vigila);
    }, 300);
  }
})();
"""

os.makedirs(os.path.join(HERE,"assets","js"),exist_ok=True)
_cardv = hashlib.md5(b"".join(open(os.path.join(HERE,"assets","img","tarjetas",k+"_carta.png"),"rb").read() for k in CARDS)).hexdigest()[:10]
js = (JS_TEMPLATE.replace("__BADGE__", json.dumps(BADGE_INFO, ensure_ascii=False))
                 .replace("__CARDS__", json.dumps(CARD_TITLES, ensure_ascii=False))
                 .replace("__CARDV__", _cardv)
                 .replace("__MONEDA__", json.dumps(MONEDA, ensure_ascii=False))
                 .replace("__RANGOS__", json.dumps(RANGOS, ensure_ascii=False))
                 .replace("__NIVELES__", json.dumps([list(n) for n in NIVELES], ensure_ascii=False))
                 .replace("__XPVIAJE__", json.dumps(XP_VIAJE, ensure_ascii=False)))
GB.js_valido("stargate.js", js)   # (antes _js_valido: el JS generado se comprueba ANTES de escribirlo)
open(os.path.join(HERE,"assets","js","stargate.js"),"w",encoding="utf-8").write(js)
open(os.path.join(HERE,"assets","js","tour.js"),"w",encoding="utf-8").write(
  TOUR_JS.replace("__CRED_A__", str(CREDITOS["relampago"])).replace("__CRED_B__", str(CREDITOS["retoB"]))
         .replace("__TOPE_FRASE__", ("Nadie registra más de %d retos por semana." % TOPE_RETOS_SEMANA) if TOPE_RETOS_SEMANA else "Sin tope: a su ritmo, y si alguien registra muchos de golpe, su docente lo ve."))

# 🔴 Y TODOS los .js del sitio, no solo los generados aquí. El 27-ago se desplegó un `recluta.js`
# con una línea metida entre un `if` y su `else if`: el fichero entero dejaba de compilar y la Nave
# se quedaba EN BLANCO para todos los grupos. Nadie lo cantó — el banco prueba el Apps Script, no el
# JS del navegador—, y se descubrió porque un profesor dijo «no se puede hacer nada aquí».
# Un fichero roto no se puede desplegar: el build se para.
_dir_js = os.path.join(HERE, "assets", "js")
_n = GB.comprobar_js([_dir_js])
print("js: los %d ficheros de assets/js compilan" % _n)

# ================= CÓMO SE HIZO (comosehizo.html) =================
# Norberto quiso una página propia: «hacer clic e ir a otra página con todo explicado». La portada
# se queda con el adelanto y el botón; aquí cabe el detalle sin apretar.
# 🔴 PÚBLICA: sin puerta.js. Es la cara del proyecto hacia fuera, igual que la portada.
casting_html = "\n".join(
  '<tr><td><b>{n}</b><em>{p}</em></td><td>{v}</td><td class="nota">{a}</td></tr>'.format(
     n=n_, p=p_, v=v_, a=a_) for n_, p_, v_, a_ in CASTING)

COMOSEHIZO = head("STARGATE · Cómo se hizo",
  "El proceso real detrás de STARGATE: la narrativa a cuatro manos, el casting de voces, las anclas "
  "de personaje, los modelos y los borradores. Contado con los datos de producción.",
  "comosehizo", publica=True) + f'''
<header class="hero"><div class="kicker">Cómo se hizo</div>
<h1>Esto lo ha montado un profesor</h1>
<p>Sin estudio, sin productora y sin equipo: un docente, un ordenador y cuatro herramientas. Lo cuento entero —incluida la parte fea— porque la pregunta que más me hacen
al enseñarlo es «¿y esto cuánto cuesta encargarlo?», y la respuesta es que no se encargó.</p>
<p style="margin-top:18px"><span class="pill">{len(V)} vídeos</span><span class="pill">8 planetas</span>
<span class="pill">{N_INSIGNIAS} insignias</span><span class="pill">{len(CROMOS)} cartas</span></p>
</header>

<section><div class="wrap">
<div class="eyebrow teal">Las herramientas</div><h2>Una que dirige y tres que ejecutan</h2>
{comohizo_html}
<!-- 🔴 Si hay botones, se dice que son de afiliado y que gana cada parte. Ver bateria 43. -->
<p class="small muted" style="margin-top:14px">Los botones son <b>enlaces de afiliado</b>, y se dice
para que lo sepas. Donde la herramienta lo ofrece, <b>quien entra por ahí se lleva un descuento o un
crédito de bienvenida</b>; y en todos los casos este proyecto recibe créditos que se reinvierten en
seguir ampliando la aventura. Puedes ir a sus webs directamente y no pasa nada.</p>
<!-- 🔴 Los logos son de sus dueños y se usan para DECIR QUE SE USARON, nada mas. La politica de
     afiliados de OpenArt prohibe expresamente dar a entender una relacion que no existe. -->
<p class="small muted">Los logos pertenecen a sus respectivas empresas y aparecen aquí solo para
identificar las herramientas que se usaron. <b>Este proyecto no está afiliado a ninguna de ellas
ni cuenta con su respaldo</b>.</p>

<div class="two" style="margin-top:30px">
<div>
<h3>La pieza que no se ve: MCP</h3>
<p class="small">Es un estándar que permite conectar herramientas externas a Claude para que pueda
usarlas <b>durante la conversación</b>, sin que nadie copie y pegue de una ventana a otra. Pedir una
imagen, recibirla, decir «el casco más oscuro» y que la siguiente salga corregida — todo en el mismo
hilo.</p>
<p class="small">Eso es lo que convierte un rato de trabajo en algo terminado: no es que la máquina
haga el proyecto, es que <b>deja de haber costuras</b> entre pensar, escribir, dibujar y montar.</p>
</div>
<div>
<h3>Y lo que sigue siendo trabajo humano</h3>
<p class="small">La narrativa, la decisión pedagógica de qué se evalúa y qué no, el criterio para
tirar a la basura lo que no funcionaba y <b>revisarlo todo</b>. Las herramientas aceleran; no
deciden. Los ocho planetas son ocho temas de verdad, con sus rúbricas y su programación oficial
detrás.</p>
</div>
</div>
</div></section>

<section><div class="wrap">
<div class="eyebrow teal">El proceso</div><h2>De una idea a diecisiete vídeos</h2>
<p class="lead small">Sin saltarse la parte fea, que es la que más se calla.</p>
<div class="pasos-proc">{proceso_html}</div>
<div class="cifras">{cifras_html}</div>
<p class="small muted">Estas cifras se cuentan solas del disco cada vez que se publica esta web: si
mañana hay tres planos más, aquí lo pone.</p>
</div></section>

<section><div class="wrap">
<div class="eyebrow amber">El casting</div>
<h2 class="con-logo"><span class="logo-app peq"><img src="assets/img/logos/elevenlabs.svg" alt="ElevenLabs" loading="lazy"></span> Nueve voces con nombre y apellidos</h2>
<p class="lead">Cada tripulante tiene una voz elegida a mano en <b>ElevenLabs</b>, con acentos de
varios países <b>a propósito</b>: la Tripulación Cero se reclutó por todo el mundo, y se nota al
oírla. No todas salieron a la primera.</p>
<div class="scroll-x"><table class="casting">
<tr><th>Personaje</th><th>Voz</th><th>Por qué esa</th></tr>
{casting_html}
</table></div>
<p class="small muted">Los <b>recasts</b> están en la tabla a propósito. Una voz que no encaja se
nota en el primer segundo, y arreglarlo es una llamada — no rehacer el vídeo.</p>
</div></section>

<section><div class="wrap">
<div class="eyebrow teal">Las decisiones</div><h2>Por qué así y no de otra manera</h2>
<div class="grid cols-2">
<div class="card"><h3>Un sufijo de estilo, repetido en todas</h3><p class="small">Todas las imágenes
llevan pegada la misma coletilla: <i>«cinematic sci-fi, dark teal and electric blue palette, amber
accents, volumetric light, full-frame no letterbox, 16:9»</i>. Es aburrido y es justo lo que hace
que ocho planetas distintos parezcan la misma galaxia.</p></div>
<div class="card"><h3>Anclas, no descripciones</h3><p class="small">Describir a un personaje con
palabras da un parecido distinto cada vez. Las <b>anclas</b> se crearon <b>subiendo los originales</b>,
no regenerándolos. Y si en un plano hay varios personajes hay que pasarlas <b>todas</b>, o el modelo
se inventa al que falta: eso se aprendió fallando.</p></div>
<div class="card"><h3>Imágenes quietas, animadas después</h3><p class="small">Generar vídeo entero
para cada plano sería carísimo. Casi todo son <b>imágenes fijas con paneo real</b> —no solo zoom—
sobre un lienzo mucho más grande, para que no tiemblen. El vídeo generado se reserva para los planos
que de verdad lo piden.</p></div>
<div class="card"><h3>Los vídeos no nombran aplicaciones</h3><p class="small">Ni una herramienta
concreta dentro de la narrativa: solo conceptos. Así el material <b>no caduca</b> cuando una app
cambia de nombre o desaparece. Lo actual va en los mensajes semanales, que sí se reescriben.</p></div>
</div>
</div></section>

<section><div class="wrap">
<div class="two">
<div>
<div class="eyebrow amber">Si te sirve</div><h2>Cógelo</h2>
<p class="lead">Está contado para eso. Si das clase y quieres montar algo parecido en tu asignatura,
lo que necesitas no es un equipo: es tiempo, criterio para tirar lo que no funciona y aguantar los
borradores.</p>
<p><a class="btn primary" href="index.html">Ver el proyecto ↗</a></p>
</div>
<div class="trio trio-amenaza"><img src="assets/img/personajes/nebula.png" alt="NEBULA"><img src="assets/img/capitan/brazos.png" alt="El Capitán"><img src="assets/img/personajes/vaeon.png" alt="General Vaeon"></div>
</div>
</div></section>
''' + FOOT

# ================= AYUDA PARA EL ALUMNADO (ayuda.html) =================
# 🔴 PÚBLICA y sin PIN: la usa el alumnado, que no tiene. Nace de dos grabaciones de pantalla de
# Norberto (11-sep) — los GIF salen de ahí, no de una reconstrucción.
# ================= v3.64 · POLÍTICA DE PRIVACIDAD =================
# 🔴 Pública a propósito, y sin la puerta del PIN: Google la EXIGE accesible sin iniciar sesión para
# publicar la aplicación de «Iniciar sesión con Google», y el alumnado tiene derecho a leerla antes
# de pulsar el botón. Una política detrás de un PIN no es una política.
# Se describe lo que el sistema hace DE VERDAD, no lo que quedaría bonito: si mañana cambia lo que
# se recoge, esto se cambia el mismo día.
# 5-oct-2026 · con el CONSENTIMIENTO (Norberto, de baja: aprobado el 5-oct). La versión y la fecha salen de _site_data.py
# (PRIVACIDAD_V): son las mismas que guarda el alistamiento con lo que se firma y las que mira la Nave para preguntar una vez.
# 18-oct · ya se nombra la IA que se usa (Claude, de Anthropic): Norberto lo aprobó y hay que contarla como encargado del tratamiento.
_CONTACTO_A = '<a href="mailto:' + PRIVACIDAD_CONTACTO + '">' + PRIVACIDAD_CONTACTO + '</a>'
_CONSENT_JSON = json.dumps({"v": PRIVACIDAD_V, "texto": CONSENTIMIENTO_TEXTO, "contacto": PRIVACIDAD_CONTACTO}, ensure_ascii=False)
# 10-oct · y lo mismo con la piel, para la pieza común de la Nave (assets/js/consentimiento.js lee `window.GP_CONSENTIMIENTO`).
# «</» se escapa: va dentro de un <script>.
# 18-oct · con `pide` (PRIVACIDAD_PIDE): la versión nueva se publica sin sacar la ventana a quien aceptó desde el 11-oct
_CONSENT_PIEZA_JSON = json.dumps({"v": PRIVACIDAD_V, "pide": PRIVACIDAD_PIDE, "texto": CONSENTIMIENTO_TEXTO, "contacto": PRIVACIDAD_CONTACTO, "enlace": "privacidad.html",
                                  "piel": CONSENTIMIENTO_PIEL}, ensure_ascii=False).replace("</", "<\\/")
# 7-oct · LA INVESTIGACIÓN DEL TICKET (voluntaria y aparte): su texto y su versión, para la Nave y el ticket
# (assets/js/investigacion.js). «</» se escapa: va dentro de un <script>. 10-oct · la pieza es del motor (GamificaPro
# sdk/investigacion.js) y lee `window.GP_INVESTIGACION`, con la piel de STARGATE.
_INVESTIGACION_JSON = json.dumps({"v": INVESTIGACION_V, "titulo": INVESTIGACION_TITULO, "texto": INVESTIGACION_TEXTO,
                                  "acepto": INVESTIGACION_ACEPTO, "contacto": PRIVACIDAD_CONTACTO, "piel": INVESTIGACION_PIEL},
                                 ensure_ascii=False).replace("</", "<\\/")
PRIVACIDAD = head("STARGATE · Política de privacidad",
  "Qué datos recoge STARGATE, para qué, quién los ve y cómo pedir que se borren.",
  "", publica=True) + '''
<header class="hero"><div class="kicker">Última actualización: ''' + PRIVACIDAD_FECHA + ''' · Versión ''' + PRIVACIDAD_V + '''</div>
<h1>Política de privacidad</h1>
<p>STARGATE · La Bitácora Estelar es el <b>proyecto gamificado del Máster en Tecnología Educativa de
la UNIR</b>. Esta página cuenta, sin rodeos, qué datos se recogen, para qué sirven, quién puede
verlos y cómo pedir que se borren. <b>Participar es voluntario</b> y se hace con tu consentimiento.</p></header>

<section><div class="wrap">

<h2>1 · Quién trata los datos</h2>
<p>El equipo docente del máster, encabezado por <b>Norberto Cuartero</b>, con fines docentes y de
<b>investigación educativa</b> (su tesis doctoral y artículos científicos; punto 9). Para cualquier cosa relacionada con tus datos: ''' + _CONTACTO_A + '''.</p>
<p>También puedes dirigirte a la <b>Delegación de Protección de Datos de la UNIR</b> por los cauces que la
universidad ofrece a su alumnado.</p>

<h2>2 · Por qué se pueden tratar: tu consentimiento</h2>
<p>Los datos se tratan porque <b>tú das tu consentimiento</b> (artículo 6.1.a del Reglamento General de
Protección de Datos). Al alistarte marcas una casilla que dice:</p>
<p class="small"><i>«''' + CONSENTIMIENTO_TEXTO + '''»</i></p>
<p>Ese consentimiento cubre usar STARGATE y que tus datos se usen, sin tu nombre, en la investigación del punto 9.</p>
<p>Se guarda que lo aceptaste, cuándo y la versión de esta página que aceptaste. Quien se alistó antes de
la versión del 11 de octubre de 2026 lo confirma una vez, la próxima vez que entra en su Nave; los cambios
de esta versión no hace falta volver a aceptarlos.</p>
<p><b>Es voluntario:</b> si prefieres no usar STARGATE, díselo a tu docente y se acuerda otra forma de
seguir la asignatura. Y puedes retirar el consentimiento cuando quieras (punto 10); retirarlo no
afecta a lo que se hizo antes.</p>
<p>La <b>investigación</b> (el ticket de salida con seudónimo y el análisis de tus textos) lleva su propio consentimiento, aparte y voluntario (punto 8).</p>

<h2>3 · Qué datos se recogen</h2>
<p>Solo lo necesario para que el juego funcione.</p>

<h3>Al iniciar sesión con Google (es la única forma de entrar)</h3>
<p>Se recibe <b>tu dirección de correo y tu nombre público</b>. En concreto:</p>
<ul>
<li><img class=ico src=assets/img/iconos/p/candado.png alt> <b>No</b> se recibe ni se pide tu contraseña.</li>
<li><img class=ico src=assets/img/iconos/p/candado.png alt> <b>No</b> hay acceso a tu Drive, tu Gmail, tus contactos ni tus documentos. La pantalla de
  permisos de Google lo dice: solo «ver tu dirección de correo electrónico».</li>
<li>El correo sirve para <b>encontrar tu ficha</b>, para que nadie pueda registrar misiones ni
  canjear recompensas haciéndose pasar por ti y para el correo de bienvenida (punto 4).</li>
</ul>

<h3>Lo que escribes tú</h3>
<ul>
<li><b>Nombre y apellidos</b>, para que el profesorado sepa a quién corresponde cada progreso.</li>
<li><b>Alias de recluta</b>: el nombre que se ve en público.</li>
<li><b>Quién imparte tu clase</b>, para que tu docente vea tu progreso.</li>
<li><b>El enlace a tu Bitácora</b> (tu ePortfolio) y las evidencias de cada misión.</li>
<li>Una <b>biografía breve</b> de tu personaje, si quieres escribirla.</li>
<li>Las <b>dudas que envías</b> al equipo docente desde «Pregunta a NEBULA» (punto 5).</li>
<li><b>Tu ciudad y tu país</b> (o solo tu país) y tu <b>rango de edad</b>, si quieres decirlos. Se preguntan una vez: la ciudad, al fichar
  en la llamada a filas; la edad, después, al entrar en tu Nave; siempre con «Ahora no». La ciudad sirve para que tu personaje se encienda
  en el globo de tu tripulación: la ven <b>tu grupo y su equipo docente</b>, con las coordenadas de la ciudad (nunca más finas), y puedes
  marcar «Mostrar solo mi país». <b>Tu edad no la ve nadie</b>: solo cuenta en las cifras del grupo (cuántos hay de cada rango), también
  para la investigación, siempre sin nombre.</li>
</ul>

<h3>Lo que genera el juego</h3>
<p>Misiones completadas, experiencia, nivel, créditos, insignias, cartas, héroes y recompensas
canjeadas; cuándo fichas en la llamada a filas de cada clase; tus respuestas y votos en las
actividades en directo; tus compras en el Bazar, lo que intercambias en el Zoco y tus
participaciones en los sorteos. Y la constancia de tu consentimiento (punto 2).</p>

<h3>Los tickets de salida</h3>
<p><b>No llevan tu nombre.</b> Si aceptas la investigación (voluntaria), llevan un seudónimo: solo el
investigador puede saber que es tuyo, y cada consulta queda registrada (punto 8). Sirven
para que el docente sepa qué ha quedado flojo en clase, no para saber quién lo dijo.</p>

<h3>En tu navegador</h3>
<p>La web guarda en tu propio navegador tu sesión y algunas preferencias (por ejemplo, qué
bienvenidas de NEBULA has visto). <b>No hay cookies de publicidad ni de analítica.</b></p>

<h2>4 · El correo de bienvenida</h2>
<p>Al alistarte recibes <b>un único correo</b> que te recuerda con qué cuenta te has inscrito, para que
entres siempre con la misma. Lleva tu nombre, tu alias, tu grupo y tu Comandante. Sale de <b>una cuenta
de Google del equipo docente</b>, mediante Google Apps Script. No es publicidad y no hay más envíos
automáticos al alumnado.</p>

<h2>5 · El canal de ayuda («Pregunta a NEBULA»)</h2>
<ul>
<li><b>NEBULA contesta sola</b> con respuestas fijas que vienen ya escritas en la web. La búsqueda se hace
  en tu navegador: lo que le preguntas a NEBULA <b>no se envía a ningún sitio</b>.</li>
<li>Si NEBULA no sabe la respuesta y pulsas <b>«Enviar mi duda»</b>, tu mensaje llega al buzón del equipo
  docente con tu alias, tu grupo y el correo de tu cuenta (para saber que es tuyo). La respuesta te
  aparece en tu chat.</li>
<li>Las respuestas las prepara <b>NEBULA, la asistente de IA de la Nave (Claude, de Anthropic)</b>, con la
  información comprobada de la plataforma; lo que pide cambiar algo, las quejas y lo que no sabe se lo pasa a
  una persona del equipo docente, que lo contesta. Tu mensaje y los datos que lo acompañan pueden ser tratados
  por ese proveedor (punto 6). <b>No escribas en tus dudas datos personales que no hagan falta.</b></li>
<li>Para cuidar el servicio, se <b>cuenta cuántas veces usas</b> el asistente de IA (solo el número por día y de qué
  tipo: duda, charla o mensaje sin sentido; <b>no el texto</b>). Si se hace mal uso (insultos, mensajes sin sentido o un
  uso excesivo), el asistente se <b>desactiva unos días solo para ti</b> y tus mensajes los lee una persona del equipo.</li>
</ul>

<h2>6 · Dónde se guardan y quién presta el servicio</h2>
<ul>
<li><b>Google</b> (Firebase y Google Cloud) es el proveedor de la infraestructura: el inicio de sesión, la
  base de datos (<b>que está en Europa</b>), el almacenamiento de imágenes y las funciones del servidor
  (<b>que están en Estados Unidos</b>), dentro de un proyecto gestionado por el equipo docente del máster. La conexión va cifrada y las reglas de la base de datos impiden que nadie lea
  la ficha de otra persona.</li>
<li>Los <b>tickets de salida</b> no llevan tu nombre y se guardan en la propia plataforma: solo tus
  respuestas y el nombre de tu Comandante, para que cada docente vea lo de su escuadrón. Si aceptas la
  investigación (voluntaria), llevan un seudónimo: solo el investigador puede saber que es
  tuyo, y cada consulta queda registrada (punto 8). (Los de grupos anteriores
  al 5 de octubre de 2026 se recogieron con un formulario y una hoja de cálculo de Google.)
  El correo de bienvenida sale por Google Apps Script (punto 4).</li>
<li>Las páginas de la web (que no guardan tus datos) se sirven desde un <b>alojamiento web</b> que, como
  cualquier servidor, registra técnicamente las visitas.</li>
<li>Los vídeos de YouTube se insertan en su <b>modo de privacidad mejorada</b>.</li>
<li><b>Transferencias internacionales.</b> Google puede tratar datos fuera del Espacio Económico Europeo;
  cuando lo hace, se ampara en las <b>cláusulas contractuales tipo</b> aprobadas por la Comisión Europea,
  que forman parte de sus condiciones de tratamiento de datos.</li>
<li><b>Anthropic</b> (Anthropic, PBC, en Estados Unidos) presta la inteligencia artificial de los puntos 5 y 8
  como <b>encargado del tratamiento</b>, con sus condiciones comerciales: <b>no usa lo que recibe para entrenar
  sus modelos</b> y conserva lo que recibe y lo que devuelve <b>como mucho 30 días</b>, salvo lo que necesite
  guardar más tiempo por la seguridad del servicio. Sus servidores están en <b>Estados Unidos</b>: es una
  <b>transferencia internacional</b>, amparada en las <b>cláusulas contractuales tipo</b> de la Comisión Europea
  que forman parte de su acuerdo de tratamiento de datos.</li>
</ul>

<h2>7 · Quién puede verlos</h2>
<ul>
<li><b>El profesorado de tu asignatura.</b> Cada docente ve a su grupo.</li>
<li><b>El equipo docente que atiende el buzón</b> ve las dudas que le envías.</li>
<li><img class=ico src=assets/img/iconos/p/candado.png alt> <b>El tablero público de clase enseña SOLO tu alias</b>, tu avatar y tus puntos. Nunca tu
  correo ni tu nombre real, ni siquiera si el docente comparte pantalla. Está construido así a
  propósito: esos datos no salen del servidor.</li>
<li><b>Si participas en la investigación</b>, solo el investigador puede saber qué seudónimo
  es tuyo (punto 8).</li>
<li><b>Nadie más</b>, fuera de los proveedores de servicio de los puntos 5, 6 y 8. No se venden, no se ceden,
  no se usan para publicidad y no hay analítica ni rastreo de terceros en esta web.</li>
</ul>

<h2>8 · La investigación (voluntaria)</h2>
<p><b>Norberto Cuartero</b>, docente del máster, investiga para su tesis doctoral y para publicaciones
científicas cómo evoluciona la opinión del alumnado a lo largo de un curso gamificado. Participar es
<b>aparte y voluntario</b>: se te pregunta en tu Nave y en la página del ticket, y la casilla no viene marcada.</p>
<ul>
<li><b>Qué se trata.</b> Tus respuestas al ticket de salida, las mismas de siempre, con un <b>seudónimo</b>: un
  código que es siempre el mismo para ti en STARGATE. No contiene tu nombre ni tu correo, y no se puede
  deshacer sin una clave secreta que custodia el investigador. Y, con ese mismo código, <b>lo que escribes en
  STARGATE</b>: las reflexiones de tus retos, tus comentarios a las de otras personas y las respuestas
  abiertas del ticket. No se recoge ningún dato nuevo.</li>
<li><b>Con ayuda de inteligencia artificial.</b> Ese análisis lo hace cada noche la <b>inteligencia artificial
  Claude, de Anthropic</b> (en Estados Unidos, con cláusulas contractuales tipo; no usa lo que recibe para
  entrenar sus modelos): etiqueta cada texto con temas como la motivación, la dificultad o la utilidad para tu
  aula. <b>Antes de enviarlo se borran tu nombre, los de tu grupo, correos, teléfonos y documentos</b>, y no se
  envía quién lo escribió. El resultado no lo ve tu Comandante ni nadie de la clase, y <b>no cambia tu nota, tu
  xp ni tus créditos</b>. No pongas en tus textos datos personales que no hagan falta.</li>
<li><b>Para qué.</b> Solo investigación educativa: resultados de conjunto o con seudónimo, <b>nunca</b> con tu
  nombre ni con nada que te identifique. Si se citara una frase tuya, se quitaría antes lo que pudiera
  reconocerte.</li>
<li><b>Por qué se puede.</b> Por tu consentimiento para esto (artículo 6.1.a del RGPD), distinto del de usar
  STARGATE (punto 2). Se guarda que aceptaste, cuándo y la versión del texto; y también cuándo lo retiras.</li>
<li><b>Quién.</b> Solo el investigador puede saber que un código es tuyo, con la clave. Cada vez que la
  usa queda registrado: cuándo y de qué grupo. El profesorado sigue viendo las respuestas sin nombre; tus compañeros, nunca.</li>
<li><b>Cuánto tiempo.</b> Como el resto de tus datos (punto 9): no se borran al terminar el curso, se
  conservan mientras sirvan a la investigación. Si pides que se borre lo tuyo, se borran también tu
  seudónimo y tu consentimiento.</li>
<li><b>Cómo retirarlo.</b> Cuando quieras y sin dar explicaciones, en tu Nave o en la página del ticket:
  desde ese momento tus tickets dejan de llevar el código y no se analiza nada más tuyo. Con
  <b>«Borrar mi código»</b> se quita también de todo lo que ya enviaste, en todos tus grupos de STARGATE, y
  se borra el análisis de tus textos.</li>
<li><b>No cambia nada más:</b> ni tu nota, ni tu xp, ni tus créditos, ni el premio del ticket.</li>
<li>Para cualquier duda: ''' + _CONTACTO_A + '''.</li>
</ul>

<h2>9 · Cuánto tiempo</h2>
<p>Además de para la asignatura, tus datos sirven para la <b>investigación educativa</b> del docente (su
tesis doctoral y artículos científicos), que compara cursos y grupos a lo largo de los años. Por eso
<b>no se borran al terminar el curso: se conservan mientras sirvan a esa investigación</b>. En ella se usan
siempre de forma agregada o con seudónimo, <b>nunca con tu nombre ni tu correo</b>, y tu nombre solo lo ve el
equipo docente. <b>No se borra nada por sí solo</b>, pero <b>puedes pedir que se borre todo lo tuyo cuando
quieras</b> (punto 10), también años después.</p>

<h2>10 · Tus derechos y cómo dejarlo</h2>
<p>Puedes pedir <b>ver, corregir o borrar</b> tus datos, <b>oponerte</b> a su uso, <b>limitarlo</b> o
<b>llevártelos</b>, cuando quieras.</p>
<ul>
<li><b>Para dejar STARGATE y retirar tu consentimiento:</b> díselo a tu Comandante (tu docente) o escribe a
  ''' + _CONTACTO_A + '''. Se da de baja tu ficha y se borran tus datos personales, y se acuerda contigo
  otra forma de seguir la asignatura. Mientras no lo pidas, no se borra nada por sí solo.</li>
<li>Puedes <b>retirar el permiso</b> que le diste a la aplicación desde
  <a href="https://myaccount.google.com/permissions" target="_blank" rel="noopener">tu cuenta de Google</a>.</li>
<li>Si crees que tus datos no se han tratado bien, puedes reclamar ante la
  <a href="https://www.aepd.es" target="_blank" rel="noopener">Agencia Española de Protección de Datos</a>.</li>
</ul>

<h2>11 · Si esto cambia</h2>
<p>Si algún día se recoge algo distinto, se cambia esta página <b>el mismo día</b> y se avisa en
clase. La fecha y la versión de arriba dicen cuándo se tocó por última vez; si el cambio es de los que
hay que volver a aceptar, tu Nave te lo preguntará la próxima vez que entres.</p>

</div></section>
''' + FOOT

AYUDA = head("STARGATE · Cómo comparto mi evidencia",
  "Los dos enlaces que más se fallan al registrar un reto: la publicación de Padlet y la página "
  "concreta de un Genially. Con los pasos en movimiento.",
  "ayuda", alumno=True) + '''
<header class="hero"><div class="kicker">Guía rápida · alumnado</div>
<h1>Que tu enlace abra <i>lo tuyo</i></h1>
<p>Cuando un reto te pide un enlace, ese enlace tiene que llevar <b>directamente a tu trabajo</b>:
no al muro entero, no al genially por la primera página. Si quien lo abre tiene que buscarte, la
evidencia no cuenta como evidencia.</p>
<p style="margin-top:16px"><span class="pill">2 minutos</span><span class="pill">sirve para toda la asignatura</span></p>
</header>

<section><div class="wrap">
<div class="eyebrow teal">Padlet</div><h2>El enlace a <i>tu</i> publicación</h2>
<p class="lead">Copiar la dirección del navegador te da el muro entero, con las publicaciones de
todo el mundo. Lo que hace falta es el enlace de <b>tu chincheta</b>.</p>
<div class="two">
<div>
<ol class="pasos-num">
<li>Pon el ratón sobre <b>tu publicación</b>.</li>
<li>Pulsa los <b>tres puntos</b> (⋮) de la esquina.</li>
<li>Elige <b>«Copiar el enlace a la publicación»</b>.</li>
<li>Pégalo en la casilla del enlace del reto, en tu Nave, y pulsa «Lo he hecho». Ya está.</li>
</ol>
<p class="small muted">Ojo: «Abrir publicación» solo la abre para ti. El que copia el enlace es el
tercero de la lista.</p>
</div>
<div><img class="gif-ayuda" src="assets/img/ayuda/compartir-padlet.gif"
  alt="Pulsar los tres puntos de una publicación de Padlet y elegir «Copiar el enlace a la publicación»"
  loading="lazy" width="640"></div>
</div>
</div></section>

<section><div class="wrap">
<div class="eyebrow amber">Genially</div><h2>Compartir desde <i>una página concreta</i></h2>
<p class="lead">Un genially puede tener veinte páginas. Si mandas el enlace normal, se abre por la
primera y hay que buscar la tuya. Se puede mandar <b>abierto por la página exacta</b>, pero solo
desde el <b>modo visualización</b> — no desde el editor.</p>
<div class="two">
<div>
<ol class="pasos-num">
<li>En el editor, pulsa <b>Presentar</b> y luego <b>«Mostrar creación»</b>. Eso lo abre en modo
visualización, que es donde está la opción.</li>
<li>Ve a la <b>página que quieres compartir</b>.</li>
<li>Abajo a la derecha, pulsa <b>«Opciones del genially»</b> (⋯).</li>
<li>En la pestaña <b>Enlace</b>, marca <b>«Compartir desde esta página»</b>. Verás que la dirección
cambia y se le añade un trozo al final.</li>
<li>Pulsa <b>«Copiar enlace»</b> y pégalo.</li>
</ol>
<p class="small muted">Si el enlace que copias no lleva ese trozo al final, es que la casilla no
estaba marcada: se abrirá por la primera página.</p>
</div>
<div><img class="gif-ayuda" src="assets/img/ayuda/compartir-genially.gif"
  alt="Abrir el genially en modo visualización, ir a la página, abrir Opciones y marcar «Compartir desde esta página»"
  loading="lazy" width="760"></div>
</div>
</div></section>

<section id="captura"><div class="wrap">
<div class="eyebrow teal">Una captura</div><h2>Una imagen, <i>con su enlace</i></h2>
<p class="lead">La Nave no sube imágenes: pide un enlace. Si tu evidencia es una captura o una foto,
súbela a <b>postimages</b>, que no pide cuenta, y pega el enlace que te da.</p>
<ol class="pasos-num">
<li>Entra en <a href="https://postimages.org/es/" target="_blank" rel="noopener"><b>postimages.org</b></a> y pulsa <b>«Elige las imágenes»</b>.</li>
<li>Elige tu captura. Si son varias, puedes subirlas a la vez.</li>
<li>Cuando termine, copia el <b>«Enlace directo»</b>, el que empieza por <b>https://i.postimg.cc/</b>.</li>
<li>Pégalo en la casilla del enlace del reto, en tu Nave, y pulsa «Lo he hecho». Si son dos, el <b>«+»</b> añade otro enlace.</li>
</ol>
<p class="small muted">También vale subirla a tu Google Drive y compartirla como «Cualquier persona con el
enlace», o ponerla en tu Bitácora y pegar el enlace de esa página.</p>
</div></section>

<section><div class="wrap">
<div class="card"><h3>Antes de enviar, compruébalo</h3>
<p class="small">Abre tu propio enlace en una <b>ventana de incógnito</b> (o pásaselo a alguien).
Si se abre justo donde tiene que abrirse y sin pedir permisos, está bien. Es el minuto mejor
invertido de todo el reto.</p>
<p style="margin-top:14px"><a class="btn primary" href="recluta.html"><img class=ico src=assets/img/iconos/p/cohete.png alt> Volver a mi Nave</a></p></div>
</div></section>
''' + FOOT

# ================= 12-sep · EL ARCHIVO: LA HOJA DE CÁLCULO =================
# 🔴 Por qué esta página existe y no un `rm -rf`. Norberto pidió «borrar (o dejar en legacy) todo lo
# de la hoja de cálculo». Borrarlo sin más dejaría dos agujeros: los grupos que YA están corriendo
# sobre el motor viejo —con gente dentro— y la memoria de por qué el sistema es como es. Un archivo
# cuesta una página y evita las dos cosas.
LEGACY = head("STARGATE · El archivo: la hoja de cálculo",
  "Cómo funcionaba STARGATE antes del 12 de septiembre de 2026, qué pasó con los grupos de entonces "
  "y cómo volver atrás si hiciera falta.",
  "", publica=True) + '''
<header class="hero"><div class="kicker">Archivo · retirado el 12 de septiembre de 2026</div>
<h1>La hoja de cálculo</h1>
<p>Durante un año STARGATE vivió dentro de una hoja de cálculo de Google con un menú propio y tres
formularios por grupo. Funcionaba. Esta página cuenta cómo era, <b>qué pasó con los grupos que la
usaban</b> y cómo volver atrás si algún día hiciera falta.</p>
<p class="small muted">Si buscas cómo se crea un grupo <b>hoy</b>, está en
<a href="pasos.html?camino=referente">Cómo se hace</a>.</p></header>

<section><div class="wrap">

<h2>Qué se ha retirado, y qué no</h2>
<div class="grid2">
<div class="card"><h3>Retirado para grupos nuevos</h3>
<p>El menú <b>STARGATE</b> de la hoja, los tres formularios por grupo (Bitácora, canje y ticket), el
documento de enlaces, los dos PIN y el dossier del profesorado. Nada de eso hace falta ya: un grupo
se crea desde <a href="gestion.html">Gestionar grupos</a> y se gobierna desde
<a href="consola.html">la Nave del Comandante</a>.</p></div>
<div class="card"><h3>Sigue en pie</h3>
<p><b>Los grupos que ya estaban corriendo.</b> No se han tocado ni se van a migrar a la fuerza: su
Nave, su tablero y su sala funcionan igual que ayer. La web sabe con qué motor hablar en cada caso, y
un grupo viejo se abre añadiendo <code>?motor=apps</code> si hiciera falta forzarlo.</p></div>
</div>

<h2>Por qué se cambió</h2>
<p>No fue por gusto. Apps Script tiene un techo de <b>30 ejecuciones a la vez</b>, y el máster mete
unos 200 estudiantes por grupo con grupos solapados. El día que una clase entera abriera la Nave a la
vez, el primero esperaba y el resto recibía un error. Calcular el tablero costaba entre 2 y 10
segundos y había que recalcularlo entero para devolver <i>una</i> ficha.</p>
<p>Lo que hay debajo ahora es el motor de <b>GamificaPro</b> —Firestore y funciones en servidor—, que
no tiene ese techo. STARGATE conserva su cara: la misma web, los mismos retos, las mismas insignias.
Por dentro cambia quién lleva las cuentas.</p>

<h2>Qué se ganó por el camino</h2>
<ul class="lista">
<li><b>Se acabaron los PIN.</b> Un PIN compartido identifica al grupo, no a la persona: quien lo
tuviera podía escribir el correo de un compañero y entrar en su sala. Ahora se entra con la cuenta de
Google y quien pregunta <i>es</i> quien ha entrado.</li>
<li><b>Un enlace en vez de tres formularios.</b> El alumnado se alista una vez y marca sus retos
desde la propia Nave, viendo subir los puntos en el momento.</li>
<li><b>Un ticket de salida para siempre.</b> Antes se creaba uno por grupo; ahora es uno solo, con dos
huecos que se rellenan solos. Sigue siendo un formulario de Google porque tiene que ser
<b>anónimo</b>.</li>
<li><b>Enlaces de validación reutilizables.</b> Un botón en un Genially vale para el mismo reto en
cualquier grupo y en cualquier curso: se montan una vez y se olvidan.</li>
</ul>

<h2>Dónde están los datos de antes</h2>
<p>Donde estaban. La hoja maestra sigue en la cuenta de la asignatura con sus pestañas de respuestas,
y los formularios de los grupos que la usan siguen abiertos. No se ha borrado ni una fila.</p>
<p>Los <b>tickets de salida</b> fueron la excepción: se recogieron en una hoja propia, compartida por
todos los grupos, para que la hoja maestra se pudiera congelar sin arrastrar nada. Desde el 5 de octubre de
2026 ya no hay formulario: el ticket va dentro de STARGATE y sus respuestas se guardan en la plataforma. La
hoja de antes se conserva con lo que se respondió hasta entonces.</p>

<h2>Cómo era</h2>
<p class="small muted">Estas capturas se conservan porque explican de dónde viene el sistema. Las
pantallas que retratan siguen existiendo para los grupos antiguos.</p>
<div class="tiras">
<figure><img loading="lazy" src="assets/img/pasos/legacy/r1_menu.png" alt="El menú STARGATE dentro de la hoja de cálculo">
<figcaption>La sala de máquinas: el menú <b>STARGATE</b> sobre la pestaña de grupos.</figcaption></figure>
<figure><img loading="lazy" src="assets/img/pasos/legacy/r3_crear.png" alt="El diálogo de crear un grupo nuevo">
<figcaption>Crear un grupo: nombre, tipo y la fecha de la semana 1.</figcaption></figure>
<figure><img loading="lazy" src="assets/img/pasos/legacy/r5_doc.png" alt="El documento de enlaces y embeds">
<figcaption>El documento de enlaces, partido en dos: lo que se podía repartir y lo que no.</figcaption></figure>
<figure><img loading="lazy" src="assets/img/pasos/legacy/r6_pin.png" alt="El diálogo de cambiar el PIN">
<figcaption>Las dos llaves. Hoy no hay ninguna: se entra con la cuenta.</figcaption></figure>
<figure><img loading="lazy" src="assets/img/pasos/legacy/r7_dossier.png" alt="El dossier del profesorado">
<figcaption>El dossier, para repartir enlaces sin perseguir a nadie.</figcaption></figure>
<figure><img loading="lazy" src="assets/img/pasos/legacy/r8_ciclo.png" alt="El ciclo de vida de un grupo">
<figcaption>Archivar al terminar el curso. Borrar pedía escribir el nombre del grupo.</figcaption></figure>
</div>

<h2>Si hubiera que volver atrás</h2>
<p>El motor viejo <b>no se ha apagado</b>. La web decide con qué hablar mediante un interruptor, y se
puede forzar visita a visita:</p>
<ul class="lista">
<li><code>?motor=apps</code> — el sistema de siempre, con su hoja y sus formularios.</li>
<li><code>?motor=firestore</code> — el motor nuevo.</li>
</ul>
<p>Eso significa que un problema en el motor nuevo no deja a nadie tirado: se vuelve al de siempre
mientras se arregla. Ese fue el requisito desde el primer día, y por eso el traductor devuelve
exactamente el mismo tablero que devolvía la hoja.</p>

</div></section>
''' + FOOT

PAGES=[("index.html",PORTADA),("comosehizo.html",COMOSEHIZO),("ayuda.html",AYUDA),("privacidad.html",PRIVACIDAD),("guia.html",GUIA),("cronologia.html",CRONOLOGIA),("actividades.html",ACT),
       ("registro.html",REGPAGE),("recursos.html",REC),("legacy.html",LEGACY),("guia-recluta.html",GUIA_RECLUTA)]
def _ver(rel): return GB.huella(os.path.join(HERE, rel))
vc,vj,vt = _ver("assets/css/stargate.css"), _ver("assets/js/stargate.js"), _ver("assets/js/tour.js")
for name,html in PAGES:
    html=(html.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"')
              .replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"')
              .replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
    open(os.path.join(HERE,name),"w",encoding="utf-8").write(html)
    print("escrito:",name,f"{len(html)//1024} KB")
print("OK sitio v2 generado · css?v="+vc)

# ================= v2.1 · PANEL DE PROFESORADO + FORO DINÁMICO =================
# ================= EL CATÁLOGO COMPLETO DE RETOS, PARA LA NAVE =================
# 🔴 La lista de aquí abajo (RETOS_REGULAR/RETOS_PUA de la web) es un resumen id+título para la
# cronología. La Nave necesita el catálogo ENTERO —xp y tema incluidos— y su explicación, y eso vive
# en apps-script/Datos.gs, que a su vez se regenera desde el documento maestro. Se lee de ahí: si se
# inyectara el resumen, la sección de retos de la Nave saldría vacía (pasó el 29-ago: r[4] no existía).
import re as _re
_datos_src = open(os.path.join(HERE, "apps-script", "Datos.gs"), encoding="utf-8").read()
def _catalogo_retos(nombre):
    _a = _datos_src.index("var %s = [" % nombre); _b = _datos_src.index("\n];", _a)
    filas = [json.loads(m) for m in _re.findall(r'^\s*(\[.*\]),?$', _datos_src[_a:_b], _re.M)]
    # 16-sep · la fila puede traer una SEXTA casilla (la semana propia del reto: los relámpago no se
    # abren con su tema). La Nave solo necesita las cinco primeras, así que se recorta aquí.
    assert filas and all(5 <= len(f) <= 6 for f in filas), "el catálogo %s de Datos.gs no tiene la forma esperada" % nombre
    return [f[:5] for f in filas]
_RETOS_NAVE = {"REGULAR": _catalogo_retos("RETOS_REGULAR"), "PUA": _catalogo_retos("RETOS_PUA")}
# 17-sep · a la Nave solo le hace falta saber QUÉ retos tienen ejemplo y su título: el ejemplo entero (texto, capturas,
# tablas) va en ejemplo.html, que se abre en otra pestaña. S7 nunca (es secreto).
# 25-sep · las dos actividades, en ligero (sin pasos ni retos), para la Nave y la consola: cuándo se entregan y cuándo se recuerda
# 26-sep · y sus retos relacionados (Norberto: «añadir a esta tarjeta los retos relacionados»): los MISMOS de la página de
# Actividades, con lo que aporta cada uno en corto = el primer trozo en negrita de su explicación (derivado, no copiado)
def _aporta(txt):
    m = _re.search(r"\*\*(.+?)\*\*", txt or "")
    return (m.group(1) if m else (txt or "")).strip().rstrip(".")
_ACT_NAVE = [dict({k: a[k] for k in ("clave", "n", "orden", "reto", "tema", "sem", "entrega", "recuerda", "resuelve", "puntos", "planeta", "lema", "titulo")},
                  retos=[[r[0], _aporta(r[1])] for r in a.get("retos", [])],
                  # 21-dic · y su versión PUA (SG.actividadDe la pone encima en un grupo PUA)
                  **({"pua": dict(a["pua"], **{k: [[r[0], _aporta(r[1])] for r in a["pua"].get(k, [])] for k in ("retos", "despues")})} if a.get("pua") else {}))
             for a in ACTIVIDADES]
_EJ_NAVE = {k: {"titulo": v.get("titulo", "")} for k, v in EJEMPLOS_RETOS.items() if k != "S7" and (v.get("texto") or v.get("enlace"))}
# 🔴 23-sep · La explicación de cada reto se CALCULA desde el documento maestro (y no se lee del bloque AYUDA_RETOS de
# Datos.gs, que esta misma construcción reescribe MÁS ABAJO): leída de ahí, la primera construcción tras cambiar un reto
# servía el texto viejo. La misma función la usa la reescritura de Datos.gs: un cálculo, dos usos.
def _ayuda_de_gs(src):
    def _retos(nombre):
        a = src.index("var %s = [" % nombre); b = src.index("\n];", a)
        return _re.findall(r'\["([A-Z0-9]+)","([^"]*)"', src[a:b])
    ay, sin = dict(AYUDA_RETOS), []          # X1, X2, XS, S7 y A0: no están en el documento
    for nom in ("RETOS_REGULAR", "RETOS_PUA"):
        for rid, et in _retos(nom):
            if rid in ay: continue
            # el nombre del reto va entre comillas angulares: se coge el más largo que encaje («El juego» ≠ «El juego digital»)
            cand = sorted([k for k in _AYUDA_DOC if k in et], key=len, reverse=True)
            if cand: ay[rid] = _AYUDA_DOC[cand[0]]
            else: sin.append("%s · %s" % (rid, et))
    return ay, sin
_AYUDA_NAVE = _ayuda_de_gs(_datos_src)[0]
# 19 = A1-A8 + B1-B8 + X1 + X2 + XF (los PUA reutilizan los mismos ids)
assert len(_AYUDA_NAVE) >= 19, "AYUDA_RETOS de Datos.gs se ha quedado corta (%d)" % len(_AYUDA_NAVE)

# 🔴 24-sep · UN DATO, UN SITIO: la lista salía escrita a mano aquí y, al intercambiar los retos de Ecos, la sesión se
# quedó con el nombre viejo del relámpago. Ahora sale del catálogo congelado (motor/catalogo.json ← Datos.gs).
RETOS_REGULAR=[(r["id"], r["titulo"]) for r in json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))["retos"]["REGULAR"] if r["id"] != "H1"]
# 26-sep · y lo que da cada reto (sus insignias y sus xp), del mismo catálogo: la sesión lo necesita para la entrega y las
# actividades (SG_RETOS de la sesión solo lleva id y nombre, y la insignia de la actividad no salía)
RETO_PREMIO={r["id"]: [r.get("insignias") or [], r.get("xp") or 0, r.get("tema") or 0] for r in json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))["retos"]["REGULAR"]}
# PUA: sale de SU lista del catálogo (21-dic: el PUA «súper ligero», un reto por semana, los de la programación oficial; sin
# batalla final. Hasta entonces llevaba los mismos retos que REGULAR)
RETOS_PUA=[(r["id"], r["titulo"]) for r in json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))["retos"]["PUA"] if r["id"] != "H1"]
"""
🔴 20-sep · LOS FRAGMENTOS SE GANAN. Norberto: «cuando completen la misión que corresponde a un personaje, además de
ganar la insignia o el premio, desbloqueen el vídeo, el fragmento de ese personaje… los que no la completan lo tendrán
bloqueado… o mejor aún, que aparezca el vídeo dos semanas más tarde: el del tema 6 aparecería en el tema 7, el último
día. Así todos lo verán, pero los que completen la misión lo verán antes».

De dónde sale cada cosa, sin escribir nada dos veces:
 · el fragmento y su personaje, del título del vídeo del CRONO («Fragmento 6 · Joran Pike»);
 · el reto que lo recupera, del título del reto («Reto relámpago … (recupera a Joran)» → L6; hasta el 23-sep, los A);
 · la semana en que se abre para todos, del calendario: el FINAL del tema siguiente al suyo.
Si algún día se renombra un personaje en un sitio y no en el otro, el build lo canta (assert de abajo).
"""
def _tema_n(tema):
    m = __import__("re").search(r"Tema (\d)", str(tema or ""))
    return int(m.group(1)) if m else 0

# 21-dic · las insignias de cada reto de un PUA (para saber qué reto recupera a cada tripulante)
_INS_PUA = {r["id"]: (r.get("insignias") or []) for r in json.load(open(os.path.join(HERE, "motor", "catalogo.json"), encoding="utf-8"))["retos"]["PUA"]}

def _fragmentos():
    import re as _re
    # en qué semana acaba cada tema
    fin_tema = {}
    for s in CRONO:
        n = _tema_n(s["tema"])
        if n: fin_tema[n] = max(fin_tema.get(n, 0), s["sem"])
    out = []
    for s in CRONO:
        for c, cuando in s["videos"]:
            v = yt(c)
            m = _re.match(r"Fragmento\s*(\d+)\s*·\s*(.+)$", v["titulo"].strip())
            if not m: continue
            n, quien = int(m.group(1)), m.group(2).strip()
            nombre = quien.split()[0]
            reto = ""
            for rid, rtit in RETOS_REGULAR:
                if _re.search(r"\(\s*recupera a\s+" + _re.escape(nombre) + r"\s*\)", rtit, _re.I) or \
                   _re.search(r"\(\s*" + _re.escape(nombre) + r"\s*\)$", rtit.strip(), _re.I):
                    reto = rid; break
            tema = _tema_n(s["tema"])
            # se abre para todos al acabar el tema SIGUIENTE (el del último fragmento, en su semana)
            publica = (fin_tema.get(tema + 1) if tema else 0) or s["sem"]
            # 🔴 24-sep · el epílogo (sin reto, en la semana sin tema) es el DESENLACE: se abre tras la batalla, cuando acaba
            # el viaje (la semana siguiente a la última). La Nave lo abre al llegar al final (estado «fin»), también en PUA.
            if not reto and not tema: publica = s["sem"] + 1
            # 🔴 21-dic · EN UN PUA, EL RETO QUE RECUPERA AL TRIPULANTE es el que da su insignia (P*): el reto principal de su
            # semana (RETOS_PUA de Datos.gs). Sin él (Noa, el 8: la última semana no tiene reto), se abre para todos en la
            # última semana del PUA (`publica_pua`). La Nave mira `reto_pua` en un PUA (recluta.js → fragAbierto).
            ins = [b for b in (RETO_PREMIO.get(reto, [[]])[0] or []) if b.startswith("P")] if reto else []
            reto_pua = next((rid for rid, b in _INS_PUA.items() if ins and ins[0] in b), "")
            out.append({"n": n, "id": v["id"], "titulo": v["titulo"], "personaje": quien,
                        "reto": reto, "sem": s["sem"], "tema": tema, "publica": publica,
                        "reto_pua": reto_pua if reto else "", "publica_pua": SEMANAS_PER["PUA"] if (reto and not reto_pua) else 0,
                        "nota": cuando})
    return sorted(out, key=lambda x: x["n"])

FRAGMENTOS = _fragmentos()
if __import__("os").environ.get("SG_VER_FRAGMENTOS"):
    for f in FRAGMENTOS: print(f["n"], f["titulo"], "· reto", f["reto"], "· semana", f["sem"], "→ pública", f["publica"])
assert len(FRAGMENTOS) >= 8, "no encuentro los fragmentos en el CRONO (%d)" % len(FRAGMENTOS)
assert sum(1 for f in FRAGMENTOS if f["reto"]) >= 8, \
    "algún fragmento se ha quedado sin su reto: " + ", ".join(f["titulo"] for f in FRAGMENTOS if not f["reto"])

FRAGMENTOS_JSON = json.dumps(FRAGMENTOS, ensure_ascii=False)
# 24-sep · LO QUE SE ABRE TRAS LA BATALLA sin ser fragmento: el desenlace («La batalla de la Ciudadela Gris»). Se abre como el
# Fragmento Prohibido —en la Nave, cuando acaba el viaje— y no se proyecta en la sesión. No cuenta como fragmento.
TRAS_BATALLA = [{"id": yt(c)["id"], "titulo": yt(c)["titulo"], "reto": "", "desenlace": True, "sem": s["sem"], "publica": s["sem"] + 1}
                for s in CRONO for c, _ in s["videos"] if c == "desenlace"]
assert TRAS_BATALLA, "el desenlace no está en el calendario (CRONO)"
TRAS_BATALLA_JSON = json.dumps(TRAS_BATALLA, ensure_ascii=False)
SEMANAS_JSON = json.dumps([{
  "sem": s["sem"], "tema": s["tema"], "sub": s["sub"], "capitulo": s.get("capitulo"),
  "tema_n": int(__import__("re").search(r"Tema (\d)", s["tema"]).group(1)) if "Tema " in s["tema"] else 0,
  # 24-sep · la semana sin tema (el repaso) lleva el planeta de la Estática
  "planeta": None if "Tema " in s["tema"] else list(PLANETA_FIN),
  "videos": [[{"id": yt(c)["id"], "titulo": yt(c)["titulo"]}, cuando] for c, cuando in s["videos"]],
  "lanza": s["lanza"], "insignias": s["insignias"], "foro": FORO.get(s["sem"], ""), "hito": s["hito"],
  # v3.60 · el consejo y las clases ya vivian en el CRONO pero no viajaban al navegador: los necesita
  # la sala de sesion (sesion.html) para la tira de preparacion del docente.
  "consejo": s.get("consejo", ""), "clases": s.get("clases", ""),
  # 23-sep · la pregunta de cada clase (calendario oficial): abre la sesión con el comandante del docente
  "preguntas": [list(q) for q in s.get("preguntas", [])],
  # 29-sep · lo que cambia en un PUA (la semana del repaso, que en PUA va en la última sesión: calendario.js → semanasPua)
  **({"pua": dict(s["pua"], videos=[[{"id": yt(c)["id"], "titulo": yt(c)["titulo"]}, cuando] for c, cuando in s["pua"]["videos"]])} if s.get("pua") else {}),
  # 21-dic · la programación oficial del PUA, semana a semana (_site_data.py → _PUA_SEMANAS; calendario.js → semanasPua)
  **({"pua_sem": s["pua_sem"]} if s.get("pua_sem") else {})}
  for s in CRONO], ensure_ascii=False)

"""
18-sep · EN QUÉ SEMANA SE LANZA CADA RETO. Norberto: «organiza el despliegue de los retos… si un reto no se ha
explicado en clase, al estudiante le aparece sombreado con el mensaje (próxima semana)». La fuente es la misma que
usa la sesión (el `lanza` de cada semana): un dato, un sitio. Se saca aquí y viaja como `SG_SEM_RETO`.
"""
def _nucleo_reto(txt):
    import re as _re, unicodedata as _u
    m = _re.search(r"«([^»]+)»", str(txt or ""))
    if not m: return ""
    t = _u.normalize("NFD", m.group(1).lower())
    return "".join(c for c in t if _u.category(c) != "Mn").strip()

def _sem_de_reto(catalogo, semanas=None):
    idx = {}
    for r in catalogo:
        rid = r["id"] if isinstance(r, dict) else r[0]
        tit = r["titulo"] if isinstance(r, dict) else r[1]
        k = _nucleo_reto(tit if "«" in str(tit) else "«" + str(tit) + "»")
        if k and k not in idx: idx[k] = rid
    fuera = {}
    for s in (semanas if semanas is not None else CRONO):
        for txt in (s.get("lanza") or []):
            rid = idx.get(_nucleo_reto(txt))
            if rid and rid not in fuera: fuera[rid] = s["sem"]
    return fuera

"""
🔴 8-oct · EN PUA, CADA RETO EN LA SEMANA DE SU TEMA. Norberto: «En PUA, bloqueamos retos también: cada semana, todos los
retos del tema correspondiente» y «¿Por qué se bloquea? ¿Qué más da que sea PUA de 8 semanas o normal de 15? Salvo las
fechas y las peculiaridades, el resto IGUAL». Hasta hoy `SG_SEM_RETO.PUA` salía del calendario de REGULAR (el `lanza` de
sus 15 semanas), y la Nave de un PUA cerraba B5…B8 hasta la 9…14 de un curso de 8: no se abrían nunca. Ahora sale de la
MISMA regla sobre el calendario que ve un PUA: el de `calendario.js → semanasPua` (una semana por tema, y la del repaso, con
su versión `pua`, en la del último). El tema N se explica en la semana N, y con él se lanzan todos sus retos.
Es el mismo dato que el servidor (GamificaPro, `semanaDelReto.porTipo.PUA` de functions/mods/stargate.js): la batería 140
y tests/functions/mod-semana-reto.test.ts lo comparan.
"""
def _semanas_pua():
    """Lo de `semanasPua` (assets/js/calendario.js), en Python: las semanas del PUA, con su `lanza` juntado por tema."""
    ultimo = max([_tema_n(s["tema"]) for s in CRONO] + [0])
    por_tema = {}
    for s in CRONO:
        t = _tema_n(s["tema"])
        if not t:
            if not ultimo: continue
            t, s = ultimo, dict(s, **(s.get("pua") or {}))
        por_tema.setdefault(t, []).append(s)
    # 21-dic · y encima, la programación del PUA (`pua_sem`, como calendario.js)
    def _ps(t): return next((s["pua_sem"] for s in por_tema[t] if s.get("pua_sem")), {})
    return [{"sem": i + 1, "tema_n": t,
             "lanza": _ps(t).get("lanza", [x for s in por_tema[t] for x in (s.get("lanza") or [])])}
            for i, t in enumerate(sorted(por_tema))]

SEM_RETO_JSON = json.dumps({"REGULAR": _sem_de_reto(RETOS_REGULAR), "PUA": _sem_de_reto(RETOS_PUA, _semanas_pua())}, ensure_ascii=False)
# 24-sep · aquí, y no junto a `_presenta`: los retos de la presentación necesitan `_AYUDA_NAVE` y `_sem_de_reto`
_PRESENTA_JSON = json.dumps(_presenta(), ensure_ascii=False)
# 24-sep · las capturas de la presentación (assets/img/pres/guia) se piden con su huella: sin ella, el CDN guarda la vieja
# 7 días y, al rehacer una captura, la presentación seguía enseñando la de antes.
import hashlib as _hl_pres
_PG = os.path.join(HERE, "assets", "img", "pres", "guia")
_PRES_GUIA_V = json.dumps({f[:-5]: _hl_pres.md5(open(os.path.join(_PG, f), "rb").read()).hexdigest()[:8]
                           for f in sorted(os.listdir(_PG)) if f.endswith(".webp")})

# la Nave por capítulos (13-sep): lo leen la Nave, la sesión proyectable y la consola
CAPITULOS_JSON = json.dumps([{k: c[k] for k in ("n", "clave", "titulo", "icono", "semanas", "abre", "mercado",
                                                 "cabecera", "puedes", "imagen")} | {"listo": c.get("listo", True)}
                              for c in CAPITULOS], ensure_ascii=False)


PROFES = head("STARGATE · Panel del profesorado", "Panel del profesorado de STARGATE: alumnos, insignias, tickets de salida, canjes y ajustes de cada PER.", "reg") + f'''
<header class="hero"><div class="kicker">Solo profesorado · PIN</div><h1>Panel del profesorado</h1>
<p>Elige el PER y gestiona sin tocar la hoja: alumnos con nombre y correo, insignias (anular / otorgar), tickets de salida por tema, canjes pendientes de entregar, profesorado, fecha de inicio y apertura/cierre de formularios.</p></header>
<section id="panel"><div class="wrap">

<div id="profes-app"></div>
<script>window.SG_TABLERO_API="{TABLERO_API}";window.SG_BADGE_NAMES={json.dumps(BADGE_NAME, ensure_ascii=False)};window.SG_RETOS={json.dumps({"REGULAR": RETOS_REGULAR, "PUA": RETOS_PUA}, ensure_ascii=False)};</script>
<script src="assets/js/profes.js" defer></script>

</div></section>
''' + FOOT

FORO_PAGE = head("STARGATE · La orden de la semana", "El mensaje para el foro de la plataforma de UNIR de la semana en curso, con sus retos, insignias y vídeos. Se actualiza solo a partir de la fecha de la semana 1.", "crono") + f'''
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/capitan_ventana.webp')" aria-hidden="true"></div><div class="kicker">Para el foro de la plataforma de UNIR</div><h1>La orden de la semana</h1>
<p>Tu alumnado ya la ve sola en su Nave, cada semana. Aquí tienes dos usos más: <b>incrustarla</b> en el Genially del
grupo (enseña la de la semana en curso y cambia sola), o <b>verlas todas de una vez</b> y copiarlas para publicarlas
en el foro de la plataforma de UNIR.</p>
<div class="cta-row"><a class="btn primary" href="foro.html?todos=1">Ver TODOS los mensajes (para copiar) →</a></div>
<p class="small muted">Uso del artefacto dinámico: <code>foro.html?per=&lt;id&gt;</code> (toma la fecha del PER) o <code>foro.html?inicio=2026-09-14&amp;tipo=REGULAR|PUA</code>. Añade <code>&amp;embed=1</code> para incrustar y <code>&amp;semana=N</code> para forzar una semana. Todos los mensajes: <code>foro.html?todos=1</code> (con <code>&amp;per=&lt;id&gt;</code> los enlaces del tablero salen ya con tu PER).</p></header>
<section><div class="wrap">
<div id="foro-app"></div>
<script>window.SG_TABLERO_API="{TABLERO_API}";window.SG_SEMANAS={SEMANAS_JSON};</script>
<script src="assets/js/calendario.js" defer></script>
<script src="assets/js/foro.js" defer></script>
</div></section>
''' + FOOT

for name, html in [("profes.html", PROFES), ("foro.html", FORO_PAGE)]:
    html=(html.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
    open(os.path.join(HERE,name),"w",encoding="utf-8").write(html); print("escrito:",name,f"{len(html)//1024} KB")

# ================= v2.2 · PANEL VISUAL DE TICKETS =================
TICKETS = head("STARGATE · Tickets de salida", "Panel visual de los tickets de salida «Contacta con NEBULA»: valoraciones por sección y dudas por resolver, por PER y por profesor/a.", "reg") + f'''
<header class="hero"><div class="kicker">Solo profesorado</div><h1>Contacta con NEBULA</h1>
<p>Elige tu grupo y tu clase: verás de un vistazo las valoraciones (1-5) de cada sección y las dudas del alumnado, y podrás marcarlas como resueltas cuando las trates en clase.</p>
<p class="small muted">El ticket es <b>uno solo para todos los grupos y todos los años</b>, y <b>no lleva el nombre de nadie</b>: no recoge ni nombres ni correos. La Nave le dice sola de qué grupo y de qué Comandante viene cada respuesta.</p>
<p class="small muted">Embed para el Genially del profesorado: <code>tickets.html?embed=1</code> (o <code>?per=&lt;id&gt;&amp;embed=1</code>). <a href="tickets.html?demo=1">Ver una demostración con datos ficticios</a>.</p></header>
<section id="panel"><div class="wrap">
<div id="tickets-app"></div>
<script>window.SG_TABLERO_API="{TABLERO_API}";</script>
<script src="assets/js/tickets.js" defer></script>
</div></section>
''' + FOOT
html=(TICKETS.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
open(os.path.join(HERE,"tickets.html"),"w",encoding="utf-8").write(html); print("escrito: tickets.html")

# ---- La visita guiada de la sala (v3.35) ----------------------------------------------------
# Lo que más falta hacía no era «qué es cada cosa», sino EL ORDEN de lo que tiene que hacer el
# alumnado: sin la Bitácora rellenada no existe nadie en el sistema, y todo lo demás se cae detrás.
# Los objetivos los pinta clase.js; `sel2` es el bloque de reserva por si ese enlace concreto aún no
# existe (un PER sin formularios publicados). El build comprueba que las anclas siguen en clase.js.
TOUR_CLASE = {
 "clave": "sala",
 "invita": "¿Te enseño tu sala?",
 "invita2": "Sobre todo, el orden en que tu alumnado tiene que hacer las cosas.",
 "pasos": [
  {"sel":"#sala-herramientas","pose":"senala","t":"Tus tres botones",
   "x":"Lo que se usa <b>en directo</b>: proyectar la semana ya montada, el <b>aula</b> —donde tocas llamada a filas, ves quién ficha y repartes premios a mano— y la llamada suelta con el botón grande. Los dos últimos se incrustan en tu Genially y valen para todos tus grupos."},
  {"sel":"#sala-cabecera","pose":"saluda","t":"Esta es tu sala, Comandante",
   "x":"Todo lo que necesitas antes de entrar al aula, en una página. Pero empecemos por lo que más "
       "se atasca: <b>el orden en que tu alumnado tiene que hacer las cosas</b>. Son cinco pasos, y el "
       "primero no se puede saltar."},
  {"sel":"[data-acc=\'bitacora\']","sel2":"#sala-enlaces","pose":"senala","t":"1 · Que se alisten. Hoy, en clase",
   "x":"El <b>enlace de alistarse</b> —el de arriba, con el código de tu clase dentro—. Que lo abran "
       "<b>con su cuenta de Google</b> y pongan nombre real, alias, personaje y quién les da clase. "
       "Hasta que no lo hacen <b>no existen para el sistema</b>: no salen en el tablero, no tienen "
       "Nave y no pueden canjear nada. Es lo primero de la primera sesión, delante de ti.<br>"
       "<span class=\'small muted\'>En los grupos del sistema anterior esto es la Bitácora de mando, "
       "el formulario de Google.</span>"},
  {"sel":"[data-acc=\'nave\']","sel2":"#sala-enlaces","pose":"tablet","t":"2 · Dónde se ven a sí mismos",
   "x":"La <b>Nave del Recluta</b>. Entran con <b>el mismo correo de Google</b> con el que se alistaron "
       "y ahí está su personaje, su nivel, sus insignias, sus cartas y sus créditos. Si alguien dice "
       "que «no le sale nada», casi siempre es esto: entró con otra cuenta."},
  {"sel":"[data-acc=\'bitacora\']","sel2":"#sala-enlaces","pose":"pensativo","t":"3 · Cómo registran lo que van haciendo",
   "x":"Desde su <b>propia Nave</b>: en «Mi nave» ven los retos de la semana con lo que da cada uno, "
       "los abren, leen el paso a paso y pulsan <b>«Lo he hecho»</b>. Los puntos suben en el momento, "
       "arriba, donde siempre los tienen delante. No hay formulario que enviar.<br>"
       "<span class=\'small muted\'>En los grupos del sistema anterior vuelven a la misma Bitácora y "
       "editan su respuesta: no se empieza de cero.</span>"},
  {"sel":"[data-acc=\'ticket\']","sel2":"#sala-clase","pose":"senala","t":"4 · Al terminar la clase: el ticket",
   "x":"El <b>ticket de salida</b>, treinta segundos y <b>sin nombre</b>. Lo que escriban te llega aquí, "
       "a «Con qué empezar la clase», filtrable por tema y por fecha. Es tu termómetro de la sesión."},
  {"sel":"[data-acc=\'canje\']","sel2":"#sala-enlaces","pose":"brazos","t":"5 · Cuando tengan créditos: el canje",
   "x":"El <b>Mercado Estelar</b>, dentro de su Nave: canjean ahí mismo y los créditos se descuentan "
       "solos. A ti solo te llega lo que tiene que aplicar una persona —subir una nota, recalificar—, "
       "y eso queda <b>pendiente de tu visto bueno</b> en la cola de nota.<br>"
       "<span class=\'small muted\'>En los grupos del sistema anterior es el formulario de canje.</span>"},
  {"sel":"#sala-intervencion","pose":"tablet","t":"Y ahora lo tuyo: lo primero al llegar",
   "x":"<b>Requiere tu intervención</b>. Canjes ya cobrados que esperan por ti: el alumno ya pagó y ya "
       "lo sabe. Si aparece el aviso ámbar de <b>reclutas sin docente</b>, arréglalo antes que nada: "
       "sin docente, sus avisos no le llegan a ninguna persona concreta."},
  {"sel":"#sala-clase","pose":"senala","t":"La orden de la semana",
   "x":"Qué toca hoy según la fecha de la semana 1 del grupo, y el <b>mensaje del foro</b> de esta "
       "semana. <b>No tienes que repartirlo:</b> a tu alumnado ya le sale solo en su Nave, nada "
       "más entrar, y también dentro del Genially si tenéis incrustado el foro dinámico. Cambia "
       "de semana él solo. Aquí lo tienes para leerlo antes de clase — o para copiarlo al foro de "
       "la plataforma de UNIR si quieres además dejarlo escrito ahí. Debajo, las dudas del ticket."},
  {"sel":"#sala-grupo","pose":"brazos","t":"Tu gente, y sus errores",
   "x":"Tu grupo con su nivel, sus créditos y sus insignias. Pulsa <b>«Ver ficha»</b> —o la fila— y "
       "tienes la radiografía completa de esa persona: su biografía, sus insignias, sus cartas, los "
       "personajes que ha ganado y su correo. Y ahí dentro, el botón <b>Corregir</b> arregla el alias, "
       "el nombre, el docente, el enlace del ePortfolio y los retos marcados. No hace falta abrir "
       "ninguna hoja de cálculo."},
    {"sel":"#sala-pase","pose":"brazos","t":"El pase de lista en directo",
   "x":"Abre una ventana de unos minutos y enseña la consigna en tu pantalla. Quien esté en clase "
       "la teclea en su Nave y se lleva unos créditos. La consigna <b>no viaja</b>: no está en "
       "ningún enlace ni en los datos que recibe el alumnado, solo en tu pantalla. Aun así no es "
       "un control de asistencia fiable —quien está en clase puede escribírsela por el chat a "
       "quien no está—, así que ábrelo con la clase ya empezada y déjalo pocos minutos. Y si "
       "necesitas la pantalla para otra cosa, <b>tápala</b>: la ventana sigue abierta."},
  {"sel":"#sala-enlaces","pose":"tablet","t":"Todo lo del grupo, sin buscar en Drive",
   "x":"Los enlaces de <b>este</b> grupo: tablero, Nave, los tres formularios, el panel de Genially, "
       "el foro y el generador de embeds y QR. Y si eres el referente, el panel completo."},
  {"sel":"#sala-cabecera","pose":"pulgar","t":"Listo, Comandante",
   "x":"Recuerda los dos primeros pasos y el resto va solo: <b>que se alisten</b> y <b>que editen su "
       "respuesta</b> en vez de empezar de cero. Puedes volver a ver esto cuando quieras con el botón "
       "«Visita guiada» de la barra de arriba."}
 ]}

# ================= v3.11 · LA SALA DEL DOCENTE =================
# Un solo sitio para quien imparte: sus grupos, lo que requiere SU intervención, las dudas del ticket
# filtradas, su gente (con corrección de errores) y los enlaces. Con PIN, y de escritura.
CLASE = head("STARGATE · Mi clase", "La sala del docente: tus grupos, lo que requiere tu intervención, las dudas del ticket de salida y tu gente — todo en una página, sin abrir hojas de cálculo.", "cla") + f'''
<header class="hero"><div class="kicker">Solo profesorado</div><h1>Mi clase</h1>
<p>Todo lo que necesitas antes de entrar al aula, en una página: <b>lo que requiere tu intervención</b>,
la orden de la semana, las <b>dudas del ticket de salida</b> filtrables por tema y fecha, y <b>tu gente</b>
—con sus errores corregibles desde aquí—.</p>
<p class="small muted"><b>Entra con tu cuenta de Google</b>: la misma con la que tu referente te puso en
el equipo docente. No hay PIN que recordar ni correo que escribir — el servidor sabe quién eres y te
enseña solo <b>tus grupos y tu alumnado</b>.<br>
</p></header>
<section><div class="wrap"><div id="clase-app"></div>
<script>window.SG_TABLERO_API="{TABLERO_API}";window.SG_BADGE_NAMES={json.dumps(BADGE_NAME, ensure_ascii=False)};window.SG_RETOS={json.dumps({"REGULAR": RETOS_REGULAR, "PUA": RETOS_PUA}, ensure_ascii=False)};window.SG_SEMANAS={SEMANAS_JSON};window.SG_TOUR_LOCAL={json.dumps(TOUR_CLASE, ensure_ascii=False)};window.SG_BADGES={json.dumps(NAVE_BADGES)};window.SG_CROMOS={json.dumps([list(c) for c in CROMOS], ensure_ascii=False)};window.SG_HEROES={json.dumps([[h[0], h[1], h[3], h[2]] for h in HEROES + HEROES_A_BORDO], ensure_ascii=False)};window.SG_CARDV="?v={_cardv}";window.SG_FRAGMENTOS={FRAGMENTOS_JSON};window.SG_TRAS_BATALLA={TRAS_BATALLA_JSON};window.SG_A_BORDO={json.dumps(_A_BORDO, ensure_ascii=False)};window.SG_BATALLA={json.dumps(BATALLA, ensure_ascii=False)};window.SG_SIN_PUA={json.dumps(SIN_PUA, ensure_ascii=False)};window.SG_VOTACION={json.dumps(VOTACION, ensure_ascii=False)};window.SG_EJEMPLOS={json.dumps(_EJ_NAVE, ensure_ascii=False)};window.SG_TICKET_URL={json.dumps(TICKET_URL)};window.SG_TICKET_TEMAS={json.dumps(TICKET_TEMAS, ensure_ascii=False)};window.SG_SECCIONES_SESION={json.dumps([list(x) for x in SESION_SECCIONES], ensure_ascii=False)};window.SG_NOVEDADES_SESION={json.dumps(NOVEDADES_SESION, ensure_ascii=False)};</script>
<script src="assets/js/tkcomun.js" defer></script>
<script src="assets/js/clase.js" defer></script>
</div></section>
''' + FOOT
html=(CLASE.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
open(os.path.join(HERE,"clase.html"),"w",encoding="utf-8").write(html); print("escrito: clase.html")

# ================= 5-oct · LA NOTA, CON UN EJEMPLO (la rueda de la presentación) =================
# Norberto: «una gráfica circular que se llene con cada nota hasta llegar al 100 %… con un ejemplo real». La rueda es la nota
# final sobre 10: cada parte ocupa lo que pesa (actividades, tests y clases dentro del 40 % de la continua; el examen, el 60 %)
# y se llena con lo que saca el ejemplo (NOTA_EJEMPLO). El último paso, «¿y sin portfolio?»: el 20 % de cada actividad.
_EC_PESO_EP = 20
assert all("ePortfolio (%d%%)" % _EC_PESO_EP in str(a) for a in ACTIVIDADES), "en claro: la rúbrica ya no dice ePortfolio (20%)"
def _nx_num(x): return float(str(x).replace(",", "."))
def _nx_fila(nombre):
    f = [x for x in EVALUACION if x[0] == nombre]; assert f, "la nota con ejemplo: falta «%s» en EVALUACION" % nombre; return f[0]
def _nx_unidad(nombre):
    f = _nx_fila(nombre); m = _re_j.search(r"(\d+,\d+) cada", f[2]); assert m, "la nota con ejemplo: «%s» no dice cuánto vale cada uno" % nombre
    tot, uno = _nx_num(f[1]), _nx_num(m.group(1)); n = round(tot / uno); assert abs(n * uno - tot) < 1e-9; return tot, uno, n
_nx_t = lambda x: ("%.1f" % x).rstrip("0").rstrip(".").replace(".", ",") if abs(x - round(x, 1)) < 1e-9 else ("%.2f" % x).replace(".", ",")
def _nota_ejemplo(NF):
    wc, we, E = NF["continua"] / 100, NF["examen"] / 100, NOTA_EJEMPLO
    filas, ep = [], 0
    for a, v in zip(ACTIVIDADES, E["actividades"]):
        mx = _nx_num(a["puntos"]); assert 0 <= v <= mx; p = mx * _EC_PESO_EP / 100 * wc
        filas.append(dict(c="act", t="Actividad %d" % a["n"], d="Sacas un %s de %s" % (_nx_t(v), a["puntos"]), max=mx * wc, val=v * wc, ep=p)); ep += p
    tt, tu, tn = _nx_unidad("Tests de tema"); assert 0 <= E["tests"] <= tn
    filas.append(dict(c="test", t="Los tests de tema", d="Haces %d de los %d (%s cada uno)" % (E["tests"], tn, _nx_t(tu)), max=tt * wc, val=E["tests"] * tu * wc))
    at, au, an = _nx_unidad("Asistencia en directo"); assert 0 <= E["asistencias"] <= an
    filas.append(dict(c="asis", t="Las clases en directo", d="Vienes a %d de las %d (%s cada una)" % (E["asistencias"], an, _nx_t(au)), max=at * wc, val=E["asistencias"] * au * wc))
    cont = sum(f["val"] for f in filas) / wc if wc else 0
    if we: filas.append(dict(c="exa", t="El examen final", d="Sacas un %s de 10" % _nx_t(E["examen"]), max=10 * we, val=E["examen"] * we))
    assert abs(sum(f["max"] for f in filas) - 10) < 1e-6, "la nota con ejemplo: las partes no suman 10"
    tot = sum(f["val"] for f in filas)
    for f in filas: f.update(vt="+" + _nx_t(round(f["val"], 2)), max=round(f["max"], 4), val=round(f["val"], 4), ep=round(f.get("ep", 0), 4))
    return dict(filas=filas, total=round(tot, 2), continua=round(cont, 2), pesoEP=_EC_PESO_EP,
                sinEP=round(tot - ep, 2), perdidoEP=round(ep, 2), wc=NF["continua"], we=NF["examen"])
NOTA_EJEMPLO_JSON = json.dumps({"REGULAR": _nota_ejemplo(NOTA_FINAL), "PUA": _nota_ejemplo(NOTA_FINAL_PUA)}, ensure_ascii=False)

# ================= v3.60 · LA SESION DE LA SEMANA (proyectable) =================
# 🔴 Lo pidio Norberto el 11-sep: «que el docente viera todo lo de esa semana de forma que al
# compartir pantalla pudiera explicarlo sin necesidad de crear un genially». El temario, los videos,
# las misiones, las insignias y el hito son IGUALES para todo el profesorado: montarlo cada uno por
# su cuenta era trabajo repetido. Lo unico propio de cada docente son sus ejemplos, y para eso el
# mazo termina en una diapositiva en blanco.
# Con PIN, como «Mi clase»: la tira de preparacion lleva el consejo del Capitan, que no debe verse
# proyectado.
SESION = head("STARGATE · La sesión de la semana", "La semana en curso montada como presentación: planeta, vídeos, misiones, insignias y hito. Para proyectar en clase sin montar un Genially.", "cla", puerta=True) + f'''
<header class="hero corto"><div class="kicker">Solo profesorado</div><h1>La sesión de la semana</h1>
<p>La semana en curso, ya montada para proyectar: el planeta, los vídeos con el momento en que van,
las misiones que se lanzan <b>con lo que pide cada una</b>, las insignias que entregas y el hito.
Pasa con las flechas <b>←</b> y <b>→</b>.</p>
<p class="small muted">El <b>consejo del Capitán</b> y el mensaje del foro están arriba, fuera del mazo:
al pulsar <b>Proyectar</b> desaparecen y solo se ve la presentación.</p></header>
<section><div class="wrap"><div id="sesion-app"></div>
<script>window.SG_RETOS_TIPO={json.dumps(RETOS_TIPO, ensure_ascii=False)};window.SG_TABLERO_API="{TABLERO_API}";window.SG_SEMANAS={SEMANAS_JSON};window.SG_PLANETAS={json.dumps(PLANETAS, ensure_ascii=False)};window.SG_RETOS={json.dumps({"REGULAR": RETOS_REGULAR, "PUA": RETOS_PUA}, ensure_ascii=False)};window.SG_AYUDA_RETOS={json.dumps(_AYUDA_NAVE, ensure_ascii=False)};window.SG_IMGV="?v={hashlib.md5("".join(open(os.path.join(HERE,"assets","img","planetas",k+".png"),"rb").read().hex()[:64] for k,*_ in PLANETAS).encode()).hexdigest()[:10]}";window.SG_CAPITULOS={CAPITULOS_JSON};window.SG_IMG_RECOMPENSA={json.dumps(IMG_RECOMPENSA, ensure_ascii=False)};window.SG_CROMOS={json.dumps([list(c) for c in CROMOS], ensure_ascii=False)};window.SG_CARDV="?v={_cardv}";window.SG_BADGE_NAMES={json.dumps(BADGE_NAME, ensure_ascii=False)};window.SG_REFLEXION={json.dumps(REFLEXION_RETOS, ensure_ascii=False)};window.SG_FRAGMENTOS={FRAGMENTOS_JSON};window.SG_TRAS_BATALLA={TRAS_BATALLA_JSON};window.SG_A_BORDO={json.dumps(_A_BORDO, ensure_ascii=False)};window.SG_BATALLA={json.dumps(BATALLA, ensure_ascii=False)};window.SG_SIN_PUA={json.dumps(SIN_PUA, ensure_ascii=False)};window.SG_VOTACION={json.dumps(VOTACION, ensure_ascii=False)};window.SG_EJEMPLOS={json.dumps(_EJ_NAVE, ensure_ascii=False)};window.SG_TICKET_URL={json.dumps(TICKET_URL)};window.SG_TICKET_TEMAS={json.dumps(TICKET_TEMAS, ensure_ascii=False)};window.SG_ACTIVIDADES={json.dumps(ACTIVIDADES, ensure_ascii=False)};window.SG_SECCIONES_SESION={json.dumps([list(x) for x in SESION_SECCIONES], ensure_ascii=False)};window.SG_NOVEDADES_SESION={json.dumps(NOVEDADES_SESION, ensure_ascii=False)};window.SG_CAPTURAS_SESION={json.dumps(sorted(f[:-4] for f in os.listdir(os.path.join(HERE, "assets/img/sesion")) if f.endswith(".jpg")))};window.SG_EMBARQUE={json.dumps([list(x) for x in SESION_EMBARQUE], ensure_ascii=False)};window.SG_ASIGNATURA={json.dumps(ASIGNATURA, ensure_ascii=False)};window.SG_SEMANAS_PER={json.dumps(SEMANAS_PER)};window.SG_BLOQUES={json.dumps([list(x) for x in BLOQUES_ASIGNATURA], ensure_ascii=False)};window.SG_TEMARIO={json.dumps({str(k): list(v) for k, v in TEMARIO.items()}, ensure_ascii=False)};window.SG_SES_ACT={json.dumps(SESION_ACTIVIDAD, ensure_ascii=False)};window.SG_LECCIONES={json.dumps({str(k): v for k, v in LECCIONES.items()}, ensure_ascii=False)};window.SG_LECCION_AULAS={json.dumps(LECCION_AULAS, ensure_ascii=False)};window.SG_HERRAMIENTAS={json.dumps({str(k): v for k, v in HERRAMIENTAS_SESION.items()}, ensure_ascii=False)};window.SG_PRACTICA={json.dumps(PRACTICA_EN_VIVO, ensure_ascii=False)};window.SG_MATRIZ_VIVO={json.dumps(dict(MATRIZ_EN_VIVO, inteligencias=INTELIGENCIAS, bloom=BLOOM), ensure_ascii=False)};window.SG_RETO_PREMIO={json.dumps(RETO_PREMIO, ensure_ascii=False)};window.SG_MATRIZ={json.dumps({"plantilla": MATRIZ_PLANTILLA, "inteligencias": INTELIGENCIAS, "bloom": BLOOM}, ensure_ascii=False)};window.SG_ORTOGRAFIA={json.dumps(ORTOGRAFIA, ensure_ascii=False)};window.SG_CAPTURAS={json.dumps(CAPTURAS, ensure_ascii=False)};window.SG_VIDEOS={json.dumps({k: {"id": v[0], "titulo": v[1]} for k, v in V.items()}, ensure_ascii=False)};window.SG_EVALUACION={json.dumps([list(x) for x in EVALUACION], ensure_ascii=False)};window.SG_EVALUACION_EXAMEN={json.dumps(EVALUACION_EXAMEN, ensure_ascii=False)};window.SG_NOTA_FINAL={json.dumps(NOTA_FINAL)};window.SG_NOTA_FINAL_PUA={json.dumps(NOTA_FINAL_PUA)};window.SG_NOTA_EJEMPLO={NOTA_EJEMPLO_JSON};window.SG_EVALUACION_EXAMEN_PUA={json.dumps(EVALUACION_EXAMEN_PUA, ensure_ascii=False)};window.SG_PLANTILLA_EP={json.dumps(PLANTILLA_EPORTFOLIO)};window.SG_TOPE_SEMANA={TOPE_RETOS_SEMANA};;window.SG_TRIPULANTES={_TRIPUL_JSON};window.SG_RUTA={json.dumps(RUTA, ensure_ascii=False)};window.SG_SALA_JORAN={json.dumps(SALA_JORAN, ensure_ascii=False)};window.SG_DIRECTO={json.dumps(DIRECTO, ensure_ascii=False)};window.SG_ASEDIO={json.dumps(ASEDIO, ensure_ascii=False)};window.SG_JUEGOS={json.dumps(JUEGOS)};{_CAMBIO_CROMOS_JS}</script>
<script src="assets/js/calendario.js" defer></script>
<script src="assets/js/tkcomun.js" defer></script>
<script src="assets/js/guia-docente.js" defer></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js" defer></script>
<script src="assets/js/notas.js" defer></script>
<script src="assets/js/presentador.js" defer></script>
<script src="assets/js/divisor.js" defer></script>
<script src="assets/js/mazo.js" defer></script>
<script src="assets/js/leccion.js" defer></script>
<script src="assets/js/lupa.js" defer></script>
<script src="assets/js/lateral.js" defer></script>
<script src="assets/js/barras.js" defer></script>
<script>window.SG_GUIONES={json.dumps(GUIONES_SG, ensure_ascii=False)};</script>
<script src="assets/js/origen.js" defer></script>
<script src="assets/js/origen-sg.js" defer></script>
<script src="assets/js/mapaMundo.js" defer></script>
<script src="assets/js/mapaMundoTierra.js" defer></script>
<script src="assets/js/otraCuenta.js" defer></script>
<script src="assets/js/otra-cuenta-sg.js" defer></script>
<script src="assets/js/directo.js" defer></script>
<script src="assets/js/sesion.js" defer></script>
</div></section>
''' + FOOT
html=(SESION.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
open(os.path.join(HERE,"sesion.html"),"w",encoding="utf-8").write(html); print("escrito: sesion.html")

# ================= 8-nov · EL INFORME DE LA MISIÓN 1 (CCD, Actividad 1): la clase de corrección, para proyectar =================
# Norberto: «Es una sesión aparte, opcional, que el docente lanza desde la consola cuando quiera; no todos los docentes querrán
# enseñarla». No entra en sesion.html: se abre desde el banner del grupo (consola.js → INFORMES) y lo avisa una vez el anuncio
# breve (consola.js → ANUNCIOS). Misma puerta que la sesión (puerta=True: solo profesorado) y noindex. Los datos, en
# _informe_mision1.py; lo pinta assets/js/informe.js. 🔴 Privacidad: nombre de pila + inicial, ejemplos anónimos, sin notas.
from _informe_mision1 import INFORME as _INFORME
INFORME_M1 = head("STARGATE · Informe de la Misión 1", "La clase de corrección de la Actividad 1 de CCD, para proyectar: cifras, tripulación destacada y las cinco averías con su vídeo tutorial.", "cla", puerta=True).replace("</head>", '<meta name="robots" content="noindex,nofollow">\n</head>', 1) + f'''
<header class="hero corto inf-hero"><div class="kicker">Solo profesorado · sesión aparte</div><h1>Informe de la Misión 1</h1>
<p>La clase de corrección de la Actividad 1, lista para proyectar: lo que brilla y las cinco averías con su vídeo.
Pasa con las flechas <b>←</b> y <b>→</b>; <b>F</b>, pantalla completa.</p>
<p class="small muted">Opcional: no entra en la sesión de la semana. Solo nombres de pila con la inicial; los ejemplos de las averías son anónimos y no hay notas.</p>
<p><button type="button" class="btn primary" data-inf-proyectar>Proyectar a pantalla completa</button></p></header>
<section><div class="wrap"><div id="informe-app"></div>
<script>window.SG_INFORME={json.dumps(_INFORME, ensure_ascii=False)};</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js" defer></script>
<script src="assets/js/informe.js?v={_ver("assets/js/informe.js")}" defer></script>
</div></section>
''' + FOOT
open(os.path.join(HERE,"informe-mision1.html"),"w",encoding="utf-8").write(INFORME_M1.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"')); print("escrito: informe-mision1.html")

# 11-nov · EL MISMO INFORME, PARA EL ALUMNADO (feedback-mision1.html). Norberto, en clase: que su grupo lo consulte en el panel. La abre la
# marca de recluta o la de docente (puerta="sesion", como la sesión en diferido); en la Nave sale en Archivo → Sesiones con ?embed=1
# (sin menú ni portada) y el aviso del Comandante, solo en FEEDBACK_M1_AULAS (recluta.js → feedbackM1). Mismos datos que el informe.
FEEDBACK_M1 = head("STARGATE · Feedback de la Actividad 1", "Lo que brilla en las entregas de la Actividad 1 y las cinco averías más repetidas, con cómo repararlas antes de la Actividad 2.", "", puerta="sesion", alumno=True).replace("</head>", '<meta name="robots" content="noindex,nofollow">\n</head>', 1) + f'''
<header class="hero corto inf-hero"><div class="kicker">Tu Comandante · Actividad 1</div><h1>El feedback de la Actividad 1</h1>
<p>Lo que brilla en vuestras entregas y las cinco averías más repetidas, con cómo repararlas antes de la Actividad 2.
Pasa con las flechas <b>←</b> y <b>→</b>; <b>F</b>, pantalla completa.</p>
<p><button type="button" class="btn primary" data-inf-proyectar>Verlo a pantalla completa</button></p></header>
<section><div class="wrap"><div id="informe-app"></div>
<script>window.SG_INFORME={json.dumps(_INFORME, ensure_ascii=False)};</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js" defer></script>
<script src="assets/js/informe.js?v={_ver("assets/js/informe.js")}" defer></script>
</div></section>
''' + FOOT
open(os.path.join(HERE,"feedback-mision1.html"),"w",encoding="utf-8").write(FEEDBACK_M1.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"')); print("escrito: feedback-mision1.html")

# ================= 20-sep · EL PRESTRENO: la presentación para el equipo docente =================
# 🔴 Norberto: «monta la presentación. Debe ser visual, usar los recursos de STARGATE, interactiva… como las
# sesiones semanales. La diferencia clave: está orientada a docentes primerizos que van a impartir la asignatura
# y usar STARGATE por primera vez. Esta presentación está disponible si eres profe referente».
#
# Se parece a la sesión de clase A PROPÓSITO: el mismo mazo, las mismas flechas, la misma barra. Quien la ve
# proyectada está viendo el producto funcionando, que convence más que cualquier explicación. Su contenido es el
# de la PARTE 0 de la guía del profesorado (Project_CCD/GUIA_PROFES_PDF.md), y los datos —planetas, semanas,
# retos, capítulos, tripulación— salen de `_site_data.py`: un dato, un sitio.
PRESTRENO = head("STARGATE · Presentar al equipo docente",
                 "La presentación para el equipo: la historia, el temario planeta a planeta, las semanas, las mecánicas y qué hace el docente. Para proyectar en la reunión de arranque.",
                 "cla", puerta=True) + f'''
<header class="hero corto"><div class="kicker">Para el equipo docente</div><h1>Presentar STARGATE al equipo</h1>
<p>La reunión de arranque, montada para proyectar: de qué va la historia, <b>el temario planeta a planeta</b>,
las {len(CRONO)} semanas, cómo se gana y —lo que más tranquiliza— <b>qué tiene que hacer el docente y qué no</b>.
Pasa con <b>←</b> y <b>→</b>; el mapa de planetas y las preguntas se abren pulsando.</p>
<p class="small muted">El guion completo, con los minutos de cada bloque y qué decir en cada uno, está en la
<b>Parte 0</b> de la guía del profesorado.</p></header>
<section><div class="wrap"><div id="prestreno-app"></div>
<script>window.SG_ACADEMIA_PRES={json.dumps({"titulo": ACADEMIA["titulo"], "organiza": ACADEMIA["organiza"]["correo"], "no_la_hacen": ACADEMIA.get("no_la_hacen", []), "sesiones": len(ACADEMIA["estaciones"]), "min": sum(e.get("min", 10) for e in ACADEMIA["estaciones"])}, ensure_ascii=False)};window.SG_PRESENTA={_PRESENTA_JSON};window.SG_PRES_GUIA_V={_PRES_GUIA_V};window.SG_GENIALLY_CARPETA={json.dumps(GENIALLY_CARPETA)};window.SG_AVISO_RETOS_DIA={AVISO_RETOS_DIA};window.SG_SEMANAS={SEMANAS_JSON};window.SG_PLANETAS={json.dumps(PLANETAS, ensure_ascii=False)};window.SG_RETOS={json.dumps({"REGULAR": RETOS_REGULAR, "PUA": RETOS_PUA}, ensure_ascii=False)};window.SG_CAPITULOS={CAPITULOS_JSON};window.SG_CROMOS={json.dumps([list(c) for c in CROMOS], ensure_ascii=False)};window.SG_CARDV="?v={_cardv}";window.SG_IMGV="?v={hashlib.md5("".join(open(os.path.join(HERE,"assets","img","planetas",k+".png"),"rb").read().hex()[:64] for k,*_ in PLANETAS).encode()).hexdigest()[:10]}";window.SG_TOPE_SEMANA={TOPE_RETOS_SEMANA};window.SG_PER_ESCUELA={json.dumps(PER_ESCUELA)};window.SG_ENLACES={json.dumps([list(x) for x in ENLACES_EQUIPO], ensure_ascii=False)};window.SG_ACTIVIDADES={json.dumps(ACTIVIDADES, ensure_ascii=False)};window.SG_PLANTILLA_EP={json.dumps(PLANTILLA_EPORTFOLIO)};</script>
<script src="assets/js/prestreno.js" defer></script>
</div></section>
''' + FOOT
html=(PRESTRENO.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
open(os.path.join(HERE,"prestreno.html"),"w",encoding="utf-8").write(html); print("escrito: prestreno.html  (la presentación del equipo, solo referentes)")

# ================= v3.63 · PRUEBA EN PARALELO DEL LOGIN DE GOOGLE =================
# 🔴 Esta pagina NO va en el menu, ni en el pie, ni enlazada desde ningun sitio. Es un banco de
# pruebas. Norberto, 11-sep: «algo que no rompa nada, algo paralelo para probar».
# Tampoco lleva la puerta del PIN: no enseña ni un dato del curso, solo el correo de quien pulsa.
PRUEBALOGIN = head("STARGATE · Prueba de inicio de sesion", "Banco de pruebas del inicio de sesion con Google. Pagina interna.", "") + f'''
<header class="hero"><div class="kicker">Banco de pruebas · pagina interna</div><h1>Inicio de sesión con Google</h1>
<p>Esta página <b>no está enlazada desde ningún sitio</b> y no toca nada de lo que funciona: ni la
Nave, ni los formularios, ni los despliegues, ni los permisos del script. Es solo para comprobar si
podemos saber quién es cada estudiante <b>sin pedirle permiso sobre tu Drive</b>.</p>
<p class="small muted">Lo que se prueba: que el estudiante ve la pantalla <b>normal</b> de Google
(solo «ver tu correo», sin cartel rojo) y que el servidor puede <b>verificar</b> ese correo.</p></header>
<section><div class="wrap"><div id="login-app"></div>
<script>window.SG_TABLERO_API="{TABLERO_API}";window.SG_GOOGLE_CLIENT_ID="{GOOGLE_CLIENT_ID}";</script>
<script src="assets/js/pruebalogin.js" defer></script>
</div></section>
''' + FOOT
html=(PRUEBALOGIN.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
open(os.path.join(HERE,"pruebalogin.html"),"w",encoding="utf-8").write(html); print("escrito: pruebalogin.html  (interna, sin enlazar)")

# ================= v3.6 · GRUPOS (un panel de accesos por PER) =================
# La lista sale de doGet ?per=all (sin PIN); los formularios de cada grupo, de doGet ?per=<id>.
GRUPOS = head("STARGATE · Grupos", "Tus grupos (PER) de STARGATE: tablero, nave del alumnado, panel del profesorado, tickets, foro y enlaces de cada uno.", "grp", puerta=True) + f'''
<header class="hero"><div class="kicker">Un grupo, un panel</div><h1>Tus grupos</h1>
<p>Cada clase que se da de alta es un <b>PER</b>: su tablero, su nave, su foro y sus
formularios. Aquí los tienes todos, y desde el menú <b>Grupos</b> puedes saltar a cualquiera desde
cualquier página.</p>
<p class="small muted">Se listan los PER <b>no archivados</b>. Para crear uno: <b>Gestionar grupos</b> → <a href="crear.html">«+ Crear un grupo»</a>. En el sistema antiguo: hoja maestra → menú
<b>STARGATE → Crear nuevo PER</b>. Para archivarlo o borrarlo, panel del profesorado → Ajustes.</p></header>
<section><div class="wrap"><div id="grupos-app"></div>
<script>window.SG_SEMANAS={SEMANAS_JSON};</script>
<script src="assets/js/calendario.js" defer></script>
<script src="assets/js/grupos.js" defer></script>
</div></section>
''' + FOOT
html=(GRUPOS.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
open(os.path.join(HERE,"grupos.html"),"w",encoding="utf-8").write(html); print("escrito: grupos.html")

# ================= v2.3 · GENERADOR DE EMBEDS =================
EMBED = head("STARGATE · Enlaces y embeds", "Genera los enlaces, códigos de incrustación y QR de un PER para los Geniallys del alumnado y del profesorado.", "gen", puerta=True) + f'''
<header class="hero"><div class="kicker">Para montar tu Genially</div><h1>Enlaces, embeds y QR</h1>
<p>Elige el PER y tu nombre: aquí están todos los enlaces, los códigos para incrustar y los QR, listos para copiar.</p></header>
<section id="panel"><div class="wrap"><div id="embed-app"></div>
<script>window.SG_TABLERO_API="{TABLERO_API}";</script><script src="assets/js/embed.js" defer></script>
</div></section>
''' + FOOT
html=(EMBED.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"').replace('assets/js/tour.js"','assets/js/tour.js?v='+vt+'"'))
open(os.path.join(HERE,"embed.html"),"w",encoding="utf-8").write(html); print("escrito: embed.html")

# 6-oct · LAS TARJETAS IGUALES SON DEL MOTOR (GamificaPro sdk/tarjetas.js, norma de diseño de su CLAUDE.md): se copian aquí
# en cada build, antes de las páginas que las usan (su huella ?v= sale del fichero copiado); no se editan en esta web.
# (buscar_en: siempre de la carpeta de al lado, como siempre; sin él, también de GAMIFICAPRO_DIR, como el SDK)
GB.copiar_pieza(HERE, "tarjetas.js", os.path.join(HERE, "assets", "js", "tarjetas.js"), buscar_en=[GB.gamificapro_al_lado(HERE)])

# 7-oct · EL SDK DE CLIENTE DE GAMIFICAPRO (fase 5 de su docs/PLAN_CENTRALIZAR.md): las semanas, `llamar` (errores por código)
# y `miPapel` viven en GamificaPro (sdk/) y llegan en UN paquete, dist-sdk/mod-sdk.v1.<huella>.js. Aquí va FIJADO por su
# nombre: un paquete nuevo en GamificaPro no cambia esta web hasta que se cambie esta línea y se publique. De él sale también
# motor/semanas.js, la receta TAL CUAL (la cargan las páginas y las pruebas). Desde un worktree de GamificaPro:
# GAMIFICAPRO_DIR=<ruta> python3 _build_site.py
# 8-dic · 1a33f5c483: el mismo de siempre (2d27a90ffe) con solo sdk/registro.js apuntando invalid-argument (GamificaPro 9c754786)
# 22-dic · 890cb6fd94: el mismo con solo sdk/buzon.js al día (contestar con capturas, `responder(…, { adjuntos })`; GamificaPro 34bdac76)
SDK_FIJADO = "mod-sdk.v1.890cb6fd94.js"
def _traer_sdk():
    GB.traer_sdk(HERE, SDK_FIJADO, os.path.join(HERE, "assets", "js"), sacar={"semanas": os.path.join(HERE, "motor", "semanas.js")})
_traer_sdk()
# 7-oct · Y EL SIMULADOR COMÚN (GamificaPro sdk/sim, fase 5): el Firebase de mentira de la consola de ensayo llega en su propio
# paquete, dist-sdk/mod-sim.v1.<huella>.js, fijado aquí y copiado al lado del envoltorio (assets/js/sim/firebase_sim.js, que lo
# importa por su nombre). Nunca se carga en producción.
SIM_FIJADO = "mod-sim.v1.3855e2af74.js"
def _traer_sim(carpeta):
    GB.traer_sim(HERE, SIM_FIJADO, carpeta)
# ================= v3 · LA NAVE DEL RECLUTA (web del alumnado por PER) =================
RECLUTA = f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>STARGATE · La Nave del Recluta</title>
<meta name="description" content="La nave del alumnado de STARGATE: la orden de cada semana, los planetas que se desbloquean con el calendario, tu estado y tus recompensas.">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#080c14">
<link rel="icon" href="{FAV}">
<link rel="stylesheet" href="assets/css/stargate.css">
<script src="assets/js/tarjetas.js"></script>
<script src="assets/js/stargate.js" defer></script>
<script src="assets/js/menu.js" defer></script>
</head><body>
<!-- 🔴 El logo llevaba a recluta.html, o sea a si mismo: pulsarlo no hacia nada. Ahora sale a la
     portada, que es la puerta publica del proyecto. -->
<!-- 7-oct · y «Ayuda ▾» con la ayuda del alumnado (la guía, cómo compartir la evidencia y NEBULA), la misma de sus páginas -->
<nav class="nav"><div class="wrap"><a class="brand" href="index.html">◈ STARGATE <span class="modo recluta">Recluta<i> · alumnado</i></span></a>{_menu_ayuda(AYUDA_RECLUTA, "")}</div></nav>
<header class="hero con-imagen"><div class="hero-img" style="background-image:url('assets/img/pres/hangar.webp')" aria-hidden="true"></div><div class="kicker">Canal del alumnado</div><h1>La Nave del Recluta</h1>
<p>Tu puesto a bordo: la orden de cada semana, los planetas que se van desbloqueando con el viaje,
tu ficha de recluta y las recompensas. <b>NEBULA</b> te acompaña.</p></header>
<section><div class="wrap"><div id="nave-app"></div>
<script>window.SG_RETOS_TIPO={json.dumps(RETOS_TIPO, ensure_ascii=False)};window.SG_TABLERO_API="{TABLERO_API}";window.SG_GOOGLE_CLIENT_ID="{GOOGLE_CLIENT_ID}";window.SG_SEMANAS={SEMANAS_JSON};window.SG_BADGE_NAMES={json.dumps(BADGE_NAME, ensure_ascii=False)};window.SG_BADGES={json.dumps(NAVE_BADGES)};window.SG_PLANETAS={json.dumps(PLANETAS, ensure_ascii=False)};window.SG_CROMOS={json.dumps([list(c) for c in CROMOS], ensure_ascii=False)};window.SG_CROMO_SERIES={json.dumps([list(x) for x in CROMO_SERIES], ensure_ascii=False)};window.SG_SERIES_ALBUM={json.dumps([[k, _SERIE_TIT_WEB[sr], n] for k, sr, n in SERIES_ALBUM], ensure_ascii=False)};window.SG_HEROES={json.dumps([[h[0], h[1], h[3], h[2]] for h in HEROES + HEROES_A_BORDO], ensure_ascii=False)};window.SG_HEROES_OCULTOS={json.dumps(HEROES_OCULTOS + [h[0] for h in HEROES_A_BORDO], ensure_ascii=False)};window.SG_CARDV="?v={_cardv}";window.SG_IMGV="?v={hashlib.md5("".join(open(os.path.join(HERE,"assets","img","planetas",k+".png"),"rb").read().hex()[:64] for k,*_ in PLANETAS).encode()).hexdigest()[:10]}";window.SG_RETOS={json.dumps(_RETOS_NAVE, ensure_ascii=False)};window.SG_AYUDA_RETOS={json.dumps(_AYUDA_NAVE, ensure_ascii=False)};window.SG_GANCHO_RETOS={json.dumps(GANCHO_RETOS, ensure_ascii=False)};window.SG_EJEMPLOS={json.dumps(_EJ_NAVE, ensure_ascii=False)};window.SG_ESCAPE_UNI={json.dumps(ESCAPE_UNI)};window.SG_EVIDENCIA={json.dumps(EVIDENCIA_RETOS)};window.SG_REFLEXION={json.dumps(REFLEXION_RETOS, ensure_ascii=False)};window.SG_TOPE_SEMANA={TOPE_RETOS_SEMANA};window.SG_SEM_RETO={SEM_RETO_JSON};window.SG_IMG_RECOMPENSA={json.dumps(IMG_RECOMPENSA, ensure_ascii=False)};window.SG_CAPITULOS={CAPITULOS_JSON};window.SG_SECRETOS={json.dumps(SECRETOS)};window.SG_FRAGMENTOS={FRAGMENTOS_JSON};window.SG_TRAS_BATALLA={TRAS_BATALLA_JSON};window.SG_A_BORDO={json.dumps(_A_BORDO, ensure_ascii=False)};window.SG_BATALLA={json.dumps(BATALLA, ensure_ascii=False)};window.SG_SIN_PUA={json.dumps(SIN_PUA, ensure_ascii=False)};window.SG_VOTACION={json.dumps(VOTACION, ensure_ascii=False)};window.SG_ACTIVIDADES={json.dumps(_ACT_NAVE, ensure_ascii=False)};window.SG_RAMPA={json.dumps(RAMPA, ensure_ascii=False)};window.SG_VIA_RAPIDA={json.dumps(VIA_RAPIDA, ensure_ascii=False)};window.SG_EXAMEN_RETOS={json.dumps(EXAMEN_RETOS, ensure_ascii=False)};window.SG_FEEDBACK_M1_AULAS={json.dumps(FEEDBACK_M1_AULAS, ensure_ascii=False)};window.SG_BITACORA_DE={json.dumps(_bitacora.BITACORA_DE_RETO)};window.SG_PLANTILLA_EP={json.dumps(PLANTILLA_EPORTFOLIO)};window.SG_TICKET_TEMAS={json.dumps(TICKET_TEMAS, ensure_ascii=False)};window.SG_TICKET_URL={json.dumps(TICKET_URL)};window.SG_RUTA={json.dumps(RUTA, ensure_ascii=False)};window.SG_SALA_JORAN={json.dumps(SALA_JORAN, ensure_ascii=False)};window.SG_DIRECTO={json.dumps(DIRECTO, ensure_ascii=False)};window.SG_ASEDIO={json.dumps(ASEDIO, ensure_ascii=False)};window.SG_JUEGOS={json.dumps(JUEGOS)};window.SG_CONSENTIMIENTO={_CONSENT_JSON};window.SG_IA_TRANSPARENCIA={json.dumps(IA_TRANSPARENCIA, ensure_ascii=False)};window.SG_PRACTICA={json.dumps(PRACTICA_EN_VIVO, ensure_ascii=False)};window.SG_MATRIZ_VIVO={json.dumps(dict(MATRIZ_EN_VIVO, inteligencias=INTELIGENCIAS, bloom=BLOOM), ensure_ascii=False)};{_CAMBIO_CROMOS_JS}window.SG_MISIONES={json.dumps(MISIONES_ESPECIALES, ensure_ascii=False)};</script>
<script src="assets/js/secreto.js" defer></script>
<script src="assets/js/calendario.js" defer></script>
<script src="assets/js/sobre.js" defer></script>
<script src="assets/js/nebula-faq.js" defer></script>
<script src="assets/js/nebula-chat.js" defer></script>
<script src="assets/js/tkcomun.js" defer></script>
<script>window.GP_CONSENTIMIENTO={_CONSENT_PIEZA_JSON};</script><script src="assets/js/consentimiento.js" defer></script>
<script src="assets/js/origen.js" defer></script>
<script src="assets/js/origen-sg.js" defer></script>
<script src="assets/js/otraCuenta.js" defer></script>
<script src="assets/js/otra-cuenta-sg.js" defer></script>
<script src="assets/js/antesDeGastar.js" defer></script>
<script src="assets/js/rampa.js" defer></script>
<script src="assets/js/diferido.js" defer></script>
<script src="assets/js/trozos.js" defer></script>
<script src="assets/js/barras.js" defer></script>
<script>window.GP_INVESTIGACION={_INVESTIGACION_JSON};</script><script src="assets/js/investigacion.js" defer></script>
<script src="assets/js/recluta.js" defer></script>
</div></section>
<section id="nave-ranking"><div class="wrap">
<div class="eyebrow amber">El tablero de tu grupo</div>
<h2>¿Cómo va la tripulación?</h2>
<p class="lead">Ocho rankings distintos, en vivo: hay más de una forma de ir primero. Pulsa sobre cualquier
recluta para ver su ficha: su personaje, su biografía, su nivel y las insignias que lleva. Aquí solo se ven
<b>alias</b> — ni nombres ni correos.</p>
<div id="tablero-app"></div>
<script>window.SG_TABLERO_ALOJADO=true;</script>
<script src="assets/js/tablero.js" defer></script>
</div></section>
<footer><div class="wrap">STARGATE · La Bitácora Estelar — un proyecto de gamificación educativa de la <b>UNIR</b>.<br><a href="guia-recluta.html">Guía del recluta</a><span class="solo-docente" hidden> · <a href="guia.html">Guía del profesorado</a></span> · <a href="privacidad.html">Privacidad</a></div></footer></body></html>'''
html=(RECLUTA.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"').replace('assets/js/stargate.js"','assets/js/stargate.js?v='+vj+'"'))
open(os.path.join(HERE,"recluta.html"),"w",encoding="utf-8").write(html); print("escrito: recluta.html")

# ================= v3.3 · PANEL DE CONTROL (mapa de planetas sobre el universo) =================
# Pensado para incrustar en Genially (o usarlo suelto): fondo en bucle + los 8 planetas clicables.
# Cada planeta lleva al Genially de su tema (GENIALLYS en _site_data.py) o, si no lo hay, a la cronología.
POS = [(13,37),(37,32),(61,37),(85,32),(13,71),(37,76),(61,71),(85,76)]   # % (x,y): dos arcos, sin pisar título ni pie
def planeta_panel(i, key, nombre, tema):
    g = GENIALLYS.get(i, {})
    destino = g.get("view") or f"cronologia.html#sem{ {1:1,2:3,3:5,4:7,5:9,6:10,7:11,8:13}[i] }"
    pend = "" if g.get("view") else ' data-pendiente="1"'
    x, y = POS[i-1]
    abre = {1:1,2:3,3:5,4:7,5:9,6:10,7:11,8:13}[i]
    return (f'<a class="pl" style="left:{x}%;top:{y}%" href="{destino}" target="_blank" rel="noopener"{pend} data-tema="{i}" data-abre="{abre}">'
            f'<span class="orbita"></span><img src="assets/img/planetas/{key}.png" alt="{nombre}">'
            f'<b>{nombre}</b><em>{tema}</em><span class="candado">Se abre la semana {abre}</span></a>')
planetas_panel = "\n".join(planeta_panel(i, k, n, t) for i, (k, n, t) in enumerate(PLANETAS, 1))

PANEL = f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>STARGATE · Panel de control</title>
<meta name="description" content="Mapa de los ocho planetas de STARGATE: cada uno lleva a la presentación de su tema.">
<meta name="robots" content="noindex">
<link rel="icon" href="{FAV}">
<link rel="stylesheet" href="assets/css/stargate.css">
<style>
html,body{{margin:0;height:100%;background:#05080f;overflow:hidden}}
.panel{{position:relative;width:100vw;height:100vh;overflow:hidden}}
.panel>video{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:0}}
.panel .velo{{position:absolute;inset:0;background:radial-gradient(60% 60% at 50% 50%,rgba(5,8,15,.55),rgba(5,8,15,.82));z-index:1}}
.panel .tit{{position:absolute;top:2.4vh;left:0;right:0;text-align:center;z-index:3;pointer-events:none}}
.panel .tit .k{{font-size:.78rem;letter-spacing:.34em;color:var(--teal);text-transform:uppercase}}
.panel .tit h1{{font-family:'Unbounded',sans-serif;font-size:clamp(1.6rem,4.4vw,3rem);margin:.15em 0 0;color:#eaf6fb;text-shadow:0 0 34px rgba(55,224,236,.45)}}
.panel .tit p{{margin:.3em 0 0;color:var(--mut);font-size:clamp(.8rem,1.5vw,.95rem)}}
.mapa{{position:absolute;inset:0;z-index:2}}
.pl{{position:absolute;transform:translate(-50%,-50%);text-align:center;text-decoration:none;width:clamp(88px,11vw,150px);transition:transform .28s ease}}
.pl img{{width:100%;display:block;filter:drop-shadow(0 10px 26px rgba(0,0,0,.65));transition:filter .28s ease}}
.pl b{{display:block;margin-top:.35em;font-size:clamp(.8rem,1.35vw,.95rem);color:#fff;text-shadow:0 2px 12px #000}}
.pl em{{display:block;font-style:normal;font-size:clamp(.75rem,1.05vw,.82rem);color:var(--teal2);text-shadow:0 2px 10px #000;opacity:0;transition:opacity .28s ease}}
.pl:hover{{transform:translate(-50%,-50%) scale(1.14)}}
.pl:hover img{{filter:drop-shadow(0 0 26px rgba(55,224,236,.75)) drop-shadow(0 10px 26px rgba(0,0,0,.65))}}
.pl:hover em{{opacity:1}}
.pl .orbita{{position:absolute;inset:-14%;border:1px solid rgba(55,224,236,.28);border-radius:50%;opacity:0;transition:opacity .28s ease;animation:giro 14s linear infinite}}
.pl:hover .orbita{{opacity:1}}
@keyframes giro{{to{{transform:rotate(360deg)}}}}
.pl[data-pendiente] b::after{{content:'';display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--amber);margin-left:6px;vertical-align:middle;opacity:.85}}
.pl[data-pendiente] img{{opacity:.82}}
.pie{{position:absolute;bottom:1.2vh;left:0;right:0;text-align:center;z-index:3;color:var(--mut);font-size:.78rem}}
.pie a{{color:var(--teal2)}}
@media(max-width:720px){{.pl{{width:74px}} .pl em{{display:none}}}}
.pl .candado{{display:none;font-size:clamp(.75rem,1vw,.8rem);color:var(--mut);text-shadow:0 2px 10px #000}}
.pl.bloq{{pointer-events:none}}
.pl.bloq img{{filter:grayscale(1) brightness(.4) contrast(1.1)}}
.pl.bloq b{{color:var(--mut)}}
.pl.bloq b::after{{display:none}}
.pl.bloq em{{display:none}}
.pl.bloq .candado{{display:block}}
.aviso{{position:absolute;top:calc(2.4vh + 92px);left:0;right:0;text-align:center;z-index:3;color:var(--teal2);font-size:.76rem}}
</style></head><body>
<div class="panel">
<video autoplay muted loop playsinline poster="assets/img/nave/fondo_universo_poster.jpg"><source src="media/video/fondo_universo.mp4" type="video/mp4"></video>
<div class="velo"></div>
<div class="tit"><div class="k">Panel de control <span class="modo recluta">Recluta<i> · alumnado</i></span></div><h1>La galaxia de STARGATE</h1>
<p>Ocho mundos, ocho temas. Pulsa un planeta para entrar en su misión.</p></div>
<div class="mapa">{{planetas}}</div>
<div class="pie">Proyecto Gamificado del <b>Máster en Tecnología Educativa</b> de la UNIR</div>
<div class="aviso" id="aviso"></div>
</div>
<script>window.SG_TABLERO_API="{TABLERO_API}";window.SG_SEMANAS={SEMANAS_JSON};</script>
<script src="assets/js/calendario.js" defer></script>
<script src="assets/js/panel.js" defer></script>
</body></html>'''.replace("{planetas}", planetas_panel)
html=(PANEL.replace('assets/css/stargate.css"','assets/css/stargate.css?v='+vc+'"'))
open(os.path.join(HERE,"panel.html"),"w",encoding="utf-8").write(html); print("escrito: panel.html")

# ================= cache-busting de TODOS los js (tablero/profes/tickets/foro/embed) =================
import glob as _glob, re as _re
_vers = {os.path.basename(f): _ver("assets/js/"+os.path.basename(f)) for f in _glob.glob(os.path.join(HERE,"assets","js","*.js"))}

# cache-busting de las imágenes que pueden cambiar (planetas, avatares, nave): si no, el navegador
# sigue mostrando la vieja porque la URL no cambia
_IMG_DIRS = ["assets/img/planetas", "assets/img/nave", "assets/img/avatares", "assets/img/tarjetas", "media/video"]
_imgv = {}
for _d in _IMG_DIRS:
    for _f in _glob.glob(os.path.join(HERE, _d, "*")):
        if os.path.isfile(_f) and _f.rsplit(".",1)[-1].lower() in ("png","jpg","jpeg","webp","mp4"):
            _rel = _d + "/" + os.path.basename(_f)
            _imgv[_rel] = _ver(_rel)
for _html in _glob.glob(os.path.join(HERE,"*.html")):
    _s = open(_html, encoding="utf-8").read()
    _s = GB.poner_huellas(_s, {"assets/js/" + _k: _v for _k, _v in _vers.items()}, cierre='"')
    _s = GB.poner_huellas(_s, _imgv)
    open(_html, "w", encoding="utf-8").write(_s)
print("cache-bust js:", ", ".join(k+"="+v[:6] for k,v in sorted(_vers.items())))
print("cache-bust img:", len(_imgv), "imagenes versionadas · sendara =", _imgv.get("assets/img/planetas/p3_sendara.png","?")[:6])


# ================= APPS SCRIPT: catálogo de cromos y copia descargable =================
# El bloque «var CROMOS» vive en Datos.gs y se GENERA desde _site_data.CROMOS (un dato, un sitio).
# Las cuatro copias de assets/descargas/ son copias EXACTAS de apps-script/ — es lo que la página de
# instalación manda pegar en el editor, así que se reescriben en cada build y la batería 19 lo vigila.
_SERIE_TIT = _SERIE_TIT_WEB
def _js_cromos():
    filas = []
    for clave, nombre, serie, rareza, peso in CROMOS:
        filas.append('  ["%s","%s",%d,"%s","%s"],' % (clave, nombre, peso, rareza, _SERIE_TIT[serie]))
    filas[-1] = filas[-1][:-1]
    return "\n".join(filas)

def _js_heroes():
    filas = []
    for clave, nombre, rareza, peso in HEROES:
        filas.append('  ["%s",%s,%d,%s],' % (clave, json.dumps(nombre, ensure_ascii=False), peso,
                                             json.dumps(rareza, ensure_ascii=False)))
    filas[-1] = filas[-1][:-1]
    return "\n".join(filas)

def _js_niveles():
    import re as _re2
    L = []
    L.append('var MONEDA = %s;' % json.dumps(MONEDA, ensure_ascii=False))
    L.append('var RANGOS = %s;' % json.dumps(RANGOS, ensure_ascii=False))
    L.append('var NIVELES = [   // [nivel, xp REGULAR, rango de arte 1-5, titulo]')
    for n, xp, r, t in NIVELES:
        L.append('  [%d,%d,%d,%s],' % (n, xp, r, json.dumps(t, ensure_ascii=False)))
    L[-1] = L[-1][:-1]
    L.append('];')
    L.append('var XP_VIAJE = %s;' % json.dumps(XP_VIAJE, ensure_ascii=False))
    L.append('var CREDITOS = %s;' % json.dumps(CREDITOS, ensure_ascii=False))
    L.append('// Calendario del PER: los formularios abren el primer dia de la semana 1, el registro'  )
    L.append('// de misiones cierra al acabar la ultima semana y el canje aguanta una semana mas.')
    L.append('// Generado desde _site_data.py: no editar a mano.')
    L.append('var SEMANAS_PER = %s;' % json.dumps(SEMANAS_PER, ensure_ascii=False))
    # v3.37 · la primera semana en que se abre cada tema, sacada del CRONO (el mismo dato que usa la
    # web para desbloquear planetas). Lo necesita la siembra de alumnado de prueba para poner fechas
    # creíbles — un recluta no puede tener un reto del tema 5 fechado en la semana 2.
    _sem_tema = {}
    for _s in CRONO:
        _m = _re2.match(r"Tema (\d)", str(_s.get("tema") or ""))
        if _m and int(_m.group(1)) not in _sem_tema: _sem_tema[int(_m.group(1))] = _s["sem"]
    L.append('// Primera semana en que se abre cada tema. Generado desde el CRONO de la web: no editar a mano.')
    L.append('var SEMANA_DEL_TEMA = %s;' % json.dumps(_sem_tema, sort_keys=True))
    L.append('var SEMANAS_CANJE_EXTRA = %d;' % SEMANAS_CANJE_EXTRA)
    L.append('// La semana en que se abre el ARSENAL DE BATALLA (recompensas de nota).')
    L.append('var SEMANA_ARSENAL = %d;' % SEMANA_ARSENAL)
    L.append('var DIAS_APERTURA_ANTES = %d;' % DIAS_APERTURA_ANTES)
    L.append('// Insignia por serie completa. [clave, titulo de la serie tal y como aparece en CROMOS, nombre]')
    L.append('var SERIES_ALBUM = [')
    for clave, serie, nombre in SERIES_ALBUM:
        L.append('  [%s,%s,%s],' % (json.dumps(clave), json.dumps(_SERIE_TIT[serie], ensure_ascii=False),
                                    json.dumps(nombre, ensure_ascii=False)))
    L[-1] = L[-1][:-1]
    L.append('];')
    return "\n".join(L)

def _js_recompensas():
    filas = []
    for nombre, coste, mx, desc, desde, tipo in RECOMPENSAS:
        filas.append('  [%s,%d,%d,%s,%d,%s],' % (json.dumps(nombre, ensure_ascii=False), coste, mx,
                                                 json.dumps(desc, ensure_ascii=False), desde,
                                                 json.dumps(tipo, ensure_ascii=False)))
    filas[-1] = filas[-1][:-1]
    return "\n".join(filas)

def _js_sorteos():
    filas = []
    for sid, premio, desc, ganadores, coste, mx, desde, semana_sorteo, img in SORTEOS:
        if not os.path.exists(os.path.join(HERE, "assets", "img", "canje", img)):
            raise SystemExit("SORTEOS: falta la imagen assets/img/canje/%s (genera con _build_img_formularios.py)" % img)
        filas.append('  [%s,%s,%s,%d,%d,%d,%d,%d,%s],' % (json.dumps(sid), json.dumps(premio, ensure_ascii=False),
                     json.dumps(desc, ensure_ascii=False), ganadores, coste, mx, desde, semana_sorteo, json.dumps(img)))
    if filas: filas[-1] = filas[-1][:-1]
    return "\n".join(filas)

def _js_img_recompensas():
    # 🔴 GUARDA: la imagen se empareja por NOMBRE con el catálogo. Si alguien renombra una recompensa
    # en RECOMPENSAS y no toca IMG_RECOMPENSA, la recompensa se quedaría muda en el formulario sin
    # que nadie se entere. Mejor romper el build aquí que descubrirlo con el curso empezado.
    nombres = {r[0] for r in RECOMPENSAS}
    faltan, sobran = nombres - set(IMG_RECOMPENSA), set(IMG_RECOMPENSA) - nombres
    if faltan or sobran:
        raise SystemExit("IMG_RECOMPENSA no cuadra con RECOMPENSAS.\n  sin imagen: %s\n  sobran: %s"
                         % (sorted(faltan) or "—", sorted(sobran) or "—"))
    for r in RECOMPENSAS:
        ruta = os.path.join(HERE, "assets", "img", "canje", IMG_RECOMPENSA[r[0]])
        if not os.path.exists(ruta):
            raise SystemExit("IMG_RECOMPENSA: falta el fichero %s (genera con _build_img_formularios.py)" % ruta)
    filas = ['  %s: %s,' % (json.dumps(n, ensure_ascii=False), json.dumps(f, ensure_ascii=False))
             for n, f in ((r[0], IMG_RECOMPENSA[r[0]]) for r in RECOMPENSAS)]
    filas[-1] = filas[-1][:-1]
    return "\n".join(filas)

def _js_escuadrones():
    return ",\n".join('  [%s]' % ", ".join(json.dumps(x, ensure_ascii=False) for x in e)
                      for e in ESCUADRONES)

def _sustituir(txt, ini, fin, cuerpo):
    a = txt.index(ini) + len(ini); b = txt.index(fin)
    return txt[:a] + cuerpo + txt[b:]

# El catalogo vive en Datos.gs desde que Code.gs dejo de poder guardarse (Apps Script rechaza
# el fichero al pasar de ~220 KB). Aqui se inyecta donde esta el dato, no donde estaba.
_gs_path = os.path.join(HERE, "apps-script", "Datos.gs")
_gs = open(_gs_path, encoding="utf-8").read()
_gs = _sustituir(_gs, "var CROMOS = [\n", "\n];\n// CROMOS-FIN", _js_cromos())
_gs = _sustituir(_gs, "var HEROES = [\n", "\n];\n// HEROES-FIN", _js_heroes())
_gs = _sustituir(_gs, "// NIVELES-INICIO", "\n// NIVELES-FIN",
                 _gs[_gs.index("// NIVELES-INICIO")+len("// NIVELES-INICIO"):_gs.index("var MONEDA")].rstrip("\n")
                 + "\n" + _js_niveles())
_gs = _sustituir(_gs, "var ESCUADRONES = [\n", "\n];\n// ESCUADRONES-FIN", _js_escuadrones())
_gs = _sustituir(_gs, "var RECOMPENSAS_INICIALES = [\n", "\n];\n// RECOMPENSAS-FIN", _js_recompensas())
_gs = _sustituir(_gs, "var IMG_RECOMPENSA = {\n", "\n};\n// IMG-RECOMPENSA-FIN", _js_img_recompensas())
_gs = _sustituir(_gs, "var SORTEOS = [\n", "\n];\n// SORTEOS-FIN", _js_sorteos())
_gs = _sustituir(_gs, "var SIN_PUA = ", ";\n// SINPUA-FIN", json.dumps(SIN_PUA, ensure_ascii=False))
_gs = _sustituir(_gs, "var TIENDA_RETIRADA = ", ";\n// RETIRADA-FIN", json.dumps(TIENDA_RETIRADA, ensure_ascii=False))
# 14-sep · los sobres y las cápsulas: cuántas piezas trae cada uno y cuánto pesa cada rareza
_gs = _sustituir(_gs, "var COFRES = ", ";\n// COFRES-FIN", json.dumps(COFRES, ensure_ascii=False))
_gs = _sustituir(_gs, "var BONUS_PLANETA = ", ";\n// BONUS-FIN",
                 json.dumps(BONUS_PLANETA, ensure_ascii=False) + ";\nvar BONUS_RACHA = " +
                 json.dumps(BONUS_RACHA, ensure_ascii=False) + ";\nvar BONUS_TUTORIAL = " +
                 json.dumps(BONUS_TUTORIAL, ensure_ascii=False) + ";\nvar NOTA_MIN_PLANETAS = " + str(NOTA_MIN_PLANETAS) + ";\nvar BONUS_SERIE = " + json.dumps(BONUS_SERIE, ensure_ascii=False) +
                 ";\nvar BONUS_ALBUM = " + json.dumps(BONUS_ALBUM, ensure_ascii=False) +
                 ";\nvar BONUS_TRIPULACION = " + json.dumps(BONUS_TRIPULACION, ensure_ascii=False) +
                 ";\nvar BONUS_PASE = " + json.dumps(BONUS_PASE, ensure_ascii=False))
# El texto de cada reto sale del documento maestro (_AYUDA_DOC, por nombre); aquí se empareja con su
# id leyendo las etiquetas de RETOS_REGULAR/RETOS_PUA, que viven en Code.gs. Así el dato tiene UN solo
# origen y el emparejamiento tampoco se escribe a mano.
_ayuda, _sin = _ayuda_de_gs(_gs)
if _sin:
    raise SystemExit("🔴 Estos retos se quedarían SIN explicación en el formulario, y eso es justo lo "
                     "que genera los correos al profesorado:\n   " + "\n   ".join(_sin))
_gs = _sustituir(_gs, "var AYUDA_RETOS = ", ";\n// AYUDA-FIN",
                 json.dumps(_ayuda, ensure_ascii=False, indent=1, sort_keys=True))
open(_gs_path, "w", encoding="utf-8").write(_gs)
# 🔴 27-ago noche · La copia de Code.gs NO la escribía nadie, pese al comentario de arriba. La página
# de instalación manda pegar `Code.gs.txt` y llevaba un día entero parada: sin el arreglo de la Nave
# en blanco ni el de la caché del CDN. Las cuatro copias se escriben AQUÍ, en un solo bucle, y la
# batería 19 comprueba que son idénticas a su fuente.
for _f in ("Code.gs", "Datos.gs", "Bonus.gs", "Imagenes.gs", "Dialog.html", "LectorTickets.gs"):
    open(os.path.join(HERE, "assets", "descargas", _f + ".txt"), "w", encoding="utf-8").write(
        open(os.path.join(HERE, "apps-script", _f), encoding="utf-8").read())
# Copias 100% ASCII para pegar sin riesgo de que se rompan los acentos (ver _ascii_gs.py)
import subprocess as _sp, sys as _sys
_sp.run(["python3", os.path.join(HERE, "_ascii_gs.py")], check=False, capture_output=True)
print("apps-script: CROMOS (%d cartas) + HEROES (%d) + NIVELES (%d) + RECOMPENSAS (%d) + AYUDA_RETOS (%d, %d sin escribir) regenerados"
      % (len(CROMOS), len(HEROES), len(NIVELES), len(RECOMPENSAS), len(AYUDA_RETOS),
         sum(1 for _v in AYUDA_RETOS.values() if _v.startswith("(falta)"))))

# ================= LAS INSIGNIAS, EN WEBP (derivadas del PNG, nunca copiadas a mano) =================
# 🔴 23-sep · Norberto: «las páginas van más lentas cuantas más semanas». Medido en la Nave Escuela: la Nave de un
# recluta bajaba 13 MB de imágenes y 11 eran las 27 insignias, PNG de 600 px a ~430 KB cada una (el tablero pinta
# todas en cada fila, aunque esté escondido). En WebP, a la misma medida, ~74 KB y la misma cara. El PNG se queda:
# es la FUENTE (y lo que se descarga para los Geniallys); la web pide el .webp, que se rehace aquí si el PNG cambia.
def _derivar_webp(carpeta, calidad=85):
    try:
        from PIL import Image as _Img
    except ImportError:
        _Img = None
    hechas, faltan = 0, []
    for _png in sorted(glob.glob(os.path.join(carpeta, "*.png"))):
        _webp = _png[:-4] + ".webp"
        if os.path.exists(_webp) and os.path.getmtime(_webp) >= os.path.getmtime(_png):
            continue
        if _Img is None:
            faltan.append(os.path.basename(_webp)); continue
        _Img.open(_png).save(_webp, "WEBP", quality=calidad, method=6)
        hechas += 1
    if faltan:
        raise SystemExit("🔴 Faltan las insignias en WebP y aquí no hay Pillow para hacerlas (pip3 install pillow):\n   "
                         + "\n   ".join(faltan[:12]))
    return hechas
print("insignias: %d WebP rehechas desde su PNG" % _derivar_webp(os.path.join(HERE, "assets", "img", "insignias")))
# 23-sep · y las cartas (el dossier de la portada enseña las de la Tripulación Cero: en PNG eran medio mega cada una)
print("cartas: %d WebP rehechas desde su PNG" % _derivar_webp(os.path.join(HERE, "assets", "img", "tarjetas")))

# ================= LAS IMÁGENES QUE EL JS CONSTRUYE, ¿ESTÁN? =================
# El 26-ago el cartel de «HÉROE DE LA REBELIÓN» pedía `heroes/<clave>.png` y los archivos son .jpg:
# la celebración salía con la figura rota, justo lo contrario de lo que se buscaba. El fallo no lo
# ve nadie leyendo el código, porque la ruta se arma concatenando. Así que aquí se arma igual:
# se sacan del JS los trozos literales que rodean a la clave y se mira si el archivo está en disco.
_RUTA = _re.compile(r"assets/img/(heroes|tarjetas)/'\s*\+\s*[A-Za-z0-9_.\[\]]+\s*\+\s*'([^']*?\.(?:jpg|png))")
_CATALOGO = {"heroes": [h[0] for h in HEROES + HEROES_A_BORDO], "tarjetas": [c[0] for c in CROMOS]}
_rotas = []
for _js in sorted(_glob.glob(os.path.join(HERE, "assets", "js", "*.js"))):
    for _carpeta, _cola in set(_RUTA.findall(open(_js, encoding="utf-8").read())):
        for _clave in _CATALOGO[_carpeta]:
            _f = os.path.join(HERE, "assets", "img", _carpeta, _clave + _cola)
            if not os.path.exists(_f):
                _rotas.append("%s → assets/img/%s/%s%s" % (os.path.basename(_js), _carpeta, _clave, _cola))
if _rotas:
    raise SystemExit("🔴 El JS pide imágenes que no existen (saldrían rotas en la Nave):\n   "
                     + "\n   ".join(_rotas[:12])
                     + ("\n   ... y %d más" % (len(_rotas) - 12) if len(_rotas) > 12 else ""))
print("imagenes: las %d rutas que arma el JS existen todas" % (len(_CATALOGO["heroes"]) + len(_CATALOGO["tarjetas"])))

# 🔴 La ficha del alumno (sala del docente) pinta el CATALOGO ENTERO: las 24 insignias, las 20
# cartas y los 30 personajes con su variante «_bloqueado» para los que aun no tiene. Son 104
# imagenes y ninguna la arma una ruta literal, asi que si falta una sale un hueco roto en la
# pantalla que el profesorado usa para hablar con un alumno. Se comprueban aqui, al construir.
_falta_ficha = []
for _k in NAVE_BADGES:
    for _ext in (".png", ".webp"):
        if not os.path.exists(os.path.join(HERE, "assets", "img", "insignias", _k + _ext)):
            _falta_ficha.append("insignia " + _k + _ext)
for _c in CROMOS:
    if not os.path.exists(os.path.join(HERE, "assets", "img", "tarjetas", _c[0] + "_carta.png")):
        _falta_ficha.append("carta " + _c[0])
for _h in HEROES + HEROES_A_BORDO:
    for _suf in ("", "_bloqueado"):
        if not os.path.exists(os.path.join(HERE, "assets", "img", "heroes", _h[0] + _suf + ".jpg")):
            _falta_ficha.append("heroe " + _h[0] + _suf)
if not os.path.exists(os.path.join(HERE, "assets", "img", "tarjetas", CARTA_A_BORDO[0] + "_carta.png")):
    _falta_ficha.append("carta de a bordo " + CARTA_A_BORDO[0])
if _falta_ficha:
    raise SystemExit("\n🔴 A la ficha del alumno le faltan imágenes:\n   " + "\n   ".join(_falta_ficha))
print("ficha del alumno: las %d imágenes del catálogo completo existen todas"
      % (len(NAVE_BADGES) + len(CROMOS) + len(HEROES) * 2))

# ================= LAS ANCLAS DE LA VISITA GUIADA, ¿SIGUEN AHÍ? =================
# La sala del docente la pinta clase.js entera, así que los objetivos de la visita son ids y claves
# que viven en ESE fichero. Si alguien renombra un bloque, la visita señalaría al vacío sin decir ni
# mu (el paso se ve, pero no se resalta ni se baja a él). Aquí se comprueba, que es barato.
_clase_js = open(os.path.join(HERE, "assets", "js", "clase.js"), encoding="utf-8").read()
_sin_ancla = []
for _paso in TOUR_CLASE["pasos"]:
    for _sel in [_paso["sel"]] + ([_paso["sel2"]] if _paso.get("sel2") else []):
        _m = _re.match(r"^#([a-z-]+)$", _sel) or _re.match(r"^\[data-acc='([a-z]+)'\]$", _sel)
        if not _m:
            _sin_ancla.append("%s (no se sabe comprobar)" % _sel); continue
        _busca = ('id="%s"' % _m.group(1)) if _sel[0] == "#" else ("'%s')" % _m.group(1))
        if _busca not in _clase_js:
            _sin_ancla.append("%s → falta %s en clase.js" % (_sel, _busca))
if _sin_ancla:
    raise SystemExit("🔴 La visita guiada de la sala señala a sitios que ya no existen:\n   "
                     + "\n   ".join(sorted(set(_sin_ancla))))
print("visita guiada: los %d pasos de la sala señalan a anclas que existen" % len(TOUR_CLASE["pasos"]))

# ================= «CÓMO SE HACE»: LOS TRES CAMINOS (v3.43) =================
# Sustituye a los tres videos de onboarding que iba a grabar Norberto. Misma informacion,
# pero viva: el texto sale de PASOS (_site_data.py), las capturas las regenera
# _capturas_pasos.py y el audio del Capitan _audio_pasos.py. Cambiar una frase aqui la cambia
# en la pagina, en la voz y en el guion — un dato, un sitio.
_DIR_PASOS = os.path.join(HERE, "assets", "img", "pasos")
_DIR_AUD   = os.path.join(HERE, "assets", "audio", "pasos")
os.makedirs(_DIR_PASOS, exist_ok=True); os.makedirs(_DIR_AUD, exist_ok=True)

def _paso_html(i, s, camino):
    cod = s["cod"]
    clase = "paso aviso" if s.get("aviso") else "paso"
    # la captura: si falta, un hueco honesto en ambar en vez de una imagen rota
    img = s.get("img")
    if img and os.path.exists(os.path.join(_DIR_PASOS, img)):
        v = _ver(os.path.join("assets", "img", "pasos", img))
        fig = ('<figure><img src="assets/img/pasos/%s?v=%s" alt="%s" loading="lazy"></figure>'
               % (img, v, s["t"].replace('"', "")))
    else:
        # 🔴 12-sep · El texto decía «vive detrás de un PIN o dentro de la hoja maestra». Ya no queda
        # ninguna así: las dos que faltan son pulsar un botón y copiar un enlace, y una foto de eso
        # no enseña nada. Un cartel que da una razón que ya no existe confunde más que no ponerlo.
        fig = ('<div class="paso-falta"><b>Sin captura, a propósito</b>'
               'Este paso es un gesto —pulsar un botón, copiar un enlace— y una foto no añade nada. '
               'Si algún día hace falta, se deja el PNG en <code>assets/img/pasos/</code> y se '
               'vuelve a construir.</div>')
    # el audio, solo si existe el mp3
    mp3 = os.path.join(_DIR_AUD, cod + ".mp3")
    aud = ""
    if os.path.exists(mp3):
        aud = ('<button class="paso-audio" type="button" data-audio="assets/audio/pasos/%s.mp3">'
               '▶ Escuchar al Capitán</button>' % cod)
    return ('<article class="%s" id="%s"><div class="paso-num">'
            '<img class="cap" src="assets/img/capitan/%s.png" alt="" loading="lazy">'
            '<span class="n">%s</span></div>'
            '<div class="paso-cuerpo"><h3><a href="#%s">%s</a></h3>'
            '<p class="paso-hacer">%s</p>%s<p class="paso-voz">%s</p>%s</div></article>'
            % (clase, cod, s["pose"], cod, cod, s["t"], s["hacer"], fig, s["voz"], aud))

_tabs, _paneles, _faltan = [], [], []
for _ci, _c in enumerate(PASOS):
    _sel = "true" if _ci == 0 else "false"
    _tabs.append('<button class="camino-tab" role="tab" aria-selected="%s" aria-controls="cam-%s" '
                 'id="tab-%s" data-camino="%s"><i>%s</i><b>%s<span>%s</span></b></button>'
                 % (_sel, _c["id"], _c["id"], _c["id"], _c["icono"], _c["titulo"], _c["cuanto"]))
    _cuerpo = "".join(_paso_html(_i, _s, _c) for _i, _s in enumerate(_c["pasos"]))
    for _s in _c["pasos"]:
        if not _s.get("img") or not os.path.exists(os.path.join(_DIR_PASOS, _s["img"] or "")):
            _faltan.append("%s (%s)" % (_s["cod"], _c["titulo"]))
    _paneles.append('<section class="camino-panel" id="cam-%s" role="tabpanel" aria-labelledby="tab-%s"%s>'
                    '<div class="camino-intro"><p><b>Para quién:</b> %s</p><p>%s</p></div>%s</section>'
                    % (_c["id"], _c["id"], "" if _ci == 0 else " hidden", _c["quien"], _c["porque"], _cuerpo))

_PASOS_JS = """
<script>
(function(){
 var tabs=[].slice.call(document.querySelectorAll('.camino-tab'));
 var pans=[].slice.call(document.querySelectorAll('.camino-panel'));
 function ver(id,guardar){
   tabs.forEach(function(t){t.setAttribute('aria-selected', t.dataset.camino===id?'true':'false');});
   pans.forEach(function(p){p.hidden = p.id!=='cam-'+id;});
   if(guardar){ try{localStorage.setItem('sgCamino',id);}catch(e){}
     history.replaceState(null,'','?camino='+id); }
 }
 tabs.forEach(function(t){ t.onclick=function(){ver(t.dataset.camino,true);}; });
 // el enlace manda: ?camino=… o una ancla #R3 abren su camino solo
 var q=(location.search.match(/camino=([a-z]+)/)||[])[1];
 var anc=(location.hash||'').replace('#','');
 if(!q && anc){ pans.forEach(function(p){ if(p.querySelector('#'+CSS.escape(anc))) q=p.id.slice(4); }); }
 if(!q){ try{q=localStorage.getItem('sgCamino');}catch(e){} }
 if(q && document.getElementById('cam-'+q)) ver(q,false);
 if(anc){ var el=document.getElementById(anc); if(el) setTimeout(function(){el.scrollIntoView({block:'center'});},60); }
 // un solo audio a la vez
 var sonando=null;
 document.addEventListener('click',function(e){
   var b=e.target.closest && e.target.closest('.paso-audio'); if(!b) return;
   if(sonando){ sonando.pause(); document.querySelectorAll('.paso-audio').forEach(function(x){x.removeAttribute('data-sonando');x.textContent='\\u25b6 Escuchar al Capit\\u00e1n';}); }
   if(b.getAttribute('data-sonando')){ sonando=null; return; }
   sonando=new Audio(b.getAttribute('data-audio'));
   b.setAttribute('data-sonando','1'); b.textContent='\\u23f8 Parar';
   sonando.onended=function(){ b.removeAttribute('data-sonando'); b.textContent='\\u25b6 Escuchar al Capit\\u00e1n'; sonando=null; };
   sonando.play();
 });
})();
</script>"""

_html = head("STARGATE · Cómo se hace", "Los tres caminos de STARGATE paso a paso, con capturas y la voz "
             "del Capitán: crear el grupo, dar las clases y alistarse como recluta.", "pasos", puerta=True) + f'''
<header class="hero"><div class="kicker">Paso a paso</div><h1>Cómo se hace</h1>
<p>Tres caminos, según lo que seas hoy. Cada paso dice <b>dónde pulsar</b> y <b>qué está pasando</b>.
Es la misma información que habría en un vídeo, pero se actualiza con el sistema en vez de envejecer con él.</p></header>
<section id="pasos"><div class="wrap">
<div class="caminos" role="tablist" aria-label="Elige tu camino">{"".join(_tabs)}</div>
{"".join(_paneles)}
</div></section>
{_PASOS_JS}
''' + FOOT
open(os.path.join(HERE, "pasos.html"), "w", encoding="utf-8").write(_html)
print("escrito: pasos.html  (%d pasos en %d caminos)" % (sum(len(c["pasos"]) for c in PASOS), len(PASOS)))
_ntot = sum(len(c["pasos"]) for c in PASOS)
_naud = sum(1 for c in PASOS for s in c["pasos"] if os.path.exists(os.path.join(_DIR_AUD, s["cod"] + ".mp3")))
print("   capturas: %d de %d puestas%s" % (_ntot - len(_faltan), _ntot,
      ("  ·  faltan: " + ", ".join(_faltan)) if _faltan else ""))
print("   audio del Capitán: %d de %d (se genera con _audio_pasos.py)" % (_naud, _ntot))


# ================= COMPROBACIÓN DE LA WEB PUBLICADA (§12.9) =================
# A propósito NO se hace por defecto: el build tiene que funcionar sin internet. Pero el 504 de
# Hostinger del 25-ago nos costó una ejecución entera de Apps Script y se descubrió de casualidad,
# así que al menos queda el recordatorio a la vista.
if "--check" in _sys.argv:
    print("\n--- comprobando la web publicada ---", flush=True)
    _sys.exit(_sp.run([_sys.executable, os.path.join(HERE, "comprobar_web.py")]).returncode)
print("\nrecuerda: python3 comprobar_web.py  ANTES de crear un PER o actualizar las imágenes de los\n"
      "formularios (de esa web bajan los orbes; si está caída, el alta se arrastra o queda a medias).")


# ================= EL MOTOR NUEVO (Firestore) =================
# Dos páginas que no hablan con Apps Script sino con el motor de GamificaPro. Conviven con todo lo
# demás: mientras el sistema viejo siga en pie, estas son un camino paralelo que no estorba.
#
# 🔴 El catálogo NO se escribe aquí. Se congela desde Datos.gs con motor/catalogo.js, para que un
# reto añadido en la hoja llegue solo a Firestore. «Un dato, un sitio».
import json as _json, subprocess as _subp
_CAT = os.path.join(HERE, "motor", "catalogo.json")
try:
    _subp.run(["node", os.path.join(HERE, "motor", "catalogo.js")], check=True,
              stdout=open(_CAT, "w", encoding="utf-8"))
    print("escrito: motor/catalogo.json  (el catálogo, congelado desde Datos.gs)")
except Exception as _e:
    print("⚠️  no he podido regenerar motor/catalogo.json: %s" % _e)

FIREBASE = {"apiKey": "AIzaSyBv-PLACEHOLDER", # 🔴 EL NOMBRE QUE LEE UN ESTUDIANTE AL ENTRAR. Google escribe «Iniciar sesión en <authDomain>», y
    # ese era `gamificapro-99e0a.firebaseapp.com`: un identificador de máquina, en la primera
    # pantalla y justo cuando hay que dar confianza. Norberto: «¿es necesario que salga este nombre
    # tan feo?». No.
    # 🔴🔴 13-sep · Y NO: `gamificapro.mistercuarter.es` NO es Firebase Hosting. Está en Hostinger, y en
    # /__/auth/handler devuelve la app de GamificaPro con un 200 (el comodín de una SPA contesta 200 a
    # CUALQUIER ruta). El «comprobado con curl: 200» del 12-sep miraba el código y no el contenido.
    # Resultado: la ventana de Google abría GamificaPro y NUNCA terminaba de entrar. Solo funcionaban
    # las sesiones ya guardadas; una persona nueva no podía entrar. GamificaPro usa firebaseapp.com.
    # Para que ponga «stargate» hay que alojar el ayudante de Google en este dominio Y añadir su
    # dirección en la consola de Google Cloud — eso es una decisión de Norberto, no un arreglo.
    # La batería 70 comprueba que el authDomain sirve el ayudante DE VERDAD (su contenido).
    # ✅ 13-sep (tarde) · HECHO: el ayudante oficial vive en __/auth/ de esta web (copia de Firebase,
    # motor/actualizar_ayudante_google.sh) y Norberto añadió https://stargate.mistercuarter.es/__/auth/handler
    # al cliente OAuth. La ventana dice «stargate.mistercuarter.es», y además es el MISMO dominio que
    # la web: el inicio de sesión no depende de cookies de terceros (Safari, Chrome sin ellas).
    # Si algún día falla: motor/comprobar_ayudante_google.cjs, y la vuelta atrás es firebaseapp.com.
    "authDomain": "stargate.mistercuarter.es",
            "projectId": "gamificapro-99e0a", "storageBucket": "gamificapro-99e0a.firebasestorage.app",
            "messagingSenderId": "388656371280", "appId": "1:388656371280:web:b3d4178a235df271846355"}
_FB = os.path.join(HERE, "assets", "js", "firebase_config.json")
if os.path.exists(_FB):
    FIREBASE = _json.load(open(_FB, encoding="utf-8"))

def _ver_assets(html):
    """La marca de versión en CSS y JS. Sin esto el navegador sirve la hoja de estilos de ayer y la
    página sale a medio maquetar sin que nada falle: el peor tipo de error, el que no avisa."""
    return (html.replace('assets/css/stargate.css"', 'assets/css/stargate.css?v=' + _ver("assets/css/stargate.css") + '"')
                .replace('assets/js/stargate.js"', 'assets/js/stargate.js?v=' + _ver("assets/js/stargate.js") + '"')
                .replace('assets/js/tour.js"', 'assets/js/tour.js?v=' + _ver("assets/js/tour.js") + '"'))

def _v(rel):
    """La ruta con su huella. Sin esto, cambiar un fichero y no verlo cambiar es cuestión de tiempo
    —y el síntoma es siempre el mismo: «pero si eso ya lo he arreglado»."""
    return GB.con_huella(HERE, rel)

def _comandantes_genericos():
    """Claves de los comandantes genéricos (c1.jpg, c2.jpg…), en orden numérico, sacadas de la carpeta (23-sep: retrato/)."""
    d = os.path.join(HERE, "assets/img/avatares/comandantes/retrato")
    ks = [f[:-4] for f in os.listdir(d) if _re.match(r"^c\d+\.jpg$", f)]
    return sorted(ks, key=lambda k: int(k[1:]))


def _cabeza_motor():
    """Los scripts del motor, para las páginas que SIEMPRE lo usan (consola, crear, alistarse…)."""
    return (
        '<script>window.SG_FIREBASE=' + _json.dumps(FIREBASE) + ';'
        'window.SG_CATALOGO_URL="' + _v("motor/catalogo.json") + '";'
        # el grupo de ejemplo de las pantallas ?demo=1 (la consola y el aula): un dato, un sitio
        'window.SG_PER_DEMO=' + _json.dumps(PER_DEMO) + ';window.SG_PER_ACADEMIA=' + _json.dumps(PER_ACADEMIA) + ';window.SG_ACADEMIA_ORGANIZA=' + _json.dumps(ACADEMIA["organiza"]["correo"]) + ';'
        'window.SG_TICKET_URL=' + _json.dumps(TICKET_URL) + ';'
        'window.SG_TICKET_TEMAS=' + _json.dumps(TICKET_TEMAS, ensure_ascii=False) + ';'
        # 20-sep · la Nave del Comandante también lee el ticket (su caja de «Tickets de salida»)
        'window.SG_TICKETS_API=' + _json.dumps(TICKETS_API) + ';'
        'window.SG_PANEL_MAESTRO=' + _json.dumps(PANEL_MAESTRO) + ';window.SG_PANEL_MAESTRO_EDICION=' + _json.dumps(PANEL_MAESTRO_EDICION) + ';'
        'window.SG_SECCIONES_SESION=' + _json.dumps([list(x) for x in SESION_SECCIONES], ensure_ascii=False) + ';'
        'window.SG_NOVEDADES_SESION=' + _json.dumps(NOVEDADES_SESION, ensure_ascii=False) + ';'
        # 18-sep · los comandantes (c1, c2…) salen de la carpeta: se añade una imagen y ya está en la galería. Sin
        # nombres: los retratos inspirados en el equipo forman parte del reparto como los demás (Norberto)
        'window.SG_COMANDANTES_GEN=' + _json.dumps(_comandantes_genericos()) + ';window.SG_CITAS=' + _json.dumps(CITAS_EPICAS, ensure_ascii=False) + ';'
        # 19-sep · las capturas de cada sección de la sesión (herramientas/capturas_sesion.cjs): las que haya en la carpeta
        'window.SG_CAPTURAS_SESION=' + _json.dumps(sorted(f[:-4] for f in os.listdir(os.path.join(HERE, "assets/img/sesion")) if f.endswith(".jpg"))) + ';'
        # El banco de alias solo lo usa el alistamiento, pero va con el resto: son 4 KB y evita una
        # descarga aparte justo en la pantalla donde más prisa tiene la gente.
        'window.SG_ALIAS=' + _json.dumps(ALIAS_SUGERIDOS) + ';'
        # la regla de evidencia de cada reto: la consola marca a quien le falten enlaces obligatorios
        'window.SG_EVIDENCIA=' + _json.dumps(EVIDENCIA_RETOS) + ';window.SG_REFLEXION=' + _json.dumps(REFLEXION_RETOS, ensure_ascii=False) + ';window.SG_TOPE_SEMANA=' + str(TOPE_RETOS_SEMANA) + ';'
        'window.SG_CAPITULOS=' + CAPITULOS_JSON + ';window.SG_SECRETOS=' + _json.dumps(SECRETOS) + ';'
        # 15-sep (noche) · los logros de a bordo: la Nave los enseña, la consola y la sala del docente los cuentan
        # 🔴 20-sep · esto NO es una f-string: iba escrito «{FRAGMENTOS_JSON}» y salía tal cual a la página, así que
        # la Nave del Comandante reventaba con «FRAGMENTOS_JSON is not defined» en cuanto cargaba. Lo destapó el
        # laboratorio mirando los errores de consola, no las baterías: un `{...}` sin f delante no se ve leyendo.
        'window.SG_FRAGMENTOS=' + FRAGMENTOS_JSON + ';window.SG_A_BORDO=' + _json.dumps(_A_BORDO, ensure_ascii=False) + ';'
        'window.SG_BATALLA=' + _json.dumps(BATALLA, ensure_ascii=False) + ';'
        # 27-sep · la sala de Joran, el directo del final de la clase y el Asedio: la Nave, la consola y la sesión los cuentan
        'window.SG_SALA_JORAN=' + _json.dumps(SALA_JORAN, ensure_ascii=False) + ';window.SG_DIRECTO=' + _json.dumps(DIRECTO, ensure_ascii=False) + ';window.SG_ASEDIO=' + _json.dumps(ASEDIO, ensure_ascii=False) + ';window.SG_JUEGOS=' + _json.dumps(JUEGOS) + ';'
        'window.SG_SIN_PUA=' + _json.dumps(SIN_PUA, ensure_ascii=False) + ';'
        'window.SG_VOTACION=' + _json.dumps(VOTACION, ensure_ascii=False) + ';</script>'
        '<script src="' + _v("assets/js/secreto.js") + '" defer></script>'
        '<script src="' + _v("motor/paquete.js") + '" defer></script>'
        '<script src="' + _v("motor/tablero.js") + '" defer></script>'
        # 11-nov · una sala por aula (GamificaPro docs/SALAS_POR_AULA.md): motor.js lee lo de tu escuadrón con GP.directo.vistaDeAula
        '<script src="' + _v("assets/js/directo.js") + '" defer></script>'
        '<script type="module" src="' + _v("assets/js/motor.js") + '"></script>')

def _cabeza_fuente():
    """
    Para las páginas que hablan con UN motor u OTRO: la Nave, la sala de clase, el panel.

    🔴 Firebase solo se carga si de verdad se va a usar. Mientras el sistema viejo siga en pie, la
    Nave de siempre no puede pagar medio megabyte de SDK que no necesita — y sobre todo no puede
    romperse si Google tarda en servirlo.
    """
    cfg = _json.dumps(FIREBASE)
    modo = _json.dumps(MOTOR_POR_DEFECTO)
    return (
        '<script>window.SG_FIREBASE=' + cfg + ';window.SG_MOTOR=' + modo + ';'
        'window.SG_PER_DEMO=' + _json.dumps(PER_DEMO) + ';window.SG_PER_ACADEMIA=' + _json.dumps(PER_ACADEMIA) + ';window.SG_ACADEMIA_ORGANIZA=' + _json.dumps(ACADEMIA["organiza"]["correo"]) + ';'
        'window.SG_TICKETS_API=' + _json.dumps(TICKETS_API) + ';'
        'window.SG_TICKETS_HOJA=' + _json.dumps(TICKETS_HOJA) + ';'
        'window.SG_PANEL_MAESTRO=' + _json.dumps(PANEL_MAESTRO) + ';window.SG_PANEL_MAESTRO_EDICION=' + _json.dumps(PANEL_MAESTRO_EDICION) + ';'
        'window.SG_CATALOGO_URL="' + _v("motor/catalogo.json") + '";</script>'
        '<script src="' + _v("assets/js/fuente.js") + '" defer></script>'
        '<script src="' + _v("assets/js/fiesta.js") + '" defer></script>'
        '<script>(function(){var q=new URLSearchParams(location.search);'
        'if(((q.get("motor")||window.SG_MOTOR||"apps")+"").toLowerCase()!=="firestore")return;'
        '["' + _v("motor/paquete.js") + '","' + _v("motor/tablero.js") + '","' + _v("assets/js/directo.js") + '"].forEach(function(u){'
        'var e=document.createElement("script");e.src=u;e.defer=true;document.head.appendChild(e);});'
        # El catálogo lo pide motor.js, que se carga justo debajo. Pedirlo también aquí hacía dos
        # descargas del mismo fichero en cada visita.
        'var m=document.createElement("script");m.type="module";m.src="' + _v("assets/js/motor.js") + '";'
        'document.head.appendChild(m);})();</script>')

# 🔴 12-sep · GIRADO A «firestore». Hasta hoy mandaba «apps» y el motor nuevo solo se veía
# añadiendo ?motor=firestore a mano — es decir: el enlace que reparte un docente entraba al sistema
# VIEJO. Norberto lo zanjó: «vamos a usar LO NUEVO, el legacy ahora me da igual».
# La vuelta atrás sigue existiendo y es de un carácter: ?motor=apps en la URL, o este valor.
MOTOR_POR_DEFECTO = "firestore"

# ---------------------------------------------------------------- la consola del referente
_html = head("STARGATE · Crear un grupo",
             "Crea un grupo (PER) de STARGATE: calendario, equipo docente, padlet y paneles. Sin hojas de cálculo.",
             "reg").replace("</head>", _cabeza_motor() + "\n</head>") + f'''
<header class="hero corto"><div class="kicker">Solo profesorado referente</div><h1>Crear un grupo</h1>
<p>Escribe cinco datos y el grupo queda sembrado entero: los {len(RETOS_REGULAR)} retos con sus insignias, los 8 planetas,
la tienda con sus precios y fechas, el álbum de cromos y el vestuario de héroes. Sin hojas de cálculo
y sin formularios: la fecha de la semana 1 decide el calendario completo.</p></header>
<section id="crear"><div class="wrap">
<div id="crear-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/crear.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "crear.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: crear.html  (la consola del referente)")

# ---------------------------------------------------------------- 17-oct · las notas del docente, fuera de lo que se proyecta
# Norberto: el docente comparte su pantalla, así que la nota de cada diapositiva va a otra ventana (la que no comparte) o a su móvil.
# La vista es del motor (GamificaPro sdk/notas.js); notas_app.js, la puerta: con ?ventana=1 sigue a la sesión por el mismo navegador;
# sin él (el QR), entra con su cuenta y escucha mod_notas/{grupo}, que solo deja leer al equipo docente del grupo (las reglas).
_html = head("STARGATE · Notas de la sesión", "Las notas de cada diapositiva para el docente, en otra ventana o en el móvil.",
             "cla").replace("</head>", _cabeza_motor() + '<meta name="robots" content="noindex,nofollow">'
             '<script src="' + _v("assets/js/notas.js") + '" defer></script>\n</head>').replace("<body>", '<body class="notas-docente">', 1) + '''
<div id="notas-app"><p class="muted" style="padding:16px">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/notas_app.js") + '" defer></script>' + '''
</body></html>'''
open(os.path.join(HERE, "notas.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: notas.html  (las notas del docente)")

# ---------------------------------------------------------------- validar un reto desde fuera
# Pública a propósito: el enlace vive dentro de un Genially y lo pulsa el alumnado.
_html = head("STARGATE · Validar un reto",
             "Registra un reto de STARGATE desde una presentación, un escape room o un juego.",
             "reg", publica=True).replace("</head>", _cabeza_motor() + "\n</head>") + '''
<header class="hero"><div class="kicker">Registro de reto</div><h1>Validar</h1></header>
<section id="validar"><div class="wrap">
<div id="validar-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/validar.js") + '" defer></script>' + '''
<p class="small muted nota-docente" style="margin-top:22px">Para el profesorado: este enlace sirve en
<b>todos</b> los grupos y en todas las convocatorias. El grupo no va en el enlace — lo pone quien
pulsa, porque se le busca por su cuenta. Móntalo una vez en tu presentación y olvídate.</p>
</div></section>
''' + FOOT
open(os.path.join(HERE, "validar.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: validar.html  (enlaces universales para Genially)")

# ---------------------------------------------------------------- 5-oct · EL TICKET DE SALIDA, DENTRO DE GAMIFICAPRO
# Norberto: «el ticket de STARGATE, cuanto antes, prioridad 1». Sustituye al Google Form: TICKET_URL apunta aquí, y la
# sesión, la Nave y la sala de En directo lo incrustan como antes incrustaban el formulario. Envía a GamificaPro
# (`modTicket`), sin nombre (con seudónimo solo para quien acepta la investigación, 7-oct). Incrustado (o con ?embed=1),
# solo el formulario.
# 5-oct · LA CÁPSULA ES DEL MOTOR (GamificaPro sdk/capsula.js): se copia aquí en cada build; no se edita en esta web.
GB.copiar_pieza(HERE, "capsula.js", os.path.join(HERE, "assets", "js", "capsula.js"), buscar_en=[GB.gamificapro_al_lado(HERE)])
_html = head("STARGATE · Ticket de salida",
             "El ticket de salida de cada tema: sin tu nombre y en dos minutos.",
             "reg", publica=True).replace("</head>", _cabeza_motor() + """
<meta name="robots" content="noindex,nofollow">
<script>window.SG_INVITADO=/[?&]invitado=1(&|$)/.test(location.search);</script>
<style>
.tk-solo body>*:not(#tk-main){display:none!important}
.tk-solo body{background:transparent}
#tk-main{max-width:720px;margin:0 auto;padding:18px 16px 28px}
.tk-form{display:flex;flex-direction:column;gap:14px}
.tk-form h2,.tk-form .kicker,.tk-form>p{margin:0}
.tk-q{border:0;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}
.tk-q legend{font-weight:700;margin-bottom:6px;font-size:16px}
.tk-escala{display:flex;flex-wrap:wrap;gap:8px}
.tk-escala .btn{min-width:48px;justify-content:center}
.tk-extremos{display:flex;justify-content:space-between;max-width:300px}
.tk-t{width:100%;font:inherit;font-size:15px;padding:10px;border-radius:10px;border:1px solid rgba(55,224,236,.35);background:rgba(8,12,20,.6);color:inherit}
.tk-error{color:#ff8a7a;font-weight:700;margin:0}
.tk-temas{display:flex;flex-direction:column;gap:8px;margin-top:10px}
.tk-aviso p{font-size:17px;margin:0}
.tk-aviso.mal p{color:#ffb3a8}
.tk-tripu{margin:10px 0 0;padding:10px 12px;border-radius:10px;background:rgba(245,176,67,.12);border:1px solid rgba(245,176,67,.45);font-size:15px}
#tk-inv:not([hidden]){margin:0 0 12px}
.tk-elige{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:8px;margin:8px 0 14px}
.tk-elige .btn{justify-content:flex-start;text-align:left;min-height:44px;white-space:normal;min-width:0}
.tk-elige .btn[aria-pressed=true]{outline:2px solid #37e0ec}

</style>
</head>""") + '''
<main id="tk-main"><div id="ticket-app"><p class="muted">Cargando…</p></div></main>
''' + '<script src="' + _v("assets/js/tkcomun.js") + '" defer></script>' \
     + '<script src="' + _v("assets/js/capsula.js") + '" defer></script>' \
     + '<script>window.GP_INVESTIGACION=' + _INVESTIGACION_JSON + ';</script>' \
     + '<script src="' + _v("assets/js/investigacion.js") + '" defer></script>' \
     + '<script src="' + _v("assets/js/ticket.js") + '" defer></script>' + FOOT
open(os.path.join(HERE, "ticket.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: ticket.html  (el ticket de salida, en GamificaPro)")

# ---------------------------------------------------------------- 15-sep · EL FRAGMENTO PROHIBIDO (S7) → EL ESCAPE UNI
# El enlace escondido en la presentación del planeta Vínculo llevaba aquí, a un enigma. 15-sep (tarde): el reto secreto
# es el Escape UNI (Norberto), así que esta página es ya su PUERTA: quien encuentre el enlace de Vínculo entra en el
# escape. Nada de inscripciones: cifrarían la llave. Sin menú y fuera de los buscadores: sigue siendo un secreto.
_html = f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>STARGATE · Un archivo que no debería existir</title>
<meta name="robots" content="noindex,nofollow">
<meta name="description" content="Un archivo que no debería existir.">
<meta name="theme-color" content="#080c14">
<link rel="icon" href="{FAV}">
<link rel="stylesheet" href="assets/css/stargate.css">
</head><body class="fragmento">
<main id="fr-app" class="fr"><div class="fr-escena"><div class="fr-caja">
<div class="eyebrow amber">Archivo sellado · Vínculo</div>
<h1>Un archivo que no debería existir</h1>
<p class="fr-neb"><b>NEBULA:</b> «Vaeon selló aquí algo que no quería que nadie encontrara. La puerta está detrás.
Entra, resuelve lo que te pida y, al final, pulsa el botón que te espera: tu Nave lo sabrá.»</p>
<p><a class="btn epico" href="{ESCAPE_UNI}" rel="noopener"><span class="ep-luz"></span><span class="ep-txt"><img class=ico src=assets/img/iconos/p/llave.png alt> Entrar en el Escape UNI</span></a></p>
</div></div></main>
</body></html>
'''
open(os.path.join(HERE, "fragmento.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: fragmento.html  (la puerta al Escape UNI, el reto secreto S7)")

# ---------------------------------------------------------------- 5-oct · LOS VÍDEOS TUTORIALES (assets/video/tutoriales/)
# Los graba stargate/tutoriales/grabar.cjs sobre la web de verdad (consola de ensayo, simulador del estudiante y modos de
# demostración: nunca datos reales), con cursor y rótulos. Su huella va con la página: el CDN guarda 7 días.
_TUT_DIR = os.path.join(HERE, "assets", "video", "tutoriales")
TUTORIALES_V = {f[:-4]: hashlib.md5(open(os.path.join(_TUT_DIR, f), "rb").read()).hexdigest()[:10]
                for f in sorted(os.listdir(_TUT_DIR)) if f.endswith(".mp4")} if os.path.isdir(_TUT_DIR) else {}
_tut_faltan = sorted({b["video"] for e in ACADEMIA["estaciones"] for b in e["piezas"] if b.get("video")} - set(TUTORIALES_V))
assert not _tut_faltan, "faltan vídeos tutoriales de la Academia: " + ", ".join(_tut_faltan) + " (node stargate/tutoriales/grabar.cjs)"

# ---------------------------------------------------------------- 4-oct · STARGATE EN CLARO (en-claro.html)
# Del resumen del buzón del 4-oct: en una semana, 6 de los 10 mensajes eran de la misma referente, y todas sus dudas tenían
# respuesta en la web, pero repartida en varias pantallas y con el vocabulario de la ficción («no hables en chino
# mandaloriano… dímelo de forma ordenada»). Borrador en el lienzo «Nave del Comandante · borrador» (página 4-oct); Norberto
# eligió página propia + el buzón la enseña, dos versiones, la barra «Tu grupo» y «En claro» en el menú.
# 🔴 4-oct (2.ª vuelta), Norberto: «Simplifica mucho más la parte de docentes. No hagas referencia a referentes… si un docente
# NO está marcado como referente, no quiero ni que vea la opción. Cuantas menos opciones y posibilidades de liarse, mejor. Hay
# profesores que empiezan mañana y ni siquiera han hecho la Academia: que sea un punto de partida… compara el temario con la
# gamificación… más visual, que respire, alguna imagen, tarjetas de igual tamaño; si quieren más info, que se pueda ampliar».
# Y: «usa las palabras oficiales del máster (temas, sesiones, retos, portfolio…); si quieres, entre paréntesis el idioma
# STARGATE». Así que: tres pasos con capturas reales, el temario tema a tema con su planeta, cuatro fichas de lo que se gana y
# las dudas plegadas (cada una con su #ancla, que el buzón y la biblia citan). Lo de referentes, solo si lo eres.
# 🔴 UN DATO, UN SITIO: ninguna cifra a mano. XP de los retos y sus nombres (Datos.gs), créditos, las subidas de nota y la
# tienda (RECOMPENSAS), las insignias (las cuentas de la guía), la semana de cada tema (CRONO), la nota (NOTA_FINAL), las
# actividades (ACTIVIDADES) y las capturas del buzón (MAX_ADJ de buzon.js).
_EC_BZ = open(os.path.join(HERE, "assets/js/buzon.js"), encoding="utf-8").read()
_EC_CAPTURAS = int(_re.search(r"MAX_ADJ = (\d+)", _EC_BZ).group(1))
_EC_RETOS = {f[0]: f for f in _RETOS_NAVE["REGULAR"]}
_EC_XP = {k: f[3] for k, f in _EC_RETOS.items()}
_EC_ARSENAL = [(n, c, mx) for n, c, mx, d, desde, t in RECOMPENSAS if t == "nota"]
_EC_TIENDA = [r for r in RECOMPENSAS if r[5] != "nota"]
_EC_INSIGNIAS = N_INSIGNIAS_MISION + len(SERIES_ALBUM)
# 5-oct · ¿el ePortfolio es obligatorio? (Adriana). No, pero es el 20 % de cada actividad: lo que se pierde sin él sale de las
# rúbricas (ACTIVIDADES: «ePortfolio (20%)») y de los puntos de cada actividad, nunca a mano.
# _EC_PESO_EP (el 20 % del portfolio) está definido arriba, con la nota de ejemplo de la presentación
_ec_n = lambda x: ("%.2f" % x).replace(".", ",")
_EC_EP_ACT = [float(a["puntos"].replace(",", ".")) * _EC_PESO_EP / 100 for a in ACTIVIDADES]
_EC_EP_CONT = sum(_EC_EP_ACT)
_EC_EP_FINAL = _EC_EP_CONT * NOTA_FINAL["continua"] / 100
_EC_SEM_TEMA = {}
for _s in CRONO:
    _m = _re.match(r"Tema (\d)", str(_s.get("tema") or ""))
    if _m and int(_m.group(1)) not in _EC_SEM_TEMA: _EC_SEM_TEMA[int(_m.group(1))] = _s["sem"]
def _ec_nombre_reto(rid):
    t = _EC_RETOS[rid][1]; m = _re.search(r"«([^»]+)»", t)
    return m.group(1) if m else t
assert len(_EC_ARSENAL) == 4 and all(_EC_XP.get(k) for k in ("L1", "B1", "X1")), "en claro: las subidas de nota o los XP no tienen la forma esperada"
assert all(("L%d" % n) in _EC_RETOS and ("B%d" % n) in _EC_RETOS and n in _EC_SEM_TEMA for n in range(1, 9)), "en claro: falta un reto o la semana de un tema"

def _ec_ico(n): return '<img class=ico src=assets/img/iconos/p/%s.png alt>' % n
def _ec_tabla(cab, filas):
    return ('<table class="ec-tabla"><thead><tr>' + "".join('<th%s>%s</th>' % (' class="n"' if i else "", c) for i, c in enumerate(cab)) + '</tr></thead><tbody>'
            + "".join('<tr>' + "".join('<td%s>%s</td>' % (' class="n"' if i else "", c) for i, c in enumerate(f)) + '</tr>' for f in filas) + '</tbody></table>')
_EC_COPIAR = ("Copiar la invitación", "copiar", "enlace")   # el botón que el JS rellena con el enlace del grupo

# Las dudas, plegadas: (clave, título). «grupo» es solo para referentes.
EC_SECCIONES = [("antes", "Antes de empezar"), ("semana", "Cada semana"), ("gana", "Lo que ganan tus estudiantes"),
                ("falla", "Si algo falla"), ("grupo", "Solo para referentes")]
# id (el #ancla: no se cambia, la citan el buzón y la biblia), sección, la corta (para el buzón), la pregunta, la respuesta,
# el botón (texto, enlace, icono), dónde está (con el nombre de la pantalla entre paréntesis), solo para referentes, y si el
# buzón la enseña antes de escribir.
EC_PREGUNTAS = [
 dict(id="enlace-foro", sec="antes", corta="El enlace para el foro", q="¿Qué enlace pongo en el foro de la plataforma de UNIR?",
      r="Uno solo, el mismo para todos tus estudiantes, en clase o en casa: <b>la invitación de tu grupo</b>. Cada estudiante entra con su "
        "cuenta de Google y se apunta solo.",
      btn=_EC_COPIAR, donde="Tu panel (Mi nave) → portada (Puente), las tres primeras semanas; después, Estudiantes (Reclutas)", buzon=True),
 dict(id="cuando-cuenta", sec="antes", corta="Desde cuándo cuentan los retos", q="¿Desde cuándo cuentan los retos?",
      r="Desde el lunes de la <b>semana 1 de tu grupo</b>. Antes están cerrados: lo que se registre no suma.",
      btn=("Ver el calendario de mi grupo", "consola.html?tab=calendario", "calendario"), donde="Tu panel (Mi nave) → Calendario", buzon=True, tuyo="cuando"),
 dict(id="antes-de-clase", sec="antes", corta="¿Preparo algo antes de clase?", q="¿Tengo que preparar algo antes de cada sesión?",
      r="<b>No.</b> La sesión de cada semana ya está montada, con su vídeo, sus retos y su cierre. Si quieres, échale un vistazo y elige qué "
        "diapositivas enseñas.",
      btn=("Ver la sesión de esta semana", "sesion.html", "envivo"), donde="Tu panel (Mi nave) → la rueda junto a «Empezar la clase»"),
 dict(id="en-clase", sec="semana", corta="Qué uso en la sesión en directo", q="¿Qué uso en la sesión en directo?",
      r="«Empezar la clase» proyecta la sesión de la semana. Desde ahí pasas lista y ves quién ha hecho cada reto.",
      btn=("Empezar la clase", "sesion.html", "envivo"), donde="Tu panel (Mi nave) → Empezar la clase"),
 dict(id="panel-lateral", sec="semana", corta="La pestaña del lateral y «Más»", q="¿Cómo hago más grande la diapositiva y dónde están los botones?",
      r="En la sesión, a la vista solo queda lo que usas con la clase delante. Tus <b>Herramientas</b> (al azar, pregunta, votación, premios y tiempo) están en la "
        "<b>pestaña del borde derecho</b>: púlsala o arrástrala a la izquierda para sacarlas, y a la derecha para esconderlas. La diapositiva crece sola. "
        "Las notas, el sonido, las dos pantallas y la ventana aparte, en <b>«Más»</b> (los tres puntos). "
        "A pantalla completa y dentro del Genially, la <b>barra de pasos de abajo se esconde sola</b>: sale al llevar el ratón al borde de abajo, con su pestaña o con la tecla <b>B</b>. "
        "A tus estudiantes el panel <b>les sale solo cuando lanzas una pregunta o una votación</b>, y se esconde al contestar; también tienen su pestaña.",
      btn=("Abrir la sesión", "sesion.html", "envivo"), donde="La sesión → la pestaña «Herramientas», a la derecha"),
 # 26-dic · los juegos a pantalla entera (pruebas 179): los nombres de las pestañas, los de recluta.js, academia.js y juegos/vivo/nucleo.js
 dict(id="juegos-pantalla", sec="semana", corta="Salir de un juego", q="En un juego no veo los botones: ¿cómo salgo?",
      r="Los juegos ocupan <b>la pantalla entera</b>, también en el móvil, y sus botones se esconden solos. Para sacarlos, pulsa la <b>pestaña pequeña del borde</b>. "
        "En los juegos que proyectas en clase es <b>«Mando»</b>, abajo (o la tecla <b>B</b>). "
        "A tus estudiantes les sale arriba, en su Nave: <b>«Nave»</b> o <b>«Sala»</b>. En la Academia, abajo: <b>«Salir»</b>.",
      btn=("Abrir la sesión", "sesion.html", "envivo"), donde="Dentro del juego → la pestaña pequeña del borde"),
 dict(id="no-suma", sec="semana", corta="No le suma un reto", q="A un estudiante no le suma un reto",
      r="Casi siempre es una de tres: <b>el grupo aún no ha empezado</b>; <b>falta el enlace</b> a lo que hizo (casi todos los retos lo piden); "
        "o es algo de nota y <b>espera tu visto bueno</b>. Si lo viste hacer, dáselo a mano.",
      btn=("Ver mis estudiantes", "consola.html?tab=alumnado", "gente"), donde="Tu panel (Mi nave) → Estudiantes (Reclutas)", buzon=True),
 dict(id="a-mano", sec="semana", corta="Dar o quitar un reto a mano", q="¿Cómo doy (o quito) un reto a mano?",
      r="En tus estudiantes, pulsa su fila y, en su ficha, el reto. Arriba en tu panel tiene que estar puesto «Mando manual». Si lo quitas, "
        "se le descuenta lo que le dio.",
      btn=("Ver mis estudiantes", "consola.html?tab=alumnado", "retos"), donde="Tu panel (Mi nave) → Estudiantes (Reclutas) → su fila → el reto"),
 dict(id="cola-nota", sec="semana", corta="Aprobar lo que cuenta para nota", q="¿Cómo apruebo lo que cuenta para nota?",
      r="Ninguna nota cambia sola. Lo que pidan tus estudiantes te espera en <b>Cola de nota</b> (solo aparece cuando hay algo). "
        "«Conceder» o «Denegar y devolver»: si deniegas, recupera sus créditos.",
      btn=("Ver mis estudiantes", "consola.html?tab=alumnado", "hecho"), donde="Tu panel (Mi nave) → Estudiantes (Reclutas) → Cola de nota", buzon=True),
 # 22-dic · tu clase en tres pasos, quien llega tarde y el diferido (propuestas 4, 5, 7 y 8): los números, de CIERRE_CLASE_MIN y VIA_RAPIDA
 dict(id="tres-pasos", sec="semana", corta="Lo mínimo de cada clase", q="¿Qué es lo mínimo que tengo que hacer en cada clase?",
      r="Tres cosas, y tu panel te las dice cada semana en <b>«Tu clase en tres pasos»</b>: <b>pasar lista</b>, <b>lanzar el reto</b> que toca y <b>cerrar con el ticket</b> cuando acaba el tema. "
        f"En directo, <b>una sola herramienta</b>; las demás, para saber más. Y a los <b>{CIERRE_CLASE_MIN} minutos</b>, cierra. Con «Copiar» te lo llevas a tus notas.",
      btn=("Abrir mi panel", "consola.html", "nave"), donde="Tu panel → Mi nave"),
 dict(id="llega-tarde", sec="semana", corta="Quien se apunta tarde", q="¿Qué pasa si un estudiante se apunta con el curso empezado?",
      r=f"Entra igual, y su web no le enseña todo lo atrasado: le propone <b>{len(VIA_RAPIDA['REGULAR']['elige']) + 1} retos</b>, de uno en uno, durante {VIA_RAPIDA['REGULAR']['semanas']} semanas ({VIA_RAPIDA['PUA']['semanas']} en un PUA). "
        f"Cuenta como tarde desde la semana {VIA_RAPIDA['REGULAR']['desde']} ({VIA_RAPIDA['PUA']['desde']} en un PUA). Y NEBULA le cuenta <b>un capítulo al día</b>, no todos seguidos. Puede verlo todo con «Ver toda mi Nave». <b>No le pidas que se ponga al día con todo</b>: esos retos bastan para empezar.",
      btn=("Ver mis estudiantes", "consola.html?tab=alumnado", "gente"), donde="Su web (Nave del recluta) → Mi nave"),
 dict(id="diferido", sec="semana", corta="Quien ve la clase en diferido", q="¿Y quien ve la clase en diferido?",
      r="Puede hacer los mismos retos y ganar lo mismo por ellos. Y también puede <b>fichar</b>: di una <b>palabra clave</b> en la grabación y, después de pasar lista, pulsa «Poner la palabra clave» en tu panel. Le sale en su web, la escribe y gana lo mismo que en clase. "
        "Tu panel te dice hasta cuándo dura, y a quien ya vino no le sale nada. Ayúdale también con la grabación: si puedes, <b>grábala por partes</b> (inicio, práctica y cierre) y di en voz alta qué reto se lanza.",
      btn=("Abrir mi panel", "consola.html", "nave"), donde="Tu panel → Tu clase en tres pasos → Quien la vea grabada también puede fichar"),
 dict(id="sin-entrar", sec="semana", corta="Quien deja de entrar", q="¿Qué pasa si un estudiante deja de entrar?",
      r="A la <b>semana sin entrar</b>, le llega un correo automático (de NEBULA) con un botón al reto de esos días. Dos como mucho en todo el curso, y "
        "ninguno en vacaciones. No tienes que hacer nada; si quieres, escríbele tú también: tu mensaje pesa más.",
      btn=("Ver mis estudiantes", "consola.html?tab=alumnado", "hecho"), donde="Quién lleva más tiempo sin entrar te llega en el correo del domingo"),
 dict(id="puntos", sec="gana", corta="Qué gana con cada reto", q="¿Qué gana un estudiante con cada reto?",
      r="Dos cosas: <b>XP</b>, que suben su nivel y nunca bajan, y <b>créditos (" + MONEDA + ")</b>, que gasta en la tienda.",
      tabla=_ec_tabla(["Reto", "XP", MONEDA], [("En clase (relámpago)", _EC_XP["L1"], CREDITOS["relampago"]),
                                                ("En casa (reto principal)", _EC_XP["B1"], CREDITOS["retoB"]),
                                                ("Actividad de la UNIR entregada", _EC_XP["X1"], CREDITOS["actividad"])]),
      btn=("Ver los retos", "consola.html?tab=retos", "retos"), donde="Tu panel (Mi nave) → Retos"),
 dict(id="subir-nota", sec="gana", corta="Subir nota o recalificar", q="¿Puede subir nota o recalificar algo entregado fuera de plazo?",
      r=f"Sí, con sus créditos (en STARGATE, el «Arsenal de batalla»): desde la <b>semana {SEMANA_ARSENAL}</b> (PUA: la {SEMANAS_PER['PUA']}), "
        f"con <b>{NOTA_MIN_PLANETAS} temas completos</b> y una vez cada opción. Ninguna se aplica sin tu visto bueno.",
      tabla=_ec_tabla(["Opción", MONEDA, "Máx."], [(n, c, mx) for n, c, mx in _EC_ARSENAL]),
      nota="Si ya tiene la nota máxima de la evaluación continua, subir no le da nada.",
      btn=("Ver mis estudiantes", "consola.html?tab=alumnado", "hecho"), donde="Lo pide en su web (Nave del recluta → Mercado); tú decides en Cola de nota", buzon=True),
 dict(id="mercado", sec="gana", corta="En qué gasta los créditos", q="¿En qué gasta los créditos?",
      r=f"En la tienda de su web (Mercado): {len(_EC_TIENDA)} cosas del juego (sobres de cartas, héroes, adornos) desde la semana "
        f"{min(r[4] for r in _EC_TIENDA)}, y desde la {SEMANA_ARSENAL}, las {len(_EC_ARSENAL)} subidas de nota, lo único que toca la nota. "
        "<b>Antes de cada compra, su web les avisa</b> de que los créditos también valen nota y de cuántos les quedan.",
      btn=None, donde="Su web (Nave del recluta) → Mercado"),
 dict(id="portfolio", sec="gana", corta="¿El portfolio es obligatorio?", q="¿El portfolio es obligatorio?",
      r=f"Técnicamente no, pero cuenta mucho: es el <b>{_EC_PESO_EP} % de cada actividad</b>. Sin él se pierden hasta <b>{_ec_n(_EC_EP_CONT)} puntos</b> "
        f"de 10 en la evaluación continua ({' + '.join(_ec_n(x) for x in _EC_EP_ACT)}), unos <b>{_ec_n(_EC_EP_FINAL)} de la nota final</b> "
        f"(PUA: {_ec_n(_EC_EP_CONT)}). Además, casi todos los retos se demuestran con una entrada en el portfolio: quien lo lleva al día suma retos. "
        "Qué lleva, con un ejemplo terminado para tus estudiantes: <a href=\"bitacora.html\" target=\"_blank\" rel=\"noopener\">la Bitácora ↗</a>.",
      btn=("Ver la evaluación", "actividades.html", "notas"), donde="Guía → Actividades y evaluación (rúbricas oficiales)", buzon=True),
 # 22-dic · el examen en los retos (propuesta 11): solo lo que ya es público en la ficha del examen
 dict(id="examen-retos", sec="gana", corta="¿Los retos preparan el examen?", q="¿Los retos preparan el examen?",
      r=f"Sí: el examen es construir, no memorizar. <b>{len(EXAMEN_RETOS)} retos</b> dicen en su ficha qué parte del examen entrenan (el logo, un producto digital, el enlace público…). "
        "Lo que hacen en los retos lo pueden reutilizar ese día. En un grupo <b>PUA</b> no hay examen, y por eso no sale.",
      btn=("Ver los retos", "guia.html#retos", "retos"), donde="Su web (Nave del recluta) → Retos → abre un reto"),
 # 22-dic · la rampa y los trozos (solo PUA): los números, de RAMPA; las misiones, por su nombre del catálogo
 dict(id="pua-empieza", sec="gana", corta="PUA: qué ve al empezar", q="Mi grupo es PUA: ¿qué ven mis estudiantes las primeras semanas?",
      r=f"<b>Una sola cosa: el reto que toca.</b> Las {RAMPA['PUA']['semanas']} primeras semanas, su web enseña los {len(RAMPA['PUA']['pasos'])} primeros retos de uno en uno. "
        f"Se abre entera al hacer los {len(RAMPA['PUA']['pasos'])} o al empezar la semana {RAMPA['PUA']['semanas'] + 1}, y pueden abrirla antes con «Ver toda mi Nave». "
        "Además, <b>cada reto dice de qué actividad es un trozo</b>: hacerlo adelanta la entrega o reutiliza lo ya entregado.",
      btn=("Ver las actividades", "actividades.html", "notas"), donde="Su web (Nave del recluta) → Mi nave"),
 dict(id="insignias", sec="gana", corta="Cuántas insignias hay", q="¿Cuántas insignias puede ganar?",
      r=f"<b>{_EC_INSIGNIAS}</b>: {N_INSIGNIAS_MISION} del curso (por los retos, los temas y los hitos) y {len(SERIES_ALBUM)} por completar las colecciones de cartas.",
      btn=("Ver las insignias", "guia.html#retos", "medalla"), donde="Guía → Dos retos por tema", buzon=True),
 dict(id="nota", sec="gana", corta="¿Los retos puntúan?", q="¿Los retos puntúan?",
      r=f"No. La nota es la de siempre: <b>{NOTA_FINAL['continua']} % evaluación continua y {NOTA_FINAL['examen']} % examen</b> "
        f"(PUA: {NOTA_FINAL_PUA['continua']} % continua). Lo único del juego que toca la nota son las subidas de nota, con tu visto bueno.",
      btn=("Ver la evaluación", "actividades.html", "notas"), donde="Guía → Actividades y evaluación"),
 dict(id="escribir", sec="falla", corta="Cómo os escribo", q="¿Cómo os escribo?",
      r="Con «¿Dudas? ¿Algo falla?», en cualquier pantalla. Contestamos en menos de 24 horas.",
      btn=("Escribir al buzón", "buzon.html", "mensaje"), donde="El botón de ayuda de cualquier pantalla"),
 dict(id="bloquea", sec="falla", corta="«Me está bloqueando la clase»", q="¿Cuándo marco «Me está bloqueando la clase ahora mismo»?",
      r="Solo si algo te impide dar la sesión en ese momento (no entran, no se abre…). Pasa delante de todo. Para una duda, sin marcar.",
      btn=("Escribir al buzón", "buzon.html", "aviso"), donde="Buzón → Algo no funciona → la casilla de abajo", buzon=True),
 dict(id="captura", sec="falla", corta="Mandar una captura", q="¿Puedo mandar una captura de pantalla?",
      r=f"Sí, hasta {_EC_CAPTURAS} por mensaje: «Añadir una captura», arrastrándola o pegándola con Ctrl+V. También al contestar, con «Necesito algo más». "
        "Tapa antes los nombres y las notas de tus estudiantes.",
      btn=("Escribir con una captura", "buzon.html", "anadir"), donde="Buzón → Añadir una captura"),
 # ── solo para referentes (la parte de docentes no los nombra)
 dict(id="mi-papel", sec="grupo", corta="¿Referente o docente?", q="¿Soy referente o docente? ¿Qué cambia?",
      r="Depende del grupo. <b>Referente</b>: abre el grupo y lleva su equipo, su calendario y sus ajustes. <b>Docente</b>: da las sesiones. "
        "A los docentes esta página no les habla de esto.",
      btn=("Ver el equipo del grupo", "gestion.html?tab=equipo", "gente"), donde="Gestionar grupos → el grupo → Equipo docente", ref=True, buzon=True),
 dict(id="crear-grupo", sec="grupo", corta="Abrir un grupo nuevo", q="¿Cómo abro un grupo nuevo?",
      r="«+ Crear un grupo»: nombre, tipo (regular o PUA), el primer día de la semana 1, el equipo por su correo y los enlaces de la clase. "
        "En un minuto queda montado y sale el código de clase.",
      btn=("Crear un grupo", "crear.html", "anadir"), donde="Gestionar grupos → + Crear un grupo", ref=True),
 dict(id="equipo", sec="grupo", corta="Añadir a alguien al equipo", q="¿Cómo añado a alguien al equipo de mi grupo?",
      r="Con su correo, en el equipo docente del grupo. Tiene que entrar con esa misma cuenta de Google: con otra, la web no le reconoce.",
      btn=("Ver el equipo del grupo", "gestion.html?tab=equipo", "gente"), donde="Gestionar grupos → el grupo → Equipo docente", ref=True, buzon=True),
 dict(id="calendario", sec="grupo", corta="El calendario del grupo", q="¿Dónde cambio el calendario del grupo?",
      r="En el calendario del grupo: la semana 1 y las semanas sin clase (las fiestas de la UNIR ya vienen puestas). Al guardar, todo se recoloca solo.",
      btn=("Abrir el calendario", "gestion.html?tab=calendario", "calendario"), donde="Gestionar grupos → el grupo → Calendario", ref=True),
 dict(id="academia-equipo", sec="grupo", corta="Quién ha hecho la Academia", q="¿Quién de mi equipo ha hecho la Academia?",
      r="En la Academia, la pestaña «Tu profesorado»: cada docente con su porcentaje y su última actividad. Cuenta por el correo del equipo.",
      btn=("Abrir la Academia", "academia.html", "libro"), donde="Academia → Tu profesorado", ref=True),
 dict(id="baja", sec="grupo", corta="Congelar o dar de baja", q="¿Cómo congelo o doy de baja a un estudiante?",
      r="En su ficha, en «Solo el referente»: <b>Congelar</b> (mira, pero no hace nada) o <b>Dar de baja</b>.",
      btn=("Abrir los estudiantes", "gestion.html?tab=alumnado", "gente"), donde="Gestionar grupos → Alumnado → su ficha", ref=True),
 dict(id="cerrar-curso", sec="grupo", corta="Al acabar el curso", q="¿Qué hago al acabar el curso?",
      r="«Graduar y archivar», en Cerrar el curso: los estudiantes conservan lo que ganaron, no se borra nada y se puede reabrir para la recuperación.",
      btn=("Cerrar el curso", "gestion.html?tab=cerrar", "medalla"), donde="Gestionar grupos → el grupo → Cerrar el curso", ref=True),
]
assert len({p["id"] for p in EC_PREGUNTAS}) == len(EC_PREGUNTAS), "en claro: dos preguntas con la misma ancla"
# 5-oct · los vídeos tutoriales (los mismos de la Academia): «Ver el vídeo» en la duda que lo tiene
EC_VIDEOS = {'enlace-foro': 'copiar-invitacion', 'antes-de-clase': 'antes-de-la-primera-sesion', 'en-clase': 'empezar-la-clase', 'no-suma': 'validar-quitar-reto', 'a-mano': 'validar-quitar-reto', 'cola-nota': 'cola-de-nota', 'subir-nota': 'cola-de-nota', 'puntos': 'alumno-registrar-reto', 'portfolio': 'alumno-bitacora', 'mercado': 'alumno-su-web', 'cuando-cuenta': 'semanas'}
for _p in EC_PREGUNTAS:
    if _p["id"] in EC_VIDEOS: _p["video"] = EC_VIDEOS[_p["id"]]
assert all(v in TUTORIALES_V for v in EC_VIDEOS.values()), "en claro: un vídeo que no existe"
assert all(not p.get("ref") or p["sec"] == "grupo" for p in EC_PREGUNTAS), "en claro: lo de referentes, solo en su sección"
assert not any(_re.search(r"referente", p["q"] + p["r"] + p["donde"], _re.I) for p in EC_PREGUNTAS if not p.get("ref")), \
    "en claro: la parte de docentes no nombra a los referentes (Norberto, 4-oct)"

# Tu semana, en tres pasos (capturas reales de la sesión, 16:9): número, título, texto (corto y de largo parecido: las tres
# tarjetas miden lo mismo), imagen, botón y la duda que lo amplía.
EC_PASOS = [
 ("Invita a tu clase", "Un solo enlace para todos tus estudiantes. Se pega en el foro de la plataforma de UNIR.", "assets/img/sesion/unete.jpg",
  _EC_COPIAR, "enlace-foro"),
 ("Proyecta la sesión", "Cada semana ya está montada: vídeo, retos y cierre. No tienes que preparar nada.", "assets/img/sesion/portada.jpg",
  ("Empezar la clase", "sesion.html", "envivo"), "en-clase"),
 ("Ellos hacen sus retos", "Dos por tema, uno en clase y otro en casa. Lo que cuenta para nota espera tu «sí».", "assets/img/sesion/misiones.jpg",
  ("Ver mis estudiantes", "consola.html?tab=alumnado", "gente"), "cola-nota"),
]
# Lo que ganan: cuatro fichas iguales (lo grande, el nombre, una línea y la duda que lo amplía)
EC_GANA = [("XP", "Su nivel", "Suben con cada reto y nunca bajan.", "puntos"),
           (MONEDA, "Créditos", "Su moneda: la gastan en la tienda.", "mercado"),
           (str(_EC_INSIGNIAS), "Insignias", "Una por cada logro del curso.", "insignias"),
           ("%d %%" % NOTA_FINAL["continua"], "Evaluación continua", "La nota, como siempre: los retos no puntúan.", "nota")]
# Palabras de STARGATE que verán en pantalla, en llano
EC_TRADUCTOR = [("Mi nave", "tu panel"), ("Puente", "la portada de tu panel"), ("Reclutas", "tus estudiantes"),
                ("Nave del recluta", "la web de tus estudiantes"), ("Planeta", "tema"), ("Relámpago", "reto en clase"),
                ("Reto principal", "reto en casa"), ("Bitácora", "el portfolio"), (MONEDA + " créditos", "la moneda"),
                ("Mercado", "la tienda"), ("Arsenal", "las subidas de nota"), ("El Mando", "quien contesta el buzón")]

def _ec_boton(b, clase="btn"):
    if not b: return ""
    t, h, i = b
    if h == "copiar":
        return '<button type="button" class="btn primary ec-btn" data-ec-inv>' + _ec_ico(i) + " " + t + "</button>"
    return '<a class="' + clase + ' ec-btn" href="' + h + '"' + (' data-ec-per' if h.startswith(("consola.html", "sesion.html")) else "") + '>' + _ec_ico(i) + " " + t + "</a>"
def _ec_duda(p):
    return ('<details class="ec-duda" id="' + p["id"] + '"' + (' data-solo="ref"' if p.get("ref") else "") + '><summary>' + p["q"] + '</summary>'
            '<div class="ec-duda-c"><p>' + p["r"] + '</p>' + p.get("tabla", "") + ('<p class="ec-nota">' + p["nota"] + '</p>' if p.get("nota") else "")
            + ('<p class="ec-tuyo" data-ec-tuyo="' + p["tuyo"] + '" hidden></p>' if p.get("tuyo") else "")
            + '<div class="ec-duda-b">' + _ec_boton(p["btn"]) + ('<a class="btn ec-btn ec-video" href="assets/video/tutoriales/' + p["video"] + '.mp4?v=' + TUTORIALES_V[p["video"]] + '" target="_blank" rel="noopener">' + _ec_ico("video") + ' Ver el vídeo</a>' if p.get("video") else "") + '<span class="ec-donde">' + p["donde"] + '</span>'
            '<a class="ec-ancla" href="#' + p["id"] + '" title="Enlace a esta respuesta" aria-label="Enlace a esta respuesta">#</a></div></div></details>')
def _ec_grupo_dudas(claves):
    return "".join('<h3 class="ec-dudas-t">' + t + '</h3>' + "".join(_ec_duda(p) for p in EC_PREGUNTAS if p["sec"] == k) for k, t in EC_SECCIONES if k in claves)
def _ec_paso(i, x):
    t, txt, img, btn, ancla = x
    return ('<article class="ec-paso card"><img class="ec-paso-img" src="' + img + '" alt="" loading="lazy" width="480" height="270">'
            '<div class="ec-paso-c"><h3><span class="ec-num">' + str(i + 1) + '</span>' + t + '</h3><p>' + txt + '</p>'
            '<div class="ec-paso-b">' + _ec_boton(btn) + '<a class="ec-mas" href="#' + ancla + '">Más</a></div></div></article>')
def _ec_tema(n):
    k, nombre, _ = PLANETAS[n - 1]
    return ('<article class="ec-tema"><img src="assets/img/fondos/' + k + '.webp" alt="" loading="lazy">'
            '<div class="ec-tema-c"><span class="ec-tema-n">Tema ' + str(n) + ' · semana ' + str(_EC_SEM_TEMA[n]) + '</span>'
            '<h3>' + TEMARIO[n][0] + '</h3><span class="ec-tema-p">(planeta ' + nombre + ')</span>'
            '<ul><li><b>En clase</b> ' + _ec_nombre_reto("L%d" % n) + '</li><li><b>En casa</b> ' + _ec_nombre_reto("B%d" % n) + '</li></ul></div></article>')
def _ec_gana(x):
    g, t, txt, ancla = x
    return '<a class="ec-gana card" href="#' + ancla + '"><b class="ec-gana-g">' + g + '</b><span class="ec-gana-t">' + t + '</span><span>' + txt + '</span></a>'
def _ec_cab(icono, titulo, sub=""):
    return ('<div class="ec-sec-t"><img src="assets/img/iconos/' + icono + '.png" alt=""><div><h2>' + titulo + '</h2>'
            + ('<p>' + sub + '</p>' if sub else "") + '</div></div>')

_html = head("STARGATE en claro",
             "Tu punto de partida en STARGATE: lo que haces tú, lo que hacen tus estudiantes y el temario tema a tema, sin la historia.",
             "claro", puerta=True).replace("</head>", '<script>window.SG_FIREBASE=' + _json.dumps(FIREBASE) + ';window.SG_CATALOGO_URL="' + _v("motor/catalogo.json") + '";'
             'window.SG_PER_ACADEMIA=' + _json.dumps(PER_ACADEMIA) + ';</script><script type="module" src="' + _v("assets/js/motor.js") + '"></script>\n</head>') + '''
<main id="ec" class="ec" data-vista="doc"><div class="wrap">
<header class="ec-cab"><div><h1>STARGATE en claro</h1>
<p>Tu punto de partida: lo que haces tú, lo que hacen tus estudiantes y el temario, sin la historia.</p></div>
<div class="ec-vista" role="group" aria-label="Qué parte ver" hidden><button type="button" data-vista="doc" aria-pressed="true">Docentes</button><button type="button" data-vista="ref" aria-pressed="false">Referentes</button></div>
</header>
<div class="ec-grupo" id="ec-grupo" hidden></div>

<section class="ec-sec" id="s-pasos">''' + _ec_cab("brujula", "Tu semana, en tres pasos") + '''
<div class="ec-pasos">''' + "".join(_ec_paso(i, x) for i, x in enumerate(EC_PASOS)) + '''</div></section>

<section class="ec-sec" id="s-temario">''' + _ec_cab("libro", "El temario, tal cual",
  "Cada tema de la asignatura es un planeta de la historia, con dos retos prácticos. Las " + str(len(ACTIVIDADES))
  + " actividades y el examen, como siempre.") + '''
<div class="ec-flujo" aria-hidden="true"><span>Tema</span><i>→</i><span>2 retos: en clase y en casa</span><i>→</i><span>XP, créditos e insignias</span><i>→</i><span>su portfolio crece</span></div>
<div class="ec-temas">''' + "".join(_ec_tema(n) for n in range(1, 9)) + '''</div></section>

<section class="ec-sec" id="s-gana">''' + _ec_cab("monedas", "Lo que ganan tus estudiantes") + '''
<div class="ec-ganas">''' + "".join(_ec_gana(x) for x in EC_GANA) + '''</div></section>

<section class="ec-sec" id="s-dudas">''' + _ec_cab("calendario", "Dudas rápidas", "Pulsa una pregunta para ver la respuesta y el botón que te lleva.") + '''
<div class="ec-dudas"><div>''' + _ec_grupo_dudas(("antes", "semana")) + '''</div><div>''' + _ec_grupo_dudas(("gana", "falla")) + '''</div></div></section>

<section class="ec-sec" id="s-grupo" data-solo="ref">''' + _ec_cab("llave", "Solo para referentes", "Esto no lo ve un docente.") + '''
<div class="ec-dudas"><div>''' + "".join(_ec_duda(p) for i, p in enumerate([q for q in EC_PREGUNTAS if q.get("ref")]) if i % 2 == 0) + '''</div><div>''' + "".join(_ec_duda(p) for i, p in enumerate([q for q in EC_PREGUNTAS if q.get("ref")]) if i % 2 == 1) + '''</div></div></section>

<section class="ec-sec" id="s-palabras">''' + _ec_cab("mensaje", "Lo que verás en pantalla", "Las palabras de la historia, en llano.") + '''
<div class="ec-palabras">''' + "".join('<div class="ec-pal"><b>' + a + '</b><span>' + b + '</span></div>' for a, b in EC_TRADUCTOR) + '''</div></section>

<div class="ec-fin">
<div class="ec-fin-c card"><img src="assets/img/iconos/aviso.png" alt=""><div><h3>¿Algo falla?</h3><p>Escríbenos: contestamos en menos de 24 horas.</p>
<a class="btn ec-btn" href="buzon.html">''' + _ec_ico("mensaje") + ''' Escribir al buzón</a></div></div>
<div class="ec-fin-c card"><img src="assets/img/iconos/libro.png" alt=""><div><h3>¿Quieres más?</h3><p>La guía lo cuenta todo, con la historia y paso a paso.</p>
<a class="btn ec-btn" href="guia.html">''' + _ec_ico("libro") + ''' Abrir la guía</a></div></div>
</div>
</div></main>
<script src="''' + _v("assets/js/en-claro.js") + '''" defer></script>
''' + FOOT
open(os.path.join(HERE, "en-claro.html"), "w", encoding="utf-8").write(_ver_assets(_html))

# ---------------------------------------------------------------- 7-oct · LAS GUÍAS (guias.html): la rápida o la completa
# Norberto: «En claro y Guía… quizá pudieran compartir una página en la que hubiera dos botones con fotos de personajes
# diferenciando la guía exhaustiva o la guía rápida. Así vamos quitando opciones que agobien al docente». «Ayuda ▾ → Guías»
# lleva aquí; las dos páginas siguen donde estaban (sus enlaces no se rompen). Dos tarjetas iguales (la norma de las tarjetas,
# GamificaPro sdk/tarjetas.js: misma altura, el botón abajo en las dos), cada una con su personaje: el Capitán, con su
# tableta, para la rápida (las órdenes, al grano); NEBULA, que narra el viaje, para la completa (con la historia).
GUIAS_OPCIONES = [
    ("en-claro.html", "assets/img/capitan/tablet.png", "El Capitán, con su tableta", "La guía rápida", "STARGATE en claro",
     "Sin la historia y al grano: lo que haces tú, lo que hacen tus estudiantes y el temario, tema a tema.",
     "Abrir la guía rápida"),
    ("guia.html", "assets/img/personajes/nebula.png", "NEBULA", "La guía completa", "La Guía",
     "Con la historia entera: la Tripulación Cero, los retos y las insignias, el calendario de las 15 semanas y la evaluación.",
     "Abrir la guía completa"),
]
_html = head("STARGATE · Las guías",
             "Las dos guías de STARGATE para el profesorado: la rápida, sin la historia, y la completa.",
             "guias", puerta=True).replace("</head>", '<script src="' + _v("assets/js/tarjetas.js") + '"></script>\n</head>') + '''
<header class="hero gs-hero"><div class="kicker">Ayuda · profesorado</div><h1>Las guías</h1>
<p>Dos maneras de conocer STARGATE. Elige la de hoy: puedes cambiar cuando quieras.</p></header>
<section class="gs"><div class="wrap"><div class="gpt-rejilla gs-rejilla">''' + "".join(
    '<div class="gpt-celda"><a class="gpt-tarjeta card gs-tarjeta" href="' + h + '">'
    '<span class="gs-foto"><img src="' + img + '" alt="' + alt + '" loading="lazy"></span>'
    '<span class="gs-texto"><span class="kicker">' + k + '</span><b class="gs-t">' + t + '</b><span class="gs-que">' + que + '</span>'
    '<span class="btn primary gs-btn gpt-pie">' + boton + ' →</span></span></a></div>'
    for h, img, alt, k, t, que, boton in GUIAS_OPCIONES) + '''</div></div></section>
''' + FOOT
open(os.path.join(HERE, "guias.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: guias.html  (las dos guías: la rápida y la completa)")
# lo que el buzón enseña antes de escribir (y sus enlaces): las marcadas `buzon`, con su sección
SG_CLARO = [[p["id"], p["corta"], next(s[1] for s in EC_SECCIONES if s[0] == p["sec"]), 1 if p.get("ref") else 0] for p in EC_PREGUNTAS if p.get("buzon")]
print("escrito: en-claro.html  (STARGATE en claro: %d dudas, %d solo para referentes)" % (len(EC_PREGUNTAS), sum(1 for p in EC_PREGUNTAS if p.get("ref"))))

# ---------------------------------------------------------------- 15-sep · EL BUZÓN DEL MANDO
# «📡 Frecuencia de mando»: el profesorado escribe problemas, dudas e ideas; mientras escribe, el
# Capitán le ofrece la solución si ya existe (AVERIAS + FAQ, de arriba); si lo envía, las respuestas
# llegan aquí. Lo resuelve el asistente del proyecto; lo que no, lo decide el coordinador.
_html = head("STARGATE · Frecuencia de mando",
             "Escribe al equipo de STARGATE: un problema, una duda o una idea. Te respondemos aquí.",
             "buzon").replace("</head>", _cabeza_motor()
               + '<script>window.SG_AVERIAS=' + json.dumps(AVERIAS, ensure_ascii=False) + ';window.SG_FAQ=' + json.dumps(FAQ, ensure_ascii=False) + ';window.SG_CLARO=' + json.dumps(SG_CLARO, ensure_ascii=False)
               + ';window.SG_GENIALLY_CARPETA=' + json.dumps(GENIALLY_CARPETA) + ';window.SG_DRIVE_EQUIPO=' + json.dumps(DRIVE_EQUIPO) + ';</script>'
               + "\n</head>") + '''
<header class="hero corto"><div class="bz-cab"><img class="bz-cap-grande" src="assets/img/capitan/saluda.png" alt="">
<div><div class="kicker"><img class=ico src=assets/img/iconos/p/envivo.png alt> Frecuencia de mando</div><h1>¿Qué necesitas, Comandante?</h1>
<p>Pregunta tu duda y el Capitán te contesta al momento, con los datos de tus grupos. Si es un problema o una idea, transmítela:
la lee el equipo del proyecto, con la ayuda de un asistente de IA que resuelve lo que puede cada día; lo demás lo decide el
coordinador. Las respuestas te llegan aquí y te avisamos por correo.</p></div></div></header>
<section id="buzon"><div class="wrap">
<div id="bz-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/capturas.js") + '" defer></script>\n<script src="' + _v("assets/js/buzon.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "buzon.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: buzon.html  (el buzón del Mando)")

# ---------------------------------------------------------------- 15-sep · LA INVITACIÓN DE REFERENTE
# Un enlace de un solo uso que crea el Mando en Profesores: quien lo abre entra con Google y esa cuenta queda
# como profe referente (no hace falta saber su correo: por el nombre no se puede, cualquiera se lo pone).
_html = head("STARGATE · Invitación", "Tu invitación para entrar en STARGATE como profe referente.", "grp").replace(
    "</head>", _cabeza_motor() + '<meta name="robots" content="noindex,nofollow">\n</head>') + '''
<section id="invitacion"><div class="wrap"><div id="inv-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/invitacion.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "invitacion.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: invitacion.html  (la invitación de referente)")

# ---------------------------------------------------------------- 15-sep · PROFESORES (solo el Mando)
_html = head("STARGATE · Profesores", "El profesorado de STARGATE: referentes, grupos, conexiones e invitaciones.", "grp").replace(
    "</head>", _cabeza_motor() + '<meta name="robots" content="noindex,nofollow">\n</head>') + '''
<header class="hero corto"><div class="kicker">★ Solo el Mando</div><h1>Profesores</h1>
<p>Todos los profes que son o han sido: sus grupos, sus conexiones y sus números. Aquí se invita a un referente,
se hace o se quita, y se añade a alguien a un grupo.</p></header>
<section id="profesores"><div class="wrap"><div id="pr-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/profesores.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "profesores.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: profesores.html  (solo el Mando)")

# ---------------------------------------------------------------- 13-oct · ESTADÍSTICAS (solo el Mando: lo decide el servidor)
# Norberto: «desde mi cuenta debo tener un botón de Estadísticas y desde allí poder ver la info total de todo STARGATE, filtrar
# por grupos, escuadrones, rango de fechas, retos…». La página es del motor (assets/js/estadisticas.js, copia de GamificaPro);
# aquí, la piel (stargate.css, «13-oct · ESTADÍSTICAS») y la puerta (assets/js/estadisticas-pagina.js). El botón, en «Gestionar grupos».
_html = head("STARGATE · Estadísticas", "Las cifras de STARGATE: grupos, escuadrones, retos, horas y horarios de clase.", "grp").replace(
    "</head>", _cabeza_motor() + '<meta name="robots" content="noindex,nofollow">\n'
    + '<script src="' + _v("assets/js/tarjetas.js") + '"></script>\n'
    + '<script src="' + _v("assets/js/estadisticas.js") + '" defer></script>\n</head>') + '''
<section id="estadisticas"><div class="wrap"><p class="es-volver"><a href="gestion.html">← Gestionar grupos</a></p>
<div id="es-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/estadisticas-pagina.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "estadisticas.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: estadisticas.html  (solo el Mando)")

# ---------------------------------------------------------------- 29-sep · LA ACADEMIA DE LA CERO (el curso del profesorado)
# El recorrido de los docentes, en asíncrono y a lo grande (assets/js/academia.js con el contenido de _site_data.py → ACADEMIA).
# Se entra por su enlace con Google: así queda el registro del profesorado que crear.html enseña para añadirlo con un clic.
_html = head("STARGATE · La Academia de la Cero", "El curso del profesorado de STARGATE: la historia, el temario dentro de ella, la plataforma desde los dos lados y cómo hacerla tuya.",
             "acad").replace("</head>", _cabeza_motor() + '<meta name="robots" content="noindex,nofollow">\n'
               + '<script>window.SG_TUTORIALES=' + json.dumps(TUTORIALES_V) + ';window.SG_ACADEMIA=' + json.dumps(ACADEMIA, ensure_ascii=False).replace("</", "<\\/") + ';</script>\n</head>') + '''
<section id="academia"><div class="wrap"><div id="acd-app"><p class="muted">Cargando la Academia…</p></div>
''' + '<script src="' + _v("assets/js/barras.js") + '" defer></script>' + '<script src="' + _v("assets/js/fiesta.js") + '" defer></script>' + '<script src="' + _v("assets/js/academia.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "academia.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: academia.html  (la Academia de la Cero, el curso del profesorado)")

# ---------------------------------------------------------------- 15-sep · LA PRUEBA MANUAL, PARA EL EQUIPO
# Norberto: «haz una versión general de prueba manual publicada en la web para que la prueben Caridad y Anita».
# Temporal y sin indexar. Sin correos de nadie ni comandos internos (esos solo están en su guía privada).
_PE = [
 ("Antes de empezar", [
   ("Abre el <b>enlace de invitación</b> que te ha mandado Norberto y entra con la cuenta de Google que vayas a usar en STARGATE.",
    "«¡Bienvenida al puente, Comandante!»: esa cuenta ya es <b>profe referente</b>. (Si Norberto te ha hecho referente con tu correo, entra sin más por la portada.)"),
   ("Ten a mano, si puedes, <b>otra cuenta de Google</b> (una personal) para hacer de estudiante al final.",
    "No hace falta para casi nada; solo para ver la Nave del alumnado por dentro."),
   ("Abre la <a href='ensayo.html'>consola de ensayo</a>: tu Nave con un grupo de mentira de 30 reclutas y el curso entero.",
    "Así verás rankings, fichas y entregas de verdad, sin tocar ningún grupo: nada sale de tu navegador. Para aprenderlo con calma, la <a href='academia.html'>Academia de la Cero</a>."),
 ]),
 ("1 · Tu Nave (la Nave del Comandante)", [
   ("Entra en <a href='consola.html'>Mi nave</a>.",
    "Aterrizas dentro de tu grupo. Arriba, tu <b>ficha</b> (pulsa el retrato para elegir tu comandante), el modo <b>Piloto automático / Mando manual</b>, «Ajustes» y «¿Dudas? ¿Algo falla?»; al lado, NEBULA con lo que pasa en tu grupo. Debajo, una pestaña por grupo en marcha (si llevas varios, cambias ahí) y las secciones: <b>Puente</b>, <b>Reclutas</b>, <b>Rankings</b>, <b>Calendario</b> y, en Mando manual, <b>El Zoco</b>, <b>Premios</b> y <b>Enlaces</b> (desde la semana de Ludo, también <b>Simulador</b>). Si alguien ha pedido subir nota, <b>Reclutas</b> brilla con un número."),
   ("En el Puente (pasada la semana 3, en <b>Reclutas</b>), pulsa «Copiar invitación» y pégala en un documento.",
    "Un mensaje listo para el foro de la plataforma de UNIR, con el enlace directo y el código. El <b>código de clase</b> sale tapado: pulsa «Mostrar»."),
   ("Pasa a <b>Mando manual</b> y abre <b>Enlaces</b>.",
    "Todo en un sitio y en tres apartados: <b>la sesión de clase</b> (el inicio, el cierre y la sesión completa), <b>en clase</b> (las herramientas, la llamada a filas, el tablero, la sala de Joran y la pantalla del directo) y <b>para tu alumnado</b> (alistarse, su Nave, el padlet de la clase, que escribes ahí mismo, y tu Nave de ejemplo). Cada fila: <b>Abrir ↗</b>, <b>⧉</b> (en su propia ventana, solo con ese contenido), <b>Enlace</b> y <b>&lt;/&gt; Código</b>, el mismo para todos tus grupos."),
   ("Arriba del todo, pulsa «Modo docente».",
    "Desaparece todo lo de referente (del menú se va <b>Gestionar grupos</b>): lo que ve un profe en clase. En <b>Reclutas</b> solo sale <b>tu escuadrón</b>, sin los botones de los demás. Vuelve con «★ Modo referente»."),
 ]),
 ("2 · Gestionar grupos (solo referentes)", [
   ("En el menú, <b>Gestionar grupos</b> → «+ Crear un grupo»: un nombre de prueba, REGULAR y como semana 1 un lunes de septiembre u octubre.",
    "El resumen dice cuándo acaba y <b>salta solo las semanas festivas de la UNIR</b>: las dos de Navidad y la de Semana Santa."),
   ("Créalo.", "En un minuto, el grupo sembrado entero y su código."),
   ("Vuelve a <b>Gestionar grupos</b> → «Gestionar» en tu grupo → <b>Calendario</b>.", "Un calendario de verdad: una fila por semana con sus 7 días (S1, S2…), las festivas de la UNIR con <img class=ico src=assets/img/iconos/p/calendario.png alt> y lo que se abre cada semana."),
   ("Pulsa una semana que aún no haya llegado.", "Pasa a <b>no lectiva</b> y las de detrás se renumeran; abajo, «Al guardar» dice a qué día se mueve cada una. «Deshacer los cambios» lo deja como estaba."),
   ("<b>Alumnado</b>: pulsa una fila.", "La ficha del recluta, con «Solo el referente»: <b>cambiar de Comandante</b>, <b>cambiar de grupo</b>, congelar o dar de baja."),
   ("<b>Escuadrones</b>: pulsa uno.", "Se despliega con su Comandante, sus cifras y su gente; cada fila abre también la ficha."),
   ("<b>Equipo docente</b>.", "Una tarjeta por persona: hacerla referente o docente, pasar su alumnado a otro, quitarla del equipo, ver su escuadrón y en qué otros grupos está. Abajo, «<img class=ico src=assets/img/iconos/p/anadir.png alt> Añadir a alguien al equipo» por su correo de Google."),
   ("<b>Ajustes del grupo</b> y <b>Cerrar el curso</b>.", "Los enlaces del grupo (el padlet, el panel oficial), su código de acceso y los códigos «Para los Geniallys». Y al acabar, <b>graduar y archivar</b> (no se borra nada y se reabre con otro clic) o, si es de prueba, borrarlo para siempre."),
 ]),
 ("3 · La sesión de la semana (lo que se proyecta)", [
   ("En el Puente, «1 · Empezar la clase».", "Arriba, solo para ti: el consejo del Capitán y el mensaje del foro para copiar. Abajo, el mazo que se proyecta. La rueda de al lado del botón (en Mando manual) elige qué diapositivas salen."),
   ("Pasa a la diapositiva «El mensaje».", "El mensaje de la semana como la apertura de una saga, con música épica (si no suena, «Música»)."),
   ("En «¿Quién las ha superado?», pulsa la cara de un recluta.", "Su ficha: nivel, insignias, cartas y retos. Y bajo quien entregó enlace, «<img class=ico src=assets/img/iconos/p/enlace.png alt> Ver»: se abre su trabajo."),
   ("Llega a «La Nave» y cambia la semana del selector.", "La Nave de un estudiante simulada, en la semana que elijas: para enseñar en clase lo que se abre (el Mercado, el Zoco…)."),
   ("Arriba, elige la <b>semana 9</b> y pasa a «Lo nuevo».", "Se presentan «<img class=ico src=assets/img/iconos/p/medalla.png alt> <b>Los logros de a bordo</b>»: 16 primeras veces en la Nave, 5 cubiertas con premio y el <b>Contramaestre de la Nave</b>. En «Enséñalo», NEBULA lo cuenta en la Nave simulada."),
   ("Elige la <b>semana 12</b> y busca «Lo que dijisteis».", "Las reflexiones que el alumnado escribió en los retos de hace dos semanas, primero las de tu escuadrón, con su enlace. «Ocultar» quita una de la diapositiva."),
   ("Y elige la <b>semana 1</b>: tras la portada, «Únete a la clase».", "El código de tu grupo en grande, para copiarlo de la pantalla, y «Copiar el enlace para alistarse». Sale en las semanas 1 y 2."),
   ("Mira el <b>rótulo de arriba</b> del mazo: 1 · Apertura → 2 · Presentación → 3 · Cierre.",
    "Una clase no es un continuo: primero se repasa (portada, llamada a filas, el parte de vuelo, el ticket de la semana pasada), después va <b>tu</b> presentación con la teoría, y al final se lanzan los retos de la semana —con el <img class=ico src=assets/img/iconos/p/rayo.png alt> relámpago— y el vídeo de cierre."),
   ("Si tienes un Genially: inserta el código de «La sesión · 1 · apertura» en tu diapositiva de arranque y el de «3 · cierre» después de tu teoría (Insertar → Otros → Código).",
    "Cada uno abre directo en su tiempo, así no navegas por dentro del panel delante de la clase. Dentro pide tu cuenta y el grupo. Abajo, «⏻» para cerrar sesión. Si entra un estudiante, va a su Nave. (Si prefieres proyectar desde la web, usa «La sesión entera»: ahí tu Genially va embebido en medio.)"),
 ]),
 ("4 · El aula (la clase en directo)", [
   ("«<img class=ico src=assets/img/iconos/p/envivo.png alt> El aula» → «<img class=ico src=assets/img/iconos/p/clase.png alt> Llamada a filas».", "El alumnado pulsa «<img class=ico src=assets/img/iconos/p/gente.png alt> Presente» en su Nave y aquí se ve entrar a cada uno."),
   ("«<img class=ico src=assets/img/iconos/p/premios.png alt> Premiar»: elige a alguien y dale un sobre o un cofre.", "Le llega al momento a su Nave."),
   ("«<img class=ico src=assets/img/iconos/p/dados.png alt> ¿A quién pregunto?» y la pestaña «<img class=ico src=assets/img/iconos/p/tiempo.png alt> Tiempo» (3 min → Empezar).", "Una cuenta atrás grande, a pantalla completa, con aviso al terminar."),
   ("Pestaña «<img class=ico src=assets/img/iconos/p/voto.png alt> Votación»: escribe una pregunta («¿qué herramienta vemos la semana que viene?»), dos o tres opciones y publícala.",
    "La ve tu alumnado en su Nave y la responde durante la semana; tú ves el recuento en vivo, ellos no. Al cerrarla, la <b>sesión</b> de la semana siguiente la proyecta con la ganadora. Quien lo tenga muy claro puede <b>comprar un voto extra</b> con sus créditos."),
 ]),
 ("5 · Dentro del grupo", [
   ("En tu Nave, <b>Reclutas</b>.", "Arriba, un botón por escuadrón (empieza en el tuyo) y «Todos»; y el <b>código de clase</b> con «Copiar invitación», por si falta alguien."),
   ("Pulsa una fila.", "Su ficha se abre en una ventana: sus <b>retos e insignias por temas</b> (encendidas las ganadas), lo que entregó en una línea por reto con sus <b>reflexiones</b> (con «Quitar», para moderar), sus <b>logros de a bordo</b> y lo que el profe puede hacer: pulsar un reto para validarlo o anularlo (en <b>Mando manual</b>) con un mensaje que le llega a su Nave. Cambiar de Comandante, congelar o dar de baja, en la misma ficha desde <b>Gestionar grupos → Alumnado</b>. Se cierra con ✕ o Escape."),
   ("En la ficha, pulsa un reto (verde = registrado).", "Se despliega <b>debajo de su tema</b>: qué se le suma o se le quita, su enlace y un <b>mensaje para el recluta</b> con motivos rápidos («El enlace no abre», «No es público»…). Anula uno con un motivo: al recluta le sale arriba de su Nave hasta que pulsa «Entendido»."),
   ("Sección <b><img class=ico src=assets/img/iconos/p/rankings.png alt> Rankings</b>.", "Los mismos rankings que ve el alumnado en su Nave, del <b>grupo entero o de un escuadrón</b>, con el emblema de cada escuadrón en la tabla. Seis formas de medir (xp, esta semana, constancia, coleccionistas, los hitos del Simulador y escuadrones): para ensalzar en clase a quien destaca en cada cosa."),
   ("En Mando manual, <b>El Zoco</b> y <b>Premios</b> (Premios por enlace, Sorteos, Ofertas).", "El Zoco dice el día exacto en que se abre. La <b>Cola de nota</b> solo aparece —dentro de Reclutas, brillando— cuando alguien pide subir nota."),
 ]),
 ("6 · ¿Dudas? El buzón", [
   ("Pulsa «<img class=ico src=assets/img/iconos/p/envivo.png alt> ¿Dudas? ¿Algo falla?» y toca «<img class=ico src=assets/img/iconos/p/llave.png alt> ¿Cuál es el código de invitación?».", "El Capitán contesta al momento, con los datos de tus grupos."),
   ("Escribe ahí todo lo que te llame la atención de esta prueba (un fallo, algo que no se entiende, una idea).",
    "Llega a Norberto con su contexto y se responde en la misma página (y te avisa por correo)."),
 ]),
 ("7 · Como estudiante (con tu otra cuenta)", [
   ("En otra ventana, con la otra cuenta, entra por la <a href='index.html'>portada</a> y escribe el código de tu grupo.", "Te alistas en un minuto (alias y Comandante) y NEBULA te enseña la Nave."),
   ("«Retos»: busca el <b>reto principal de Fôrge</b>, «La Bitácora en marcha».",
    "El curso entero termina en un ePortfolio y se empieza por él: crearlo, publicar su <b>primera experiencia</b> (los recursos creados con IA) y pegar el enlace <b>aquí y en tu BIO</b>. No hace falta enseñar la plataforma en clase: el alumnado ya trae el curso de competencia digital A1-A2."),
   ("Busca un reto con el sello <b>«<img class=ico src=assets/img/iconos/p/rayo.png alt> En clase · 10-15 min»</b>.",
    "Son los <b>relámpago</b>: uno por tema (dos en Fôrge), de quince minutos, para hacerse <b>en clase</b> con el cronómetro del aula proyectado — quien viene, sale con el reto hecho, y quien no pudo venir lo hace esa semana. Cada uno nace de la pregunta de su clase, <b>recupera al tripulante</b> del planeta y deja un trozo para la actividad: una imagen con IA, un QR, un juego encontrado… Con cinco de los ocho planetas se gana la insignia «Mano rápida»."),
   ("«Retos»: despliega un reto y márcalo.", "La misma tarjeta que la de la semana, con su insignia. Casi todos piden el <b>enlace</b> (hay un «+» para un segundo); sin él, no se registra. Algunos traen «<img class=ico src=assets/img/iconos/p/estrella.png alt> Ver un ejemplo»."),
   ("«Botín».", "Tus insignias, por planetas: el tripulante y el reto de cada tema."),
   ("«Botín» → «<img class=ico src=assets/img/iconos/p/medalla.png alt> <b>Logros de a bordo</b>» (en el grupo de prueba ya están; en uno nuevo, desde la semana 9).", "Lo que ya has hecho, con su fecha, y lo que falta con «Ir». Registra un reto o compra un sobre: NEBULA lo celebra al momento. Al completar una cubierta llega su premio, y con las cinco, el <b>Contramaestre</b>: un héroe legendario y una carta con tu alias."),
   ("La <b>sala de Joran</b>: pulsa «<img class=ico src=assets/img/iconos/p/diana.png alt> Entrar en la sala» (se abre con el planeta Ludo).", "Cinco máquinas arcade y el <b>Simulador de vuelo</b> (la Ruta para repasar, en tres niveles). La plata de cada máquina enciende la siguiente; sus hitos dan créditos una vez y la sala no da xp. Dentro: el Cuaderno de vuelo, el ranking de la clase, el Salón de la fama y la Galería de juegos."),
   ("Y con tu cuenta de docente, en tu Nave → <b>Simulador</b>.", "La sala en <b>modo ensayo</b>, para enseñarla en clase sin que cuente; y cómo funcionan el directo del final de la clase y el Asedio."),
   ("Al acabar el viaje (última semana), en la Nave sale «<img class=ico src=assets/img/iconos/p/libro.png alt> Tu diploma».", "Con tu alias, tu nombre, tus insignias y tus cifras, firmado por tu Comandante. Se descarga o se imprime.")
 ]),
]
def _pe_html():
    n = 0; out = []
    for tit, pasos in _PE:
        out.append('<section class="pe-bloque"><h2>' + tit + '</h2><ol class="pe-pasos">')
        for qq, ver in pasos:
            n += 1
            out.append('<li class="pe-paso"><label><input type="checkbox" class="pe-tick" data-n="' + str(n) + '"><span class="pe-qq">' + qq
                       + '</span></label><p class="pe-ver">' + ver + '</p></li>')
        out.append('</ol></section>')
    return "\n".join(out), n
_pe_cuerpo, _pe_n = _pe_html()
_html = head("STARGATE · Prueba manual", "La prueba manual de STARGATE para el equipo docente.", "grp").replace(
    "</head>", '<meta name="robots" content="noindex,nofollow">\n</head>') + '''
<header class="hero corto"><div class="kicker"><img class=ico src=assets/img/iconos/p/brujula.png alt> Prueba manual · para el equipo</div><h1>Prueba STARGATE, paso a paso</h1>
<p>Una ronda por todo lo que usarás en el curso, en el orden en que te lo encontrarás. Marca cada paso al hacerlo
(se guarda en este navegador) y cuéntanos lo que veas desde el buzón: «<img class=ico src=assets/img/iconos/p/envivo.png alt> ¿Dudas? ¿Algo falla?».
<span class="pe-cuenta" id="pe-cuenta">0 / ''' + str(_pe_n) + '''</span></p></header>
<section id="prueba-equipo"><div class="wrap pe-wrap">
''' + _pe_cuerpo + '''
<p class="small muted">Página temporal, para la prueba del equipo: desaparecerá cuando termine.</p>
<script>(function(){ var K="sgPruebaEquipo", v={}; try{ v=JSON.parse(localStorage.getItem(K)||"{}"); }catch(e){}
  var ts=[].slice.call(document.querySelectorAll(".pe-tick")), c=document.getElementById("pe-cuenta");
  function cuenta(){ c.textContent=ts.filter(function(t){return t.checked;}).length+" / "+ts.length; }
  ts.forEach(function(t){ var n=t.getAttribute("data-n"); t.checked=!!v[n]; t.closest(".pe-paso").classList.toggle("hecho", t.checked);
    t.onchange=function(){ v[n]=t.checked; t.closest(".pe-paso").classList.toggle("hecho", t.checked); try{ localStorage.setItem(K, JSON.stringify(v)); }catch(e){} cuenta(); }; });
  cuenta(); })();</script>
</div></section>
''' + FOOT
open(os.path.join(HERE, "prueba-equipo.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: prueba-equipo.html  (la prueba manual del equipo · temporal)")

# ---------------------------------------------------------------- la llamada a filas (embed Genially)
# Pública a propósito: vive dentro del Genially que el docente PROYECTA, así que la ve la clase
# entera. Quien no sea Comandante recibe un mensaje que lo explica y no pasa nada más.
_html = head("STARGATE · Llamada a filas",
             "El botón del pase de lista de STARGATE: lo toca el Comandante y el fichaje se abre "
             "solo para su escuadrón, el tiempo que él decida.",
             "reg", publica=True).replace("</head>", _cabeza_motor() + "\n</head>") + '''
<header class="hero corto"><div class="kicker">Pase de lista</div><h1>Llamada a filas</h1></header>
<section id="llamada"><div class="wrap">
<div id="llamada-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/llamada.js") + '" defer></script>' + '''
<p class="small muted nota-docente" style="margin-top:22px">Para el profesorado: este enlace vale en
<b>todos</b> los grupos y en todas las convocatorias. El grupo no va dentro — se deduce de quién
pulsa. Móntalo una vez en tus presentaciones y no vuelvas a tocarlo.<br>
Para ponerlo en un Genially, copia su código en <a href="consola.html">tu Nave</a> → <b>Enlaces</b> → «&lt;/&gt; Código» (en Mando manual).</p>
</div></section>
''' + FOOT
open(os.path.join(HERE, "llamada.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: llamada.html  (el pase de lista, dentro del Genially)")

# ---------------------------------------------------------------- LA PUERTA ÚNICA
# 🔴 12-sep · «Después botón de iniciar sesión con Google y ya detecta si es docente, estudiante o
# referente. Una vez iniciada sesión, si no detecta usuario, le pide introducir código de clase.»
#
# Pública porque es, literalmente, la puerta: si pidiera algo para llegar a ella no serviría de
# nada. Y deliberadamente CORTA — una tarjeta y un botón, sin hero que empuje nada bajo el pliegue.
# Esa fue la causa exacta del fallo que la trajo: en `clase.html` el botón de Google quedaba a 734 px
# de scroll y la persona concluía que no había forma de entrar.
_html = head("STARGATE · Entrar",
             "Entra en STARGATE con tu cuenta de Google. El sistema reconoce si eres estudiante o "
             "docente y te lleva a tu sitio.",
             "reg", publica=True).replace("</head>", _cabeza_motor() + "\n</head>") + \
'''
<section id="entrar"><div class="wrap wrap-puerta">
<div id="entrar-app"><div class="card puerta-unica"><h3>Abriendo…</h3></div></div>
''' + '<script src="' + _v("assets/js/otraCuenta.js") + '" defer></script><script src="' + _v("assets/js/otra-cuenta-sg.js") + '" defer></script>' + '<script src="' + _v("assets/js/entrar.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "entrar.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: entrar.html  (la puerta única: Google decide quién eres)")

# ---------------------------------------------------------------- el huevo de Pascua
# 🔴 Pública como la llamada, y por el mismo motivo: vive DENTRO de una presentación. Aquí el
# secreto no es el enlace —circulará, seguro— sino ENCONTRARLO. Y aunque alguien lo comparta, cada
# escondite se reclama una sola vez por persona: lo impide la marca en su propia ficha.
# 🔴 13-sep · el título, neutro: la misma página sirve para un escondite en una presentación y para
# el héroe que se gana al superar un reto de clase («Un escondite» ahí no tenía sentido).
_html = head("STARGATE · Un premio para ti",
             "Un premio de la Tripulación Cero: reclámalo con tu cuenta.",
             "reg", publica=True).replace("</head>", _cabeza_motor() + "\n</head>") + '''
<header class="hero corto"><h1>Un premio para ti</h1></header>
<section id="huevo"><div class="wrap">
<div id="huevo-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/sobre.js") + '" defer></script>' + '<script src="' + _v("assets/js/huevo.js") + '" defer></script>' + '''
<p class="small muted nota-docente" style="margin-top:22px">Para el profesorado: un enlace por premio
(el que copias con «<img class=ico src=assets/img/iconos/p/notas.png alt> Copiar enlace»), y cada uno vale en <b>todos</b> los grupos y todas las
convocatorias — el grupo se deduce de quién pulsa. Se configuran en
<a href="consola.html">tu Nave</a> → <b>Premios</b> → <b>Premios por enlace</b> (en Mando manual), con su botón
«&lt;/&gt; Copiar para insertar» (en Genially: Insertar → Otros → Código).</p>
</div></section>
''' + FOOT
open(os.path.join(HERE, "huevo.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: huevo.html  (el escondite de cada presentación)")

# ---------------------------------------------------------------- la página de un ejemplo
# 17-sep · Norberto: «si metemos el ejemplo dentro de la ficha del reto, se verá fatal… cada ejemplo con su página
# dedicada, en una pestaña, con un estilo más académico (no hace falta la estética de la app) y un botón para cerrarla».
# Una sola página (ejemplo.html?reto=A5; sin reto, el índice) que pinta assets/js/ejemplo.js con los datos de aquí:
# el ejemplo, el nombre y el tema del reto y su consigna. S7 nunca: es secreto.
_ids_ej = [k for k in EJEMPLOS_RETOS if k != "S7"]
_filas_ej = {f[0]: f for f in _RETOS_NAVE["PUA"]}
_filas_ej.update({f[0]: f for f in _RETOS_NAVE["REGULAR"]})
_SG_EJ = {"ejemplos": {k: EJEMPLOS_RETOS[k] for k in _ids_ej},
          "retos": {k: _filas_ej[k] for k in _ids_ej if k in _filas_ej},
          "consignas": {k: _AYUDA_NAVE[k] for k in _ids_ej if k in _AYUDA_NAVE},
          "planetas": [list(x) for x in PLANETAS],
          # en los que se responden en la caja del reto, el texto del ejemplo ES esa respuesta (en primera persona)
          "reflexion": [k for k in REFLEXION_RETOS if k in _ids_ej]}
_datos_ej = json.dumps(_SG_EJ, ensure_ascii=False).replace("</", "<\\/")
_html = ('<!DOCTYPE html>\n<html lang="es"><head>\n'
  '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
  '<title>STARGATE · Ejemplo de un reto</title>\n'
  '<meta name="description" content="Un caso resuelto de un reto de STARGATE: qué hizo una docente, con qué herramienta y dónde lo dejó.">\n'
  '<meta name="robots" content="noindex">\n<meta name="theme-color" content="#fbfaf7">\n'
  '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 100 100%27%3E%3Ctext y=%27.9em%27 font-size=%2790%27%3E%F0%9F%92%A1%3C/text%3E%3C/svg%3E">\n'
  '<link rel="stylesheet" href="' + _v("assets/css/ejemplo.css") + '">\n'
  '<script>window.SG_EJ=' + _datos_ej + ';</script>\n'
  '</head><body>\n'
  '<div class="ej-barra"><span><b>STARGATE</b> · Máster en Tecnología Educativa · UNIR</span>\n'
  '<button type="button" class="ej-cerrar" id="ej-cerrar">✕ Cerrar esta pestaña</button>\n'
  '<p class="ej-cerrar-nota" id="ej-cerrar-nota" hidden>Tu navegador no deja cerrarla desde aquí: ciérrala con la ✕ de la pestaña (⌘W o Ctrl+W).</p></div>\n'
  '<main id="ej-app"><p>Cargando el ejemplo…</p></main>\n'
  '<footer>STARGATE · La Bitácora Estelar — Proyecto Gamificado del Máster en Tecnología Educativa de la UNIR.</footer>\n'
  '<script src="' + _v("assets/js/ejemplo.js") + '" defer></script>\n'
  '</body></html>\n')
open(os.path.join(HERE, "ejemplo.html"), "w", encoding="utf-8").write(_html)
print("escrito: ejemplo.html  (un ejemplo por reto, en su pestaña)")

# ---------------------------------------------------------------- 22-dic · la Bitácora, explicada una vez y bien (_bitacora.py)
_html = _bitacora.pagina(_v, PLANTILLA_EPORTFOLIO, next(a["puntos"] for a in ACTIVIDADES if a["clave"] == "a1"), "assets/docs/Pautas_ePortfolio.docx")
open(os.path.join(HERE, "bitacora.html"), "w", encoding="utf-8").write(_html)
print("escrito: bitacora.html  (qué es, qué lleva y un ejemplo terminado)")

# ---------------------------------------------------------------- la batalla (el Simulador de Joran)
# 🔴 16-sep · EL RETO A6 ES UNA BATALLA (Norberto: «se van a enfrentar a un juego de preguntas contra Joran… debe
# existir la posibilidad de embeber el juego/batalla: el usuario inicia sesión y comienza la batalla»). Pública y
# embebible como el escondite: vive dentro del Genially del tema 6. El grupo no va en el enlace — se deduce de quién
# pulsa—, así que un solo código vale para todos los grupos y todos los años.
_html = head("STARGATE · El Simulador de Joran",
             "La batalla de preguntas contra RUTA AZUL, el simulador de entrenamiento de Joran Pike: gánale y el "
             "simulador se queda en tu Nave para repasar cada tema.",
             "reg", publica=True).replace("</head>",
             '<link rel="stylesheet" href="' + _v("assets/css/batalla.css") + '">'
             + _cabeza_motor()
             + '<script>window.SG_PLANETAS=' + json.dumps(PLANETAS, ensure_ascii=False)
             + ';window.SG_IMGV="?v=' + hashlib.md5("".join(open(os.path.join(HERE, "assets", "img", "planetas", k + ".png"), "rb").read().hex()[:64] for k, *_ in PLANETAS).encode()).hexdigest()[:10] + '";</script>'
             + "\n</head>") + \
'''
<section id="batalla"><div class="wrap">
<div id="bt-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/batalla.js") + '" defer></script>' + '''
<p class="small muted nota-docente" style="margin-top:22px">Para el profesorado: este enlace vale en <b>todos</b> los
grupos y en todas las convocatorias — el grupo se deduce de quién pulsa. Para ponerlo en un Genially, copia su código en
<a href="consola.html">tu Nave</a> → <b>Simulador</b> (o <b>Enlaces</b> → «&lt;/&gt; Código»; en Genially: Insertar → Otros → Código).</p>
</div></section>
''' + FOOT
open(os.path.join(HERE, "batalla.html"), "w", encoding="utf-8").write(_ver_assets(_html))
# 🔴 27-sep · LA RUTA Y LA SALA DE JORAN (borrador): lo que se cuenta de cada misión y de cada máquina sale de _site_data.py
for _dir, _nombre, _dato in (("juegos/ruta", "RUTA", RUTA), ("juegos/joran", "SALA_JORAN", SALA_JORAN), ("juegos/directo", "DIRECTO", DIRECTO), ("juegos/asedio", "ASEDIO", ASEDIO)):
    if os.path.isdir(os.path.join(HERE, _dir)):
        open(os.path.join(HERE, _dir, "datos.js"), "w", encoding="utf-8").write(
            "// GENERADO por _build_site.py desde _site_data.py (" + _nombre + "): no se edita a mano.\nexport const " + _nombre + " = "
            + json.dumps(_dato, ensure_ascii=False, indent=1) + ";\n")
print("escrito: juegos/{ruta,joran,directo,asedio}/datos.js")
_versionar_juegos()
print("escrito: batalla.html  (el Simulador de Joran)")

# ---------------------------------------------------------------- el diploma (el broche de oro)
# 🔴 16-sep · Norberto: «al finalizar la gamificación, un diploma con el alias del jugador, su nombre real, insignias
# completadas, porcentajes… un mensaje final del comandante y NEBULA, agradeciendo los servicios». Decidió que se
# DESCARGUE desde su Nave (sin correos) y que lleve su nombre real y la firma de su Capitán. Pública como la batalla:
# el grupo se deduce de quién entra, y cada cual ve SOLO el suyo.
_html = head("STARGATE · Tu diploma",
             "El diploma de la Tripulación Cero: tu alias, tu nombre, tus insignias y todo lo que has recorrido, "
             "firmado por tu Comandante.",
             "reg", publica=True).replace("</head>",
             '<link rel="stylesheet" href="' + _v("assets/css/diploma.css") + '">'
             + _cabeza_motor()
             + "\n</head>") + \
'''
<section id="diploma"><div class="wrap">
<div id="dp-app"><p class="muted">Cargando…</p></div>
''' + '<script>window.SG_RETOS_TIPO=' + json.dumps(RETOS_TIPO, ensure_ascii=False) + ';window.SG_BADGES=' + json.dumps(NAVE_BADGES) + ';</script>' + '<script src="' + _v("assets/js/diploma.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "diploma.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: diploma.html  (el diploma de la tripulación)")

# ---------------------------------------------------------------- el aula (embed del docente)
# 🔴 El puesto de mando del docente DENTRO del Genially. El enemigo de una gamificación en clase es
# tener que salir de la presentación: abrir otra pestaña, buscar el grupo, volver, perder el hilo.
# Aquí está lo que hace falta para mover la clase sin salir. Y el grupo no va en el enlace: se
# deduce de quién pulsa, así que es UNO para todos los Geniallys y todos los años.
_html = head("STARGATE · El aula",
             "El puesto de mando del docente dentro del Genially: llamada a filas, quién ficha en "
             "directo, a quién felicitar, el ranking y premios a mano.",
             "reg").replace("</head>", _cabeza_motor() + chr(10) + '<script>window.SG_SEMANAS=' + SEMANAS_JSON + ';</script>' + "\n</head>") + '''
<header class="hero corto"><div class="kicker">Profesorado</div><h1>El aula</h1>
<p>Todo lo que hace falta para mover tu clase, sin salir del Genially.</p></header>
<section id="aula"><div class="wrap">
<div id="aula-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/aula.js") + '" defer></script>' + '''
<p class="small muted" style="margin-top:22px">Este enlace vale en <b>todos</b> tus grupos y en todas
las convocatorias: el grupo se deduce de tu cuenta y, si das clase en varios, lo eliges arriba.<br>
Para ponerlo en un Genially, copia su código en <a href="consola.html">tu Nave</a> → <b>Enlaces</b> → «&lt;/&gt; Código» (en Mando manual).</p>
</div></section>
''' + FOOT
open(os.path.join(HERE, "aula.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: aula.html  (el puesto de mando dentro del Genially)")

# ---------------------------------------------------------------- alistarse (sustituye al formulario)
_html = head("STARGATE · Alistarse",
             "Alístate en tu grupo de STARGATE: entra con tu cuenta, elige Comandante y personaje y abre tu Bitácora.",
             "reg", publica=True).replace("</head>", _cabeza_motor() + "\n</head>") + '''
<header class="hero corto"><div class="kicker">Alistamiento</div><h1>Únete a la tripulación</h1>
<p>Se hace una vez. Entra con tu cuenta, di quién eres y elige a tu Comandante: él te llevará a tu escuadrón.</p></header>
<section id="alistarse"><div class="wrap">
<div id="alistarse-app"><p class="muted">Cargando…</p></div>
''' + '<script src="' + _v("assets/js/otraCuenta.js") + '" defer></script><script src="' + _v("assets/js/otra-cuenta-sg.js") + '" defer></script>' + '<script>window.SG_PLANTILLA_EP=' + json.dumps(PLANTILLA_EPORTFOLIO) + ';window.SG_CONSENTIMIENTO=' + _CONSENT_JSON + ';</script><script src="' + _v("assets/js/alistarse.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "alistarse.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: alistarse.html  (el alistamiento, sin formularios)")

# ---------------------------------------------------------------- la consola (sustituye a la hoja)
_html = head("STARGATE · Mi nave",
             "La Nave del Comandante de STARGATE: tu grupo, la clase en directo, tu gente y la cola de nota.",
             "reg").replace("</head>", _cabeza_motor() + "\n</head>") + '''
<!-- 🔴 HERO MÍNIMO. Aquí se viene a hacer algo, no a leer: un titular de tres líneas explicando la
     página empujaba los grupos fuera de la primera pantalla. Quien entra ya sabe a qué viene, y si
     no lo sabe, verlos es la mejor explicación posible. -->
<header class="hero corto"><h1>Mi nave</h1></header>
<section id="consola"><div class="wrap">
<div id="consola-app"><p class="muted">Cargando…</p></div>
''' + '<script>window.SG_RETOS_TIPO=' + json.dumps(RETOS_TIPO, ensure_ascii=False) + ';window.SG_BADGES=' + json.dumps(NAVE_BADGES) + ';window.SG_BADGE_NAMES=' + json.dumps(BADGE_NAME, ensure_ascii=False) + ';window.SG_BATALLA=' + json.dumps(BATALLA, ensure_ascii=False) + ';window.SG_SEMANAS=' + SEMANAS_JSON + ';window.SG_SEM_RETO=' + SEM_RETO_JSON + ';window.SG_HERRAMIENTA_CLASE=' + json.dumps(HERRAMIENTA_CLASE, ensure_ascii=False) + ';window.SG_CIERRE_CLASE=' + str(CIERRE_CLASE_MIN) + ';window.SG_GANCHO_RETOS=' + json.dumps(GANCHO_RETOS, ensure_ascii=False) + ';window.SG_AYUDA_RETOS=' + json.dumps(_AYUDA_NAVE, ensure_ascii=False) + ';window.SG_ACTIVIDADES=' + json.dumps(_ACT_NAVE, ensure_ascii=False) + ';window.SG_PLANTILLA_EP=' + json.dumps(PLANTILLA_EPORTFOLIO) + ';window.SG_AVISO_RETOS_DIA=' + str(AVISO_RETOS_DIA) + ';window.SG_EJEMPLOS=' + json.dumps(_EJ_NAVE, ensure_ascii=False) + ';</script>' + '<script src="' + _v("assets/js/tkcomun.js") + '" defer></script>' + '<script src="' + _v("assets/js/hojaSemana.js") + '" defer></script>' + '<script src="' + _v("assets/js/diferido.js") + '" defer></script>' + '<script src="' + _v("assets/js/consola.js") + '" defer></script>' + '<script src="' + _v("assets/js/tablero.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "consola.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: consola.html  (el puesto de mando, sin hoja de cálculo)")

# ---------------------------------------------------------------- la consola de ensayo (29-sep, la Academia de la Cero)
def motor_simulador():
    """29-sep · LA CONSOLA DE ENSAYO (ensayo.html): motor_sim.js es motor.js tal cual, con sus cuatro imports de Firebase
    cambiados por el Firebase de mentira en memoria (assets/js/sim/firebase_sim.js). Así el ensayo es la consola de verdad y
    nunca se queda atrás. El import lleva la huella del simulador y de sus datos, para que no se sirva una copia vieja.
    🔴 Y un `localStorage` propio del módulo: el motor apunta en el navegador «esta cuenta es docente / referente» (lo que
    enciende «Crear grupo» en el menú) y lo borra al salir. El docente de ensayo no puede tocarle esas marcas a la cuenta de
    verdad de quien ensaya."""
    import re as _re_s
    _traer_sim(os.path.join(HERE, "assets", "js", "sim"))
    sim = open(os.path.join(HERE, "assets", "js", "sim", "firebase_sim.js"), "rb").read()
    assert ('import "./' + SIM_FIJADO + '";').encode() in sim, "sim/firebase_sim.js no importa " + SIM_FIJADO
    huella = hashlib.sha1(sim + open(os.path.join(HERE, "assets", "sim", "escuela.json"), "rb").read()).hexdigest()[:10]
    src = open(os.path.join(HERE, "assets", "js", "motor.js"), encoding="utf-8").read()
    patron = r'from "https://www\.gstatic\.com/firebasejs/[\d.]+/firebase-(?:app|auth|firestore|functions)\.js"'
    assert len(_re_s.findall(patron, src)) == 4, "motor.js: esperaba 4 imports de Firebase; revisa motor_simulador()"
    src = _re_s.sub(patron, 'from "./sim/firebase_sim.js?h=' + huella + '"', src)
    # 30-sep · las capturas de la Academia cargan Storage aparte (import dinámico): en el ensayo no se sube nada
    src, n_st = _re_s.subn(r'import\("https://www\.gstatic\.com/firebasejs/[\d.]+/firebase-storage\.js"\)',
                           'Promise.reject(new Error("En la consola de ensayo no se suben archivos."))', src)
    assert "gstatic.com" not in src, "motor_sim.js aún llama a Google: revisa motor_simulador()"
    assert "window.localStorage" not in src, "motor.js usa window.localStorage: el ensayo podría tocar las marcas de verdad"
    marcas = ('const localStorage = (() => { const L = window.localStorage, NO = /^sgEs(Docente|Referente|Recluta)$/;\n'
              '  return { getItem: (k) => L.getItem(k), setItem: (k, v) => { if (!NO.test(k)) L.setItem(k, v); },\n'
              '           removeItem: (k) => { if (!NO.test(k)) L.removeItem(k); } }; })();\n')
    open(os.path.join(HERE, "assets", "js", "motor_sim.js"), "w", encoding="utf-8").write(
        "/* GENERADO por _build_site.py desde motor.js (motor_simulador) — no editar a mano. La consola de ensayo: la misma\n"
        " * centralita contra un Firebase de mentira en memoria (assets/js/sim/firebase_sim.js). Nada sale del navegador. */\n" + marcas + src)
motor_simulador()
_tag_motor = '<script type="module" src="' + _v("assets/js/motor.js") + '"></script>'
assert _tag_motor in _html, "consola.html sin su motor: revisa la consola de ensayo"
_ens = (_html.replace(_tag_motor, '<script>window.SG_ENSAYO=1;</script><script type="module" src="' + _v("assets/js/motor_sim.js") + '"></script>')
             .replace("<title>STARGATE · Mi nave</title>", "<title>STARGATE · Consola de ensayo</title>")
             .replace('<header class="hero corto"><h1>Mi nave</h1></header>', '<header class="hero corto"><h1>Consola de ensayo</h1></header>')
             .replace("</head>", '<meta name="robots" content="noindex">\n</head>', 1))
assert "motor_sim.js" in _ens and "Consola de ensayo</h1>" in _ens and "Consola de ensayo</title>" in _ens, "ensayo.html a medias"
open(os.path.join(HERE, "ensayo.html"), "w", encoding="utf-8").write(_ver_assets(_ens))
print("escrito: ensayo.html  (la consola de ensayo: la de verdad, contra un Firebase de mentira)")

# ---------------------------------------------------------------- gestionar grupos (19-sep, solo referentes)
# La misma consola en su otro modo (`window.SG_GESTION`): crear, graduar, borrar, el equipo, los escuadrones, los ajustes
# del grupo, editar el calendario y mover reclutas. Lo que se hace una o dos veces por curso, fuera de la Nave.
_html = head("STARGATE · Gestionar grupos",
             "Solo referentes: crear, graduar y borrar grupos, el equipo docente, los escuadrones y mover reclutas.",
             "gest").replace("</head>", _cabeza_motor() + "\n</head>") + '''
<header class="hero corto"><h1>Gestionar grupos</h1></header>
<section id="consola"><div class="wrap">
<div id="consola-app"><p class="muted">Cargando…</p></div>
''' + '<script>window.SG_RETOS_TIPO=' + json.dumps(RETOS_TIPO, ensure_ascii=False) + ';window.SG_GESTION=1;window.SG_BADGES=' + json.dumps(NAVE_BADGES) + ';window.SG_BADGE_NAMES=' + json.dumps(BADGE_NAME, ensure_ascii=False) + ';window.SG_BATALLA=' + json.dumps(BATALLA, ensure_ascii=False) + ';window.SG_SEMANAS=' + SEMANAS_JSON + ';window.SG_SEM_RETO=' + SEM_RETO_JSON + ';window.SG_HERRAMIENTA_CLASE=' + json.dumps(HERRAMIENTA_CLASE, ensure_ascii=False) + ';window.SG_CIERRE_CLASE=' + str(CIERRE_CLASE_MIN) + ';window.SG_GANCHO_RETOS=' + json.dumps(GANCHO_RETOS, ensure_ascii=False) + ';window.SG_AYUDA_RETOS=' + json.dumps(_AYUDA_NAVE, ensure_ascii=False) + ';window.SG_ACTIVIDADES=' + json.dumps(_ACT_NAVE, ensure_ascii=False) + ';window.SG_PLANTILLA_EP=' + json.dumps(PLANTILLA_EPORTFOLIO) + ';window.SG_AVISO_RETOS_DIA=' + str(AVISO_RETOS_DIA) + ';window.SG_EJEMPLOS=' + json.dumps(_EJ_NAVE, ensure_ascii=False) + ';</script>' + '<script src="' + _v("assets/js/tkcomun.js") + '" defer></script>' + '<script src="' + _v("assets/js/hojaSemana.js") + '" defer></script>' + '<script src="' + _v("assets/js/diferido.js") + '" defer></script>' + '<script src="' + _v("assets/js/consola.js") + '" defer></script>' + '<script src="' + _v("assets/js/tablero.js") + '" defer></script>' + '''
</div></section>
''' + FOOT
open(os.path.join(HERE, "gestion.html"), "w", encoding="utf-8").write(_ver_assets(_html))
print("escrito: gestion.html  (gestionar grupos, solo referentes)")

# 24-sep · la presentación lee TU ficha de docente para poner tu comandante (Norberto: «el comandante que aparece no es el
# que tengo configurado»): solo el motor, sin paquete ni tablero. Aquí, al final, porque `_v` aún no existe donde se escribe.
_ruta = os.path.join(HERE, "prestreno.html"); _h = open(_ruta, encoding="utf-8").read()
if "assets/js/motor.js" not in _h:
    _h = _h.replace("</head>", '<script>window.SG_FIREBASE=' + _json.dumps(FIREBASE) + ';window.SG_CATALOGO_URL="' + _v("motor/catalogo.json") + '";</script>'
                    '<script type="module" src="' + _v("assets/js/motor.js") + '"></script>\n</head>', 1)
    open(_ruta, "w", encoding="utf-8").write(_ver_assets(_h))

# ---------------------------------------------------------------- el interruptor, en las páginas de siempre
# La Nave, la sala de clase, el panel y la sesión proyectable tienen que poder hablar con CUALQUIERA
# de los dos motores. Se les añade aquí, al final, porque se escriben mucho antes de que exista
# `_cabeza_fuente` — y moverlas de sitio para ahorrarse este paso sería tocar media construcción por
# una elegancia que nadie va a ver.
for _f in ("recluta.html", "clase.html", "panel.html", "sesion.html", "grupos.html", "tickets.html",
           "profes.html", "registro.html", "embed.html", "foro.html"):
    _ruta = os.path.join(HERE, _f)
    if not os.path.exists(_ruta):
        continue
    _h = open(_ruta, encoding="utf-8").read()
    if "assets/js/fuente.js" in _h:
        continue
    _h = _h.replace("</head>", _cabeza_fuente() + "\n</head>", 1)
    open(_ruta, "w", encoding="utf-8").write(_ver_assets(_h))
print("interruptor de motor puesto en: recluta, clase, panel, sesión, grupos, tickets y profes")

# ---------------------------------------------------------------- las semanas, una cuenta para todos
# 13-sep · motor/semanas.js (con las semanas congeladas del calendario del referente) va la PRIMERA y
# sin «defer» en TODA página que calcule semanas. Se pone aquí, al final, cuando ya están escritas
# todas: el traductor y el paquete se cargan a veces por detrás (sin orden garantizado) y la
# necesitan ya. La batería 73 comprueba que no falta en ninguna.
import glob as _glob2, re as _re2
_TAG_SEM = '<script src="motor/semanas.js?v=' + _ver("motor/semanas.js") + '"></script>'
# 7-oct · y detrás, el SDK de GamificaPro (el motor lo necesita antes de cargar; su nombre ya es su huella)
_TAG_SEM += '<script src="assets/js/' + SDK_FIJADO + '"></script>'
_USA_SEMANAS = ("assets/js/calendario.js", "assets/js/fuente.js", "motor/paquete.js", "motor/tablero.js", "assets/js/motor.js")
_con_sem = []
for _html in _glob2.glob(os.path.join(HERE, "*.html")):
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="motor/semanas\.js(\?v=[0-9a-f]+)?"></script>(<script src="assets/js/mod-sdk\.[^"]+"></script>)?', '', _s)
    if any(u in _s2 for u in _USA_SEMANAS) and '<script' in _s2:
        _i = _s2.index('<script'); _s2 = _s2[:_i] + _TAG_SEM + _s2[_i:]; _con_sem.append(os.path.basename(_html))
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)
print("semanas.js en:", len(_con_sem), "páginas")

# ---------------------------------------------------------------- el aviso de respuestas (1-oct)
# Norberto: «¿cómo saben ellos que les has respondido? Necesito algo llamativo: que cuando tengan mensajes, nada más entrar se
# les abra una ventana… y junto con la respuesta un botón de ¿He resuelto la pregunta? ¿Necesitas algo más?». assets/js/aviso-buzon.js
# va SOLO en las páginas del docente que no se proyectan (nunca en la sesión, el aula, la presentación ni la consola de ensayo).
# 25-nov · y en la Nave del recluta (recluta.html): sus dudas a NEBULA, con NEBULA de cara (aviso-buzon.js, RECLUTA)
AVISO_EN = ("consola.html", "academia.html", "gestion.html", "profesores.html", "crear.html", "en-claro.html", "recluta.html")
_TAG_AVISO = ('<script src="assets/js/capturas.js?v=' + _ver("assets/js/capturas.js") + '" defer></script>\n'   # 22-dic · adjuntar al contestar
              '<script src="assets/js/avisoRespuestas.js?v=' + _ver("assets/js/avisoRespuestas.js") + '" defer></script>\n'   # 26-nov · la ventana, del motor
              '<script src="assets/js/aviso-buzon.js?v=' + _ver("assets/js/aviso-buzon.js") + '" defer></script>')
for _f in AVISO_EN:
    _ruta = os.path.join(HERE, _f)
    if not os.path.exists(_ruta):
        continue
    _s = open(_ruta, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="assets/js/(aviso-buzon|avisoRespuestas|capturas)\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s)
    assert "assets/js/motor.js" in _s2, _f + " sin motor: el aviso de respuestas no podría leer el buzón"
    _s2 = _s2.replace("</head>", _TAG_AVISO + "\n</head>", 1)
    if _s2 != _s:
        open(_ruta, "w", encoding="utf-8").write(_s2)
print("aviso de respuestas en:", ", ".join(AVISO_EN))

# ---------------------------------------------------------------- 7-oct · el menú «Ayuda ▾», con su huella en TODAS las páginas
# assets/js/menu.js (GamificaPro sdk/menu.js) lo pide la cabecera de cada página del profesorado y del alumnado; unas se
# escriben antes del cache-bust general y otras después, así que la huella se pone aquí, al final, en todas a la vez.
_TAG_MENU = 'assets/js/menu.js?v=' + _ver("assets/js/menu.js") + '"'
_con_menu = []
for _html in _glob2.glob(os.path.join(HERE, "*.html")):
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'assets/js/menu\.js(\?v=[0-9a-f]+)?"', _TAG_MENU, _s)
    if 'data-gpm' in _s2:
        assert 'assets/js/menu.js' in _s2, os.path.basename(_html) + ": lleva «Ayuda ▾» pero no carga assets/js/menu.js"
        _con_menu.append(os.path.basename(_html))
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)
print("menú «Ayuda ▾» en:", len(_con_menu), "páginas")

# ---------------------------------------------------------------- 9-oct · lo que se desliza, que se note (GamificaPro sdk/desliza.js)
# En TODAS las páginas, con su huella, como el menú: bordes difuminados en lo que se desliza de lado (la tanda de móviles).
_TAG_DESLIZA = '<script src="assets/js/desliza.js?v=' + _ver("assets/js/desliza.js") + '" defer></script>'
for _html in _glob2.glob(os.path.join(HERE, "*.html")):
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="assets/js/desliza\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s)
    if "</head>" in _s2:
        _s2 = _s2.replace("</head>", _TAG_DESLIZA + "\n</head>", 1)
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)

# ---------------------------------------------------------------- 11-oct · el parte del ticket, en líneas (GamificaPro sdk/parte.js)
# En cada página que carga tkcomun.js, justo antes (con defer, en orden): SG.TK.lineasParte y compañía son GP.parte con la piel «tkp».
_TAG_PARTE = '<script src="assets/js/parte.js?v=' + _ver("assets/js/parte.js") + '" defer></script>'
# 17-oct · y la de las respuestas que aportan (GamificaPro sdk/respuestasUtiles.js), también justo antes de tkcomun.js
_TAG_RESP = '<script src="assets/js/respuestasUtiles.js?v=' + _ver("assets/js/respuestasUtiles.js") + '" defer></script>'
for _html in _glob2.glob(os.path.join(HERE, "*.html")):
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="assets/js/parte\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s)
    _s2 = _re2.sub(r'<script src="assets/js/respuestasUtiles\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s2)
    _s2 = _re2.sub(r'(<script src="assets/js/tkcomun\.js(\?v=\w+)?" defer></script>)', lambda m: _TAG_RESP + "\n" + _TAG_PARTE + "\n" + m.group(1), _s2)
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)

# ---------------------------------------------------------------- 10-oct · ordenar arrastrando (GamificaPro sdk/ordena.js)
# En cada página que carga consola.js o sesion.js (la rueda y la sesión), en el <head>, con su huella.
_TAG_ORDENA = '<script src="assets/js/ordena.js?v=' + _ver("assets/js/ordena.js") + '" defer></script>'
for _html in _glob2.glob(os.path.join(HERE, "*.html")):
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="assets/js/ordena\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s)
    if _re2.search(r'src="assets/js/(consola|sesion)\.js', _s2) and "</head>" in _s2:
        _s2 = _s2.replace("</head>", _TAG_ORDENA + "\n</head>", 1)
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)

# ---------------------------------------------------------------- 23-oct · el anuncio breve (GamificaPro sdk/anuncio.js): la consola
# 14-nov · y la Nave del recluta: la ventana del ticket de salida sin enviar, la primera vez y dos insistencias (recluta.js → insistirTicket)
_TAG_ANUNCIO = '<script src="assets/js/anuncio.js?v=' + _ver("assets/js/anuncio.js") + '" defer></script>'
for _html in [os.path.join(HERE, "consola.html"), os.path.join(HERE, "recluta.html")]:
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="assets/js/anuncio\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s)
    assert "</head>" in _s2, os.path.basename(_html) + " sin </head>: revisa el anuncio"
    _s2 = _s2.replace("</head>", _TAG_ANUNCIO + "\n</head>", 1)
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)

# ---------------------------------------------------------------- 2-dic · el escaparate del Zoco (GamificaPro sdk/escaparate.js)
# La Nave del recluta (zocoVista) y la consola del docente (verZoco; y su gemela, la consola de ensayo): en el <head>, con defer y
# su huella, antes que su JS.
_TAG_ESCAPARATE = '<script src="assets/js/escaparate.js?v=' + _ver("assets/js/escaparate.js") + '" defer></script>'
for _html in [os.path.join(HERE, "consola.html"), os.path.join(HERE, "ensayo.html"), os.path.join(HERE, "recluta.html")]:
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="assets/js/escaparate\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s)
    assert "</head>" in _s2, os.path.basename(_html) + " sin </head>: revisa el escaparate"
    _s2 = _s2.replace("</head>", _TAG_ESCAPARATE + "\n</head>", 1)
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)

# ---------------------------------------------------------------- 9-oct · cambiar el correo con el que entro (GamificaPro sdk/cuenta.js)
# Solo en la Nave del recluta (recluta.html): el botón está en su menú «···». Con su huella, como desliza.js.
_TAG_CUENTA = '<script src="assets/js/cuenta.js?v=' + _ver("assets/js/cuenta.js") + '" defer></script>'
for _html in [os.path.join(HERE, "recluta.html")]:
    _s = open(_html, encoding="utf-8").read()
    _s2 = _re2.sub(r'<script src="assets/js/cuenta\.js(\?v=[0-9a-f]+)?" defer></script>\n?', '', _s)
    if "</head>" in _s2:
        _s2 = _s2.replace("</head>", _TAG_CUENTA + "\n</head>", 1)
    if _s2 != _s:
        open(_html, "w", encoding="utf-8").write(_s2)
