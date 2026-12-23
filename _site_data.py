# -*- coding: utf-8 -*-
"""Datos del sitio STARGATE v2 (portada + cronología + geniallys + registro).
Los textos del foro se parsean de ../FORO_DINAMIZADOR_STARGARTE.md al construir."""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYLIST = "https://www.youtube.com/playlist?list=PLKZsWVJaEna0"
# Bucle del hero: la nave surcando el espacio (ida+vuelta = bucle infinito sin corte).
# Vive en el repo (media/video/) para que se despliegue con la web.
# Vídeos por jsDelivr (CDN de GitHub): resisten caídas del hosting (25-ago-2026)
CDN_VIDEO = "https://cdn.jsdelivr.net/gh/MrCuarter/stargate@main/media/video"
HERO_MP4 = CDN_VIDEO + "/hero_nave_loop.mp4"
HERO_POSTER = "assets/img/nave/hero_poster.jpg"

# ---------- catálogo de vídeos (id de YouTube -> título/rol) ----------
V = {
 "trailer":   ("BTF3BDh8EJU", "Tráiler oficial"),
 "teaser":    ("QawOVpEFFaQ", "Tráiler «La Bitácora»"),
 "opening":   ("EFhNelFVS6g", "Opening (cabecera de la serie)"),
 "sinopsis":  ("5CqyMqs8zE8", "Cap. 0 · Sinopsis"),
 "bitacora":  ("TBMPGAPB_sY", "Misión · La Bitácora (ePortfolio)"),
 "t1i": ("_8FoAlZgp9k", "T1 Fôrge · intro"),      "act1": ("1vgVhuxYG5A", "Misión · Actividad 1 (imagen con IA)"),
 "t1c": ("3VWUwUI_FCM", "T1 Fôrge · cierre"),     "f1": ("9e_EhKUr2ac", "Fragmento 1 · Bran Okafor"),
 "t2i": ("0H5yrzGGC6o", "T2 Ecos · intro"),       "t2c": ("oc2qjSfkgfg", "T2 Ecos · cierre"),
 "f2": ("z_ry9joLUEY", "Fragmento 2 · Tomás Reyer"),
 "t3i": ("QiBE3TMT4HM", "T3 Sendara · intro"),    "act2": ("dCqsHmtPhUE", "Misión · Actividad 2 (paisaje)"),
 "t3c": ("XSOQrs2IKWw", "T3 Sendara · cierre"),   "f3": ("c3CLpXGL5Hw", "Fragmento 3 · Sylla Bren"),
 "t4i": ("ciTK0GpyCeg", "T4 Reliae · intro"),     "t4c": ("t52SLxzgxPo", "T4 Reliae · cierre"),
 "f4": ("K8djfd302TE", "Fragmento 4 · Amara Sol"),
 "t5i": ("I9cMr2b87RE", "T5 Umbral · intro"),     "t5c": ("VK1iT4umlJU", "T5 Umbral · cierre"),
 "f5": ("6z11HqfPWqg", "Fragmento 5 · Vera Khal"),
 "t6i": ("8XKVjDnTLSU", "T6 Ludo · intro"),       "t6c": ("dS2UNfjuoiA", "T6 Ludo · cierre"),
 "f6": ("LZTeVGnbPDo", "Fragmento 6 · Joran Pike"),
 "t7i": ("9JKdZreboOc", "T7 Vínculo · intro"),    "t7c": ("2Mqik8zgrTc", "T7 Vínculo · cierre"),
 "f7": ("bC4baV80OcU", "Fragmento 7 · Mara Voss"),
 "t8i": ("CgJBqiMO1Rk", "T8 Liminar · intro"),    "f8": ("D2jB9A2SbmI", "Fragmento 8 · Noa Lieth"),
 "finale": ("-QH2gsjl5VA", "T8 Liminar · FINALE — La verdad de la Cero"),
 "plan": ("8nR6SKpy3TI", "Plan de Ataque (el examen)"),
 "f9": ("ZfBQYGolFnA", "Fragmento 9 · El Fragmento Prohibido"),
 # 24-sep · retirado el 20-jul y rescatado: la batalla del examen, contada. Es el DESENLACE: se abre en la Nave de cada
 # cual tras la batalla (como el Fragmento Prohibido, y justo antes que él). Oculto en YouTube, como el resto de la serie
 "desenlace": ("7z3cAg-7Kow", "El desenlace · La batalla de la Ciudadela Gris"),
}

def yt(clave):
    vid, tit = V[clave]
    return {"id": vid, "titulo": tit, "url": f"https://youtu.be/{vid}"}

# ---------- cronología: las 15 semanas ----------
# videos: [(clave_V, cuándo dentro de la semana)]
# insignias: claves de assets/img/insignias que se ENTREGAN esa semana
# lanza: retos que se lanzan (se resuelven después)
# preguntas: 🔴 23-sep · la pregunta de cada clase, tal cual el calendario oficial de la asignatura («Resolución de problemas
#   en las clases en directo»). Solo las que son preguntas: las presentaciones, resoluciones, el repaso y el simulacro no
#   llevan. La sesión abre con ella (el comandante del docente, recortado, y la pregunta en grande) y NO se contesta: la
#   resuelve el docente en clase (Norberto: «solo lanzamos la pregunta de reflexión y el docente la va respondiendo»).
CRONO = [
 dict(sem=1, tema="Tema 1 · Fôrge", sub="Creación de contenido multimedia — Bienvenida",
      capitulo="El reclutamiento",
      # 23-sep · el tráiler oficial abre la sesión, a oscuras (Norberto: «mira a ver qué vídeo es bueno para empezar»)
      videos=[("trailer","Apertura: a oscuras, antes de decir nada"),
              ("sinopsis","Primera sesión: el gancho de arranque"),
              ("bitacora","Apertura: tras la sinopsis, presenta la Bitácora (ePortfolio) y la asignatura"),
              ("t1i","Tras el despegue: al abrir el Tema 1, antes de sus retos")],
      lanza=["Reto «Preséntate a tu tripulación» (vídeo 60 s)", "Reto relámpago «La hoja de ruta» (tu programación didáctica) — en clase, 15 min"],
      insignias=["E1_nebula","H1_reclutamiento"],
      preguntas=[("2", "¿Cómo empezamos nuestra programación de aula en un documento académico? ¿Nos puede asistir la IA para crear nuestras planificaciones?")],
      hito="Presentación ante el mando · Bitácora de la semana: un recurso multimedia con IA",
      clases="Clases 01–02",
      consejo="Preséntate como su Comandante y reparte la insignia de Reclutamiento en público. El Opening puede abrir cada clase."),
 dict(sem=2, tema="Tema 1 (cont.) · Fôrge", sub="Actividad 1",
      capitulo=None,
      videos=[("act1","Al lanzar la Actividad 1"),
              ("t1c","Al cerrar el trabajo del planeta"),
              ("f1","Justo tras el cierre: la recompensa del bloque")],
      lanza=["Actividad 1 — actividad didáctica a partir de una imagen con IA", "Reto relámpago «Del boceto a la forja» (recupera a Bran) — en clase, 15 min", "Reto principal «La Bitácora en marcha» (tu ePortfolio)"],
      insignias=["P1_bran","R1_la-chispa","E2_capitan","H2_primera-forja"],
      preguntas=[("3", "¿Cómo creamos recursos didácticos para nuestras clases y cómo la IA puede ayudarnos en la creación de estos materiales?")],
      hito="Presenta la Act. 1 · Test del Tema 1",
      clases="Clases 03–04",
      consejo="La de Bran (P1) y La chispa (R1) se entregan con el relámpago de la clase 3; la del Capitán y Primera Forja, al presentar/entregar la Act. 1."),
 dict(sem=3, tema="Tema 2 · Ecos", sub="El vídeo como recurso",
      capitulo=None,
      videos=[("t2i","Al abrir el Tema 2")],
      lanza=["Reto principal «El eco que enseña» (tu videotutorial)"],   # 24-sep · intercambiados con la semana 4
      insignias=["R2_el-eco-que-ensena"], hito="Videotutorial en marcha", clases="Clase 05",
      preguntas=[("5", "¿Cómo creamos nuestros videotutoriales con herramientas que pueden agilizar los procesos, como IA?")],
      consejo="Ecos = solo regresa el mensaje que se entiende. Conecta con el aula invertida."),
 dict(sem=4, tema="Tema 2 (cont.) · Ecos", sub="El vídeo que pregunta",
      capitulo=None,
      videos=[("t2c","Al cerrar el bloque"),("f2","Tras el cierre")],
      lanza=["Reto relámpago «El vídeo que pregunta» (recupera a Tomás) — en clase, 15 min"], insignias=["P2_tomas"],
      preguntas=[("6", "¿Cómo nos podemos asegurar de que han visto y entendido los conceptos que se trabajan en un vídeo? ¿La IA nos puede ayudar a generar preguntas para el videoquiz?")],
      hito="Test del Tema 2 · Bitácora: videotutorial enriquecido", clases="Clase 06",
      consejo="El fragmento de Tomás (su hija Lena) es el momento emocional del bloque: dale su espacio."),
 dict(sem=5, tema="Tema 3 · Sendara", sub="Contenidos interactivos",
      capitulo="Una ruta hacia la Tierra",
      videos=[("t3i","Al abrir el Tema 3")],
      lanza=["Reto relámpago «Dos senderos» (recupera a Sylla) — en clase, 15 min"],
      insignias=["P3_sylla"], hito="Itinerario de aprendizaje", clases="Clase 07",
      preguntas=[("7", "¿Cómo podemos crear un itinerario de aprendizaje? ¿Las herramientas de IA nos pueden facilitar la planificación?")],
      consejo="El mapa de un solo sendero de Sendara ES el itinerario; guárdate el paisaje para la semana 6."),
 dict(sem=6, tema="Tema 3 (cont.) · Sendara", sub="Actividad 2 — el paisaje",
      capitulo=None,
      videos=[("act2","Al lanzar la Actividad 2"),
              ("t3c","Al cerrar el bloque"),("f3","Tras el cierre")],
      lanza=["Actividad 2 — planifica y crea un paisaje de aprendizaje", "Reto principal «El itinerario» (refuerzo y ampliación en Genially)"],
      insignias=["R3_la-matriz"],
      preguntas=[("8", "¿Cómo podemos atender a la personalización del aprendizaje con un paisaje de aprendizaje?")],
      hito="Presenta la Act. 2 · Test del Tema 3 · Bitácora: itinerario o paisaje", clases="Clases 08–09",
      consejo="La Act. 2 se presenta ahora y se resuelve en la semana 13: recuérdalo para que no la dejen morir."),
 dict(sem=7, tema="Tema 4 · Reliae", sub="M-learning",
      capitulo="Estableciendo comunicaciones",
      videos=[("t4i","Al abrir el Tema 4")],
      lanza=["Reto relámpago «Abre el canal» (recupera a Amara) — en clase, 10 min"],
      insignias=["P4_amara"], hito="Compartir de forma organizada", clases="Clase 10",
      preguntas=[("10", "¿Qué tendríamos que hacer para compartir de manera organizada los materiales del aula con nuestros alumnos?")],
      consejo="Primero compartir ordenado (Sites/Classroom/Moodle); la comunicación viva llega la semana que viene."),
 dict(sem=8, tema="Tema 4 (cont.) · Reliae", sub="El entorno digital de aula",
      capitulo=None,
      videos=[("t4c","Al cerrar el bloque"),("f4","Tras el cierre")],
      lanza=["Reto principal «El entorno de aula» (Classroom o Sites)"], insignias=["R4_entorno-de-aula"],
      preguntas=[("11", "¿Qué tendríamos que hacer para compartir de manera organizada los materiales con nuestros alumnos, establecer actividades, calificarlas o incluso comunicarnos con ellos?")],
      hito="Test del Tema 4 · Bitácora: tu entorno de aula", clases="Clase 11",
      consejo="La lección de Amara (compartir a tiempo, pulir después) es oro contra el perfeccionismo del alumnado."),
 dict(sem=9, tema="Tema 5 · Umbral", sub="Evaluación y ePortfolio — aparece la Estática",
      capitulo="Evaluando la situación",
      videos=[("t5i","Al abrir el Tema 5 (¡aparece Vaeon!)"),
              ("t5c","Al cerrar el bloque"),("f5","Tras el cierre")],
      lanza=["Reto relámpago «Mide con método» (recupera a Vera) — en clase, 15 min", "Reto principal «Tu centro de recursos» (web abierta + rúbrica)"],
      insignias=["P5_vera","R5_bitacora-medida"],
      preguntas=[("12", "¿Qué herramientas son más útiles para seguir el progreso del alumno?")],
      hito="Resolución de la Act. 1 · Test del Tema 5 · Bitácora: Google Forms para registrar el progreso", clases="Clase 12",
      consejo="El momento dramático del curso: justo cuando saben medir, aparece el enemigo que silencia. Y se resuelve la Act. 1."),
 dict(sem=10, tema="Tema 6 · Ludo", sub="Aprendizaje Basado en el Juego (ABJ)",
      capitulo="Aprender jugando",
      videos=[("t6i","Al abrir el Tema 6"),
              ("t6c","Al cerrar el bloque"),("f6","Tras el cierre")],
      lanza=["Reto relámpago «Encuentra el juego» (recupera a Joran) — en clase, 15 min", "Reto principal «El juego» (juego digital)"],
      insignias=["P6_joran","R6_el-juego"],
      preguntas=[("13", "¿Cómo planificamos y creamos nuestro material para impartir una clase bajo el Aprendizaje Basado en el Juego?"), ("14", "¿Cómo integramos los juegos digitales en el paisaje de aprendizaje?")],
      hito="Test del Tema 6 · Bitácora: un juego digital", clases="Clases 13–14",
      consejo="En Ludo SE JUEGA: el juego es la actividad. Fija ya la diferencia con lo que viene en Vínculo."),
 dict(sem=11, tema="Tema 7 · Vínculo", sub="Gamificación",
      capitulo="El arte de motivar",
      videos=[("t7i","Al abrir el Tema 7")],
      lanza=["Reto relámpago «Un porqué» (recupera a Mara) — en clase, 15 min"],
      insignias=["P7_mara"], hito="Microgamificación en marcha", clases="Clase 15",
      preguntas=[("15", "¿Cómo planificamos y creamos nuestro material para impartir una clase bajo un PBL?")],
      consejo="Aquí NO se juega: se toman elementos del juego. Es el error conceptual más común del curso — apóyate en Joran y Mara."),
 dict(sem=12, tema="Tema 7 (cont.) · Vínculo", sub="Gamificación profunda",
      capitulo=None,
      videos=[("t7c","Al cerrar el bloque"),("f7","Tras el cierre")],
      lanza=["Reto principal «La microgamificación»"], insignias=["R7_microgamificacion","E3_vaeon"],
      preguntas=[("16", "¿Cómo planificamos y creamos nuestro material para impartir una clase bajo una gamificación profunda?")],
      hito="Test del Tema 7 · Bitácora: tu microgamificación", clases="Clase 16",
      consejo="Momento meta: STARGATE es una gamificación profunda funcionando delante de sus ojos. Díselo."),
 dict(sem=13, tema="Tema 8 · Liminar", sub="Realidad Aumentada",
      capitulo=None,
      videos=[("t8i","Al abrir el Tema 8")],
      lanza=["Reto relámpago «El QR» (recupera a Noa) — en clase, 10 min"],
      insignias=["P8_noa","H3_cartografo"],
      preguntas=[("17", "¿Cómo aprovechamos la RA en el aula?")],
      hito="Resolución de la Act. 2", clases="Clase 17",
      consejo="Se resuelve la Actividad 2: la insignia de Cartógrafo se entrega con el paisaje presentado. Con el QR de Noa se completa la Cero."),
 dict(sem=14, tema="Tema 8 (cont.) · Liminar", sub="Realidad Virtual — NEBULA casi completa",
      capitulo=None,
      # 24-sep · Norberto: «solo falta el cierre del tema 8. Ponlo». El finale (la verdad de la Cero) ES el cierre de
      # Liminar: pasa de abrir la semana 15 a cerrar la 14, y la última semana se queda solo con el plan de ataque.
      videos=[("finale","Al cerrar el bloque: la verdad de la Cero"),
              ("f8","NEBULA recuerda por qué la Cero se quedó: el fragmento de Noa cae aquí")],
      lanza=["Reto principal «El último umbral» (tu Bitácora publicada)"], insignias=["R8_ultimo-umbral","H4_tripulacion-cero"],
      preguntas=[("18", "¿Cómo aprovechamos la RV en el aula?")],
      hito="Test del Tema 8 · la Tripulación Cero queda completa", clases="Clase 18",
      consejo="Con la Cero completa llega la insignia de hito Tripulación Cero. El finale cierra el tema: la verdad de la Cero, sin resolver todavía."),
 dict(sem=15, tema="Repaso · La liberación", sub="Simulacro y salto final",
      capitulo="La liberación",
      # 24-sep · la última semana, solo el plan de ataque. El Fragmento Prohibido (el epílogo de Vaeon, que empieza «La
      # batalla terminó… Ganamos») NO se proyecta: se abre en la Nave de todos cuando acaba el viaje, tras el examen.
      videos=[("plan","El Capitán presenta el examen: la batalla ES el examen"),
              # 24-sep · Norberto: «coincido con tu propuesta» — el desenlace tras la batalla, en la Nave, antes del Fragmento Prohibido
              ("desenlace","Tras la batalla (el examen): cómo se ganó, en la Nave de cada cual cuando acaba el viaje"),
              ("f9","Y detrás, el último secreto de la Cero: se abre con el desenlace")],
      lanza=["Reto «El simulacro del examen» (90 minutos de reloj, en la clase de repaso)"], insignias=["H5_la-liberacion"],
      hito="Repaso + simulacro del examen · Bitácoras publicadas", clases="Clases 19–20",
      consejo="Celebra las Bitácoras publicadas: son el producto real del curso. Despídete con «Vuelve después de la batalla para ver el desenlace»: cuando acaba el viaje se abren en su Nave «La batalla de la Ciudadela Gris» y, detrás, el Fragmento Prohibido.",
      # 🔴 29-sep · EN PUA, ESTA SEMANA VA EN LA ÚLTIMA SESIÓN (calendario.js → semanasPua la suma a la sesión 8 con ESTO en su
      # lugar). 🔴 21-dic · y sin reto: el PUA «súper ligero» no tiene batalla final de 90 minutos (las clases son de 60 y la
      # última es RA/RV y la resolución de la Actividad 2). La batalla de la historia se gana con las Bitácoras publicadas.
      pua=dict(sub="El cierre del viaje",
               videos=[("desenlace","Tras la batalla: cómo se ganó, en la Nave de cada cual cuando acaba el viaje"),
                       ("f9","Y detrás, el último secreto de la Cero: se abre con el desenlace")],
               lanza=[],
               hito="Bitácoras publicadas",
               consejo="En un PUA no hay examen ni batalla final: la evaluación continua es el 100 %. Celebra las Bitácoras publicadas: "
                       "son el producto real del curso y la defensa contra la Estática. Despídete con «Vuelve cuando acabe el viaje para "
                       "ver el desenlace»: entonces se abren en su Nave «La batalla de la Ciudadela Gris» y, detrás, el Fragmento Prohibido.")),
]

# ────────────── 🔴 21-dic-2026 · EL PUA, SEMANA A SEMANA, COMO LA PROGRAMACIÓN OFICIAL (PER 19054 en adelante) ──────────────
# Norberto, con la programación corregida de la coordinación (Programacion_semanal_PUA_PER19054_corregida.docx): «ahí debe
# salir exactamente lo que vamos a hacer». Dos clases de 60 minutos por semana; la Actividad 1 se presenta en la clase 3 y la
# 2 en la clase 10; un reto por semana, que es la «experiencia en mi portfolio» de esa semana; la 8, sin reto.
# La vista PUA junta las semanas de REGULAR por tema (calendario.js → semanasPua; _semanas_pua de _build_site.py) y luego pone
# ENCIMA esto (`pua_sem` de la primera semana de cada tema): los retos (`lanza`, de donde salen también SG_SEM_RETO.PUA y el
# candado del servidor), el hito, las clases, las insignias y el mensaje del foro. Lo demás (vídeos, preguntas, consejo), lo
# de REGULAR.
_ACT1, _ACT2 = CRONO[1]["lanza"][0], CRONO[5]["lanza"][0]
assert _ACT1.startswith("Actividad 1") and _ACT2.startswith("Actividad 2")
_PUA_SEMANAS = [
  # (semana de REGULAR donde empieza el tema, clases, hito, retos, insignias, lo que cuenta el foro)
  (1, "Clases 1–2", "Presentación de la asignatura · Test del Tema 1 · Bitácora: recursos multimedia creados con IA",
   ["Reto relámpago «Del boceto a la forja» (recupera a Bran) — en clase, 15 min", "Reto principal «La Bitácora en marcha» (tu ePortfolio)"],
   ["H1_reclutamiento", "P1_bran", "R1_la-chispa", "R0_bitacora-en-marcha"],
   "Bienvenida a bordo de La Constancia. La Estática apaga mundos apagando a quien registra, y nuestra defensa es una Bitácora "
   "abierta. Esta semana la abres: crea tu ePortfolio y publica en él lo primero que forjes con IA. En clase, un boceto a medias "
   "se convierte en imagen, y con él recuperamos a Bran."),
  (3, "Clases 3–4", "Presentación de la Act. 1 · Test del Tema 2 · Bitácora: tu videotutorial con Edpuzzle",
   [_ACT1, "Reto principal «El eco que enseña» (tu videotutorial con Edpuzzle)"],
   ["E2_capitan", "H2_primera-forja", "R2_el-eco-que-ensena", "P2_tomas"],
   "Llegamos a Ecos. Tomás grababa todo dos veces: una para la misión y otra para quien no pudo estar. Esta semana grabas tu "
   "videotutorial y le metes preguntas con Edpuzzle, para que el vídeo se detenga y compruebe que se ha entendido. Y en clase "
   "presentamos la Actividad 1."),
  (5, "Clases 5–6", "Test del Tema 3 · Bitácora: itinerario o paisaje de aprendizaje en Genially",
   ["Reto principal «El itinerario» (refuerzo y ampliación en Genially)"],
   ["R3_la-matriz", "P3_sylla"],
   "Sendara no tiene un camino: tiene muchos. Esta semana diseñas en Genially un itinerario con dos caminos, refuerzo y "
   "ampliación, para que cada estudiante elija el suyo. Es el esqueleto del paisaje de la Actividad 2, y con él vuelve Sylla."),
  (7, "Clases 7–8", "Entrega de la Act. 1 (el lunes) · Test del Tema 4 · Bitácora: tu entorno digital de aula (Sites o Classroom)",
   ["Reto principal «El entorno de aula» (Classroom o Sites)"],
   ["R4_entorno-de-aula", "P4_amara"],
   "En Reliae, lo que no está ordenado no llega. Esta semana montas tu aula en Google Classroom o en Google Sites: una tarea y "
   "tres materiales organizados para tu alumnado. Abre el canal y recupera a Amara."),
  (9, "Clases 9–10", "Presentación de la Act. 2 · Test del Tema 5 · Bitácora: Google Forms para registrar el progreso",
   [_ACT2, "Reto principal «Mide con método» (Google Forms)"],
   ["R5_bitacora-medida", "P5_vera"],
   "Umbral: aquí se mide, pero con método. Esta semana creas una rúbrica de autoevaluación y un formulario de Google Forms para "
   "seguir el progreso de tu alumnado; así recuperamos a Vera. Y en clase presentamos la Actividad 2: tu paisaje de aprendizaje."),
  (10, "Clases 11–12", "Entrega de la Act. 2 (el lunes) · Resolución de la Act. 1 · Test del Tema 6 · Bitácora: un juego digital",
   ["Reto principal «El juego» (juego digital)"],
   ["R6_el-juego", "P6_joran"],
   "En Ludo se juega de verdad. Esta semana creas un juego digital con niveles o varias formas de jugarlo y lo metes en tu "
   "paisaje. Con él vuelve Joran. Y en clase resolvemos la Actividad 1."),
  (11, "Clases 13–14", "Seguimiento de la Act. 2 · Test del Tema 7 · Bitácora: recursos de gamificación",
   ["Reto principal «La microgamificación»"],
   ["R7_microgamificacion", "P7_mara", "H4_tripulacion-cero"],
   "Vínculo: aquí no se juega, se gamifica. Esta semana envuelves una tarea real con una narrativa, tres retos y una recompensa "
   "con su porqué. Con Mara a bordo, la Tripulación Cero vuelve a estar completa. Y en clase repasamos la Actividad 2."),
  (13, "Clases 15–16", "Resolución de la Act. 2 · Test del Tema 8 · Bitácoras publicadas",
   [],
   ["H3_cartografo", "H5_la-liberacion"],
   "Último planeta: Liminar, la realidad aumentada y la virtual. Esta semana no hay reto: es la de cerrar tu Bitácora, completa "
   "y pública, porque una Bitácora abierta no se puede apagar. Noa nos espera en el Archivo. En clase resolvemos la Actividad 2."),
]

def _foro_pua(n, retos, cuenta, clases):
    ordenes = [r.replace(" — en clase, 15 min", " (en clase, 15 minutos)") for r in retos] + ["Test del Tema %d." % n]
    return ("Reclutas:\n\n" + cuenta + "\n\nÓRDENES DE LA SEMANA\n" + "\n".join("· " + o for o in ordenes)
            + "\n\nCuando lo tengas, regístralo en tu Nave y llévalo a tu Bitácora.\n\n— Tu Comandante · (" + clases + ")")

for _n, (_sem, _clases, _hito, _retos, _ins, _cuenta) in enumerate(_PUA_SEMANAS, 1):
    _s = next(c for c in CRONO if c["sem"] == _sem)
    assert ("Tema %d " % _n) in _s["tema"] + " ", (_n, _s["tema"])
    _s["pua_sem"] = dict(clases=_clases, hito=_hito, lanza=list(_retos), insignias=list(_ins),
                         foro=_foro_pua(_n, _retos, _cuenta, _clases))

# ---------- Plantilla Genially del ePortfolio (la Bitácora) ----------
# Enlace público de la plantilla de Genially que el alumnado puede reutilizar.
PLANTILLA_EPORTFOLIO = "https://view.genially.com/695f825d05cc22f3f7fac45b"

# ---------- 5-oct-2026 · EL CONSENTIMIENTO (con el sí de Norberto) ----------
# 🔴 Un dato, un sitio: la versión de la política de privacidad es LA de lo que se acepta. La página la enseña arriba
# («Versión 2026-10-05»), el alistamiento la guarda con lo que se firma (privado/datos.consentimiento = {v, t}) y la Nave
# vuelve a preguntar una vez a quien tenga otra versión o ninguna. Si la política cambia en algo que haya que volver a
# aceptar, se cambia aquí (y la fecha de la página va con ella).
# 7-oct · sube con la investigación del ticket (abajo): la política cuenta qué se recoge si se acepta, así que se vuelve a
# preguntar el consentimiento general una vez (GamificaPro, docs/INVESTIGACION_TICKET.md, §7).
# 11-oct · sube otra vez (Norberto, 10-oct): los datos NO se borran al terminar el curso, se conservan mientras sirvan a su
# investigación educativa (tesis y artículos), y la casilla lo dice. Como cambia lo que se acepta, a cada recluta le sale UNA vez la
# ventana de aceptar (la pieza común, GamificaPro sdk/consentimiento.js).
# 18-oct · NORBERTO APRUEBA LA IA («ACEPTO LA PRIVACIDAD»; GamificaPro docs/PRIVACIDAD_IA_STARGATE_PROPUESTA.md): los puntos 5 (NEBULA
# contesta el buzón), 6 (Anthropic como encargado), 7 y 8 (la investigación con IA, voluntaria y aparte). Versión nueva, pero SIN volver a
# pedir el sí: lo que se manda del alumnado no cambia (L1 y el Vigía siguen apagados hasta Navidad). `PRIVACIDAD_PIDE`: la más antigua
# que vale sin preguntar (GamificaPro sdk/consentimiento.js → `pide`); quien se aliste desde hoy firma la nueva.
# 11-nov · la ciudad, el país y el rango de edad (pieza `origen`, encendida con el curso en marcha): punto 3. Tampoco se vuelve a pedir el sí:
# se preguntan aparte, con «Ahora no», y la ventana que los pide dice para qué son.
PRIVACIDAD_V = "2026-11-11"
PRIVACIDAD_FECHA = "11 de noviembre de 2026"
PRIVACIDAD_PIDE = "2026-10-11"
PRIVACIDAD_CONTACTO = "n.cuartero.10@gmail.com"
CONSENTIMIENTO_TEXTO = ("He leído la política de privacidad y acepto participar en STARGATE y que mis datos se usen, sin mi nombre, "
                        "para investigación educativa. Es voluntario: puedo dejarlo y pedir que se borren mis datos cuando quiera.")
# 10-oct · LA PIEL de la pieza común (GamificaPro sdk/consentimiento.js, que el build copia como assets/js/consentimiento.js; hasta
# hoy, `pedirConsentimiento` y `ventanaConsentimiento` de recluta.js): lo que ya decía NEBULA en la Nave, tal cual. `no`, la clave
# de «ya dijo que no en esta visita» (la de siempre); las clases de las ventanas de NEBULA. «{contacto}» = el enlace al correo.
CONSENTIMIENTO_PIEL = {
    "no": "sgConsNo_",
    "clases": {"capa": "sgp-capa", "caja": "sgp-caja", "quien": "sgp-quien", "txt": "sgp-txt", "pie": "sgp-bot", "boton": "btn min",
               "primario": "primary"},
    "textos": {
        "quien": "<img class=ico src=assets/img/iconos/p/envivo.png alt> NEBULA",
        "titulo": "Antes de seguir, una cosa importante",
        "intro": "<p>Hemos puesto al día la política de privacidad de STARGATE. Para seguir a bordo necesito que me confirmes esto:</p>",
        "no": "No quiero participar", "si": "Acepto",
        "gracias": "<b>Gracias, recluta.</b> Seguimos a bordo.",
        "sinGuardar": "No he podido guardar tu respuesta. Te lo volveré a preguntar la próxima vez que entres.",
        "salidaTitulo": "Sin problema: participar es voluntario",
        "salida": "<p>Puedes dejar STARGATE y seguir la asignatura de otra forma. Para darte de baja y que se borren tus datos, "
                  "<b>díselo a tu Comandante</b> (tu docente) o escribe a {contacto}.</p>"
                  "<p>Mientras no lo pidas, tu ficha se queda como está: <b>no se borra nada por sí solo</b>. Si cambias de idea, te lo "
                  "volveré a preguntar la próxima vez que entres.</p>",
        "volver": "Volver", "ok": "Entendido",
    },
}

# ---------- 7-oct-2026 · LA INVESTIGACIÓN DEL TICKET (texto aprobado por Norberto: «Me parece genial») ----------
# 🔴 Voluntaria de verdad y APARTE del consentimiento de arriba: nunca obliga, nunca bloquea, no cambia la nota, ni la xp,
# ni los créditos, ni el premio del ticket. Quien acepta, sus tickets llevan un seudónimo (lo calcula el servidor de
# GamificaPro con un secreto: `modConsentimiento`, `modOlvidarSeudonimo`; docs/INVESTIGACION_TICKET.md, §5). La versión es
# la del texto que se enseña y se guarda con el sí. Si el texto cambia, cambia la versión (y lo decide el comité de ética).
# 18-oct · NORBERTO LO APRUEBA: el texto del §4 de GamificaPro docs/INVESTIGACION_IA.md, con la piel de STARGATE (la codificación con IA).
# Versión nueva: quien aceptó «inv-2026-10» sigue igual y se le ofrece UNA vez el nuevo, con la tarjeta de siempre (sdk/investigacion.js →
# desactualizado). Solo quien acepta ESTA versión entra en la codificación (GamificaPro functions/mods/stargate.js → INVESTIGACION.ia.versiones).
INVESTIGACION_V = "inv-ia-2026-10"
INVESTIGACION_TITULO = "Investigación sobre el curso · voluntaria"
INVESTIGACION_TEXTO = [
    "Norberto Cuartero, docente de este máster, investiga para su tesis doctoral y para publicaciones científicas cómo "
    "evoluciona la experiencia del alumnado a lo largo de un curso gamificado.",
    "<b>Qué se recoge.</b> Nada nuevo. Si aceptas, tus respuestas al ticket llevan un <b>seudónimo</b>, un código que es siempre el "
    "mismo para ti en STARGATE, y <b>lo que escribes en STARGATE</b> (las reflexiones de tus retos, tus comentarios a las de otras "
    "personas y las respuestas abiertas del ticket) se analiza para la investigación con ese mismo código. El código no contiene tu nombre ni tu correo, y no se puede "
    "deshacer sin una clave secreta que custodia el investigador.",
    "<b>Con ayuda de inteligencia artificial.</b> Ese análisis lo hace cada noche la <b>inteligencia artificial Claude, de "
    "Anthropic</b> (en Estados Unidos, con cláusulas contractuales tipo; no usa lo que recibe para entrenar sus modelos): etiqueta "
    "cada texto con temas como la motivación, la dificultad o la utilidad para tu aula. <b>Antes de enviarlo se borran tu nombre, "
    "los de tu grupo, correos, teléfonos y documentos</b>, y no se envía quién lo escribió. El resultado no lo ve tu Comandante ni "
    "nadie de la clase, y <b>no cambia tu nota, tu xp ni tus créditos</b>. No pongas en tus textos datos personales que no hagan falta.",
    "<b>Para qué.</b> Solo para investigación educativa: resultados de conjunto o con seudónimo, <b>nunca</b> con tu nombre ni con "
    "nada que te identifique. Si alguna vez se citara una frase tuya, se quitaría antes lo que pudiera reconocerte.",
    "<b>Quién puede saber que un código es tuyo.</b> Solo el investigador, con la clave. "
    "Cada vez que la usa queda registrado: cuándo y de qué grupo. Tu Comandante y el resto del profesorado "
    "siguen viendo las respuestas sin nombre, como siempre. Tus compañeros, nunca.",
    "<b>Es voluntario.</b> Si no aceptas, todo sigue igual: tus textos no se analizan y tu ticket se guarda sin código. <b>No "
    "afecta a tu nota</b>, ni a tu xp, ni a tus créditos, ni al premio del ticket: la cápsula te toca igual.",
    "<b>Puedes retirarlo cuando quieras</b>, en tu Nave o en la página del ticket: desde ese momento no se analiza nada más tuyo y "
    "tus tickets dejan de llevar el código. Con <b>«Borrar mi código»</b> se quita además el código de todo lo que ya enviaste, en "
    "todos tus grupos de STARGATE, y se borra el análisis de tus textos. Si algo no va, escribe a "
    + PRIVACIDAD_CONTACTO + ".",
]
INVESTIGACION_ACEPTO = ("Acepto que mis tickets lleven un seudónimo y que mis textos de STARGATE se analicen con ayuda de IA para "
                        "esta investigación, en estas condiciones.")
# 18-oct · LA TRANSPARENCIA DEL REGLAMENTO EUROPEO DE IA (art. 50.1): una línea fija y discreta en el chat de NEBULA, no en cada mensaje.
# Es LA de GamificaPro functions/mods/stargate.js → ia.transparencia (la batería lo compara).
IA_TRANSPARENCIA = "NEBULA es la asistente de IA de la Nave; si algo no te cuadra, escribe y lo verá una persona."
# 10-oct · LA PIEL de la pieza común (GamificaPro sdk/investigacion.js, que el build copia como assets/js/investigacion.js; hasta
# hoy era de esta web): lo que ya se veía, tal cual. `visto`, la clave de lo ya ofrecido en el navegador (la de siempre: nadie ve
# la tarjeta otra vez); `alias`, el nombre que usan recluta.js y ticket.js (SG.INV); las clases y los dos textos de STARGATE.
INVESTIGACION_PIEL = {
    "visto": "sgInvVisto:", "alias": ["SG", "INV"],
    "clases": {"capa": "sgp-capa", "caja": "sgp-caja", "pie": "sgp-bot", "boton": "btn min", "primario": "primary"},
    "textos": {"alcance": "en todos tus grupos de STARGATE", "donde": "en tu Nave y en la página del ticket"},
}

# ---------- Geniallys (rellenar cuando haya enlaces) ----------
# 15-sep · el paquete del equipo en Drive (mutecdgami): se comparte SOLO LECTURA con cada docente que se añade a un
# grupo (lo hace el Mando cada día: mando/buzon.cjs compartir-drive). Hasta entonces, «pídesela a tu referente».
DRIVE_EQUIPO = "https://drive.google.com/drive/folders/1Dp0il1ZQq8Cw8St0Pue_cwlabLAot6e7"
GENIALLY_CARPETA = ("https://app.genially.com/teams/6567099bd7d7460014e6ec9c/spaces/"
                    "65e1bbeb0eea250014729589/folder/6a8abdcd38a70c07f841fe70")
# Por tema: view = enlace público (view.genially.com/...) cuando exista; None = pendiente
# 7-dic-2026 · versión 2.0 (piel STARGATE), en la carpeta «Stargate 3.0»; la 1.0 está en «Stargate 3.0/V.1.0».
GENIALLYS = {
 1: {"nombre": "Fôrge · Contenido multimedia", "view": "https://view.genially.com/6b16dfd6a2e96948ee592c33"},
 2: {"nombre": "Ecos · El vídeo", "view": "https://view.genially.com/6b16dfd7a2e96948ee592df2"},
 3: {"nombre": "Sendara · Interactivos", "view": "https://view.genially.com/6b16dfd8082d617b9c5428c0"},
 4: {"nombre": "Reliae · M-learning", "view": "https://view.genially.com/6b16dfd9b6215bf7bdfd8be9"},
 5: {"nombre": "Umbral · Evaluación", "view": "https://view.genially.com/6b16dfda082d617b9c542baf"},
 6: {"nombre": "Ludo · ABJ", "view": "https://view.genially.com/6b1662bdc7217e69ec46efd8"},
 7: {"nombre": "Vínculo · Gamificación", "view": "https://view.genially.com/6b16d38490fe9e234ebe2977"},
 8: {"nombre": "Liminar · RA/RV", "view": "https://view.genially.com/6b16d385b7a4ebe8e8dad30c"},
}

# ---------- foro dinamizador (parsea el MD del proyecto) ----------
def foro_por_semana():
    """Devuelve {sem: texto_plano} con los placeholders de vídeo resueltos."""
    src = os.path.join(HERE, "..", "FORO_DINAMIZADOR_STARGARTE.md")
    out = {}
    try:
        txt = open(src, encoding="utf-8").read()
    except OSError:
        return out
    partes = re.split(r"### Semana (\d+) —", txt)
    for k in range(1, len(partes), 2):
        sem = int(partes[k])
        cuerpo = partes[k + 1]
        cuerpo = cuerpo.split("\n---")[0]
        # primera línea = resto del título
        lineas = cuerpo.strip().splitlines()
        cuerpo = "\n".join(lineas[1:]).strip()
        # placeholders de vídeo -> enlaces reales
        cuerpo = cuerpo.replace("{vídeo de bienvenida}", yt("sinopsis")["url"])
        cuerpo = cuerpo.replace("{vídeo}", yt("finale")["url"])
        cuerpo = cuerpo.replace("{plan de ataque}", yt("plan")["url"])   # 24-sep · la semana 15, con su vídeo
        # {tablero} -> el RANKING PÚBLICO del grupo (el foro dinámico sustituye el id solo; en la
        # copia estática, el profe pone el id de su PER). 🔴 13-sep · con `solo=1`: sin él, el enlace
        # llevaba a la página del método, que está tras la puerta del profesorado, y el alumnado que
        # lo pulsaba desde el foro se daba con «Material del profesorado».
        cuerpo = cuerpo.replace("{tablero}", "https://stargate.mistercuarter.es/registro.html?solo=1&per={id-del-PER}")
        # markdown ligero -> texto plano (negritas/cursivas fuera)
        cuerpo = re.sub(r"\*\*(.+?)\*\*", r"\1", cuerpo, flags=re.S)
        cuerpo = re.sub(r"\*(.+?)\*", r"\1", cuerpo, flags=re.S)
        out[sem] = cuerpo.strip()
    return out

# ---------- PRUEBA EN PARALELO · inicio de sesion con Google (11-sep-2026) ----------
# ID de cliente de OAuth (Google Cloud → Credenciales → ID de cliente de OAuth → Aplicacion web,
# con https://stargate.mistercuarter.es en «Origenes autorizados de JavaScript»).
# 🔴 NO es un secreto: viaja en el HTML de cualquier web que use «Iniciar sesion con Google». Lo que
# protege la puerta es que el servidor comprueba que el token se emitio PARA este id (el campo
# `aud`), no que el id sea privado.
# Vacio = la prueba esta APAGADA: la pagina lo dice y no carga nada de Google.
GOOGLE_CLIENT_ID = "631545413622-fpc6e9lteh6j9ikk79o2opdquh0a1art.apps.googleusercontent.com"

# ---------- tablero de reclutas (web app de Apps Script en mutecdgami) ----------
# URL del despliegue «Aplicación web» (termina en /exec). Vacío = tablero pendiente de conectar.
TABLERO_API = "https://script.google.com/macros/s/AKfycbxlrRGIBJPD9h8-6D46Y4IJ8Gb2fu9v4-6wYZjgPAom2W1QfLh14ltBZmXV2Sx3_nXvPg/exec"

# ---------- el grupo de demostración ----------
# 🔴 20-sep · Las pantallas de ejemplo (?demo=1: la Nave, la consola, el aula, las capturas de «Cómo se hace») leen un
# grupo DE VERDAD por la puerta pública. Su identificador estaba escrito a mano en seis sitios, apuntando a
# «demo-motor»… que ya no existe: el botón «Probar la Nave como estudiante» de la guía llevaba a un error, y las
# capturas no se podían regenerar. Un dato, un sitio. Si algún día se cambia el grupo de ejemplo, se cambia AQUÍ.
PER_DEMO = "demo-stargate"
# 🔴 20-sep · LA NAVE ESCUELA: el grupo donde el profesorado trastea (30 reclutas, el curso entero y un selector
# de semanas). Lo siembra `motor/sembrar_prueba.js --escuela`. Va aquí para que lo sepan la web y la presentación
# del equipo sin que nadie escriba el identificador dos veces.
PER_ESCUELA = "nave-escuela"

# ---------- 29-sep · LA ACADEMIA DE LA CERO: el curso del profesorado (academia.html) ----------
# 🔴 Norberto (29-sep): «un grupo solo para docentes, que se alistan como estudiantes… un recorrido asíncrono… de lo más grande
# a lo más concreto, con hitos autocorregibles… conexión directa contigo una vez al día» (la receta: CCD/RECETA_CURSO_DOCENTES.md,
# nacida en DPG1 como «El Camino del Mentor»). Y: «los profes se unirán a través de un enlace, así ya les obligamos a usar una
# cuenta de Google (avisa que los estudiantes nunca verán el mail…), así cuando cree un grupo nuevo, puedo ver ya la lista de
# profes registrados y marcar con tic para añadirlos». Decidido con él: «Academia de la Cero», título final «Comandante de la
# Cero», la actividad del alumnado es la imagen con IA (el relámpago L1), el ensayo es el que ya existe y la revisión es diaria.
# 🔴 El repo es PÚBLICO: aquí no hay destripes (ni qué fue de la Cero, ni quién es NEBULA, ni el pasado de Vaeon) y las
# respuestas de los cuestionarios quedan a la vista (se corrige en el navegador: vale para un curso de docentes).
# Tipos de hito: quiz (con `minimo` aciertos) · clasificar (componente, mecánica o dinámica) · auto (lo comprueba la plataforma:
# alta, reto:<id>, ruta:<misión>, repaso; y el ENSAYO, en este navegador: sim:consola, sim:clase, sim:estudiante, sim:rueda,
# sim:panel, dif:<semana>) · diseno (se da por hecho con todo relleno; Claude lo comenta). `botones`: [texto, enlace].
PER_ACADEMIA = "academia-cero"
ACADEMIA = {
  "grupo": PER_ACADEMIA,
  # 29-sep · Norberto: «ponme a mí como docente organizador» (el referente del grupo de la Academia, donde se alistan)
  "organiza": {"nombre": "Norberto Cuartero", "correo": "n.cuartero.10@gmail.com"},
  # 9-oct · a quien se cuela en la Academia sin ser docente (espera la bendición), el camino a SU clase: alistarse en ella y elegir
  # su comandante (Norberto: «prepara un mensaje sencillo que les lleve a alistarse a ese per y escojan ellos su comandante»)
  "clase_alumnado": {"nombre": "PER 16450", "enlace": "alistarse.html?per=per-16450&codigo=SYA87B"},
  # 30-sep · las cuentas del equipo que NO hacen la Academia (en la presentación, «quién ha subido a bordo» no las cuenta):
  # quien la organiza ya va aparte; esta es la cuenta de servicio del Mando
  "no_la_hacen": ["mutecdgami@gmail.com"],
  "codigo": "UT795T",   # el código de clase del grupo: lo escribe CCD/academia/academia_grupo.cjs --crear
  "titulo": "La Academia de la Cero",
  "sub": "El curso del profesorado de STARGATE: ocho paradas cortas, en el orden en que las vas a necesitar, cada una con su vídeo",
  # 🔴 30-sep · LA ACADEMIA, PLANETA A PLANETA (borradores/academia-planetas: Norberto eligió la B). Un prólogo a bordo de La Constancia y
  # una sesión por planeta: su tripulante y su historia en dos frases (sin destripes), el tema que representa, una o dos
  # piezas de la herramienta, UNA misión en la consola de ensayo que se corrige sola y lo real (en el grupo de la Academia).
  # Y las cinco preguntas de cada planeta van DENTRO de su minijuego (Norberto: «¡usa los minijuegos para preguntar!»): la
  # que se falla vuelve a salir; con todas acertadas, «Enhorabuena… seguir jugando o pasar al siguiente módulo».
  # Las preguntas: {p, o (la buena, la primera), ok, porque}. Son públicas (el curso del profesorado), NO el banco del alumnado.
  # juego: una máquina de la sala de Joran (conquista, evacuacion, laberinto, ruta-azul, descenso) o la Ruta («ruta:m5»…).
  # 🔴 5-oct · LA ACADEMIA, ÚTIL (Norberto: «ni los profes referentes han hecho el curso… necesito que la Academia sea un lugar
  # ÚTIL»). Ocho paradas en el orden en que un docente las necesita (las propuso él): la narrativa, antes del primer día, el
  # primer día, la primera semana, el progreso, tus estudiantes, cerrando el curso y los canjes. Una parada por planeta (los
  # fondos de siempre), con las palabras del máster y la de STARGATE entre paréntesis; cada explicación con su VÍDEO TUTORIAL
  # (tutoriales/grabar.cjs graba la web de verdad, con cursor y rótulos: assets/video/tutoriales/), una práctica corta en la
  # consola de ensayo que se corrige sola y el minijuego con sus preguntas como repaso OPCIONAL (`opcional`: no cierra la
  # parada). Todas las paradas abiertas desde el principio: quien solo quiere «el primer día», va directo.
  # 🔴 Ninguna cifra a mano: {{SEM_ARSENAL}}, {{ARSENAL}}, {{CAPITULOS}}… los rellena _build_site.py con los datos del motor.
  "estaciones": [
    {"id": "forge", "planeta": "Fôrge", "titulo": "La historia y tu panel", "tema": "Lo justo de la historia y dónde está cada cosa", "min": 4,
     "bg": "assets/img/fondos/p1_forge_llegada.webp", "suelo": "assets/img/fondos/p1_forge.webp", "carta": "assets/img/tarjetas/P1_bran_carta.webp",
     "hoy": "La historia en un minuto, quién es quién y tu panel (Mi nave).",
     "piezas": [
       {"h": "La historia, en un minuto", "pj": "nebula", "img": "assets/img/pres/ocho_mundos.webp",
        "p": "Una fuerza, <b>la Estática</b>, apaga mundos: la gente deja de crear y de compartir. Tu grupo viaja en la nave <b>La Constancia</b> para recuperar a la <b>Tripulación Cero</b>. <b>Cada tema del máster es un planeta</b>: 8 temas, 8 planetas.",
        "pasos": ["<b>Tus estudiantes</b> son los reclutas (Reclutas) y van en tu escuadrón.", "<b>Tú</b> eres su Comandante, con tu nombre y el retrato que elijas.",
                  "El <b>Capitán</b> y <b>NEBULA</b> son personajes de los vídeos. NEBULA, además, contesta las dudas de tus estudiantes en su web.",
                  "No tienes que contarla tú: <b>cada sesión trae su vídeo</b> y el mensaje del foro ya va escrito."],
        "botones": [["Ver la sinopsis (opcional, 3 minutos)", "https://youtu.be/5CqyMqs8zE8"]]},
       {"h": "Tu panel (Mi nave)", "pj": "capitan:senala", "video": "tu-panel",
        "p": "Todo lo tuyo está en <b>Mi nave</b>, en el menú de arriba.",
        "pasos": ["<b>La portada</b> (Puente): la semana de tu grupo y «Empezar la clase».", "<b>Estudiantes</b> (Reclutas): quién está, sus retos y lo que espera tu visto bueno.",
                  "<b>Retos</b> y <b>Calendario</b>: qué toca cada semana.", "¿Te pierdes? <b>En claro</b> (arriba, en <b>Ayuda ▾ → Guías</b>) lo cuenta todo sin la historia."]},
     ],
     "hitos": [
       {"id": "panel-ensayo", "tipo": "auto", "comprobar": "ens:puente", "titulo": "Date una vuelta por tu panel de ensayo",
        "como": "La <b>consola de ensayo</b> es tu panel con un grupo de mentira de 30 estudiantes. Ábrela y mira la portada: aquí nada se rompe.", "boton": "sim:consola"},
     ],
     "juego": {"maquina": "conquista", "n": "La conquista de Fôrge"},
     "preguntas": [
       {"p": "En la historia, ¿qué es cada tema del máster?", "o": ["Un planeta", "Un tripulante", "Una insignia"], "ok": 0, "porque": "8 temas, 8 planetas: en cada uno se recupera a un tripulante."},
       {"p": "¿Quiénes son los reclutas?", "o": ["Tus estudiantes", "Los personajes de los vídeos", "El equipo docente"], "ok": 0, "porque": "Cada estudiante es un recluta, con su alias, su avatar y tu escuadrón."},
       {"p": "¿Quién eres tú en la historia?", "o": ["El Comandante de tu escuadrón", "El Capitán de la Nave", "NEBULA"], "ok": 0, "porque": "El Capitán y NEBULA son personajes; tú eres el Comandante, con tu nombre."},
       {"p": "¿Tienes que contar la historia en clase?", "o": ["No: cada sesión trae su vídeo", "Sí, al empezar cada sesión", "Solo el primer día"], "ok": 0, "porque": "La historia llega sola: vídeos, foro y retos."},
       {"p": "¿Dónde está todo lo tuyo?", "o": ["En Mi nave, en el menú de arriba", "En la guía", "En el foro de la UNIR"], "ok": 0, "porque": "Mi nave es tu panel: tu grupo, la sesión y tus estudiantes."},
     ]},
    {"id": "ecos", "planeta": "Ecos", "titulo": "Antes del primer día", "tema": "Lo que puedes dejar preparado (todo es opcional)", "min": 4,
     "bg": "assets/img/fondos/p2_ecos_llegada.webp", "suelo": "assets/img/fondos/p2_ecos.webp",
     "hoy": "Tus diapositivas, tu Genially y la invitación de tu grupo.",
     "piezas": [
       {"h": "Tus diapositivas y tu Genially", "pj": "capitan:tablet", "video": "antes-de-la-primera-sesion",
        "p": "La sesión de cada semana <b>ya viene montada</b>. Si quieres, la ajustas:",
        "pasos": ["<b>La rueda</b>, junto a «Empezar la clase»: desmarca las diapositivas que no quieras proyectar.",
                  "<b>Tu panel de control → Cambiar el enlace</b>: pega tu Genially y tus estudiantes abrirán el tuyo.",
                  "Usa <b>tu copia</b> de la plantilla (en Genially, Duplicar), nunca la plantilla común."],
        "botones": [["Los fondos de cada planeta (Drive del equipo)", "https://drive.google.com/drive/folders/1Dp0il1ZQq8Cw8St0Pue_cwlabLAot6e7"]]},
       {"h": "La invitación de tu grupo", "pj": "nebula", "video": "copiar-invitacion",
        "p": "<b>Un solo enlace</b> para todos tus estudiantes, en clase o en casa.",
        "pasos": ["Mi nave → <b>Copiar invitación</b> (en la portada las tres primeras semanas; después, en Estudiantes).",
                  "Si quieres adelantarte, pégala en el foro de la plataforma de UNIR. Si no, el primer día el código sale en grande.",
                  "Tú entra siempre con la cuenta de Google con la que estás en el equipo."]},
     ],
     "hitos": [
       {"id": "liminar-tuya", "tipo": "auto", "comprobar": "sim:rueda+sim:panel", "titulo": "Quita una diapositiva y pon tu Genially",
        "como": "En la consola de ensayo: la <b>rueda</b> junto a «Empezar la clase» (desmarca al menos una) y <b>Tu panel de control → Cambiar el enlace</b> (pega cualquier enlace de Genially y guarda).", "boton": "sim:consola"},
     ],
     "juego": {"maquina": "evacuacion", "n": "La Evacuación"},
     "preguntas": [
       {"p": "¿Qué te toca antes de clase?", "o": ["En principio, nada: está todo montado", "Escribir el guion de la clase", "Montar las diapositivas de la semana"], "ok": 0, "porque": "La sesión, su vídeo y el mensaje del foro ya están. Lo que viene genial: echar un vistazo a la sesión de la semana, enlazar tu Genially si quieres y escoger qué diapositivas mostrar."},
       {"p": "Quieres quitar una diapositiva. ¿Qué pulsas?", "o": ["La rueda, junto a «Empezar la clase»", "Mando manual", "Calendario"], "ok": 0, "porque": "La rueda enseña cada diapositiva con su miniatura."},
       {"p": "¿Dónde pones tu propio Genially?", "o": ["Tu panel de control → Cambiar el enlace", "En el foro, cada semana", "Se lo mandas a tus estudiantes"], "ok": 0, "porque": "Desde ahí, tus estudiantes abren el tuyo."},
       {"p": "¿Cuántos enlaces de invitación hay para tus estudiantes?", "o": ["Uno, para todos, en clase o en casa", "Uno por estudiante", "Uno por semana"], "ok": 0, "porque": "Copiar invitación: un solo enlace con el código dentro."},
       {"p": "¿Sobre qué trabajas para cambiar el Genially?", "o": ["Sobre tu copia de la plantilla", "Sobre la plantilla común", "Sobre el de otro docente"], "ok": 0, "porque": "La plantilla es de todos: en Genially, Duplicar."},
     ]},
    {"id": "sendara", "planeta": "Sendara", "titulo": "El primer día", "tema": "Lanzar la sesión y que tus estudiantes se unan", "min": 4,
     "bg": "assets/img/fondos/p3_sendara_llegada.webp", "suelo": "assets/img/fondos/p3_sendara.webp",
     "hoy": "Cómo se lanza la sesión y cómo se unen tus estudiantes.",
     "piezas": [
       {"h": "Lanza la sesión", "pj": "capitan:senala", "video": "empezar-la-clase",
        "p": "<b>«Empezar la clase»</b> abre la sesión de la semana, lista para proyectar. Pasas con las flechas ← →.",
        "pasos": ["<b>Apertura</b>: la pregunta del día, el mensaje y el vídeo.", "<b>Despegue</b>: tu Genially, con la teoría de siempre.",
                  "<b>Cierre</b>: los retos de la semana y el ticket de salida.", "La primera semana trae, además, <b>«La presentación»</b> de la asignatura (junto a «Empezar la clase»).",
                  "En tu panel, <b>«Tu clase en tres pasos»</b> te dice lo mínimo de esa semana. A los <b>{{CIERRE_MIN}} minutos</b>, cierra: lo que falte, para saber más.",
                  "Al azar, pregunta, votación, premios y tiempo: en la pestaña <b>«Herramientas»</b> del borde derecho. Se saca y se esconde, y la diapositiva crece. Lo demás, en <b>«Más»</b> (los tres puntos).",
                  "Al presentar, la barra de abajo se esconde: vuelve con el ratón en el borde o con la tecla <b>B</b>."],
        "botones": [["Tu clase en tres pasos", "en-claro.html#tres-pasos"], ["La pestaña y «Más»", "en-claro.html#panel-lateral"]]},
       {"h": "Cómo se unen tus estudiantes", "pj": "nebula", "video": "alumno-unirse",
        "p": "Se apuntan solos, una vez, con <b>su cuenta de Google</b>.",
        "pasos": ["En la diapositiva <b>«Únete a la clase»</b> sale el código en grande.", "Entran en stargate.mistercuarter.es con Google y escriben el código (o abren tu invitación).",
                  "Eligen alias, avatar y <b>Comandante</b>: al elegirte, entran en tu escuadrón.", "Si alguien entra con otra cuenta, que pulse «Entrar con otra cuenta»."]},
     ],
     "hitos": [
       {"id": "sim-clase", "tipo": "auto", "comprobar": "sim:clase", "titulo": "Pasa una sesión entera",
        "como": "Abre la <b>sesión de ensayo</b> y pásala con la flecha → hasta la última diapositiva. <b>Ábrela en este mismo navegador.</b>", "boton": "sim:clase"},
     ],
     "juego": {"maquina": "laberinto", "n": "El Laberinto de La Constancia"},
     "preguntas": [
       {"p": "¿Qué pulsas para proyectar la sesión?", "o": ["«Empezar la clase», en tu panel", "La guía", "El foro"], "ok": 0, "porque": "Abre la sesión de la semana, lista para proyectar."},
       {"p": "¿Dónde ven tus estudiantes el código el primer día?", "o": ["En la diapositiva «Únete a la clase»", "En su correo", "Se lo dictas tú"], "ok": 0, "porque": "Sale en grande en la sesión de las semanas 1 y 2."},
       {"p": "¿Con qué entran tus estudiantes?", "o": ["Con su cuenta de Google", "Con un PIN", "Con su correo de la UNIR y una contraseña nueva"], "ok": 0, "porque": "Cualquier cuenta de Google, siempre la misma."},
       {"p": "¿Cómo entra un estudiante en tu escuadrón?", "o": ["Eligiéndote como Comandante al apuntarse", "Lo añades tú, uno a uno", "Por sorteo"], "ok": 0, "porque": "Quien elige Comandante, hereda su escuadrón."},
       {"p": "¿Qué hay en el cierre de cada sesión?", "o": ["Los retos de la semana y el ticket de salida", "La teoría", "El examen"], "ok": 0, "porque": "El cierre lanza los retos y recoge el ticket."},
     ]},
    {"id": "reliae", "planeta": "Reliae", "titulo": "La primera semana", "tema": "Los retos, el portfolio, el ticket y el foro", "min": 5,
     "bg": "assets/img/fondos/p4_reliae_llegada.webp", "suelo": "assets/img/fondos/p4_reliae.webp",
     "hoy": "Los primeros retos, el portfolio, el ticket de salida y el mensaje del foro.",
     "piezas": [
       {"h": "Los retos de cada tema", "pj": "nebula", "video": "alumno-registrar-reto",
        "p": "Cada tema trae <b>dos retos prácticos</b>: uno <b>en clase</b> (relámpago) y otro <b>en casa</b> (reto principal), que deja una entrada en su portfolio.",
        "pasos": ["Lo registra el estudiante en su web: <b>Retos</b> → el reto → el enlace de lo que ha hecho → <b>«Lo he hecho»</b>.",
                  "Casi todos piden un enlace: sin él no se registran.", "<b>Los retos no puntúan</b>: la nota es la de siempre.",
                  "¿Tu grupo es <b>PUA</b>? Hay un reto por semana, cada uno adelanta un trozo de una actividad, y al empezar su web los enseña <b>de uno en uno</b>."],
        "botones": [["Qué ven en un PUA", "en-claro.html#pua-empieza"]]},
       {"h": "El portfolio, a un clic", "pj": "capitan:tablet", "video": "alumno-bitacora",
        "p": "El portfolio (en STARGATE, la <b>Bitácora</b>) es el <b>{{PESO_EP}} % de cada actividad</b>. Tus estudiantes lo enlazan en su web y tú lo ves en su ficha.",
        "pasos": ["En su web: <b>«Añadir mi Bitácora»</b> y pegan la dirección pública.", "Si aún no lo tienen, al lado está la plantilla.",
                  "¿Dudan de qué poner? Pásales <b>un ejemplo terminado</b>, página a página."],
        "botones": [["La Bitácora, con un ejemplo", "bitacora.html"]]},
       {"h": "El ticket de salida y el foro", "pj": "capitan:senala", "video": "ticket-y-foro",
        "p": "Al acabar cada tema, el <b>ticket de salida</b>: sin nombre, algo positivo que se llevan y algo a mejorar (una duda, un problema, una sugerencia). Va al final de la sesión; quien no esté, lo ve en su web.",
        "pasos": ["Tú ves los resultados en tu panel → <b>Tickets de salida</b>.", "El <b>mensaje del foro</b> de cada semana ya va escrito: a tus estudiantes les sale solo en su web y, si quieres, lo copias al foro de la UNIR."]},
     ],
     "hitos": [
       {"id": "web-estudiante", "tipo": "auto", "comprobar": "sim:estudiante", "titulo": "Mira la web de tus estudiantes",
        "como": "Ábrela en el <b>simulador</b>: la web de un estudiante de mentira, con sus retos. Pasa por la pestaña <b>Retos</b>.", "boton": "sim:estudiante"},
     ],
     "juego": {"maquina": "ruta-azul", "n": "Ruta azul"},
     "preguntas": [
       {"p": "¿Cuántos retos trae cada tema?", "o": ["Dos: uno en clase y otro en casa", "Uno", "Cinco"], "ok": 0, "porque": "El relámpago, en clase; el principal, en casa."},
       {"p": "¿Quién registra un reto?", "o": ["El estudiante, en su web, con su enlace", "Tú, uno a uno", "Se registran solos"], "ok": 0, "porque": "Retos → el reto → el enlace → «Lo he hecho»."},
       {"p": "¿Los retos puntúan?", "o": ["No: la nota es la de siempre", "Sí, un 20 %", "Solo los de casa"], "ok": 0, "porque": "Lo que cuenta sigue en la plataforma de la UNIR."},
       {"p": "¿Es anónimo el ticket de salida?", "o": ["Sí: sin nombre. Con seudónimo solo si lo aceptan para la investigación", "No: lleva su nombre", "Solo lo ve el equipo de la UNIR"], "ok": 0, "porque": "Nadie del profesorado ve quién dijo qué: por eso dicen lo que piensan de verdad. La investigación es voluntaria y aparte."},
       {"p": "¿Tienes que escribir el mensaje del foro?", "o": ["No: ya va escrito y les sale en su web", "Sí, cada semana", "Solo el primer día"], "ok": 0, "porque": "Copiarlo al foro de la UNIR es opcional."},
     ]},
    {"id": "umbral", "planeta": "Umbral", "titulo": "El progreso", "tema": "Qué se abre cada semana, las novedades y el soporte", "min": 3,
     "bg": "assets/img/fondos/p5_umbral_llegada.webp", "suelo": "assets/img/fondos/p5_umbral.webp",
     "hoy": "Cómo crece STARGATE semana a semana y a quién preguntar.",
     "piezas": [
       {"h": "Cada semana se abre algo", "pj": "nebula", "video": "semanas",
        "p": "Para no agobiar, la web de tus estudiantes <b>se abre poco a poco</b>. NEBULA les presenta cada novedad:",
        "pasos": ["{{CAPITULOS}}"]},
       {"h": "Las novedades y el soporte", "pj": "capitan:tablet", "img": "assets/img/pres/guia/buzon.webp",
        "p": "El botón <b>«¿Dudas? ¿Algo falla?»</b>, en cualquier pantalla, a cualquier hora:",
        "pasos": ["Si es un <b>error de la web</b>, queda arreglado en menos de 24 horas.", "Si es una <b>duda</b>, te contestamos en menos de 24 horas.",
                  "Si hay que <b>consultarlo</b> con el coordinador, queda «en marcha» y te avisamos al resolverlo.", "¿Te bloquea la sesión? Marca <b>«Me está bloqueando la clase ahora mismo»</b>: pasa delante de todo."],
        "botones": [["STARGATE en claro", "en-claro.html"]]},
     ],
     "hitos": [
       {"id": "ver-calendario", "tipo": "auto", "comprobar": "tab:calendario", "titulo": "Mira el calendario de tu grupo",
        "como": "En la consola de ensayo, <b>Calendario</b>: las semanas del curso, qué tema toca y qué se lanza cada semana.", "boton": "ensayo:calendario"},
     ],
     "juego": {"maquina": "descenso", "n": "El Descenso"},
     "preguntas": [
       {"p": "¿Por qué la web de tus estudiantes se abre poco a poco?", "o": ["Para no agobiar el primer día", "Porque no está terminada", "Para castigar a quien llega tarde"], "ok": 0, "porque": "Cada semana, una pieza nueva, y NEBULA la presenta."},
       {"p": "¿Cuándo se abre la tienda (Mercado)?", "o": ["En la semana {{SEM_MERCADO}}", "El primer día", "Al final del curso"], "ok": 0, "porque": "Desde la semana {{SEM_MERCADO}} gastan sus créditos."},
       {"p": "Encuentras un error en la web. ¿Qué pasa?", "o": ["Se arregla solo en menos de 24 horas", "Hay que esperar al curso que viene", "Lo arreglas tú"], "ok": 0, "porque": "Escribe al buzón: los errores de la web se arreglan en menos de 24 horas."},
       {"p": "¿Cuándo marcas «Me está bloqueando la clase»?", "o": ["Solo si algo te impide dar la sesión en ese momento", "Siempre", "Nunca"], "ok": 0, "porque": "Para una duda, sin marcar."},
       {"p": "¿Dónde está todo explicado sin la historia?", "o": ["En «En claro» (Ayuda ▾ → Guías)", "En los vídeos", "En el foro"], "ok": 0, "porque": "En claro: lo esencial, para entenderlo en dos minutos."},
     ]},
    {"id": "ludo", "planeta": "Ludo", "titulo": "Tus estudiantes", "tema": "Qué ven, y cómo validar o quitar un reto", "min": 4,
     "bg": "assets/img/fondos/p6_ludo_llegada.webp", "suelo": "assets/img/fondos/p6_ludo.webp",
     "hoy": "La web de tus estudiantes y lo que puedes hacer desde su ficha.",
     "piezas": [
       {"h": "Lo que ven tus estudiantes", "pj": "nebula", "video": "alumno-su-web",
        "p": "Su web (Nave del recluta): su ficha, sus <b>retos</b>, lo que han ganado, la tienda y la clasificación.",
        "pasos": ["Ganan <b>XP</b> (su nivel, nunca baja) y <b>créditos</b> (su moneda).", "Cuando tienen una duda, preguntan a <b>NEBULA</b> en su web: contesta al momento o la pasa al buzón.",
                  "Si alguien lleva <b>una semana sin entrar</b>, NEBULA le escribe sola (dos veces como mucho; en vacaciones, no). Tú no tienes que hacer nada.",
                  "Quien se apunta <b>con el curso en marcha</b> ve al entrar {{N_VIA}} retos elegidos y un capítulo de NEBULA al día, no todo lo atrasado. No le pidas que se ponga al día."],
        "botones": [["Si alguien llega tarde", "en-claro.html#llega-tarde"], ["El examen, en los retos", "en-claro.html#examen-retos"]]},
       {"h": "Validar o quitar un reto", "pj": "capitan:tablet", "video": "validar-quitar-reto",
        "p": "En <b>Estudiantes</b> (Reclutas), pulsa su fila y, en su ficha, el reto.",
        "pasos": ["<b>Validar</b>: si lo hizo y no lo registró.", "<b>Anular</b>, con un porqué que le llega: si no hay evidencia. Se le descuenta lo que le dio.",
                  "Hace falta <b>«Mando manual»</b>, arriba en tu panel.", "Desde su ficha también le mandas un <b>mensaje</b> a su web."]},
     ],
     "hitos": [
       {"id": "sendara-validar", "tipo": "auto", "comprobar": "ens:validar+ens:anular", "titulo": "Valida un reto y anula otro",
        "como": "En la consola de ensayo, abre la ficha de alguien y <b>valida</b> un reto que no tenga; en otra ficha, <b>anula</b> uno con su porqué.", "boton": "sim:consola"},
     ],
     "juego": {"maquina": "ruta:m5", "n": "La Ruta de la Estática, rumbo a Ludo"},
     "preguntas": [
       {"p": "¿Qué son los XP?", "o": ["Su nivel: suben y nunca bajan", "Su nota", "Su moneda"], "ok": 0, "porque": "La moneda son los créditos; la nota no la tocan."},
       {"p": "Un estudiante hizo un reto en clase y no lo registró. ¿Qué haces?", "o": ["Lo validas desde su ficha", "Nada", "Se lo registras tú desde su cuenta"], "ok": 0, "porque": "Estudiantes → su fila → el reto → Validar."},
       {"p": "Un reto registrado no tiene evidencia. ¿Qué haces?", "o": ["Lo anulas con un porqué que le llega", "Lo borras de la base de datos", "Nada"], "ok": 0, "porque": "Se le descuenta lo que le dio y puede volver a registrarlo bien."},
       {"p": "¿Qué hace falta para validar o anular?", "o": ["Tener puesto «Mando manual»", "Pedírselo a la UNIR", "Esperar al final del curso"], "ok": 0, "porque": "Arriba en tu panel: Piloto automático o Mando manual."},
       {"p": "¿A quién preguntan primero tus estudiantes?", "o": ["A NEBULA, en su web", "A ti, por correo", "Al foro"], "ok": 0, "porque": "Contesta al momento; si no lo sabe, lo pasa al buzón."},
     ]},
    {"id": "vinculo", "planeta": "Vínculo", "titulo": "Cerrando el curso", "tema": "Los últimos días: retos, sorteo y examen", "min": 3,
     "bg": "assets/img/fondos/p7_vinculo_llegada.webp", "suelo": "assets/img/fondos/p7_vinculo.webp",
     "hoy": "Qué pasa en las últimas semanas, y cuándo.",
     "piezas": [
       {"h": "Las últimas semanas", "pj": "nebula", "img": "assets/img/sesion/cierre.jpg",
        "p": "El curso dura <b>{{SEM_TOTAL}} semanas</b>, y la siguiente es la del canje:",
        "pasos": ["<b>Semana {{SEM_TOTAL}}</b>: repaso y simulacro del examen. Es la <b>última semana para registrar retos</b>.",
                  "<b>Semana {{SEM_CANJE}}</b> (canje): ya no hay retos nuevos; gastan lo que han ganado.",
                  "<b>El Gran Sorteo</b> (dos licencias de Genially de un año) se resuelve en la <b>semana {{SEM_CANJE}}</b>: al entrar en su web ven el resultado.",
                  "Después, el grupo se archiva: tus estudiantes conservan lo que ganaron y no se borra nada."]},
       {"h": "El sorteo, en tu panel", "pj": "capitan:tablet", "video": "sorteo",
        "p": "Cada participación es una papeleta: la compran en la tienda o se la regalas tú. En tu panel ves quién participa.",
        "pasos": ["Mi nave → <b>Sorteos</b> (con «Mando manual»).", "No tienes que hacer nada el día del sorteo: se resuelve solo."]},
     ],
     "hitos": [
       {"id": "ver-sorteo", "tipo": "auto", "comprobar": "tab:sorteos", "titulo": "Mira el sorteo de tu grupo de ensayo",
        "como": "En la consola de ensayo, <b>Sorteos</b>: quién participa y cuándo se resuelve.", "boton": "ensayo:sorteos"},
     ],
     "juego": {"maquina": "ruta:m6", "n": "La Ruta de la Estática, rumbo a Vínculo"},
     "preguntas": [
       {"p": "¿Cuál es la última semana para registrar retos?", "o": ["La {{SEM_TOTAL}}", "La {{SEM_CANJE}}", "La 1"], "ok": 0, "porque": "En la {{SEM_CANJE}} solo se canjea."},
       {"p": "¿Qué pasa en la semana del canje?", "o": ["No hay retos nuevos: gastan lo ganado", "Empieza otro tema", "Se borra todo"], "ok": 0, "porque": "Es la semana de propina para canjear."},
       {"p": "¿Cuándo se resuelve el Gran Sorteo?", "o": ["En la semana {{SEM_CANJE}}", "Cada semana", "El primer día"], "ok": 0, "porque": "Ese día, al entrar en su web, ven el resultado."},
       {"p": "¿Tienes que hacer algo el día del sorteo?", "o": ["No: se resuelve solo", "Sí, sacar las papeletas", "Avisar por correo a cada estudiante"], "ok": 0, "porque": "Solo mirar quién ha ganado, si quieres."},
       {"p": "Al archivar el grupo, ¿qué pasa con lo que ganaron?", "o": ["Lo conservan: no se borra nada", "Se borra", "Pasa al curso siguiente"], "ok": 0, "porque": "Su web sigue con todo lo que ganaron."},
     ]},
    {"id": "liminar", "planeta": "Liminar", "titulo": "Los canjes: subir nota", "tema": "Lo único del juego que toca la nota", "min": 3,
     "bg": "assets/img/fondos/p8_liminar_llegada.webp", "suelo": "assets/img/fondos/p8_liminar.webp",
     "hoy": "Las subidas de nota (Arsenal), cuándo se piden y cómo las apruebas.",
     "piezas": [
       {"h": "Subir nota con sus créditos", "pj": "nebula", "img": "assets/img/pres/guia/mercado.webp",
        "p": "Son los mismos créditos de la tienda: <b>antes de gastarlos en otra cosa, su web les avisa</b>. Desde la <b>semana {{SEM_ARSENAL}}</b>, con <b>{{PLANETAS_NOTA}} temas completos</b>, pueden pedir en la tienda (en STARGATE, el <b>Arsenal de batalla</b>), una vez cada opción:",
        "pasos": ["{{ARSENAL}}"]},
       {"h": "Tú decides: la Cola de nota", "pj": "capitan:tablet", "video": "cola-de-nota",
        "p": "Ninguna nota cambia sola. Lo que piden te espera en <b>Estudiantes → Cola de nota</b> (solo aparece cuando hay algo).",
        "pasos": ["<b>Conceder</b>: luego pones tú la nota donde corresponda.", "<b>Denegar y devolver</b>: recupera sus créditos.",
                  "Si ya tiene la nota máxima de la evaluación continua, subir no le da nada."]},
     ],
     "hitos": [
       {"id": "umbral-cola", "tipo": "auto", "comprobar": "ens:cola", "titulo": "Resuelve la Cola de nota",
        "como": "En la consola de ensayo, <b>Estudiantes → Cola de nota</b>: hay dos subidas de nota esperando. Concede una o deniégala.", "boton": "ensayo:canjes"},
     ],
     "juego": {"maquina": "ruta:m7", "n": "La Ruta de la Estática, rumbo a Liminar"},
     "preguntas": [
       {"p": "¿Desde qué semana pueden pedir subir nota?", "o": ["La {{SEM_ARSENAL}}", "La 1", "La {{SEM_MERCADO}}"], "ok": 0, "porque": "Y con {{PLANETAS_NOTA}} temas completos."},
       {"p": "¿Cuántas veces pueden pedir cada opción?", "o": ["Una", "Las que quieran", "Una por tema"], "ok": 0, "porque": "Una vez cada opción."},
       {"p": "¿Se aplica sola una subida de nota?", "o": ["No: espera tu visto bueno en la Cola de nota", "Sí, al instante", "Se aplica a fin de curso"], "ok": 0, "porque": "Ninguna nota cambia sin ti."},
       {"p": "Deniegas una petición. ¿Qué pasa con sus créditos?", "o": ["Se le devuelven", "Se pierden", "Se los quedas tú"], "ok": 0, "porque": "Denegar y devolver."},
       {"p": "Ya tiene la nota máxima de la continua. ¿Le sirve subir nota?", "o": ["No: no le da nada", "Sí, pasa de 10", "Se guarda para otro curso"], "ok": 0, "porque": "Que lo compruebe antes de gastar."},
     ]},
  ],
  "final": {"titulo": "Comandante de La Constancia", "texto": "Has hecho las ocho paradas: la historia, el primer día, la primera semana, tus estudiantes y el cierre. Lo demás ya está montado. Si te surge algo, el botón «¿Dudas? ¿Algo falla?» y, sin la historia, «En claro»."},
}

# ---------- cromos: el álbum del «Sobre de cromos» ----------
# FUENTE ÚNICA del álbum. De aquí salen (a) el catálogo que pinta la Nave del Recluta
# (window.SG_CROMOS) y (b) el bloque «var CROMOS» del Apps Script, que _build_site.py
# reescribe solo entre los marcadores CROMOS-INICIO / CROMOS-FIN. Nunca copiar a mano.
# serie: (clave, título, subtítulo del álbum)
CROMO_SERIES = [
 ("I",   "Serie I · La Tripulación Cero", "Los ocho que se quedaron"),
 ("II",  "Serie II · Los Ecos",           "Las personas a las que la Cero les cambió la vida"),
 ("III", "Serie III · La Nave",           "Quienes te acompañan… y tú"),
 ("IV",  "Serie IV · La Sombra",          "El silencio, y quien acabó sirviéndolo"),
 ("V",   "Serie V · La caída de Vaeon",   "Cómo un buen hombre acabó siendo el enemigo"),
]
# Insignia por completar una SERIE entera (§12.5). El álbum completo (26 cartas) no es
# meta realista; una serie sí. Van en un campo aparte del tablero (insignias_album), NUNCA entre las
# 24 de la misión: ese contador se pinta como «n/24» en cuatro sitios y dejaría de ser cierto.
SERIES_ALBUM = [
 ("A1_tripulacion", "I",   "La Tripulación Cero al completo"),
 ("A2_ecos",        "II",  "Los Ecos al completo"),
 ("A3_nave",        "III", "La Nave al completo"),
 ("A4_sombra",      "IV",  "La Sombra al completo"),
 # 🔴 12-sep · EL ARCO DE VAEON. Petición de Norberto: «la historia cronológica de Vaeon, desde su
 # infancia, su evolución hasta convertirse en el malo malvado; ver cómo se va corrompiendo en cada
 # carta». Seis, no diez: con veinte cromos ya cuesta completar el álbum y veinte más lo harían
 # imposible. Y seis bastan para que la corrupción se LEA de un vistazo en la rejilla.
 # Resuelve además un agujero de la narrativa: hasta ahora Vaeon aparecía de golpe en la semana 9
 # sin que nadie supiera de dónde salía. Ahora su caída se cuenta sin un vídeo más.
 ("A5_caida",       "V",   "La caída de Vaeon al completo"),
]
# [clave, nombre en el álbum, serie, rareza, peso] · los pesos suman 100
CROMOS = [
 ("P1_bran",        "Bran Okafor",                    "I",     "común",        5),
 ("P2_tomas",       "Tomás Reyer",                    "I",     "común",        5),
 ("P3_sylla",       "Sylla Bren",                     "I",     "común",        5),
 ("P4_amara",       "Amara Sol",                      "I",     "común",        5),
 ("P5_vera",        "Vera Khal",                      "I",     "común",        5),
 ("P6_joran",       "Joran Pike",                     "I",     "común",        5),
 ("P7_mara",        "Mara Voss",                      "I",     "común",        5),
 ("P8_noa",         "Noa Lieth",                      "I",     "común",        5),
 ("L1_lena",        "Lena Reyer",                     "II",    "rara",         3),
 ("L2_kel",         "Kel Bren",                       "II",    "rara",         3),
 ("L3_copistas",    "Los Copistas de Fôrge",          "II",    "rara",         3),
 ("L4_ilan",        "Ilan Kesh",                      "II",    "rara",         3),
 ("L5_ruta_azul",   "Los Niños de la Ruta Azul",      "II",    "rara",         3),
 ("L6_oren",        "Oren Vash",                      "II",    "rara",         3),
 ("E1_nebula",      "NEBULA",                         "III",   "rara",         5),
 ("E2_capitan",     "El Capitán",                     "III",   "rara",         5),
 ("N1_recluta",     "El Recluta",                     "III",   "épica",        3),
 ("S2_estatica",    "La Estática",                    "IV",    "épica",        4),
 ("E3_vaeon",       "General Vaeon",                  "IV",    "LEGENDARIA",   2),
 ("S1_ander",       "Ander Vaeon",                    "IV",    "LEGENDARIA",   1),
 ("V1_nino",        "Ander, el niño que preguntaba",  "V",     "común",        6),
 ("V2_aprendiz",    "Ander, el aprendiz",             "V",     "común",        5),
 ("V3_archivista",  "Ander, Archivista Mayor",        "V",     "rara",         4),
 ("V4_noche",       "La noche de la Estática",        "V",     "rara",         3),
 ("V5_relectura",   "La relectura",                   "V",     "épica",        3),
 ("V6_sello",       "El primer sello",                "V",     "LEGENDARIA",   1),
]
assert sum(c[4] for c in CROMOS) == 100, "los pesos de CROMOS deben sumar 100"

# 19-dic · LA RAREZA DE CADA CARTA, ESCRITA DESDE EL CATÁLOGO (mensaje VgEoqPlJ4eoT9g0muqbC: una recluta no sabía si el Archivista
# Mayor era rara, épica o legendaria porque los textos solo nombraban las series I-IV). Un dato, un sitio: las frases del sobre, la
# guía, la biblia y el álbum salen de CROMOS; nada de repetir a mano qué carta es de qué rareza.
def rarezas_cromos_texto(html=False):
    """«Comunes: …; raras: …; épicas: …; LEGENDARIAS: …» con el nombre de cada carta, tal como sale en el álbum."""
    negrita = (lambda t: "<b>%s</b>" % t) if html else (lambda t: t)
    partes = []
    for r, plural in (("común", "Comunes"), ("rara", "Raras"), ("épica", "Épicas"), ("LEGENDARIA", "LEGENDARIAS")):
        cs = [c for c in CROMOS if c[3] == r]
        if not cs:
            continue
        nombres = ", ".join(c[1] + (" (%d de cada 100 sobres)" % c[4] if r == "LEGENDARIA" else "") for c in cs)
        partes.append("%s (%d): %s" % (negrita(plural), len(cs), nombres))
    return "; ".join(partes) + "."

# ---------- vestuario: skins del personaje + héroes coleccionables (v3.16) ----------
# DOS COSAS DISTINTAS, y conviene no mezclarlas:
#   · SKINS. Tu personaje tiene 5 versiones de arte (RANGOS) que se desbloquean POR NIVEL. Antes se
#     imponían al subir; ahora se ELIGEN. No hacen falta imágenes nuevas: son las de siempre.
#   · HÉROES. Figuras únicas de la Rebelión que salen AL AZAR de la recompensa «Héroe de la
#     Rebelión». Se acumulan y también se eligen. Uno por imagen: ni ella/él ni evoluciones — por eso
#     un catálogo grande es asumible.
# El fichero vive en assets/img/heroes/<clave>.jpg.
# [clave, nombre, rareza, peso] · los pesos suman 100
HEROES = [
 # 30 figuras de la Rebelión. Salen AL AZAR al canjear «Héroe de la Rebelión» y se acumulan: los que
 # no tienes se ven en sombra, y la sombra es la del héroe de verdad — por eso reconoces el contorno
 # cuando por fin te toca. Van en parejas él/ella para que nadie se quede sin alguien en quien verse.
 # 🔴 Los pesos suman 100 (lo comprueba el assert de abajo): son la probabilidad de cada uno.
 #   14 raras × 4 = 56 · 12 épicas × 3 = 36 · 4 LEGENDARIAS × 2 = 8
 ("H01_custodio",    "Custodio de Fôrge",                "épica",       3),
 ("H02_custodia",    "Custodia de Fôrge",                "épica",       3),
 ("H03_xeno",        "Xeno de Liminar",                  "rara",        4),
 ("H04_xena",        "Xena de Liminar",                  "rara",        4),
 ("H05_eco",         "Eco de la Cero",                   "épica",       3),
 ("H06_eca",         "Eca de la Cero",                   "épica",       3),
 ("H07_tejedor",     "Tejedor de Sendara",               "rara",        4),
 ("H08_tejedora",    "Tejedora de Sendara",              "rara",        4),
 ("H09_pregonero",   "El Pregonero de Ecos",             "rara",        4),
 ("H10_pregonera",   "La Pregonera de Ecos",             "rara",        4),
 ("H11_emisario",    "El Emisario de Reliae",            "rara",        4),
 ("H12_emisaria",    "La Emisaria de Reliae",            "rara",        4),
 ("H13_agrimensor",  "El Agrimensor de Umbral",          "épica",       3),
 ("H14_agrimensora", "La Agrimensora de Umbral",         "épica",       3),
 ("H15_croupier",    "El Croupier de Ludo",              "rara",        4),
 ("H16_croupiera",   "La Croupier de Ludo",              "rara",        4),
 ("H17_abanderado",  "El Abanderado de Vínculo",         "épica",       3),
 ("H18_abanderada",  "La Abanderada de Vínculo",         "épica",       3),
 ("H19_relojero",    "El Relojero de la Cero",           "épica",       3),
 ("H20_relojera",    "La Relojera de la Cero",           "épica",       3),
 ("H21_cartografo",  "El Cartógrafo de lo que no existe","épica",       3),
 ("H22_cartografa",  "La Cartógrafa de lo que no existe","épica",       3),
 ("H23_bardo",       "El Último Bardo",                  "rara",        4),
 ("H24_juglar",      "La Última Juglar",                 "rara",        4),
 ("H27_silencioso",  "El Silencioso de Fôrge",           "rara",        4),
 ("H28_silenciosa",  "La Silenciosa de Fôrge",           "rara",        4),
 ("H25_desertor",    "El Desertor de la Estática",       "LEGENDARIA",  2),
 ("H26_desertora",   "La Desertora de la Estática",      "LEGENDARIA",  2),
 ("H29_heredero",    "Heredero de la Sombra",            "LEGENDARIA",  2),
 ("H30_heredera",    "Heredera de la Sombra",            "LEGENDARIA",  2),
]
assert sum(h[3] for h in HEROES) == 100, "los pesos de HEROES deben sumar 100"
# Los LEGENDARIOS no se pueden previsualizar: bloqueados salen como una silueta negra
# (assets/img/heroes/<clave>_bloqueado.jpg). Querer algo que no sabes cómo es tira más que verlo.
HEROES_OCULTOS = [h[0] for h in HEROES if h[2] == "LEGENDARIA"]

# ─────────────────────────── LOS LOGROS DE A BORDO (15-sep, noche) ───────────────────────────
# Norberto: «un tipo de insignia, reconocimiento o premio a medida que vayan usando la plataforma: la
# primera vez que compran algo en el mercado, cuando colocan algo en el zoco, su primera venta, su primer
# avatar, los primeros retos…», «un avatar y una carta personalizada, especial, legendaria, que se consigue
# solo al completar todos» y «piensa también en entrar días consecutivos… si puede haber varias
# recompensas relacionadas con conjuntos de hitos concretos, hazlo».
# 16 hitos (la PRIMERA vez que se hace algo) en 5 cubiertas de la Nave; cada cubierta completa trae su
# premio, y las cinco, el CONTRAMAESTRE DE LA NAVE (héroe legendario, él y ella, y una carta legendaria
# con tu alias). Ninguno da xp: la xp ordena lo aprendido, no lo usado.
# 🔴 Lo decide el servidor (GamificaPro, functions/stargateABordo.js + stargateHitos.js): claves,
# cubiertas y premios tienen que decir lo MISMO allí y aquí — la batería 79 los compara.
# 🔴 El «tiempo conectado» NO está, a propósito: una pestaña olvidada contaría igual que una tarde de
# trabajo, y medir cuánto rato pasa cada persona conectada es vigilar. Los días a bordo sí: se cuenta
# UNA visita por día, en la zona horaria de cada cual (hay alumnado a los dos lados del Atlántico).
#   cubierta: (clave, nombre, de qué va, premio {tipo: sobre | capsula | creditos, n})
CUBIERTAS_A_BORDO = [
 ("puente",     "El puente",         "Tus retos",                      {"tipo": "sobre"}),
 ("mercado",    "El Mercado",        "Tu colección",                   {"tipo": "creditos", "n": 25}),
 ("camarote",   "El camarote",       "Tu imagen",                      {"tipo": "sobre"}),
 ("zoco",       "El Zoco",           "El trueque",                     {"tipo": "capsula"}),
 ("constancia", "La constancia",     "Los días a bordo",               {"tipo": "creditos", "n": 30}),
]
#   hito: (clave, cubierta, icono, título, qué hay que hacer, pestaña de la Nave donde se hace)
HITOS_A_BORDO = [
 ("reto",       "puente",     "<img class=ico src=assets/img/iconos/p/cohete.png alt>", "Primer salto",          "Registra tu primer reto.",                                   "retos"),
 # 🔴 23-sep · con los 20 retos ninguno se responde por escrito: «Tu voz» (tu primera reflexión) y «Eco de la tripulación»
 # (comentar una) ya no se podían ganar, y sin ellos nadie completaba el puente ni llegaba al Contramaestre. Los dos
 # retos de cada tema ocupan su sitio.
 ("relampago",  "puente",     "<img class=ico src=assets/img/iconos/p/rayo.png alt>", "Chispa en clase",       "Registra tu primer reto relámpago (el que se hace en clase).", "retos"),
 ("principal",  "puente",     "<img class=ico src=assets/img/iconos/p/diana.png alt>", "Tu gran reto",          "Registra tu primer reto principal (el de casa).",            "retos"),
 ("compra",     "mercado",    "<img class=ico src=assets/img/iconos/p/mercado.png alt>", "Primera compra",        "Compra algo en el Mercado Estelar.",                         "mercado"),
 ("carta",      "mercado",    "<img class=ico src=assets/img/iconos/p/sobre.png alt>", "Primera carta",         "Consigue tu primera carta del álbum.",                       "mercado"),
 ("heroe",      "mercado",    "<img class=ico src=assets/img/iconos/p/escudo.png alt>", "Un héroe a tu lado",    "Consigue tu primer héroe de la Rebelión.",                   "mercado"),
 ("sorteo",     "mercado",    "<img class=ico src=assets/img/iconos/p/ticket.png alt>", "Boleto dorado",         "Consigue una participación del Gran Sorteo.",                "mercado"),
 ("viste",      "camarote",   "<img class=ico src=assets/img/iconos/p/gente.png alt>", "Otra cara",             "Ponte uno de tus héroes como avatar.",                       "botin"),
 ("skin",       "camarote",   "<img class=ico src=assets/img/iconos/p/rankings.png alt>", "Has evolucionado",      "Ponte una skin que hayas desbloqueado al subir de nivel.",   "botin"),
 ("adorno",     "camarote",   "<img class=ico src=assets/img/iconos/p/estrella.png alt>", "Con estilo",            "Ponte un título, un marco o un fondo.",                      "botin"),
 ("cambio",     "zoco",       "<img class=ico src=assets/img/iconos/p/zoco.png alt>", "Nada se tira",          "Vende o funde tus cartas repetidas; cambia tus héroes repetidos.", "botin"),
 ("zoco",       "zoco",       "<img class=ico src=assets/img/iconos/p/monedas.png alt>", "Tu puesto",             "Pon una pieza en el Zoco Estelar.",                          "zoco"),
 ("trato",      "zoco",       "<img class=ico src=assets/img/iconos/p/hecho.png alt>", "Trato hecho",           "Cierra un trato en el Zoco, comprando o vendiendo.",         "zoco"),
 ("dias3",      "constancia", "<img class=ico src=assets/img/iconos/p/fuego.png alt>", "Tres días seguidos",    "Entra en tu Nave tres días seguidos.",                       ""),
 ("dias7",      "constancia", "<img class=ico src=assets/img/iconos/p/calendario.png alt>", "Una semana entera",     "Entra en tu Nave siete días seguidos.",                      ""),
 ("dias20",     "constancia", "<img class=ico src=assets/img/iconos/p/varios.png alt>", "Veinte días a bordo",   "Entra en tu Nave veinte días distintos.",                    ""),
]
assert {h[1] for h in HITOS_A_BORDO} == {c[0] for c in CUBIERTAS_A_BORDO}, "cada hito, en una cubierta que exista"
# El premio de las cinco: el Contramaestre de la Nave. Van FUERA de HEROES a propósito: HEROES es lo que
# sale en las cápsulas (el catálogo de Datos.gs, los porcentajes del Mercado, lo que se regala en clase y
# lo que se esconde en un enlace). Estos dos solo se ganan. La Nave, el tablero y la sala del docente los
# pintan igual que a los demás (SG_HEROES los lleva al final) y sin descubrir salen en sombra.
HEROES_A_BORDO = [
 ("H31_contramaestre", "El Contramaestre de la Nave", "LEGENDARIA", 0),
 ("H32_contramaestra", "La Contramaestre de la Nave", "LEGENDARIA", 0),
]
# La carta legendaria: no está en el álbum ni sale en ningún sobre. El NOMBRE va en blanco en la imagen y
# la Nave escribe encima el alias de quien la ha ganado (Retos e Insignias/_work/cartas.py → CARTA_A_BORDO).
CARTA_A_BORDO = ("Z1_contramaestre", "Contramaestre de la Nave")

# ---------- niveles, rangos y economía (v3.7) ----------
# DOS MONEDAS, a propósito (y es la lección de gamificación de la asignatura):
#   · XP  = progreso del viaje. SOLO SUBEN. Determinan el NIVEL y la evolución del avatar.
#   · ◈ CRÉDITOS = moneda de misión. Se ganan con el mismo trabajo y son lo ÚNICO que se gasta.
# Fuente única: de aquí salen el JS de la web (window.SG_NIVELES) y los bloques NIVELES /
# CREDITOS / RECOMPENSAS del Apps Script, que _build_site.py reescribe entre marcadores.
MONEDA = "◈"
# 10 niveles. El umbral es xp acumulados en REGULAR; en PUA se escala por el total del viaje.
# rango = tramo de arte del avatar (1-5): el personaje EVOLUCIONA al entrar en los niveles 3, 5, 8 y 10.
RANGOS = ["Recluta", "Cadete", "Oficial", "Comandante", "Leyenda"]
# [nivel, xp REGULAR, rango (1-5), título del nivel]
NIVELES = [
 ( 1,    0, 1, "Recluta raso"),
 ( 2,  300, 1, "Recluta de guardia"),
 ( 3,  650, 2, "Cadete"),
 ( 4, 1050, 2, "Cadete de vuelo"),
 ( 5, 1550, 3, "Oficial"),
 ( 6, 2050, 3, "Oficial de puente"),
 ( 7, 2600, 3, "Oficial mayor"),
 ( 8, 3200, 4, "Comandante"),
 ( 9, 3850, 4, "Comandante de flota"),
 (10, 4650, 5, "Leyenda de la Cero"),
]
# v3.41 · fuera la Batalla final (500), dentro el huevo de Pascua S7 (150) — también en PUA.
# El nivel 10 exige los bonus de planeta: Leyenda = completarlo de verdad. 🔴 23-sep · la curva entera, escalada al viaje
# de 20 retos (× 5.260 / 5.680, redondeada a 50): el mismo esfuerzo relativo para cada nivel.
# 🔴 23-sep · de 27 retos a 20: fuera A1-A8 y los relámpago de escribir; los relámpago (100 xp) recuperan al tripulante.
# = xp de los retos del catálogo (Datos.gs) + reclutamiento (100) + hitos derivados (750). La batería 85 lo comprueba.
# 🔴 21-dic · PUA «súper ligero» (PER 19054): diez retos (los de la programación oficial), Tripulación Cero con siete tripulantes y
# La liberación con las dos actividades; Mano rápida no existe (un solo relámpago). 2.850 + 100 + 300 + 300.
XP_VIAJE = {"REGULAR": 5260, "PUA": 3550}
# ◈ que da cada tipo de logro (el xp lo sigue fijando la tabla de retos del Apps Script)
# 26-ago · SUBE LO QUE SE GANA. Con el vestuario de héroes hay mucho más donde gastar, y con la
# economía vieja (590 ◈ el viaje entero) elegir una recompensa de nota significaba renunciar a
# coleccionar del todo. Ahora el viaje completo son 1.000 ◈ redondos en REGULAR.
# ================= QUÉ HAY QUE HACER EN CADA RETO =================
# Va dentro del formulario, en la sección de su tema. Un alumno que no sabe qué se le pide ESCRIBE
# UN CORREO, y cada correo evitado aquí es media hora que tu equipo no pierde. Google Forms no
# permite ayuda por opción, así que las líneas se juntan bajo la casilla de cada tema.
#
# Se edita AQUÍ, no en Code.gs: _build_site.py lo inyecta.
#
# 🔴 PENDIENTE DE TUS PALABRAS: los ocho «Reto A» llevan un texto provisional. De ellos solo existe
# el título en todo el proyecto, así que no me invento lo que piden. Sustituye las líneas marcadas
# con «(falta)» por una frase tuya que diga QUÉ se entrega. Lo demás sale de la propia etiqueta del
# reto, que ya nombra el entregable.
# ================= BONUS =================
# 🔴 Se conceden UNA VEZ y quedan escritos en AJUSTES, no se recalculan. La racha BAJA cuando se
# falla una semana: si el bonus se recalculara, alguien que llegó a 6 semanas y luego falló perdería
# créditos que ya se ha gastado, y el saldo se iría a negativo. Lo ganado, ganado.
BONUS_PLANETA = {"xp": 150, "creditos": 40}   # todos los retos de un tema registrados
# [semanas seguidas, créditos]. Sin xp a propósito: la constancia no debe mover el nivel ni los
# rankings, solo dar de gastar.
BONUS_RACHA = [[3, 40], [6, 80], [10, 150]]
# El Capitán paga el tutorial. 30 ◈ = DOS sobres de cromos exactos: acabas de aprender cómo funciona
# el álbum y puedes ir a abrirlo, en vez de quedarte con un número abstracto. Sin xp: no has
# producido nada, solo has escuchado.
# 2-dic · el precio del sobre de cromos, en UN sitio: lo usan BONUS_TUTORIAL (dos sobres justos), CAPITULOS (texto) y
# RECOMPENSAS (stargate/ECONOMIA_CROMOS_2026-12.md: de 15 a 25)
PRECIO_SOBRE = 25
BONUS_TUTORIAL = {"creditos": PRECIO_SOBRE * 2}

# 🔴 SUBIR NOTA EXIGE HABER TRABAJADO. La idea no es que alguien se ponga la última semana a entregar
# chapuzas y compre puntos: es premiar a quien ha hecho varias misiones. Se pide en PLANETAS
# COMPLETOS, no en racha, a propósito — una gripe de una semana no puede dejarte fuera, y el sistema
# no sabe cuándo hiciste el trabajo, solo cuándo lo registraste.
NOTA_MIN_PLANETAS = 4

# Completar colecciones mueve el motor: gastas créditos en sobres y parte vuelve, así que sigues
# jugando. NO es una máquina de dinero — completar el álbum cuesta muchísimos más sobres de los que
# devuelve (la legendaria sale 1 de cada 100).
# 🔴 Las series NO dan xp a propósito: los xp son el viaje y mueven el nivel y el ranking principal.
# Pagarlos por comprar sobres dejaría escalar a quien tiene créditos, no a quien ha trabajado. Para
# eso está el ranking de Colección. El ÁLBUM ENTERO sí los da: eso ya es una gesta.
BONUS_SERIE = {"creditos": 40}
BONUS_ALBUM = {"xp": 300, "creditos": 200}

# EL PARTE DE LA TRIPULACIÓN · si en un tema responde al ticket al menos esta fracción del grupo,
# TODA la tripulación cobra. Colectivo a propósito: el ticket es ANÓNIMO, así que no se puede saber
# quién respondió — y contando cabezas en vez de nombres, nadie tiene que renunciar a decir la verdad
# para cobrar. 🔧 Se ajusta sin tocar código desde el menú (Mantenimiento → Bonus de la tripulación);
# esto es solo el valor de partida.
BONUS_TRIPULACION = {"fraccion": 0.25, "creditos": 15, "semanas_activo": 4}

# EL PASE DE LISTA · el docente abre una ventana desde su sala y enseña una consigna de 4 letras;
# quien esté en la clase EN DIRECTO la teclea en su Nave y se lleva unos créditos. Una vez por
# sesión. Es simbólico a propósito: si un docente se olvida de abrirlo, sus alumnos no pueden hacer
# nada al respecto, así que la diferencia tiene que ser pequeña.
# 🔴 Y hay que decirlo claro: en un máster online esto mide «estaba mirando cuando se abrió», no
# «asistió». La consigna se puede pasar por chat. Sube el listón; no es una prueba de asistencia.
# 50 minutos = lo que dura una clase, a propósito. Con una ventana corta, quien entra cinco
# minutos tarde se queda fuera y le pide al docente que la reabra: eso revienta el chat y le
# roba la clase. El pase premia ASISTIR, no estar conectado en el minuto exacto.
BONUS_PASE = {"creditos": 5, "minutos": 50}

def _ayuda_de_los_retos():
    """Saca de RETOS_INSIGNIAS_STARGATE.md lo que pide cada reto (su bloque LITERAL).

    🔴 NO se copian a mano. El documento maestro es de donde salen también los ocho
    Material_Genially/T*/Retos_del_tema.md (comprobado: 8 copias, 0 discrepancias). Copiarlos aquí
    crearía un TERCER sitio con el mismo dato, y el día que se toque uno los otros mentirían.

    Si el documento cambia una redacción, el formulario la recoge al recompilar. Y si un reto se
    queda sin texto, esto REVIENTA en vez de dejar al alumnado sin saber qué se le pide.
    """
    import os, re, io
    doc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "RETOS_INSIGNIAS_STARGATE.md")
    if not os.path.exists(doc):
        raise SystemExit("🔴 No encuentro RETOS_INSIGNIAS_STARGATE.md: sin él, el formulario no puede "
                         "explicar los retos. Está en Project_CCD/.")
    txt = io.open(doc, encoding="utf-8").read()
    porNombre = {}
    for bloque in re.split(r"^####\s*", txt, flags=re.M)[1:]:
        cab = bloque.split("\n")[0]
        m = re.search(r"«([^»]+)»", cab)
        lit = re.search(r"\*\*LITERAL:\*\*\s*(.+?)(?=\n- \*\*NARRATIVO|\n####|\n---|\Z)", bloque, re.S)
        if not (m and lit):
            continue
        t = re.sub(r"\s+", " ", lit.group(1)).strip()
        t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)          # el formulario no entiende markdown
        t = re.sub(r"\*(.+?)\*", r"\1", t)
        # El foro es el de la plataforma de UNIR: dicho así, nadie pregunta cuál.
        t = re.sub(r"\bel foro\b", "el foro de la plataforma de UNIR", t)
        porNombre[m.group(1)] = t
    return porNombre

_AYUDA_DOC = _ayuda_de_los_retos()

# Lo que se le enseña al alumnado bajo la casilla de su tema. Sale del documento maestro; aquí solo
# se escriben a mano las piezas que ese documento no cubre (las Actividades y el examen).
AYUDA_RETOS = {
 "A0": "Graba un vídeo de MÁXIMO 60 segundos presentándote al resto de la tripulación y publícalo en la "
       "sección «Preséntate» del padlet de la clase (título = tu alias; primera línea = «Comandante: tu profe»). No hace falta guion de cine — si te da apuro, "
       "responde a tres o cuatro de estas: ¿quién eres y a qué te dedicas? ¿desde dónde te conectas? "
       "¿por qué educación? ¿una herramienta que ames y una que sufras? ¿un dato curioso que nadie "
       "adivinaría? Grábalo del tirón con el móvil: natural gana a perfecto. Después copia el enlace de TU "
       "publicación (los tres puntos ⋮ → «Copiar el enlace a la publicación») y pégalo aquí. Sirve para ponernos cara "
       "desde el primer día — y NEBULA te da su insignia: lo que se comparte no se apaga.",
  "X1": "La Actividad 1 entregada donde te la pide tu profesor. Pulsa «Lo he hecho» cuando la hayas ENVIADO, no cuando la empieces, y pega el enlace o los enlaces que compartiste en tu actividad (es obligatorio; el «+» añade un segundo).",
  "X2": "La Actividad 2 entregada donde te la pide tu profesor. Igual: al ENVIARLA, y pega el enlace o los enlaces que compartiste en tu actividad (es obligatorio; el «+» añade un segundo).",
  # 16-sep · el simulacro de la semana 15. La clase 20 ya se llama «Simulacro del examen» en la
  # programación oficial de la asignatura: esto solo le pone premio y una lista de comprobación.
  "XS": "El ensayo general, con el reloj de verdad: 90 minutos para resolver un caso como el del examen. Se hace en la "
        "clase de repaso (semana 15). Se te dará un planteamiento y tendrás que montar, EN ESE RATO, una plataforma "
        "digital (web o Genially) con su portada, su logo con la palabra clave, dos módulos y tres productos digitales "
        "—algunos puedes reutilizarlos de los que ya has hecho en el viaje: para eso está tu Arsenal—. Al terminar, pega "
        "aquí el enlace público y sube tus capturas. No lleva nota: lleva una lista de comprobación que repasas tú "
        "mismo delante de todos (¿el logo lleva la palabra?, ¿se abre en incógnito?, ¿hay dos módulos?, ¿tres "
        "productos?, ¿la justificación cabe en diez líneas?). Nadie sabe lo que son noventa minutos hasta que los vive.",
  # 15-sep · el reto secreto es el Escape UNI (Norberto): se registra solo, con el botón del final del escape
  "S7": "Hay una sala de la que no se sale sin pensar: el Escape UNI. Entra, resuelve sus enigmas y, al final, "
        "pulsa el botón que te espera: el reto se registra solo en tu Nave. Nadie va a darte las respuestas: "
        "los secretos de la gamificación se encuentran jugando.",
}
# ---------------------------------------------------------------- el gancho de cada reto
# 🔴 UNA LÍNEA por reto, la que se lee SIN abrir la tarjeta. Existe porque el título solo dice el
# nombre («Reto B "La chispa"») y la explicación entera son seis líneas: entre las dos faltaba lo
# único que decide si alguien abre el desplegable o pasa de largo — QUÉ hay que hacer.
#
# 🔴 Y no se inventa: cada línea es el resumen fiel de su entrada de AYUDA_RETOS (apps-script/
# Datos.gs). Si la tarea cambia allí, esta línea miente — y mentir aquí es peor que no decir nada,
# porque esto es lo que se lee y lo otro lo que se abre.
# ─── QUÉ EVIDENCIA PIDE CADA RETO, Y CUÁNTOS SE PUEDEN REGISTRAR (13-sep; por SEMANA desde el 17-sep) ─
# Norberto: «¿qué opinas sobre poner un tope de misiones validadas al día? ¿3? … Así evitamos un
# ansioso que hace clic en todo y llega al nivel 10 sin pestañear. Y que en determinados retos sea
# obligatorio poner la URL… Las actividades requieren una URL del artefacto sí o sí».
#
# 🔴 Por qué hacía falta, con cifras del laboratorio: un recluta marcó 15 retos de un tirón, sin
# evidencia, y se llevó +4.100 xp y +880 ◈ en un minuto; se lo gastó en 63 sobres y, cuando su
# docente se lo anuló todo, conservó el álbum entero. El tope y la URL no lo hacen imposible —quien
# quiera mentir pegará «www.culo.com»—, pero lo frenan (3 por semana) y dejan RASTRO: el docente ve el
# enlace, puede comprobarlo y, si es bueno, enseñarlo en clase.
#
#   obligatoria  → sin un enlace, «Lo he hecho» no registra. Las actividades (X) y todos los Reto B:
#                  cada uno produce un artefacto digital que va a la Bitácora. Y A4, que es una
#                  publicación en redes: tiene enlace público y es lo más fácil de verificar.
#   recomendada  → se pide con cariño, no se exige: vídeos o borradores en el Padlet o en el foro de
#                  la plataforma de UNIR, donde sacar el enlace de UNA publicación no siempre es
#                  cómodo. A0 va aquí a propósito: es lo primero que se hace en clase y frenar ahí es
#                  frenar la entrada.
#   (vacío)      → sin enlace: los que se responden en la caja (A1, L2, L3, L6), A6 (se gana en el Simulador) y el
#                  secreto (S7). (17-sep: A3, A5 y A8 ya piden enlace; este comentario lo decía al revés)
EVIDENCIA_RETOS = {
 # 15-sep · Norberto, reto a reto: todos piden su enlace (A0 el de su publicación del padlet).
 # 🔴 23-sep · desde que los retos son SOLO prácticos (crear, diseñar, encontrar), todos piden su enlace o su captura:
 # ya no hay retos de escribir en la caja.
 "X1": "obligatoria", "X2": "obligatoria", "A0": "obligatoria",
 "B1": "obligatoria", "B2": "obligatoria", "B3": "obligatoria", "B4": "obligatoria",
 "B5": "obligatoria", "B6": "obligatoria", "B7": "obligatoria", "B8": "obligatoria",
 "L0": "obligatoria", "L1": "obligatoria", "L2": "obligatoria", "L3": "obligatoria", "L4": "obligatoria",
 "L5": "obligatoria", "L6": "obligatoria", "L7": "obligatoria", "L8": "obligatoria",
 "XS": "obligatoria",
}
# 15-sep (noche) · LOS RETOS QUE SE RESPONDEN EN EL PROPIO RETO. Norberto: «en los retos en los que tienen que compartir
# una breve reflexión o escribir algo concreto, en vez de ponerlo en el foro, que lo respondan directamente sobre el reto…
# una caja de texto más grande… y dos semanas después, en la presentación de clase, podrían aparecer las respuestas,
# priorizando las del escuadrón del profesor activo». Y: «que pudieran ver el del resto de sus compañeros así como el
# enlace (servirá de ejemplo) y responderse/comentar». La reflexión vive en `stargate_reflexiones` (la ve el grupo por su
# alias) y sus comentarios en `stargate_comentarios` (reglas de GamificaPro). En la Nave, la caja grande con su pregunta y
# «Lo que ha escrito tu tripulación»; en la sesión, «Lo que dijisteis» dos semanas después de lanzarse el reto.
#   modo "texto": se responde en la caja y el enlace es opcional (EVIDENCIA_RETOS lo dice)
#   modo "ambos": el enlace a lo creado sigue siendo obligatorio y la reflexión va en la caja
REFLEXION_RETOS = {
 # 🔴 23-sep · VACÍO A PROPÓSITO. Norberto: «los retos deben ser prácticos (crear algo, diseñar, encontrar…)»; la reflexión
 # pasa a la pregunta de cada clase, que resuelve el docente en directo. El mecanismo (la caja grande, «Lo que ha escrito
 # tu tripulación», «Lo que dijisteis») se queda por si algún día vuelve a hacer falta un reto de escribir.
}
# 🔴 17-sep · TRES POR SEMANA, no al día (Norberto, en la prueba humana: «“Como mucho, 3 retos al día”. ¡Debería ser 3 retos a
# la semana!»). La semana, de lunes a domingo. Cuentan los que registra el propio recluta (A0, B, X, S7); no los hitos (van
# solos), ni los relámpago (se hacen en clase), ni los que valida su docente desde la ficha (`stargateOtorgados`). Deshacer
# uno libera su hueco. Lo aplica también el servidor (gamificapro/functions/stargateTope.js), con el mismo número.
# 🔴 25-sep · SIN TOPE. Norberto: «vamos a quitar el límite de 3 retos a la semana… algunos estudiantes lo hacen al final a
# modo de repaso, no quiero frenarles. Ahora bien, al docente del grupo sí que le debería saltar un aviso (ojo, el recluta X
# ha completado +6 retos en un solo día, deberías revisar los enlaces)». 0 = sin tope (la web y el servidor lo leen así).
TOPE_RETOS_SEMANA = 0
# …y el aviso: con tantos retos registrados el MISMO día (en las dos últimas semanas), NEBULA avisa a su docente en el
# Puente y su fila en Reclutas lo marca.
AVISO_RETOS_DIA = 6

# ────────────────────── LAS DOS MISIONES MAYORES (las actividades que SÍ puntúan) ──────────────────────
# 🔴 21-sep · Norberto: «Necesito saber qué misiones/retos están directamente relacionados con la act1 y act2. En las
# sesiones en vivo de los temas 1 y 3 debes añadir un par de diapositivas explicando la actividad que toca. Es importante
# que aparezcan los retos relacionados para que vean que los retos forman parte del proceso. Las actividades sí cuentan
# para su nota final, los retos no».
#
# 🔴 UN DATO, UN SITIO. Esto es el enunciado oficial, y de aquí sale TODO lo que lo cuenta: la página «Actividades y
# evaluación» (actividades.html), las dos diapositivas de la sesión en directo de las semanas 2 y 6, y la guía del
# profesorado. Antes vivía escrito a mano dentro del HTML de `_build_site.py`: lo leía quien abriera esa página y nadie
# más — ni el docente que proyecta, ni el recluta que registra el reto.
#
#   pasos    → el enunciado paso a paso, como lo pide el documento oficial. Lo marcado **así** se pinta en negrita
#              (ni la sesión ni la página entienden markdown: las dos convierten esa marca y escapan el resto).
#   retos    → 🔴 LA PREGUNTA DE NORBERTO, respondida en el dato: qué reto deja hecho qué trozo de la actividad.
#              No son «retos del mismo tema»: cada línea dice la PIEZA de la entrega que ese reto ya produce. Si un día
#              un reto deja de alimentar la actividad, se quita de aquí y desaparece de los tres sitios a la vez.
#   resuelve → la semana en la que se corrige y se devuelve (no la de entrega). Sale de CRONO («Se resuelve la Act. 1»).
# ─────────────── 🔴 5-dic · LA RÚBRICA DE LA ACTIVIDAD 2, UN SOLO DATO ───────────────
# Una estudiante escribió: la sesión decía «Evidencias (15 %) · Justificación (5 %)» y la rúbrica del aula virtual da 1 punto
# a cada una. Norberto: «es 10 % y 10 %, arréglalo para siempre». La rúbrica buena es la de Moodle (campus, 7-nov-2026; la
# misma de la ficha del corrector ccd-act2): 1 · 2 · 2,5 · 2,5 · 1 · 1. El PDF y el xlsx oficiales de referencias/ dicen
# 15/5 y 3/2: están desfasados, no se copian. Los porcentajes del ePortfolio que se leen en la página y en la sesión SALEN de
# aquí (_pct_a2): si un día cambia un peso, se cambia en esta lista y en ningún otro sitio.
#   (criterio, puntos, dónde se entrega, lo que pide el nivel 4)
RUBRICA_A2 = [
 ("Contextualización", 1, "PDF", "Completa: nivel, área, objetivos, contenidos o competencias y criterios, y justifica las decisiones del paisaje."),
 ("Matriz de programación", 2, "PDF", "Cruces realistas y explicados entre la demanda cognitiva y cada actividad, alineados con los objetivos."),
 ("Diseño de las actividades", 2.5, "PDF", "Completas y coherentes con la matriz, con obligatorias, optativas y voluntarias bien diferenciadas."),
 ("El paisaje de aprendizaje", 2.5, "PDF", "Cuidado y motivador, con varios itinerarios que dan autonomía al alumnado."),
 ("ePortfolio · evidencias", 1, "ePortfolio", "El paisaje embebido o compartido, con la matriz a la vista y coherente con lo planificado."),
 ("ePortfolio · justificación", 1, "ePortfolio", "Precisa: con referencias a tus actividades, tu matriz y la atención a la diversidad."),
]
assert sum(r[1] for r in RUBRICA_A2) == 10, "la rúbrica de la actividad 2 suma 10"
def _pct_a2(criterio=None, donde=None):
    """El peso en % (sobre 10 puntos) de un criterio de RUBRICA_A2, o de todo lo que se entrega en `donde`."""
    p = sum(r[1] for r in RUBRICA_A2 if (criterio is None or r[0] == criterio) and (donde is None or r[2] == donde))
    return f"{p * 10:g}%"
ACTIVIDADES = [
 dict(clave="a1", n=1, entrega=5, recuerda=[4, 5], orden="I", reto="X1", video="act1", tema=1, sem=2, resuelve=9, puntos="4,3",
      planeta="Fôrge", lema="La primera chispa",
      titulo="Actividad didáctica a partir de una imagen con IA",
      resumen="El recluta diseña una actividad para su aula a partir de una imagen creada con IA, "
              "documentando el proceso con criterio docente.",
      pasos=[
        ("Planifica", "obligatorio",
         "Define el alumnado, el tema del aula y la tarea que harán con la imagen."),
        ("Crea la imagen con IA", "iteración",
         "Prompt estructurado (contexto educativo + tipo de imagen + finalidad, modelo tipo CRAFT/RITA), "
         "**al menos una iteración**, y selección final con **tu criterio docente**. Cita la herramienta y "
         "respeta derechos de autor."),
        ("Tabla técnica", "",
         "Documenta función de la IA, prompt inicial, iteración, criterio docente, evidencia del proceso "
         "(enlace o capturas) y citación."),
        ("Tabla reflexiva", "ePortfolio",
         "Reflexión crítica: cómo integraste la IA, cómo transformó la actividad, qué pusiste tú y qué aprendiste."),
        ("Entregables", "",
         "**PDF (80%)**, máx. 4 páginas, con planificación, actividad, referencia a la IA, capturas de las tablas "
         "y el enlace al ePortfolio. **ePortfolio (20%)** con la imagen, la tarea, las tablas completas y la "
         "evidencia del proceso."),
      ],
      retos=[
        ("L0", "Tu programación de aula, hecha en la clase 2: es **la unidad real de la que parte la actividad** — el "
               "alumnado, el tema y la tarea ya están planificados."),
        ("L1", "Tu imagen, hecha en clase a partir de un boceto, con instrucción, iteración y criterio docente: es **el núcleo "
               "de la tabla técnica de la Actividad 1**. Quien hizo el relámpago ya tiene media entrega."),
        ("B1", "Tu Bitácora, creada y publicada: es **donde vive la página de la Actividad 1**, y esa página es el "
               "20 % de su nota."),
      ],
      # 🔴 21-dic · EN UN PUA, LAS SEMANAS DE LA PROGRAMACIÓN OFICIAL (PER 19054, Norberto: «ahí debe salir exactamente lo que
      # vamos a hacer»): se presenta en la clase 3 (semana 2), se entrega el LUNES de la semana 4 a las 23:59 (1-feb-2027,
      # calendario oficial del PUA, 21-dic) y se resuelve en la 6. `dia`: días desde el lunes de la semana de entrega (0 = lunes;
      # sin él, 4 = viernes, como en REGULAR).
      # SG.actividadDe(a, tipo) lo pone encima en la Nave, la consola y la sesión.
      pua=dict(sem=2, entrega=4, dia=0, recuerda=[3, 4], resuelve=6,
               retos=[("L1", "Tu imagen, hecha en clase a partir de un boceto, con instrucción, iteración y criterio docente: es **el "
                             "núcleo de la tabla técnica de la Actividad 1**."),
                      ("B1", "Tu Bitácora, con los recursos que has creado con IA: es **donde vive la página de la Actividad 1**, y "
                             "esa página es el 20 % de su nota.")],
               # 🔴 22-dic · CADA RETO, UN TROZO DE LA ENTREGA (propuesta 2 del informe; solo PUA, los REGULAR en marcha no cambian).
               # `retos`: los que la adelantan; `despues`: los que reutilizan lo ya entregado. Lo lee GP.trozos (del motor) y lo dice
               # la ficha de cada reto en la Nave (recluta.js → trozoDeEntrega). Todos los retos de un PUA tocan una: batería 174.
               despues=[("B4", "Tu aula en Classroom o Sites: **la tarea que publicas puede ser la actividad con imagen que acabas "
                               "de entregar**.")])),
 dict(clave="a2", n=2, entrega=9, recuerda=[7, 8], orden="II", reto="X2", video="act2", tema=3, sem=6, resuelve=13, puntos="4,3",
      planeta="Sendara", lema="Cuarenta y ocho senderos",
      titulo="Planifica y crea un paisaje de aprendizaje",
      resumen="Ante un aula con ritmos muy dispares, el recluta diseña un paisaje de aprendizaje que atiende a "
              "la diversidad: no hay una sola ruta.",
      pasos=[
        ("Contextualiza", "",
         "Describe una unidad didáctica real de tu nivel: edad, área, tema y elementos curriculares "
         "(objetivos, contenidos, criterios de evaluación)."),
        ("Matriz de programación 8×6", "núcleo",
         "Tabla de doble entrada: **8 inteligencias múltiples × 6 niveles de Bloom** = 48 casillas. Rellena "
         "**al menos 6 cruces** variados en complejidad y en talento, con una actividad en cada uno."),
        ("Cada actividad, completa", "",
         "Objetivo, tarea del alumno, recursos (con cita/enlace), instrumentos de evaluación, tiempo estimado "
         "y tipo: obligatoria, optativa o voluntaria."),
        ("El paisaje interactivo", "",
         "Convierte una **imagen interactiva** (no una presentación) en el paisaje, con las actividades "
         "integradas dentro del territorio y **sin un orden fijo**: cada cual entra por donde quiere."),
        ("Entregables", "",
         f"**PDF ({_pct_a2(donde='PDF')})** (máx. 10 páginas para 6 actividades, +1 por actividad extra) con planificación y matriz. "
         f"**ePortfolio ({_pct_a2(donde='ePortfolio')})**: evidencias de matriz y paisaje ({_pct_a2('ePortfolio · evidencias')}) "
         f"+ justificación del diseño y atención a la diversidad ({_pct_a2('ePortfolio · justificación')})."),
      ],
      retos=[
        ("L0", "La unidad de tu aula que programaste en la clase 2: **la actividad empieza describiéndola**."),
        ("L3", "Tus dos senderos para un mismo objetivo: **el paisaje en pequeño**, sin el susto de las 48 casillas."),
        ("B3", "Tu itinerario en Genially, con refuerzo y ampliación: **el esqueleto del paisaje interactivo**. La matriz "
               "8×6 se hace ya dentro de la actividad."),
      ],
      # 🔴 21-dic · PUA: se presenta en la clase 10 (semana 5), se entrega el LUNES de la semana 6 a las 23:59 (15-feb-2027) y se
      # resuelve en la 8 (calendario oficial del PER 19054, 21-dic).
      pua=dict(sem=5, entrega=6, dia=0, recuerda=[5, 6], resuelve=8,
               retos=[("B2", "Tu videotutorial con preguntas dentro: **un recurso listo para una de las actividades de tu paisaje**."),
                      ("B3", "Tu itinerario en Genially, con refuerzo y ampliación: **el esqueleto del paisaje interactivo**. La "
                             "matriz 8×6 se hace ya dentro de la actividad."),
                      ("B5", "Tu rúbrica y tu formulario: **el instrumento de evaluación que te pide cada actividad del paisaje**.")],
               despues=[("B6", "Tu juego digital: **va dentro del paisaje que acabas de entregar**."),
                        ("B7", "Tu tarea gamificada: **puede ser una de las actividades de tu paisaje**.")])),
]

# ────────────────────────── 23-sep · CÓMO SE EVALÚA (un dato: la página y la sesión de la semana 1) ──────────────────────────
# Vivía escrito a mano en el HTML de «Actividades y evaluación». La sesión de la semana 1 lo cuenta ahora en clase («cuándo
# empiezan las actividades oficiales y cuándo se entregan»), así que pasa a ser un dato. Las dos actividades, de ACTIVIDADES.
#   (nombre, puntos, cómo)
# 25-sep · y el día de entrega: Norberto, «la actividad 1 se entrega siempre el último día de la semana 5 y la actividad 2 el
# último día de la semana 9» (la programación oficial de 2026-27; referencias/PROGRAMACION_SEMANAL_OFICIAL_2026-27.pdf).
# `entrega`: esa semana (la fecha, del calendario de cada grupo: su último día lectivo, a las 23:59); `recuerda`: las semanas
# en que la Nave, la sesión y el Puente lo recuerdan con su tarjeta (Norberto: «en la 4 y 5 la act1, y la 7 y 8 la act2»).
# ─────────────── 🔴 26-sep · LA SESIÓN DE CADA ACTIVIDAD (sesion.html?act=1 / ?act=2) ───────────────
# Norberto: «aquí están las actividades 1 y 2. En la semana que toquen, quiero una sesión tanto para el estudiante como para el
# docente explicando la actividad. Usa a NEBULA, el Capitán y el Comandante para explicar lo más importante. Debe quedar muy
# claro. Puedes crear ejemplos concretos… Quiero separarlas de los temas… una sesión dedicada… que el estudiante la pueda ver
# en diferido. También te dejo las rúbricas… una versión reducida e interactiva para que sepan exactamente lo que necesitan
# para tener un 10». Fuente: los enunciados y las rúbricas oficiales (Project_CCD/referencias/actividades_2026-27/). Los
# ejemplos resueltos son los de siempre (EJEMPLOS_RETOS): Pilar (L1, su infografía) y Patricia (X2, su huerto).
# La rúbrica, reducida: el peso de cada criterio y lo que pide el nivel 4 (sobresaliente), en una línea.
MATRIZ_PLANTILLA = "https://view.genially.com/6829b625ff56e91aba84861d/horizontal-infographic-review-corregida-matriz-de-programacion"
INTELIGENCIAS = ["Lingüística", "Lógico-matemática", "Visual-espacial", "Corporal-cinestésica", "Musical", "Interpersonal",
                 "Intrapersonal", "Naturalista"]
BLOOM = ["Crear", "Evaluar", "Analizar", "Aplicar", "Comprender", "Recordar"]   # de arriba abajo, como en la matriz
ORTOGRAFIA = "Ortografía: −0,10 por cada falta y −0,25 por cada cinco tildes."
# 26-sep · LAS CAPTURAS, OBLIGATORIAS (Norberto: «la obligatoriedad de hacer capturas de pantalla: es la única prueba y evidencia
# de haber hecho las cosas en la fecha prevista y ayuda a prevenir problemas de enlaces restringidos o privados; enseña cómo
# hacer captura en Mac, Windows y Chromebook con atajos de teclado»). Una diapositiva en la sesión de cada actividad.
CAPTURAS = dict(
    por_que=["Son la **única prueba** de que lo hiciste **a tiempo**: el enlace cambia; la captura, no.",
             "Te salvan si un enlace sale **restringido o privado**: lo que se ve en la captura, se ve."],
    que=["Cada paso importante: tu **prompt**, las **versiones**, las **tablas** y tu **ePortfolio** publicado.",
         "Si puedes, con la **fecha y la hora** a la vista (el reloj de tu barra de tareas)."],
    atajos=[("Mac", [("Cmd + Mayús + 3", "Toda la pantalla"), ("Cmd + Mayús + 4", "Una zona: arrástrala"),
                     ("Cmd + Mayús + 5", "El menú: ventana, zona o grabación")], "Se guardan en el Escritorio."),
            ("Windows", [("Win + Mayús + S", "Una zona, una ventana o toda la pantalla"), ("Win + Impr Pant", "Toda la pantalla, guardada")],
             "Se guardan en Imágenes › Capturas de pantalla (la de Win + Mayús + S va al portapapeles: pégala o guárdala)."),
            ("Chromebook", [("Ctrl + Mostrar ventanas", "Toda la pantalla"), ("Ctrl + Mayús + Mostrar ventanas", "Una zona o una ventana")],
             "«Mostrar ventanas» es la tecla del rectángulo con dos rayas, en la fila de arriba. Se guardan en Descargas.")])
SESION_ACTIVIDAD = {
  "a1": dict(
    mision=("Tu primera misión mayor",
            "Recluta: en Fôrge se forja lo que luego se usa en el aula. Tu misión es diseñar una actividad para tu clase a "
            "partir de una imagen que crees con IA… y demostrar que la IA la has usado TÚ, con criterio."),
    objetivo="Diseñar una actividad didáctica basada en una imagen creada con IA y documentar cómo has usado la IA: con "
             "criterio, citándola y reflexionando sobre ella.",
    pdf=["Máximo **4 páginas**, con la **plantilla**, sus estilos e **índice automático**.",
         "La **planificación**, la **imagen** y la **actividad**, y la referencia al uso de la IA.",
         "**Capturas** de la tabla técnica, de la reflexiva y de la imagen.",
         "El **enlace único** a tu ePortfolio y las citas en **APA**."],
    portfolio=["Formato y plataforma **libres** (la plantilla es opcional).",
               "La **imagen** y la **tarea** para el alumnado.",
               "Las **dos tablas completas**: técnica y reflexiva.",
               "La **evidencia** del proceso: el enlace al chat o capturas."],
    tareas=["Señala las partes de…", "Rellena la ficha con los elementos que…", "Clasifica los objetos que ves según…",
            "Describe la imagen…", "Anota las diferencias entre…", "Detecta los errores del mapa mental y justifica…",
            "Responde a las cuestiones a partir del esquema…", "Imagina una situación como la de la imagen y describe…",
            "Explica los conceptos de la infografía…", "Añade el texto que acompañaría a cada paso del proceso…"],
    ejemplo=dict(
      quien="Pilar, maestra de 6.º de Primaria", imagen="L1.jpg",
      alumnado="6.º de Primaria (11-12 años)", tema="El aparato circulatorio · Ciencias de la Naturaleza",
      tarea="Explicar con sus palabras el recorrido de la sangre a partir de una infografía",
      herramienta="Microsoft Designer",
      prompt=[("Contexto", "Para una clase de 6.º de Primaria sobre el aparato circulatorio,"),
              ("Rol", "actúa como ilustrador de materiales escolares"),
              ("Acción", "y crea una infografía del recorrido de la sangre: corazón, pulmones y resto del cuerpo,"),
              ("Formato", "vertical, con flechas rojas y azules,"),
              ("Tono", "clara y amable para niños. Finalidad: que el alumnado explique el recorrido con sus palabras.")],
      modelo="CRAFT",
      iteracion="La primera versión traía etiquetas inventadas y en inglés. Segundo prompt: «Solo seis etiquetas, en "
                "español, con letra grande y fondo blanco».",
      criterio="Elijo la versión 2: se lee desde el fondo del aula y distingue por color la sangre con y sin oxígeno, que "
               "es justo lo que voy a evaluar.",
      evidencia="El enlace al chat de la herramienta y las capturas de las dos versiones.",
      cita="Microsoft. (2026). Microsoft Designer [Generador de imágenes con IA]. https://designer.microsoft.com",
      funcion="Generar un organizador gráfico (una infografía) del recorrido de la sangre, a partir de su boceto.",
      enunciado=["Observa la infografía y **señala** el camino de la sangre del corazón a los pulmones, y de vuelta.",
                 "**Responde**: ¿por qué unas flechas son rojas y otras azules?",
                 "**Explica** a tu compañero, con tus palabras, qué pasa en los capilares."],
      reflexion="La IA me dio en un minuto lo que dibujo cada año en la pizarra, pero la primera versión tenía errores y "
                "estaba en inglés: sin mi revisión no servía. He aprendido a pedirle con una finalidad didáctica y a no "
                "quedarme con la primera respuesta."),
    tecnica=[("Función de la IA", "Apoyo para generar una imagen con finalidad didáctica (ilustración, organizador gráfico o infografía), explorando opciones.", "funcion"),
             ("Prompt inicial", "Claro y estructurado: contexto educativo, tipo de imagen y finalidad, siguiendo un modelo (CRAFT, RITA o RCTA).", "prompt"),
             ("Iteración", "Ajustar el prompt al menos una vez para mejorar la imagen, visual o pedagógicamente.", "iteracion"),
             ("Criterio docente", "Elegir la imagen final con tu criterio y justificar por qué encaja con la actividad y el nivel.", "criterio"),
             ("Evidencia del proceso", "Conservar el enlace al chat o capturas de la interacción con la IA.", "evidencia"),
             ("Citación", "Citar la IA y las herramientas empleadas según la normativa (APA).", "cita")],
    reflexiva=[("Integración crítica", "¿Cómo has usado la IA en tu actividad de forma reflexiva y crítica?"),
               ("Transformación", "¿La IA ha transformado la actividad? ¿De qué manera?"),
               ("Conocimiento propio", "¿Cómo combinaste lo que te ofreció la IA con lo que tú sabes?"),
               ("Justificación", "¿Por qué es relevante lo que has integrado de la IA?"),
               ("Aprendizaje", "¿Cómo ha cambiado tu forma de pensar? ¿Qué has aprendido?")],
    errores=[("Una sola versión", "Sin al menos una iteración, la tabla técnica se queda corta."),
             ("El prompt sin modelo", "Di qué modelo sigues (CRAFT, RITA o RCTA) y que se vean sus partes."),
             ("La reflexión, solo en el PDF", "La tabla reflexiva va completa en el ePortfolio; en el PDF, captura o resumen."),
             ("La IA sin citar", "La herramienta y cada imagen, en APA."),
             ("Fuera de la plantilla", "Más de 4 páginas, sin estilos o sin índice automático: eso solo vale 1,5 puntos."),
             ("Un enlace que no abre", "Tu ePortfolio, público: ábrelo en una ventana de incógnito antes de entregar.")],
    rubrica=[("Formato, estilos y funciones avanzadas", 1.5, "PDF", "La plantilla y sus estilos bien usados, e índice automático (y de figuras o tablas)."),
             ("La actividad y la imagen", 2.5, "PDF", "Alineadas con los objetivos: la imagen es pertinente, clara y creativa, y ayuda a hacer la tarea."),
             ("Uso técnico de la IA · tabla técnica", 1.5, "PDF", "Prompt estructurado con su modelo, iteraciones justificadas, criterio docente explícito y la herramienta citada."),
             ("Reflexión sobre la IA · tabla reflexiva", 1.5, "PDF", "Profunda y argumentada: lo que puso la IA y lo que pusiste tú, su impacto y sus límites, con ejemplos."),
             ("Citas y referencias · APA", 1, "PDF", "Todo citado en APA, también lo generado con IA, con enlaces que funcionan."),
             ("Organización del ePortfolio", 1, "ePortfolio", "Ordenado y coherente: evidencias, reflexión y el proceso entero, fácil de seguir."),
             ("Presentación del ePortfolio", 1, "ePortfolio", "Atractivo, legible y accesible: se entiende y se evalúa sin esfuerzo.")]),
  "a2": dict(
    mision=("Cuarenta y ocho senderos",
            "Recluta: te ha tocado un grupo con ritmos muy distintos. Lo que a uno le motiva, a otro le aburre; lo que a uno "
            "le parece fácil, otros no saben ni por dónde empezar. En Sendara no hay un solo camino: diseña un paisaje donde "
            "cada cual encuentre el suyo."),
    objetivo="Planificar un tema con una matriz de programación (inteligencias múltiples × Bloom) y convertirlo en un paisaje "
             "de aprendizaje interactivo que atienda a la diversidad.",
    pdf=["Con la **plantilla** y sus estilos; figuras **numeradas y nombradas**; citas en **APA**, también la IA.",
         "Máximo **10 páginas** para seis actividades (**+1** por cada actividad más).",
         "La **contextualización**, la **matriz** (con enlace y captura si es digital) y la **ficha** de cada actividad.",
         "El **enlace** a tu ePortfolio, con el paisaje y la matriz."],
    portfolio=[f"**Evidencias ({_pct_a2('ePortfolio · evidencias').replace('%', ' %')})**: la matriz y el paisaje, mejor **embebido**.",
               f"**Justificación ({_pct_a2('ePortfolio · justificación').replace('%', ' %')})**: un párrafo argumentado sobre cómo tu diseño atiende a la **diversidad** y a los **ritmos**.",
               "Si usaste IA (opcional): para qué, con qué criterios y con qué prompts."],
    ejemplo=dict(
      quien="Patricia, maestra de 3.º de Primaria", imagen="X2_paisaje.jpg",
      nivel="3.º de Primaria (8-9 años)", area="Ciencias de la Naturaleza · «Las plantas»",
      objetivos=["Identificar las partes de la planta y para qué sirve cada una.",
                 "Describir el ciclo de vida de una planta.",
                 "Reconocer lo que necesita una planta para crecer."],
      criterios="Explica las partes y el ciclo de vida con sus palabras; relaciona el crecimiento con el agua, la luz y la tierra.",
      # 🔴 26-sep · UN PAISAJE, NO UN ITINERARIO. Norberto: «el ejemplo de la actividad 2 es un itinerario (las actividades se
      # hacen en orden); primordialmente pedimos un paisaje, libertad total, sin orden». Fuera los números (1-8) de la imagen
      # (X2_paisaje.jpg: cada planta, solo con el color de su tipo) y de la matriz: cada cruce es una planta, y se entra por
      # la que se quiera.
      paisaje="Un huerto ilustrado en Genially, hecho imagen interactiva: cada planta abre su actividad y se entra por la que "
              "se quiera, sin orden. El color dice solo el tipo: obligatoria (verde, todos la hacen, cuando cada cual decida), "
              "optativa (azul) o voluntaria (amarilla).",
      # (planta, fila de Bloom, columna de inteligencia, tipo, título, tarea) · la planta es su nombre: no hay número ni orden
      cruces=[("Tomate", "Recordar", "Visual-espacial", "obligatoria", "Las partes de la tomatera", "Señala raíz, tallo, hojas, flor y fruto en la foto de la tomatera."),
              ("Lechuga", "Comprender", "Lingüística", "optativa", "¿Para qué sirve cada parte?", "Explícalo con tus palabras en un audio de un minuto."),
              ("Zanahoria", "Analizar", "Lógico-matemática", "voluntaria", "¿Cuánto crece mi planta?", "Medimos la planta cada semana, lo anotamos en una tabla y lo representamos en una gráfica."),
              ("Judía", "Aplicar", "Naturalista", "obligatoria", "Mi judía en un vaso", "Plántala, cuida lo que necesita (agua, luz y tierra) y anota lo que ves."),
              ("Cebolla", "Comprender", "Musical", "optativa", "La canción del ciclo de vida", "Completa la letra con las fases: semilla, germinación, planta, flor y fruto."),
              ("Calabacín", "Evaluar", "Interpersonal", "obligatoria", "¿Dónde crece mejor?", "Por parejas, comparad una planta con luz y otra sin luz, y decidid por qué."),
              ("Fresa", "Crear", "Corporal-cinestésica", "voluntaria", "De semilla a fresa", "Representa con tu cuerpo cómo crece una semilla hasta dar fruto, en un vídeo corto."),
              ("Col", "Crear", "Intrapersonal", "optativa", "Mi diario de jardinero", "Escribe qué has aprendido y qué planta cuidarías tú, y por qué.")],
      ficha=[("Actividad", "La zanahoria · ¿Cuánto crece mi planta? (Analizar × Lógico-matemática)"),
             ("Objetivo", "Reconocer lo que necesita una planta para crecer."),
             ("Tarea", "Medimos la planta cada semana, lo anotamos en una tabla y lo representamos en una gráfica."),
             ("Recursos", "Una regla y la plantilla de la tabla (enlace y captura, porque es propia)."),
             ("Evaluación", "La tabla y la gráfica, con una lista de cotejo."),
             ("Tiempo", "10 minutos a la semana, durante 4 semanas."),
             ("Tipo", "Voluntaria · sin orden: se hace cuando cada cual quiera, antes o después de las demás.")],
      justificacion="En el huerto no hay un orden: cada cual entra por la planta que quiere y decide su camino. Las verdes "
                    "aseguran lo básico para todo el grupo, cuando cada uno lo elija; las azules y las amarillas dejan que "
                    "quien va rápido llegue más lejos y que quien necesita tiempo empiece por lo que le resulta más cercano. "
                    "Por eso hay una de cada inteligencia y los seis niveles de Bloom: nadie se queda sin un sendero."),
    ia=["La **herramienta** de IA usada.", "El **prompt** que usaste.",
        "Una **reflexión** sobre si la respuesta servía y **qué cambiaste**."],
    errores=[("Una presentación, no un paisaje", "Tiene que ser una imagen interactiva; si es una presentación o lineal, no es un paisaje."),
             ("Un itinerario disfrazado", "Si todo va numerado y en orden (1, 2, 3…), es un itinerario. En un paisaje, cada cual entra por donde quiere."),
             ("Menos de seis", "Al menos seis actividades completas, variadas en Bloom y en inteligencias."),
             ("La ficha a medias", "Cada actividad: objetivo, tarea, recursos, evaluación, tiempo y tipo."),
             ("Sin decir el tipo", "Obligatoria, optativa o voluntaria (y si hay que seguir un orden)."),
             ("La IA sin citar", "La herramienta, el prompt y qué cambiaste de su respuesta."),
             ("El paisaje escondido", "En el ePortfolio, a la vista: embebido o enlazado, junto a la matriz.")],
    rubrica=RUBRICA_A2),
}

EVALUACION = [("Actividad %d" % a["n"], a["puntos"], "%s · se lanza en la semana %d, se entrega el último día de la semana %d y se resuelve en la %d" % (a["titulo"], a["sem"], a["entrega"], a["resuelve"]))
              for a in ACTIVIDADES] + [
    ("Tests de tema", "0,8", "Uno por tema, 0,1 cada uno: fijan los conceptos de cada tema"),
    ("Asistencia en directo", "0,6", "Tres clases en directo a lo largo del curso, 0,2 cada una"),
]
EVALUACION_EXAMEN = "Y el examen final, en la semana de exámenes: se construye una plataforma en directo (en la 15 hay simulacro)."
# 🔴 28-sep · EL REPARTO DE LA NOTA FINAL (Norberto): «40 % evaluación continua (tests de final de tema, asistencias más nota
# de actividades) y 60 % examen». La evaluación continua se puntúa sobre 10 (EVALUACION: 4,3 + 4,3 + 0,8 + 0,6).
NOTA_FINAL = {"continua": 40, "examen": 60}
# 🔴 5-oct · LA NOTA, CON UN EJEMPLO, EN UNA RUEDA (Norberto: «al explicar cómo será la nota del estudiante, que hubiera una
# gráfica circular que se llene con cada nota hasta llegar al 100 %… acompáñalo de un ejemplo real: si sacas un 4 en esta
# actividad, un 3 en esta, haces x tests y en el examen tienes un 9, tu nota sería…»). Solo el ejemplo vive aquí: los pesos y
# los máximos salen de ACTIVIDADES, EVALUACION y NOTA_FINAL (la cuenta la hace el build). Notas de cada actividad sobre sus
# puntos; tests y clases en directo, cuántos; el examen, sobre 10.
NOTA_EJEMPLO = {"actividades": [4, 3], "tests": 6, "asistencias": 2, "examen": 9}
# 🔴 28-sep · EN PUA NO HAY EXAMEN. Norberto: «¡Atención! En PUA no hay examen. El 100% de la nota es la ev continua».
# La evaluación continua es la misma (EVALUACION, sobre 10); lo que cambia es que es toda la nota.
NOTA_FINAL_PUA = {"continua": 100, "examen": 0}
# 🔴 28-sep · LA CITA DEL COMANDANTE. Norberto: «que escoja su cita favorita o que genere una automáticamente: "Un gran poder
# conlleva una gran responsabilidad", "Hasta el infinito y más allá"… un banco de frases épicas de películas, libros, gente
# famosa, astronautas». Frases cortas y conocidas, siempre con su autor. Sale en su rótulo, al lado de su nombre.
CITAS_EPICAS = [
    ("Un gran poder conlleva una gran responsabilidad.", "Spider-Man"),
    ("Hasta el infinito y más allá.", "Buzz Lightyear, Toy Story"),
    ("Que la Fuerza te acompañe.", "Star Wars"),
    ("Hazlo o no lo hagas, pero no lo intentes.", "Yoda, Star Wars"),
    ("Es un pequeño paso para el hombre, pero un gran salto para la humanidad.", "Neil Armstrong"),
    ("El fracaso no es una opción.", "Gene Kranz, Apolo 13"),
    ("Veo la Tierra. ¡Es tan hermosa!", "Yuri Gagarin"),
    ("¡Poyejali! ¡Vámonos!", "Yuri Gagarin"),
    ("La Tierra es la cuna de la humanidad, pero no se puede vivir en la cuna para siempre.", "Konstantín Tsiolkovski"),
    ("Somos polvo de estrellas.", "Carl Sagan"),
    ("En algún lugar, algo increíble está esperando a ser descubierto.", "Carl Sagan"),
    ("Encontraremos un camino. Siempre lo hemos hecho.", "Interstellar"),
    ("No entres dócilmente en esa buena noche.", "Dylan Thomas"),
    ("Llegar audazmente donde nadie ha llegado antes.", "Star Trek"),
    ("¡Nunca rendirse, nunca claudicar!", "Héroes fuera de órbita"),
    ("No todos los que vagan están perdidos.", "J. R. R. Tolkien"),
    ("Todo lo que tenemos que decidir es qué hacer con el tiempo que se nos ha dado.", "Gandalf, El Señor de los Anillos"),
    ("Son nuestras elecciones las que muestran lo que somos, mucho más que nuestras habilidades.", "Dumbledore, Harry Potter"),
    ("Lo esencial es invisible a los ojos.", "El Principito"),
    ("Recuerda quién eres.", "Mufasa, El Rey León"),
    ("Sigue nadando.", "Dory, Buscando a Nemo"),
    ("Lo que hacemos en la vida tiene su eco en la eternidad.", "Máximo, Gladiator"),
    ("Oh capitán, mi capitán.", "Walt Whitman"),
    ("Carpe diem. Aprovechad el día.", "El club de los poetas muertos"),
    ("Caminante, no hay camino, se hace camino al andar.", "Antonio Machado"),
    ("El que lee mucho y anda mucho, ve mucho y sabe mucho.", "Miguel de Cervantes"),
    ("La imaginación es más importante que el conocimiento.", "Albert Einstein"),
    ("La educación es el arma más poderosa para cambiar el mundo.", "Nelson Mandela"),
    ("Siempre parece imposible hasta que se hace.", "Nelson Mandela"),
    ("Dadme un punto de apoyo y moveré el mundo.", "Arquímedes"),
    ("Sapere aude: atrévete a saber.", "Horacio"),
    ("Solo sé que no sé nada.", "Sócrates"),
    ("El conocimiento es poder.", "Francis Bacon"),
    ("Vine, vi, vencí.", "Julio César"),
    ("Ad astra per aspera: a las estrellas, por el camino difícil.", "Lema latino"),
    ("No dejes que nadie te robe la imaginación.", "Mae Jemison, astronauta"),
]
# 🔴 22-dic · LA RAMPA DE ENTRADA (propuesta 1 del informe). En la primera promoción, quien hizo tres misiones en las dos primeras
# semanas siguió casi siempre. Al entrar, «Mi nave» enseña UNA cosa: la misión que toca. Se abre entera al completar las tres o al
# acabar la semana `semanas`. La cuenta es del motor (GP.rampa); las palabras, en recluta.js → rampaCaja. Un tipo que no esté
# aquí no tiene rampa: los REGULAR en marcha siguen igual. Los pasos se explican en esas semanas (batería 174).
RAMPA = {"PUA": {"semanas": 2, "pasos": ["L1", "B1", "B2"]}}

# 🔴 22-dic · LA VÍA RÁPIDA PARA QUIEN LLEGA TARDE (propuesta 5). De quien se alistó desde la semana 5, casi la mitad no hizo nada.
# A quien se alista en la semana `desde` o después, «Mi nave» le enseña tres misiones y no todo lo atrasado: las de `elige` y, para
# completar, las más recientes ya explicadas. Dura `semanas` desde su alta o hasta que complete las tres. La cuenta es del motor
# (GP.rampa.tardia); las palabras, en recluta.js → rampaCaja. Quien llegó a tiempo o ya tiene tres misiones no nota nada.
VIA_RAPIDA = {"REGULAR": {"desde": 5, "semanas": 3, "elige": ["A0", "B1"]},
              "PUA":     {"desde": 3, "semanas": 2, "elige": ["L1", "B1"]}}

# 🔴 22-dic · UNA HERRAMIENTA PRINCIPAL POR CLASE (propuesta 4). La queja que más se repitió fue el ritmo: demasiadas herramientas en
# una hora. Por semana (la clave es la del cronograma, `sem`), la única que se practica en directo; las demás, «para saber más». Sale en
# «Tu clase en tres pasos» de la consola. "" = esa semana no hay herramienta nueva.
HERRAMIENTA_CLASE = {
    "REGULAR": {1: "un generador de programaciones con IA", 2: "un generador de imágenes con IA", 3: "un grabador de pantalla",
                4: "Edpuzzle", 5: "Genially", 6: "Genially", 7: "Google Sites", 8: "Google Classroom", 9: "CoRubrics", 10: "un juego adaptado",
                11: "un generador de imágenes con IA, para la insignia", 12: "", 13: "un generador de códigos QR", 14: "Google Arts & Culture", 15: ""},
    "PUA":     {1: "un generador de imágenes con IA", 2: "Edpuzzle", 3: "Genially", 4: "Google Classroom o Sites", 5: "Google Forms",
                6: "un juego digital", 7: "", 8: ""},
}
CIERRE_CLASE_MIN = 60      # a esta altura de la clase, se cierra: ticket y despedida (propuesta 4)

# 🔴 22-dic · EL EXAMEN SE PREPARA CON LOS RETOS (propuesta 11). Qué pieza del examen entrena cada reto. SOLO lo que ya es público en la
# ficha del examen (AYUDA_RETOS["XS"]): portada, logo, dos módulos, tres productos, enlace público y justificación. 🔴 Aquí nunca se
# escribe nada de la rúbrica ni del examen de ejemplo: son reservados y este repositorio es público. El PUA no tiene examen.
EXAMEN_RETOS = [
    ["L1", "el logo, que se hace igual: una idea, una imagen con IA"],
    ["B2", "un producto digital en vídeo"],
    ["L2", "un producto digital: un vídeo con preguntas"],
    ["L3", "la justificación: decir en pocas líneas para qué sirve cada actividad"],
    ["B3", "la plataforma en Genially, con portada y dos caminos"],
    ["B4", "la plataforma en una web, con su material ordenado"],
    ["L5", "un producto digital: un formulario que evalúa"],
    ["B5", "una web con enlace público y tres recursos"],
    ["L6", "un producto digital: un juego adaptado"],
    ["B6", "un producto digital: un juego con niveles"],
    ["L7", "el logo o una carta, con IA"],
    ["B7", "un producto digital: una tarea gamificada"],
    ["L8", "el enlace público: comprobar que lo abre cualquiera"],
    ["B8", "tu Arsenal: todo lo hecho, junto y a mano"],
]

# LO QUE CAMBIA POR TIPO DE GRUPO en los textos de un reto: la web lo pone encima de AYUDA_RETOS y GANCHO_RETOS
# (SG.textosPorTipo). (28-sep: aquí estaba «La batalla final» del PUA, el reto de 90 minutos; salió el 21-dic.)
# 🔴 21-dic · PUA «SÚPER LIGERO» (PER 19054 en adelante). Norberto, con la programación oficial corregida: «ahí debe salir
# exactamente lo que vamos a hacer». Un reto por semana, la «experiencia en mi portfolio» de esa semana; la 8, sin reto; sin
# batalla final (las clases son de 60 minutos). Los retos de un PUA están en RETOS_PUA de Datos.gs; aquí, los textos que
# cambian: B2 lleva dentro el Edpuzzle (en REGULAR es el relámpago L2), B3 ya no parte de un relámpago, B5 es la
# experiencia de Forms (en REGULAR, el relámpago L5) y B7 pide la recompensa con su porqué (en REGULAR, el relámpago L7).
RETOS_TIPO = {"PUA": {
  "B2": {
    "ayuda": "Graba un **videotutorial** corto —de dos a cuatro minutos— sobre un procedimiento de tu área, como si se lo "
             "contaras a alguien que hoy no ha podido venir: un guion breve, la grabación (de pantalla o con el móvil) y una "
             "edición sencilla (Canva, CapCut o Clipchamp). Puedes apoyarte en una IA para el guion, la voz o los subtítulos. "
             "Después, **mételo en Edpuzzle** y añádele dos o tres preguntas justo después de cada paso difícil: pídeselas a una IA "
             "y quédate con las que de verdad comprueban que se ha entendido. Pega el **enlace** de Edpuzzle y llévalo a tu "
             "Bitácora: es la experiencia de Edpuzzle del portfolio.",
    "gancho": "Tu videotutorial, con preguntas dentro en Edpuzzle: que se entienda sin ti delante, y que lo compruebe."},
  "B3": {
    "ayuda": "Diseña en **Genially** un itinerario de aprendizaje: un punto de partida, **dos caminos** para llegar al mismo "
             "objetivo, **una actividad de refuerzo** para quien lo necesite y **una de ampliación** para quien va por delante. "
             "Cada estudiante tiene que poder elegir su camino. Pega el **enlace** (público) y llévalo a tu Bitácora. Es la "
             "experiencia de Genially del portfolio y el esqueleto del paisaje de la Actividad 2 (la matriz 8×6 se hace dentro "
             "de la Actividad).",
    "gancho": "Tu itinerario en Genially: dos caminos, con refuerzo y ampliación."},
  "B5": {
    "ayuda": "Crea una **rúbrica de autoevaluación** para tu alumnado —tres o cuatro criterios, con niveles descritos de forma "
             "observable— y **un formulario de Google Forms** para registrar lo que respondan y seguir su progreso. En clase "
             "verás CoRubrics como una opción posible (convierte la rúbrica en un formulario), pero vale cualquier formulario. "
             "Pega el **enlace** o las **capturas** de las dos piezas y llévalo a tu Bitácora: es la experiencia de Forms del "
             "portfolio.",
    "gancho": "Una rúbrica de autoevaluación y un formulario para seguir el progreso de tu alumnado."},
  "B7": {
    "ayuda": "Gamifica **una tarea real** de tu aula: una **narrativa** corta que la envuelva, una **secuencia de tres retos** y "
             "**una recompensa** —una carta, una insignia…— con su porqué: qué reconoce y por qué merece la pena ganarla. Puedes "
             "diseñarla con IA. Pega el **enlace** y llévalo a tu Bitácora: es la experiencia de recursos de gamificación del "
             "portfolio.",
    "gancho": "Gamifica una tarea real: una historia, tres retos y una recompensa con su porqué."},
}}
EVALUACION_EXAMEN_PUA = "En los grupos PUA no hay examen final: la evaluación continua es el 100 % de la nota."

# ────────────────────────── 🔴 23-sep · LA SESIÓN DE LA SEMANA 1: EL EMBARQUE ──────────────────────────
# Norberto: «esa primera semana es la presentación de la asignatura junto con la primera parte del tema 1. Esa sesión en
# vivo es especial. Debes empezar desde cero, explicando STARGATE, metiendo al estudiante en la narrativa. Mira a ver qué
# vídeo es bueno para empezar. Enseñamos la nave, dejamos tiempo para que se alisten… Para acabar esta parte proyectamos
# dentro de la presentación el ticket de salida y dejamos que lo rellenen. Después vamos a Fôrge. Replantea cómo lo
# harías para tener ese efecto WOW… Explicarás qué se hace cada semana, cuándo empiezan las actividades oficiales y
# cuándo se entregan. Especial hincapié en el ePortfolio». Es el guion del borrador del 22-sep, tal cual lo aprobó.
#
# 🔴 El orden vive AQUÍ, no en el código de la sesión: sesion.js lo lee y monta cada pieza, y la guía lo cuenta con
# su rótulo. (pieza, argumento, tiempo, rótulo para la guía)
#   tiempo: 'ap' apertura (el acto 1 y la llegada a Fôrge) · 'pr' el despegue (el Genially) · 'ci' el cierre (las misiones)
# 🔴 26-sep · LA PRESENTACIÓN DE LA ASIGNATURA, APARTE (sesión 1) · la semana 1 es ya una semana más (sesión 2, Fôrge parte 1).
# Norberto: «me gustaría aislar la sesión 1 (presentación) de la sesión 2 (tema 1 parte 1), aunque sea todo en la misma
# semana. Quiero que tanto el docente como el estudiante tengan a mano la presentación de la asignatura con la información de
# puntuaciones y fechas. Añade una diapositiva de que el proyecto STARGATE es totalmente voluntario… Incide en que la
# asistencia (la que cuenta para nota) y las actividades 1 y 2 se entregan por la plataforma UNIR… Las dudas, en el foro de
# UNIR. Explica brevemente los planetas… en 3 bloques… reorganiza las páginas como consideres mejor». Primero LO OFICIAL (la
# asignatura en tres bloques, la nota con sus fechas, UNIR y el foro); después, EL JUEGO (voluntario, y el embarque de
# siempre). Se abre siempre: sesion.html?pres=1 (el docente, en su banner y en Enlaces; el recluta, en El Archivo y en el
# índice del diferido). Lo de Fôrge (la pregunta de la clase 2, el panel, los retos y las misiones) vive en la semana 1.
SESION_EMBARQUE = [
    ("portada_asig", "", "ap", "**La asignatura**: su nombre, sus ocho temas y sus dos actividades, con tu comandante saludando"),
    ("bloque", "1", "ap", "**Bloque 1 · Creación de contenido** (temas 1 a 3): Fôrge, Ecos y Sendara, qué se trabaja en cada uno y cuándo"),
    ("bloque", "2", "ap", "**Bloque 2 · M-Learning** (temas 4 y 5): Reliae y Umbral"),
    ("bloque", "3", "ap", "**Bloque 3 · Gamificación en el aula** (temas 6 a 8): Ludo, Vínculo y Liminar"),
    ("nota", "", "ap", "**Lo que cuenta para tu nota**, con las fechas de este grupo: las dos actividades, los tests, la asistencia y, en REGULAR, el examen (en PUA no hay: la continua es el 100 %)"),
    # 5-oct · Norberto: «una gráfica circular que se llene con cada nota hasta llegar al 100 %… con un ejemplo real»
    ("nota_ejemplo", "", "ap", "**¿Qué nota sacarías?**: una rueda que se llena nota a nota con un ejemplo (un 4 y un 3 en las actividades, 6 tests, 2 clases y un 9 en el examen) y, al final, cuánto se pierde sin portfolio"),
    ("unir", "", "ap", "**Todo lo evaluable, por la plataforma de UNIR**: la asistencia que puntúa, las dos actividades y los tests"),
    ("dudas", "", "ap", "**Las dudas, en el foro de la asignatura** (UNIR)"),
    ("voluntario", "", "ap", "**Y ahora, el juego: STARGATE es voluntario**. Vivir una gamificación en primera persona, sin ninguna penalización"),
    ("video", "trailer", "ap", "A oscuras, el **tráiler oficial** (1:05)"),
    ("portada", "", "ap", "**Bienvenidos a bordo de La Constancia**, la nave de STARGATE"),
    ("mensaje", "", "ap", "**El mensaje** del Comandante, con tu rótulo"),
    ("video", "sinopsis", "ap", "**Cap. 0 · Sinopsis** (1:47): la historia entera"),
    ("nombres", "", "ap", "**Cuatro nombres**: NEBULA, la Estática, el Capitán de la Nave y su Comandante STARGATE, que eres tú, con tu avatar"),
    ("semana", "", "ap", "**Así es una semana**: la sesión, los retos, la Nave y el ticket"),
    ("video", "bitacora", "ap", "**Misión · La Bitácora** (1:36)…"),
    ("bitacora", "", "ap", "…y **la Bitácora ES el ePortfolio**: su patrón, qué acaba dentro y la plantilla"),
    # 25-sep · Norberto: «embébelo… justo después de la Bitácora (así puede usarla y pegar su enlace al alistarse)»
    ("plantilla", "", "ap", "**La plantilla de la Bitácora**, embebida: la duplican, la hacen suya y pegan su enlace al alistarse"),
    ("nave", "", "ap", "**Su Nave**, enseñada en simulacro"),
    ("alistaos", "", "ap", "**¡Alistaos!**: el código grande y las caras de quien ya está a bordo, en directo"),
    ("llamada", "", "ap", "**La llamada a filas**: su primer fichaje"),
    ("ticket", "p", "ap", "**El ticket de la presentación**, dentro de la diapositiva: lo rellenan ahí mismo"),
    # 27-sep · el primer vuelo de la Ruta de la Estática: de la Cero a Fôrge, con preguntas de la asignatura (borrador)
    ("ruta", "m0", "ap", "**La Ruta · primer vuelo**: la misión de nave hasta Fôrge, con una decena de preguntas de la asignatura (unos 5 minutos)"),
    ("hasta", "forge", "ap", "**Nos vemos en Fôrge**: tu comandante se despide hasta la sesión 2"),
]
# 26-sep · LA ASIGNATURA EN TRES BLOQUES (la presentación). Los títulos de cada tema son los de la programación oficial
# (referencias/PROGRAMACION_SEMANAL_OFICIAL_2026-27.pdf); lo que se trabaja, sus apartados en una línea.
ASIGNATURA = "Creación de Contenidos, Mobile Learning y Gamificación en el Aula"
BLOQUES_ASIGNATURA = [
    ("Creación de contenido", [1, 2, 3], "Crear materiales propios, del texto y la imagen al vídeo y lo interactivo, con la IA como ayudante."),
    ("M-Learning", [4, 5], "El aula en el móvil: compartir, comunicarse y evaluar con dispositivos móviles."),
    ("Gamificación en el aula", [6, 7, 8], "Jugar para aprender: el juego, la gamificación y las realidades aumentada y virtual."),
]
TEMARIO = {
    1: ("Creación de contenido multimedia", "Texto, imagen, audio, infografías y presentaciones multimedia."),
    2: ("El vídeo como recurso educativo", "El videotutorial, crear y editar vídeo, y el aula invertida."),
    3: ("Creación de contenidos interactivos", "Presentaciones y recursos interactivos, y paisajes de aprendizaje."),
    4: ("M-learning: aprender con dispositivos móviles", "Herramientas para difundir contenidos y comunicarse, y apps educativas."),
    5: ("La evaluación con los dispositivos móviles", "Tipos de evaluación, registro sistemático, rúbrica digital y ePortfolio."),
    6: ("El juego y el aprendizaje basado en el juego", "El ABJ, adaptar juegos tradicionales y crear juegos digitales."),
    7: ("Gamificación", "Sus elementos básicos, la microgamificación, la gamificación profunda y su gestión."),
    8: ("Realidad aumentada y realidad virtual", "La RA en el aula, iniciarse en la RV y la realidad mixta."),
}

# 18-sep · LAS SECCIONES DE LA SESIÓN EN DIRECTO. Norberto: «que cada sección tenga un nombre propio, independientemente
# de si aparece una cosa u otra en función de la semana… y que cada docente pueda marcar con una checkbox lo que quiere
# usar en su presentación. Por defecto, todo completo». Clave, nombre y qué trae. Las lee la sesión (para quitar lo que
# el docente quite) y la consola (la rueda de «1 · Empezar la clase», en el Puente de la Nave del Comandante).
# 24-sep · Norberto: «tenemos un planeta de la Estática, mete esa imagen en la semana 15». La semana sin tema (el repaso)
# lleva este planeta donde las demás llevan el suyo: la portada de la sesión, la tira de la presentación y el banner.
PLANETA_FIN = ("estatica", "La Estática", "La liberación")

# 24-sep · LA TRIPULACIÓN CERO, UNO A UNO (para la página del tripulante en la sesión). La historia sale de
# NARRATIVA_V3_LA_CERO.md (la sinopsis de cada fragmento), en corto; la cita, de CITAS (_build_site.py).
TRIPULANTES = {
 "P1_bran":  ("Bran Okafor", "El Forjador", "Durante años quemó sus bocetos porque «no estaban listos». En Fôrge, un esquema suyo a medio acabar, compartido a tiempo, guió a un refugio entero a través de la tormenta.", "Lo imperfecto compartido vale más que lo perfecto guardado."),
 "P2_tomas": ("Tomás Reyer", "El Cronista", "Cada noche grababa un mensaje para Lena, su hija en la Tierra, sabiendo que quizá no volvería. Sus grabaciones enseñan hoy a gente que él nunca conoció.", "Un buen vídeo es tu voz enseñando cuando tú ya no estás."),
 "P3_sylla": ("Sylla Bren", "La Rastreadora", "Su hermano gemelo «no servía para estudiar»: solo era que la única ruta ofrecida no era la suya. Trazó los 48 senderos de Sendara para que nadie más se quedara fuera del mapa.", "No hay una sola ruta."),
 "P4_amara": ("Amara Sol", "La Operadora", "Una vez retuvo un informe tres días «para pulirlo»; cuando lo envió, ya no quedaba nadie para leerlo. Desde entonces mantiene el canal abierto, aunque le tiemble la voz.", "Compartir a tiempo salva más que compartir perfecto."),
 "P5_vera":  ("Vera Khal", "La Médica", "Aprendió a medir sin humillar: su historia clínica de mundos es la primera Bitácora rigurosa, y su rúbrica del silencio predijo dónde golpearía la Estática.", "Evaluar es mirar con método a alguien que te importa."),
 "P6_joran": ("Joran Pike", "El Ingeniero-jugador", "Lo llamaban frívolo: «siempre jugando». Convirtió el simulacro de evacuación en un juego, y la noche de verdad los niños del refugio escaparon riendo por una ruta que conocían de memoria.", "El juego es el ensayo general del miedo."),
 "P7_mara":  ("Mara Voss", "El Mando", "Guarda medallas de una guerra que preferiría no haber ganado. Por eso en la Cero las insignias no premian obediencia. Fue ella quien propuso quedarse.", "Una insignia registra un acto con significado."),
 "P8_noa":   ("Noa Lieth", "La Arquitecta de capas", "Construía realidades superpuestas para que un mundo pudiera ensayar su futuro antes de vivirlo. Su fragmento es La Última Noche: la votación de las ocho manos y la decisión de quedarse.", "Enseñar futuros."),
}

# 🔴 5-oct · LO QUE SALE DE SERIE (Norberto: «elimina por defecto la diapositiva de la cuenta de estudiante fantasma, va a liar
# más que otra cosa… quizá no es necesario mostrar el ranking todas las sesiones, o quién ha hecho los retos… mostrar por
# defecto esa información cuando empecemos un tema nuevo. No quiero borrarlas, solo desactivar algunas por defecto para no
# agobiar de primeras a los docentes»). Un 4.º campo opcional: "off" = apagada de serie (el docente la enciende en la rueda);
# "tema" = solo en la primera clase de cada tema (o en todas, si la marca así). Lo que el docente quite, no sale nunca.
# Y después, con su sí: el mensaje de la semana, apagado (ya le sale a cada recluta en su Nave); la oferta, al empezar tema.
SESION_SECCIONES = [
    # 🔴 10-oct · EN EL ORDEN EN QUE SALEN EN LA CLASE (sesion.js, construir): la rueda «Configurar las diapositivas» las enseña así y
    # cada docente las reordena arrastrando (GamificaPro sdk/ordena.js; su orden, en stargate.modOrdenSesion). La primera (la portada)
    # y la última («En directo») no se mueven: con el ticket de salida y «Hasta pronto», van siempre al principio y al final.
    ("portada", "Portada", "El planeta de la semana y el capítulo de la historia."),
    ("unete", "Únete a la clase", "Semanas 1 y 2: el código y el enlace para alistarse, y «Copiar invitación» para el chat."),
    # 23-sep · solo en la semana 1: la presentación de la asignatura dentro de la historia
    ("embarque", "El embarque", "Semana 1: quiénes son, el viaje, cómo es una semana, lo que puntúa y la Bitácora."),
    ("llamada", "Llamada a filas", "Fichar la asistencia al empezar."),
    # 23-sep · la pregunta de la clase (calendario oficial): el comandante del docente y la pregunta en grande (24-sep: tras la llamada)
    ("pregunta", "La pregunta de la clase", "La pregunta del calendario oficial, con tu comandante. La resuelves tú en clase."),
    ("ticket", "Ticket de salida", "Lo que dijisteis al salir (o el ticket para rellenar)."),
    ("mensaje", "Mensaje de la semana", "La transmisión con el logo de STARGATE (a cada recluta ya le sale en su Nave).", "off"),
    ("videos", "Vídeos de apertura", "La sinopsis, la Bitácora o la entrada al planeta."),
    ("repaso", "Repaso de la semana anterior", "Quién hizo cada misión la semana pasada.", "tema"),
    ("clasificacion", "Clasificación", "Han movido ficha, la semana, el top 5 y los escuadrones.", "tema"),
    ("coleccion", "Coleccionistas", "Quién va más avanzado en su colección.", "tema"),
    ("simulador", "La sala de Joran", "Los récords de la clase en las máquinas de Joran.", "tema"),
    ("votacion", "Votación", "La votación de la semana, si la hay."),
    ("oferta", "Oferta de la semana", "La rebaja de esta semana en el Mercado (si la hay).", "tema"),
    # 🔴 11-dic · LA MISIÓN ESPECIAL, SIEMPRE ENCENDIDA. La Encuesta Bitácora iba en «Novedades» y en el aula de Norberto esa sección
    # estaba apagada: en su clase no salió. Norberto: «asegúrate de que esté encendido para todos los docentes para que no vuelva a
    # pasar». Modo "siempre": nadie la apaga (ni la sección ni el ojo), y solo sale mientras haya una novedad con `mision` en fechas.
    ("misionespecial", "Misión especial", "La misión con recompensa del momento (como la Encuesta Bitácora), mientras dure. Va siempre: no se puede apagar.", "siempre"),
    ("novedades", "Novedades de la semana", "Lo que se abre en la Nave esta semana."),
    # 5-oct · la Nave de un recluta de mentira, en simulacro, dentro de la clase: aparte de las novedades y apagada de serie
    ("naveejemplo", "La Nave de ejemplo", "La Nave de un recluta de mentira, para enseñarla en clase (lo que compras o registras ahí no cuenta).", "off"),
    # 27-sep · el reto entre escuadrones: semana 11, el lanzamiento; semana 12, el resultado (borrador)
    ("asedio", "El Asedio", "Semana 11: el reto entre escuadrones. Semana 12: el podio y el salón de héroes y heroínas."),
    ("despegue", "El despegue", "Tu Genially: la teoría y la práctica guiada."),
    ("herramientas", "Herramientas para jugar", "Tema 6 (semana 10): Kahoot, Wayground, Blooket, Gimkit, Wordwall y Neural Quiz, tras el despegue."),
    ("misiones", "Misiones", "El vídeo del planeta, la misión y los retos que se lanzan."),
    # 21-sep · solo en las semanas que lanzan una actividad (la 2 y la 6): qué pide y qué retos la construyen
    ("actividad", "La misión mayor", "La actividad que puntúa y los retos que ya le han hecho un trozo; y su entrega, las semanas antes."),
    # 24-sep · Norberto: «haz hincapié en el fragmento: dedica una página entera al personaje, su misión, y haz referencia
    # al fragmento prohibido para que lo desbloqueen»
    ("tripulante", "El tripulante", "Quién es el tripulante que se recupera esta semana, su historia y cómo se desbloquea su fragmento."),
    ("recompensa", "Recompensa", "Las insignias que se entregan esta semana."),
    ("cierre", "Cierre del planeta", "El vídeo de cierre y la recompensa del bloque."),
    # 27-sep · la misión de nave al cerrar cada tema (y tras la presentación, y Vaeon en la última clase) · borrador
    ("ruta", "La Ruta de la Estática", "Al cerrar cada tema: la misión de nave hasta el planeta siguiente (unos 5 minutos, una decena de preguntas). Tras la presentación, el primer vuelo; en la última clase, Vaeon."),
    # 27-sep · el juego del final de cada clase: tú lo configuras y lo lanzas; la clase, desde el móvil (borrador)
    ("directo", "En directo", "El juego del final: cada recluta desde su móvil, con su personaje. Tras el ticket."),
]

# ────────────────────────── 🔴 11-nov · LA LECCIÓN: EL BLOQUE CENTRAL SIN GENIALLY ──────────────────────────
# Norberto: «Quiero hacer COMPLETAS las presentaciones. Ahora mismo tenemos intro, actividades y outro. La parte central es
# Genially. Me gustaría poder prescindir de Genially y hacerlo todo dentro de nuestra plataforma… Son clases muy prácticas
# con mínimo de teoría». Y: «este encargo va a afectar de momento SOLO a mis grupos, así lo pruebo tranquilamente antes de
# embarcar al resto de docentes». Estructura elegida (11-nov): gancho (la pregunta de la clase, que ya existe) → lo mínimo →
# míralo hecho → manos a la obra (con cronómetro) → el puente al reto o la actividad (las misiones, que ya existen).
# Donde hay lección, va en lugar del Genially del despegue (sección «despegue»: se apaga y se mueve igual en la rueda).
# Fuentes: el temario oficial (Temario y actividades/Tema 3.pdf, con sus ejemplos y enlaces) y el enunciado de la Actividad 2.
#
# LECCION_AULAS: dónde sale, de estreno. (PER, Comandante): None = todo el grupo. En PER 16450 están Norberto (grupos 25 y 55,
# «Norberto Cuartero») y Caridad: solo el aula de él. `?leccion=1` en la URL la enseña en cualquier grupo, para mirarla.
LECCION_AULAS = [("per-16450", "Norberto Cuartero"), ("demo-stargate", None)]

# 🔴 7-dic · HERRAMIENTAS PARA JUGAR Y NEURAL QUIZ, TRAS EL DESPEGUE (Norberto: «en el tema 6 de juego, añade logos y enlaces directos y
# descripciones de varias herramientas, kahoot, wayground, wordwall, gimkit, blooket… Habla de NEURALQUIZ, explica qué es y dedica un par
# de diapositivas»). Van justo después del Genially (o de la lección), en su propia sección («herramientas»: la rueda la apaga y la
# mueve), para todo el profesorado. Cada tarjeta aparece al pasar (→ o pulsando). Los logos y las imágenes son los de Neural Quiz
# (~/Proyectos/NeuralQuiz/public), copiados en assets/img/herramientas; los enlaces, los del Genially del tema 6.
# Por semana: {sem: [diapositiva]}; cada una, {k, rot, kicker, titulo, sub, tipo: "cartas" | "neural", …}.
HERRAMIENTAS_SESION = {
    10: [
        {"k": "jugar-1", "rot": "Para jugar (1)", "tipo": "cartas", "kicker": "Tema 6 · Herramientas para jugar en clase",
         "titulo": "Concursos en directo", "sub": "La pregunta en el proyector y cada recluta responde desde su móvil, con un código.",
         "cartas": [
             {"nom": "Kahoot!", "logo": "kahoot", "url": "https://kahoot.com/", "web": "kahoot.com",
              "que": "El concurso de siempre: preguntas con tiempo, respuestas por colores y el ranking tras cada pregunta.",
              "para": "Arrancar o cerrar una clase con ritmo y ruido."},
             {"nom": "Wayground", "logo": "wayground", "url": "https://wayground.com/admin", "web": "wayground.com", "antes": "antes Quizizz",
              "que": "Cada uno ve las preguntas en su pantalla y avanza a su ritmo; tú ves el progreso de la clase en directo.",
              "para": "Repasar sin prisas, en clase o como tarea, con informe por pregunta."},
             {"nom": "Blooket", "logo": "blooket", "url": "https://www.blooket.com/", "web": "blooket.com",
              "que": "Las preguntas van dentro de minijuegos: acertar da ventaja en el juego (defender la torre, buscar oro…).",
              "para": "Enganchar a quien se aburre con un test de toda la vida."},
         ]},
        {"k": "jugar-2", "rot": "Para jugar (2)", "tipo": "cartas", "kicker": "Tema 6 · Herramientas para jugar en clase",
         "titulo": "Estrategia y plantillas", "sub": "Cuando el juego pide algo más que responder rápido.",
         "cartas": [
             {"nom": "Gimkit", "logo": "gimkit", "url": "https://www.gimkit.com/", "web": "gimkit.com",
              "que": "Cada acierto da dinero que se invierte en mejoras: además de saber, hay que decidir.",
              "para": "Partidas por equipos; y en KitCollab, el alumnado propone las preguntas."},
             {"nom": "Wordwall", "logo": "wordwall", "url": "https://wordwall.net/es", "web": "wordwall.net",
              "que": "Escribes el contenido una vez y cambias de plantilla con un clic: ruleta, emparejar, anagrama, sopa de letras…",
              "para": "Proyectarlo, que lo jueguen solos o imprimirlo."},
             {"nom": "¿Cuál elijo?", "icono": "brujula",
              "que": "¿Repaso rápido? Kahoot. ¿Cada uno a su ritmo? Wayground. ¿Enganchar? Blooket o Gimkit. ¿Variedad o papel? Wordwall.",
              "para": "Y tus preguntas pasan de una a otra con Neural Quiz (lo vemos ahora)."},
         ]},
        {"k": "neural-1", "rot": "Neural Quiz", "tipo": "neural", "kicker": "Tema 6 · Una herramienta de la casa",
         "titulo": "Neural Quiz", "img": "neuralquiz-portada", "url": "https://neuralquiz.mistercuarter.es", "web": "neuralquiz.mistercuarter.es",
         "sub": "Crea, convierte y juega cuestionarios en clase. Gratis y sin anuncios.",
         "puntos": [
             {"icono": "rayo", "t": "Crea", "d": "Preguntas con IA a partir de un tema, un PDF, una web o un Excel."},
             {"icono": "enlace", "t": "Convierte", "d": "Trae un Kahoot, un Wayground o un Blooket y llévalo a otra: Kahoot, Wayground, Blooket, Wordwall, Genially, Google Forms, Socrative…"},
             {"icono": "hecho", "t": "Sin rehacer", "d": "Lo que ya tienes hecho en una herramienta te sirve en todas."},
         ]},
        {"k": "neural-2", "rot": "Neural Quiz: jugar", "tipo": "neural", "kicker": "Tema 6 · Neural Quiz",
         "titulo": "Y además, se juega", "img": "neuralquiz-sala", "fondo": True, "url": "https://neuralquiz.mistercuarter.es", "web": "neuralquiz.mistercuarter.es",
         "sub": "Tus preguntas, dentro de un juego.",
         "puntos": [
             {"icono": "dados", "t": "La sala de juegos", "d": "Minijuegos con las preguntas que eliges, en el proyector o como reto en casa, a su ritmo (también las máquinas de la sala de Joran)."},
             {"icono": "envivo", "t": "En directo", "d": "Cada estudiante desde su móvil, con su alias: competitivo, por equipos o cooperativo contra el Olvido."},
             {"icono": "diana", "t": "Pruébalo hoy", "d": "Convierte un cuestionario tuyo y juégalo con la clase antes de que acabe la sesión."},
         ]},
    ],
}
# 11-nov · EL FEEDBACK DE LA ACTIVIDAD 1, PARA EL ALUMNADO (Norberto, en clase: «cuando inicien sesión solo mi grupo, ponles que
# el comandante les diga revisa el feedback de la actividad 1 y que lo puedan consultar en el panel, al igual que pueden consultar
# otras actividades»). Es el Informe de la Misión 1 (los mismos datos, _informe_mision1.py) en una página para reclutas
# (feedback-mision1.html, puerta de sesión). Quién lo ve en su Nave (aviso del Comandante + Archivo → Sesiones), como la lección.
FEEDBACK_M1_AULAS = [("per-16450", "Norberto Cuartero"), ("demo-stargate", None)]
# 11-nov (2) · LA PRÁCTICA EN VIVO: «me he atascado» y la galería (Norberto eligió estas dos de las cuatro propuestas). Va sobre la
# pregunta en directo que ya existía (modClase, sala envivo: lanzarPregunta / responderPregunta / vigilarRespuestas): sin
# servidor nuevo. El docente la abre desde «Manos a la obra»; al recluta le salta en la Nave y en la sesión con dos botones
# (los textos de abajo, tal cual) y una caja para pegar su enlace; puede cambiarla mientras siga abierta. Una respuesta con
# enlace va a la galería; «Me he atascado» se cuenta y se nombra en la diapositiva para ir a ayudarle.
PRACTICA_EN_VIVO = dict(prefijo="Manos a la obra · ", texto="pega aquí el enlace de lo que has creado cuando lo tengas.",
                        atascado="Me he atascado", voy="Voy bien")
# 11-nov (3) · LA MATRIZ DE LA CLASE, EN VIVO (Norberto eligió «Matriz en vivo» de las herramientas propuestas). Como el tablero de
# la práctica, va sobre la pregunta en directo de siempre: el texto empieza por `prefijo` y sigue el tema que escribe el docente.
# Cada recluta manda UN cruce (lo puede cambiar): «inteligencia × nivel · su idea». Las listas son las de INTELIGENCIAS y BLOOM.
MATRIZ_EN_VIVO = dict(prefijo="Matriz en vivo · ", tema="El agua", separa=" · ", por=" × ",
                      pista="Elige un talento y un nivel, y escribe tu actividad en una frase.")
# Cada lección, por semana del grupo (REGULAR). Tipos de diapositiva (los pinta la pieza del motor, GamificaPro sdk/leccion.js;
# sesion.js → diasLeccion le pone la piel):
#   tarjetas · (kicker, titulo, tarjetas=[(titulo, texto)], pie)            · todas iguales, de un vistazo
#   piezas   · (talentos, niveles, pie) las 8 inteligencias y los 6 niveles de Bloom (de INTELIGENCIAS y BLOOM: un dato, un sitio)
#   matriz   · la matriz 8×6 con un ejemplo: cada casilla con actividad se pulsa y se lee
#   ejemplos · tarjetas con «Verlo aquí» (visor dentro de la diapositiva) y «Abrir aparte»
#   manos    · manos a la obra: pasos numerados, consejo y cronómetro (el del relámpago)
#   ia       · la IA como ayudante: el prompt para copiar y lo que decide tu criterio
#   lista    · la lista de comprobación (se marca en pantalla; no se guarda)
#   galeria  · lo que han creado: los enlaces que pegan en el tablero de la práctica (PRACTICA_EN_VIVO), con el visor
#   matrizvivo · la matriz DE LA CLASE: el docente escribe un tema y cada recluta manda un cruce desde el móvil (MATRIZ_EN_VIVO)
LECCIONES = {
 # ── 15-nov · TEMA 1 · FÔRGE (semanas 1 y 2) y TEMA 2 · ECOS (semanas 3 y 4), para el próximo grupo (Norberto: «Sí, hazlos»).
 # Fuentes: el temario (Tema 1.pdf y Tema 2.pdf), el Genially de cada tema (y el «04 Tema 2A»), el enunciado de la Actividad 1
 # y los retos. 1: la programación de aula con IA en un documento académico (relámpago «La hoja de ruta»); 2: del boceto a la
 # imagen (relámpago «Del boceto a la forja») y la lista de la Actividad 1; 3: el videotutorial, guion y primera toma (reto
 # «El eco que enseña»); 4: el videoquiz en Edpuzzle (relámpago «El vídeo que pregunta»). Fuera: trabajos de estudiantes con
 # nombre, enlaces de afiliado y la Actividad 1 vieja (videotutorial) que aún traía el Genially.

 1: dict(tema=1, parte="Tema 1 · 1.ª parte", titulo="Tu hoja de ruta, en un documento", dias=[
   dict(tipo="tarjetas", rot="Cuatro preguntas", kicker="Lo mínimo", titulo="Una programación de aula, en cuatro preguntas",
        notas=["Pregunta rápida al chat: ¿quién tiene ya una unidad programada este curso? Esa vale para hoy.",
               "Que cada cual piense ya en una unidad **real**: de ella salen la Actividad 1 y la Actividad 2.",
               "No hace falta jerga curricular: si responden a las cuatro preguntas, la programación existe."],
        tarjetas=[("¿Para quién?", "Etapa, curso y área, y cómo es **tu grupo**: cuántos son, qué ritmos y qué necesidades."),
                  ("¿Qué aprenderán?", "Los **objetivos** y los **contenidos** de tu currículo, con sus **criterios de evaluación**."),
                  ("¿Cómo?", "Las **actividades** en orden, la metodología y cuántas **sesiones** lleva cada parte."),
                  ("¿Cómo lo sabré?", "La **evaluación**: con qué instrumento (rúbrica, lista de cotejo, observación) y cuándo.")],
        pie="Una unidad **real** de tu aula: de ella salen las dos Actividades del curso."),
   dict(tipo="tarjetas", rot="Documento académico", kicker="Lo mínimo", titulo="Un documento académico, en cuatro funciones",
        notas=["Enséñalo en vivo en cualquier documento: aplica Título 1, inserta el índice, cambia un título y actualízalo.",
               "Compartir es lo que más falla en las entregas: dedica un minuto a «Cualquier persona con el enlace».",
               "El temario cita la IA así: Microsoft. (2024). Copilot (versión del 23 mayo) [Modelo de lenguaje amplio]."],
        tarjetas=[("Estilos", "**Título 1**, **Título 2** y texto normal, en vez de negrita a mano. Cambias uno y cambian todos."),
                  ("Índice automático", "Sale de los estilos en dos clics y se **actualiza** solo. También el de figuras y tablas."),
                  ("Citas y referencias", "En **APA**, también lo hecho con IA. Word, **Zotero** o **Mendeley** ayudan; revisa lo que generan."),
                  ("Enlace que abre", "Compartir → **Cualquier persona con el enlace**. Pruébalo en **incógnito** antes de enviarlo.")],
        pie="Lo pide la Actividad 1: la **plantilla**, sus **estilos** y el **índice automático**."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Las herramientas de hoy, por dentro",
        notas=["Abre el artículo de Profesor Productivo y enseña cómo se forma el prompt al marcar casillas.",
               "La biblioguía de la Complutense es la referencia para citar la IA todo el curso: que la guarden."],
        ejemplos=[("Generador de prompts para unidades didácticas", "Profesor Productivo · blog",
                   "Marcas rol, tema y metodología en una hoja de cálculo, y el prompt se escribe solo.",
                   "https://profesorproductivo.com/blog/generador-de-prompts-para-unidades-didacticas-con-chat-gpt/", "aparte"),
                  ("La plantilla del generador", "Profesor Productivo · Hojas de cálculo de Google",
                   "Haz tu copia: es la que usamos hoy en «Manos a la obra».",
                   "https://docs.google.com/spreadsheets/u/0/d/1BiuMbvsbTedZdBLMsCd5pRbVbID2tgyJhb1iPvyhnHs/copy", "aparte"),
                  ("Citar la IA en APA 7", "Biblioguías · Universidad Complutense",
                   "Cómo citar y referenciar un texto o una imagen generados con IA.",
                   "https://biblioguias.ucm.es/estilo-apa-septima/citar_inteligencia_artificial", "aparte"),
                  ("Citar y crear bibliografía con Word", "UNIR · vídeo",
                   "Las citas y la bibliografía automáticas de Word, paso a paso.",
                   "https://unir.cloud.panopto.eu/Panopto/Pages/Embed.aspx?id=8628b1c0-e940-4307-adf4-b0ca00cba4c3", "aparte")]),
   dict(tipo="ia", rot="La IA te ayuda", kicker="La IA, de ayudante", titulo="Revisa tu programación con IA… y decide tú",
        notas=["Pruébalo en directo con la programación que te pase alguien de la clase.",
               "La IA inventa normativa y referencias con mucha seguridad: todo lo que cite, se comprueba."],
        prompt="Actúa como docente experto en [etapa] y revisa esta programación de [área y curso] para [comunidad autónoma]: "
               "[pega tu programación]. Dime si los objetivos, las actividades y la evaluación están alineados; qué actividades "
               "no caben en [número] sesiones; y una medida de atención a la diversidad para [necesidad de tu grupo]. No la "
               "reescribas: señala y justifica cada cambio.",
        criterio=["¿Coincide con **tu currículo** (el de tu comunidad)?", "¿Lo harías **de verdad** con tu grupo y tu tiempo?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="L0", rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu programación de aula, con IA, en 15 minutos", minutos=15,
        notas=["Comparte pantalla y hazlo tú a la vez con una unidad tuya: el generador, el chat y el documento.",
               "Abre el tablero al empezar; a los 15 minutos, que peguen su enlace aunque esté a medias. Es el relámpago «La hoja de ruta».",
               "Quien no esté dando clase, que use la unidad de sus prácticas o una que le gustaría dar."],
        pasos=[("Elige tu unidad", "una **real**, de tu aula o la próxima que vas a dar: etapa, curso, área y tema."),
               ("Copia el generador", "la plantilla de Profesor Productivo: Archivo → **Hacer una copia**. Marca rol, tema y metodología."),
               ("Completa el prompt", "con lo que no trae: **tu grupo**, cuántas **sesiones** y tu **comunidad** (su currículo)."),
               ("Pídeselo a la IA", "pégalo en **ChatGPT**, **Gemini** o **Copilot** y guarda el enlace del chat: es tu evidencia."),
               ("Revisa y quita", "lo que no harías con tu grupo, lo que no está en tu currículo y lo que no puedas comprobar."),
               ("Pásalo a un documento", "Google Docs o Word, con **Título 1** y **Título 2** en cada apartado e **índice automático**."),
               ("Compártelo", "**Cualquier persona con el enlace · Lector**, ábrelo en **incógnito** y pega el enlace en el tablero.")],
        consejo="¿Sin IA o sin cuenta? Vale un documento con seis apartados: nivel, área, objetivos, contenidos, actividades y "
                "evaluación. **Que exista hoy**; se mejora después."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Vuestras hojas de ruta",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Abre dos o tres: ¿se abren sin pedir permiso? ¿Se ven los apartados y el índice?"]),
 ]),
 2: dict(tema=1, parte="Tema 1 · 2.ª parte", titulo="Del boceto a la imagen", dias=[
   dict(tipo="tarjetas", rot="Para qué una imagen", kicker="Lo mínimo", titulo="Una imagen que se usa, no que adorna",
        notas=["Pregunta rápida: ¿qué dibujas cada curso en la pizarra? Esa es una buena candidata para hoy.",
               "El visual thinking da un paso más: que sea el alumnado quien dibuja sus apuntes (Additio App, 2024)."],
        tarjetas=[("Ilustrar", "Una escena o una ficha que **describir**, contar o comparar: buscar diferencias, narrar lo que pasa."),
                  ("Organizar", "Un **mapa mental** o un esquema que ordena las ideas de un tema y cómo se relacionan."),
                  ("Ordenar", "Una **línea temporal** o un cronograma: épocas, fases de un proyecto o los pasos de una tarea."),
                  ("Explicar un proceso", "Una **infografía** o un GIF que se mueve: el ciclo del agua, el recorrido de la sangre.")],
        pie="En la Actividad 1, el alumnado **necesita la imagen para hacer la tarea**: si la quitas, la tarea no se puede hacer."),
   dict(tipo="tarjetas", rot="Cuatro caminos", kicker="Lo mínimo", titulo="Cuatro caminos para conseguir tu imagen",
        notas=["Las herramientas cambian cada mes: cuenta para qué sirve cada una, no sus menús.",
               "Ética, como dice el temario: ni caras reales del alumnado ni imágenes con derechos de otros.",
               "Para el segundo recurso de la Bitácora (texto, audio o infografía) valen también ElevenLabs (voz), Suno (música) o Gamma."],
        tarjetas=[("Buscar", "En bancos libres: **Pixabay**, **ARASAAC** (pictogramas) o **Flaticon**. Mira la **licencia** y cita."),
                  ("Retocar", "**remove.bg** quita el fondo; **Magic Eraser** borra lo que sobra; **Canva** lo compone todo."),
                  ("Generar", "Desde un texto: **Copilot**, **Gemini**, **ChatGPT** o **Leonardo**. La primera versión casi nunca sirve."),
                  ("Esquematizar", "**Napkin** convierte un párrafo en diagrama; **MindMeister**, unas ideas en mapa mental.")],
        pie="Con IA o sin ella, **tú respondes** de lo que enseñas: derechos de autor, datos personales y errores."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Imágenes que trabajan en el aula",
        notas=["Abre el ejemplo resuelto: fíjate en la tabla técnica, con el prompt inicial y su iteración.",
               "La plantilla del portfolio, con «Verlo aquí»: es la base de la Bitácora para quien no quiera empezar de cero."],
        ejemplos=[("Ejemplo resuelto de la Actividad 1", "Educación Infantil · 4-5 años",
                   "Los números del 1 al 10 con forma de animal: planificación, prompts CRAFT, tablas y citas.",
                   "https://docs.google.com/document/d/1Lddc41MNYvAXsSLhp4vyrxAtVVWQpS3n/edit?usp=sharing", "aparte"),
                  ("Visual thinking en el aula", "Ana Aguilar · Proyecto Simbiosis",
                   "Su experiencia: apuntes visuales de su alumnado y las herramientas que usa.",
                   "https://proyectosimbiosis.colectivocrecet.com/blog/visual-thinking-en-el-aula/", "aparte"),
                  ("Portfolio MUTECD", "Plantilla oficial · Genially",
                   "La plantilla de la Bitácora: duplícala y cambia colores, foto y textos.",
                   "PORTFOLIO"),   # PLANTILLA_EPORTFOLIO (un dato, un sitio)
                  ("Podcast Aula de Infantil", "Canal de aula · iVoox",
                   "Las canciones de clase, juntas en un canal para el alumnado y las familias.",
                   "https://www.ivoox.com/podcast-podcast-aula-infantil_sq_f153563_1.html", "aparte")]),
   dict(tipo="ia", rot="La tarea, con IA", kicker="La IA, de ayudante", titulo="De la imagen a la tarea, con IA… y decide tú",
        notas=["Pruébalo con una imagen que te pase alguien de la clase y elegid entre todos el mejor enunciado.",
               "El enunciado para el alumnado es el producto de la Actividad 1: la IA propone, el docente redacta."],
        prompt="Actúa como docente de [etapa y curso]. Tengo esta imagen: [descríbela o adjúntala], creada para trabajar "
               "«[tema]». Mi objetivo es: [objetivo]. Propón tres enunciados de tarea para mi alumnado que no se puedan hacer "
               "sin mirar la imagen, con verbos de acción (señala, clasifica, describe, compara, explica), en un lenguaje "
               "adecuado a [edad] y con cómo evaluaría cada uno.",
        criterio=["¿La tarea **necesita la imagen** para hacerse?", "¿Encaja con **tu objetivo** y con la edad de tu alumnado?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**: va a tu tabla técnica."]),
   dict(tipo="manos", reto="L1", rot="Manos a la obra", kicker="Manos a la obra", titulo="De tu boceto a la imagen, con IA", minutos=15,
        notas=["Hazlo tú a la vez con un boceto en papel hecho delante de ellos: que vean que la primera versión falla.",
               "Abre el tablero al empezar; a los 15 minutos, que peguen el antes y el después aunque no sea perfecto.",
               "Es el relámpago «Del boceto a la forja»: quien lo hace hoy ya tiene media tabla técnica."],
        pasos=[("Saca tu boceto", "un dibujo en papel, unas notas o una foto: **lo que ya tienes a medias**. Hazle una foto."),
               ("Decide la finalidad", "qué hará tu alumnado con la imagen: **señalar**, describir, ordenar o explicar."),
               ("Escribe el prompt", "con un modelo (**CRAFT**): contexto educativo, rol, qué imagen, formato y tono. Adjunta el boceto."),
               ("Genera", "en **Copilot**, **Gemini** o **ChatGPT**. Guarda la primera versión y el **enlace del chat**."),
               ("Itera al menos una vez", "corrige lo que falla: etiquetas inventadas, letra pequeña, colores o idioma."),
               ("Elige con criterio", "la versión que sirve a **tu tarea y tu nivel**, y explica por qué en dos líneas."),
               ("Antes y después", "el boceto y la versión elegida, juntos en una captura o un documento: pégalo en el tablero.")],
        consejo="¿Mejor un logo de tu palabra clave? También vale. Guarda los **prompts**, las **versiones** y el **enlace del "
                "chat**: son la tabla técnica de la Actividad 1."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Del boceto a la forja",
        notas=["Se llena con los antes y después que pegan en el tablero de «Manos a la obra».",
               "Abre dos o tres y pregunta: «¿Qué tarea haría tu alumnado con esta imagen? ¿Se podría hacer sin ella?»."]),
   dict(tipo="lista", rot="¿Está listo?", kicker="Antes de entregar", titulo="¿Tu Actividad 1 está lista?",
        notas=["Es lo que pide el enunciado de la Actividad 1: que la repasen antes de entregar.",
               "El PDF se sube al aula de la UNIR antes de la fecha límite; el ePortfolio va enlazado dentro.",
               "La rúbrica entera y el ejemplo de Pilar están en la sesión de la Actividad 1."],
        items=["La **planificación**: a quién va, qué tema y qué tarea, con la imagen integrada.",
               "La **imagen** creada con IA y el **enunciado** de la tarea para tu alumnado.",
               "La **tabla técnica**: prompt con modelo (CRAFT, RITA o RCTA), al menos **una iteración**, tu criterio y la evidencia.",
               "La **tabla reflexiva**, completa en tu **ePortfolio**, junto a la imagen, la tarea y el enlace al chat o capturas.",
               "El **PDF**: máximo **4 páginas**, con la plantilla, sus **estilos** e **índice automático**, y las capturas.",
               "La IA y cada herramienta, citadas en **APA**.",
               "El **enlace único** a tu ePortfolio, **público**: probado en una ventana de **incógnito**."]),
 ]),

 3: dict(tema=2, parte="Tema 2 · 1.ª parte", titulo="Tu voz cuando no estás", dias=[
   dict(tipo="tarjetas", rot="Para qué un vídeo", kicker="Lo mínimo", titulo="Un vídeo que enseña, no una película",
        notas=["Un minuto: que digan en el chat para qué han usado un vídeo en su aula este curso.",
               "La idea fuerza: el vídeo educativo tiene **objetivo**, **destinatario** y una **actividad** que lo acompaña.",
               "El aula invertida es la que más lo exprime: la retomamos la semana que viene, con las preguntas."],
        tarjetas=[("Explicar un paso", "Un **procedimiento** que repites cada curso: resolver una ecuación o usar el "
                                       "microscopio. Lo explicas una vez y queda."),
                  ("Abrir o cerrar", "Al **empezar** un tema, para despertar la curiosidad y conectar con lo que saben; al "
                                     "**cerrarlo**, para recapitular."),
                  ("Aula invertida", "Lo ven **en casa**, a su ritmo y las veces que haga falta; en clase, el tiempo es para "
                                     "**hacer** y resolver dudas."),
                  ("Que lo graben ellos", "El alumnado se graba leyendo, hablando en inglés o resolviendo un problema: una "
                                          "**evidencia** de lo aprendido.")],
        pie="Hoy, el primero: **un procedimiento de tu área** que se entienda **sin ti delante**."),
   dict(tipo="tarjetas", rot="Las cuatro fases", kicker="Lo mínimo", titulo="Las cuatro fases de un videotutorial",
        notas=["Son las fases de Orellana-Guevara y Castro (2021), las mismas del Genially: planificación, grabación, producción y publicación.",
               "La IA ayuda en todas, pero no decide ninguna: el contenido y su veracidad son cosa del docente.",
               "Los avatares (Synthesia, HeyGen, D-ID) piden suscripción a la larga: cuéntalo como «hoy por hoy»."],
        tarjetas=[("Planificar", "El **guion**: objetivo, a quién va, los pasos y los segundos de cada uno. La IA te da el "
                                 "**borrador**; tú lo corriges."),
                  ("Grabar", "La **pantalla** con Loom o ScreenPal, el **móvil** con un trípode si es algo físico, o un "
                             "**avatar** que lo locuta (Synthesia, D-ID)."),
                  ("Producir", "**Cortar**, añadir títulos, un zoom en el botón clave y **subtítulos** automáticos: "
                               "Clipchamp, CapCut o Canva."),
                  ("Publicar", "YouTube en **oculto** (solo con el enlace) o Drive con **permiso de lectura**. Mejor en "
                               "streaming que un archivo para descargar.")],
        pie="Piensa dónde lo vas a publicar **desde el guion**: no es lo mismo un aula virtual que una red social."),
   dict(tipo="ejemplos", rot="Cuatro formatos", kicker="Míralo hecho", titulo="Cuatro formas de hacer un videotutorial",
        notas=["Abre el de Postimages «aparte»: dura un minuto y no le sobra nada. Esa es la medida.",
               "El de Clideo y el directo del INTEF, con «Verlo aquí»: un tutorial de herramienta y una emisión que queda grabada.",
               "Pregunta: ¿cuál de los cuatro formatos encaja con el procedimiento que vas a grabar hoy?"],
        ejemplos=[("Compartir una imagen con Postimages", "Loom · grabación de pantalla",
                   "Un videotutorial de un minuto: un procedimiento, paso a paso, y nada más.",
                   "https://www.loom.com/share/0385224aba6d403f9c24d36a2acb98de", "aparte"),
                  ("Clideo: editar vídeo en línea", "Ingrid Mosquera · profesora de la UNIR",
                   "El tutorial de una herramienta: qué hace y cómo se usa, contado paso a paso.",
                   "https://www.youtube.com/embed/yeSc4In8qNc"),
                  ("Misión CDD", "Powtoon · vídeo animado",
                   "Una animación hecha con plantillas: personajes y textos que se mueven, sin cámara.",
                   "https://www.powtoon.com/c/e8xEnHmExrQ/1/m", "aparte"),
                  ("Mesa redonda #MenorSeguroEnRed", "INTEF · emisión en directo",
                   "Un directo de YouTube con chat que queda grabado para quien lo vea en diferido.",
                   "https://www.youtube.com/embed/kSnRPBTFJHc")]),
   dict(tipo="ia", rot="El guion con IA", kicker="La IA, de ayudante", titulo="Tu guion con IA… y decides tú",
        notas=["Pruébalo en directo con el procedimiento que te diga alguien de la clase, en Gemini, Copilot o ChatGPT.",
               "Señala un paso que la IA explique mal o en otro orden: corregirlo es el criterio docente.",
               "Para recortar un vídeo largo en clips con subtítulos hay herramientas con IA (vidyo.ai, CapCut): ayudan en la producción, no en el contenido."],
        prompt="Actúa como docente de [etapa y curso]. Escribe el guion de un videotutorial de [2 a 4] minutos que enseñe a "
               "[procedimiento]. Lo verá mi alumnado de [edad] [en casa antes de clase / para repasar]. Organízalo en una "
               "tabla: escena, qué se ve en pantalla, qué digo (frases cortas, de tú) y segundos. El primer paso, antes de "
               "los 15 segundos. Señala el paso en el que más se equivocan y cómo lo explico para que no fallen.",
        criterio=["¿Los pasos son **correctos** y van en el orden en que **tú** lo haces?",
                  "¿Se entiende **sin ti delante** y cabe en el tiempo?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="B2", rot="Primera toma", kicker="Manos a la obra", titulo="Tu videotutorial: guion y primera toma", minutos=25,
        notas=["Graba tú uno de un minuto en directo, con Loom o con el grabador del sistema, mientras lo hacen.",
               "Abre el tablero al empezar; a los 25 minutos, que peguen el enlace aunque sea la toma sin editar.",
               "Es el reto principal «El eco que enseña»: lo que graben hoy ya está empezado."],
        pasos=[("Elige un procedimiento", "**uno solo**, de tu área, que tengas que explicar cada curso. Cuanto más pequeño, mejor."),
               ("Escribe el guion", "una tabla: escena, **qué se ve**, **qué digo** y segundos. Máximo **seis escenas**."),
               ("Prepara la pantalla", "cierra pestañas, silencia las **notificaciones** y sube el zoom del navegador."),
               ("Graba", "con **Loom** (te da el enlace al terminar) o con el grabador del sistema: **Win + G** en Windows, "
                         "**Cmd + Mayús + 5** en Mac. Algo físico, con el **móvil**."),
               ("Una toma, sin parar", "si te equivocas, respira y repite la frase: **se corta después**."),
               ("Edita lo mínimo", "corta el principio y el final y añade un **título**, en Clipchamp, CapCut o Canva."),
               ("Compártelo", "en YouTube **oculto** o en Drive con **permiso de lectura**, ábrelo en **incógnito** y pega el "
                              "enlace en el tablero.")],
        consejo="Hoy basta con **la primera toma**, aunque no sea perfecta. Los subtítulos y los retoques, en casa."),
   dict(tipo="galeria", rot="Vuestros vídeos", kicker="La galería", titulo="Lo que habéis grabado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Pon dos o tres y pregunta a la clase: ¿se entiende sin su autor delante? ¿Qué segundo cortaríais?"]),
   dict(tipo="lista", rot="¿Está listo?", kicker="Antes de entregar", titulo="¿Tu videotutorial está listo?",
        notas=["Es lo que pide el reto principal «El eco que enseña»: que la repasen antes de entregarlo.",
               "Recuérdales que la semana que viene, en clase, le meterán las preguntas: que lo tengan subido."],
        items=["Enseña **un procedimiento** de tu área, de principio a fin.",
               "Dura **de dos a cuatro minutos** y el primer paso llega pronto.",
               "Tiene **guion** y una **edición sencilla**: cortes, título y, si puedes, subtítulos.",
               "Si te ayudó una IA: **herramienta, prompt** y **qué cambiaste**, citados.",
               "Se entiende **sin ti delante**: se lo has enseñado a alguien.",
               "El enlace está en **oculto** o con **permiso de lectura**, y lo has probado en **incógnito**.",
               "Está en el reto y en tu **Bitácora**."]),
 ]),
 4: dict(tema=2, parte="Tema 2 · 2.ª parte", titulo="El vídeo que pregunta", dias=[
   dict(tipo="tarjetas", rot="Ver no es entender", kicker="Lo mínimo", titulo="Del vídeo que se ve al vídeo que pregunta",
        notas=["Pregunta rápida: ¿cómo sabes hoy si tu alumnado ha visto el vídeo que mandaste?",
               "La diferencia práctica: con un cuestionario aparte sabes si lo entienden; con el vídeo enriquecido, además, si lo han visto y qué parte repiten."],
        tarjetas=[("Vídeo suelto", "Lo mandas para casa y esperas: en clase no sabes **si lo han visto** ni **si lo han "
                                  "entendido**."),
                  ("Vídeo y cuestionario", "El vídeo en YouTube y las preguntas en Forms o Kahoot: sabes si lo **entienden**, "
                                           "pero no si lo **han visto**."),
                  ("Vídeo enriquecido", "Las preguntas **dentro** del vídeo, que se para hasta que responden: sabes las dos "
                                        "cosas y **qué trozo** vuelven a ver.")],
        pie="Aula invertida: lo ven en casa, miras los datos antes de clase y **la clase empieza por lo que fallaron**."),
   dict(tipo="tarjetas", rot="Con qué se hace", kicker="Lo mínimo", titulo="Cuatro herramientas para que el vídeo pregunte",
        notas=["Comparativa del temario: eXeLearning es la más completa; Edpuzzle, la más intuitiva y la que más datos da.",
               "Con menores: la clase abierta de Edpuzzle no pide correos, pero tampoco guarda quién respondió qué.",
               "Las condiciones gratuitas cambian: cuéntalas como «hoy por hoy»."],
        tarjetas=[("Edpuzzle", "La más **intuitiva**: con Google Classroom, nota, intentos y **qué parte** repiten. Gratis "
                               "hasta **20 vídeos**."),
                  ("eXeLearning", "**Libre** y sin límites, pero se instala. Más tipos de pregunta: relacionar, rellenar "
                                  "huecos u **ordenar**."),
                  ("Educaplay", "Muchas actividades, entre ellas el **video quiz**, y un ranking si inician sesión. Gratis, "
                                "con publicidad."),
                  ("Genially", "El vídeo y las **preguntas interactivas** dentro de tu propia presentación, con tu historia "
                               "alrededor.")],
        pie="En Edpuzzle, al asignar: **impide adelantar** el vídeo y pon fecha de entrega."),
   dict(tipo="ejemplos", rot="Vídeos que preguntan", kicker="Míralo hecho", titulo="Vídeos que preguntan, de verdad",
        # 15-nov · fuera el Edpuzzle del Genially del tema (Norberto: «si no van los vídeos, lo quitamos»): sin cuenta, pide iniciar sesión
        notas=["Abre el de Educaplay «aparte» y contéstalo como estudiante, fallando una a propósito: así ve el alumnado el feedback.",
               "La web de Aarón Asencio es el aula invertida completa: vídeos, vídeos enriquecidos y formularios por unidad.",
               "Si alguien prefiere quedarse en Genially, la guía de preguntas interactivas le basta para hoy."],
        ejemplos=[("Visionando la clase al revés", "Educaplay · formación docente",
                   "Un video quiz sobre el aula invertida: preguntas dentro del vídeo y puntuación al final.",
                   "https://es.educaplay.com/juego/12246785-visionando_la_clase_al_reves.html", "aparte"),
                  ("La web de quinto · Unidad 2", "Aarón Asencio · Primaria",
                   "Aula invertida en una web: vídeos, vídeos enriquecidos y formularios, ordenados por unidad.",
                   "https://aaronasencioferran.wixsite.com/lawebdequinto/unidad-2-cztv", "aparte"),
                  ("Preguntas interactivas en Genially", "Centro de ayuda de Genially",
                   "Cómo añadir preguntas que se autocorrigen a tu Genially, junto a un vídeo.",
                   "https://help.genially.com/es/preguntas-interactivas-en-genially-H1_tCj1en", "aparte")]),
   dict(tipo="ia", rot="Las preguntas con IA", kicker="La IA, de ayudante", titulo="Las preguntas, con IA… y eliges tú",
        notas=["La transcripción de un vídeo de YouTube está en «Mostrar transcripción», debajo del vídeo: pégala en el prompt.",
               "Hay herramientas que proponen preguntas solas a partir de un vídeo o un texto (Brisk, Conker, Questgen, el TA de Padlet): mismo criterio.",
               "Pídele ocho y quédate con tres: eso es lo que se evalúa."],
        prompt="Actúa como docente de [etapa y curso]. Esta es la transcripción de mi videotutorial sobre [procedimiento]: "
               "[pega el texto]. Propón 8 preguntas para meter dentro del vídeo, cada una con el minuto en el que va, justo "
               "después de un paso difícil. Mezcla opción múltiple (3 opciones, con errores típicos de mi alumnado como "
               "distractores) y alguna abierta. Para cada una, di qué paso comprueba y qué explicación recibe quien falla.",
        criterio=["¿Cada pregunta comprueba **un paso**, no un detalle?",
                  "¿Los distractores son **errores reales** de tu alumnado?",
                  "Quédate con **tres** y cita la herramienta, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="L2", rot="Que pregunte", kicker="Manos a la obra", titulo="Tu videoquiz en Edpuzzle, en quince minutos", minutos=15,
        notas=["Hazlo tú en directo con tu videotutorial de la semana pasada: sube, corta y mete una pregunta.",
               "Es el relámpago «El vídeo que pregunta»: a los 15 minutos, que peguen el enlace en el tablero.",
               "Quien no tenga vídeo propio, que busque en Edpuzzle uno de su área: también vale."],
        pasos=[("Entra", "en **edpuzzle.com** como docente, con tu cuenta de Google."),
               ("Trae el vídeo", "tu videotutorial (enlace de YouTube o el archivo) o uno ya hecho de tu área: YouTube, "
                                 "National Geographic o los de otros docentes."),
               ("Recórtalo", "deja solo el trozo que trabaja **tu objetivo**."),
               ("Busca los pasos difíciles", "reprodúcelo y para **justo después** de cada uno: ahí irá su pregunta."),
               ("Mete tres preguntas", "de **opción múltiple** o **abiertas**, una por paso difícil, y una **nota** con la "
                                       "explicación para quien falla."),
               ("Pruébalo", "en la **vista previa**, como estudiante: ¿se para donde toca?"),
               ("Compártelo", "asígnalo con **enlace** (o a tu clase), impide adelantar y pega el enlace en el tablero.")],
        consejo="¿No te da tiempo? Encuentra en Edpuzzle **un vídeo de tu área que ya tenga preguntas** y que te sirva."),
   dict(tipo="galeria", rot="Vuestros videoquiz", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Abre dos «aparte» y responded en grupo: ¿la pregunta comprueba un paso o un detalle sin importancia?"]),
   dict(tipo="lista", rot="¿Pregunta bien?", kicker="Antes de entregar", titulo="¿Tu vídeo que pregunta está listo?",
        notas=["Es lo que pide el relámpago «El vídeo que pregunta»: que la repasen antes de pegar el enlace.",
               "Después, el test del Tema 2 y la Bitácora: el videotutorial, ya enriquecido."],
        items=["Un vídeo **tuyo** (o uno ya hecho de tu área) con **dos o tres preguntas dentro**.",
               "Cada pregunta va **justo después de un paso difícil**.",
               "Comprueban que **se ha entendido**, no un detalle: si te las propuso una IA, has elegido tú.",
               "Quien falla recibe una **explicación** o sabe qué trozo volver a ver.",
               "Lo has probado **como estudiante** y el enlace se abre **sin tu cuenta**.",
               "El enlace está en el reto y en tu **Bitácora**, junto al videotutorial."]),
 ]),
 5: dict(tema=3, parte="Tema 3 · 1.ª parte", titulo="Que el alumnado decida", dias=[
   dict(tipo="tarjetas", rot="Lineal o interactivo", kicker="Lo mínimo", titulo="¿Qué hace interactivo un recurso?",
        tarjetas=[("Lineal", "Todo el mundo ve lo mismo, en el mismo orden, siempre. Como un PowerPoint que solo avanza."),
                  ("Interactivo", "Lo que aparece depende de lo que **elige** el docente o el estudiante: no hay un orden rígido."),
                  ("El primer paso", "Un **vínculo** que lleva a otra página o un contenido **embebido**. Con eso, cualquier "
                                     "presentación (PowerPoint, Google o Genially) deja de ser lineal.")],
        pie="Interactivo = cada cual explora a su ritmo y recibe respuesta a lo que hace."),
   dict(tipo="tarjetas", rot="Tres interactividades", kicker="Lo mínimo", titulo="Tres formas de interactividad en el aula",
        tarjetas=[("Con el alumnado, en directo", "Sondeos al momento desde el móvil: **Mentimeter**, **Vevox**, **Wooclap**. "
                                                  "Ajustas la clase a lo que responden (y también funcionan en asíncrono)."),
                  ("Con el contenido", "Actividades que **se autocorrigen** y responden según la respuesta: el videoquiz de "
                                       "**Edpuzzle** del Tema 2 es una."),
                  ("Itinerarios", "Rutas con varios recursos y actividades: **Genially**, **Prezi**, **Deck.toys** o "
                                  "**LessonPlans** de Symbaloo.")],
        pie="Hoy nos quedamos con la tercera: el itinerario es el esqueleto del paisaje de la Actividad 2."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Recursos interactivos de docentes reales",
        ejemplos=[("Crear libros interactivos", "Margarita González del Hierro", "Qué es un libro interactivo, ejemplos y consejos.",
                   "https://view.genially.com/5bac87bc304be15920346afa"),
                  ("Libro digital: La energía", "4.º de Primaria", "Una unidad didáctica completa de Ciencias de la Naturaleza.",
                   "https://view.genially.com/5b1fd46e5caad1746d1b53d9"),
                  ("Banco de recursos Cerebro", "Jorge QC", "Un banco de recursos por etapas y áreas: un REA hecho presentación.",
                   "https://view.genially.com/5e9aa4aab65e370dac6aa4e9"),
                  ("Huye con Baby Yoda: fracciones", "Norberto Cuartero · Deck.toys", "Un itinerario con varias rutas para llegar al final.",
                   "https://deck.toys/decks/71oF4PQIt/Huye-con-Baby-Yoda-Fracciones", "aparte")]),
   dict(tipo="ia", rot="La IA te ayuda", kicker="La IA, de ayudante", titulo="Planifica tu itinerario con IA… y decide tú",
        prompt="Actúa como docente de [etapa y curso]. Mi objetivo de aprendizaje es: [objetivo]. Propón un itinerario de "
               "4 pasos para conseguirlo, con dos caminos distintos en el paso 2 (uno haciendo y otro leyendo o viendo), "
               "una actividad de refuerzo para quien se atasca y una de ampliación para quien va por delante. Para cada "
               "paso: qué hace el alumnado, con qué recurso y cuánto tarda.",
        criterio=["¿Llegan los dos caminos **al mismo objetivo**?", "¿Es **realista** para tu aula y tu tiempo?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**."]),
 ]),
 6: dict(tema=3, parte="Tema 3 · 2.ª parte", titulo="Del itinerario al paisaje", dias=[
   dict(tipo="tarjetas", notas=["Enlaza con su relámpago: sus dos senderos ya son un itinerario.", "La diferencia clave: en la paleta el orden lo pones tú; en el paisaje lo elige cada estudiante."], rot="Del itinerario al paisaje", kicker="Lo mínimo", titulo="Del itinerario al paisaje",
        tarjetas=[("Itinerario", "Un camino con pasos en orden. Tus **dos senderos** del relámpago son su bifurcación."),
                  ("Paleta de inteligencias", "**8 actividades**, una por inteligencia, para un mismo objetivo… pero en un "
                                              "**orden fijo**."),
                  ("Paisaje de aprendizaje", "Actividades que cruzan **inteligencias** y **niveles de dificultad**: cada "
                                             "estudiante elige **por dónde entra** y a qué ritmo.")],
        pie="Paisaje = inteligencias múltiples (Gardner) + taxonomía de Bloom, sobre una imagen interactiva (Hernando, 2016)."),
   dict(tipo="piezas", notas=["Pregunta rápida: ¿con qué inteligencia te sientes más cómodo/a?", "Bloom va de abajo arriba: recordar es lo más fácil; crear, lo más difícil."], rot="Las dos piezas", kicker="Lo mínimo", titulo="Las dos piezas del paisaje",
        talentos="Las 8 inteligencias de Gardner: **el talento** con el que se trabaja",
        niveles="Los 6 niveles de Bloom: **la dificultad**, de recordar a crear",
        pie="Cada actividad del paisaje es **un cruce**: un talento × un nivel."),
   dict(tipo="matriz", rot="La matriz", kicker="Míralo hecho", titulo="La matriz de programación, con un ejemplo",
        ejemplo="a2",   # el huerto de Patricia: el MISMO de la sesión de la Actividad 2 (SESION_ACTIVIDAD["a2"]["ejemplo"])
        notas=["Pulsa casillas de distintas filas y columnas: variedad en talento y en dificultad.", "El color es el tipo: obligatoria, optativa, voluntaria.", "En la Actividad 2 bastan 6 cruces; no hay que llenar las 48."],
        pie="En la Actividad 2: **al menos 6 cruces**, variados en talento y en dificultad. No hace falta llenar las 48."),
   dict(tipo="matrizvivo", rot="La matriz de la clase", kicker="Manos a la obra", titulo="Ahora, la vuestra: un tema, toda la clase",
        notas=["Escribe un tema que valga para cualquiera (el agua, el barrio, el reciclaje) y abre la matriz en sus móviles.",
               "Cada recluta manda un cruce: talento × nivel y su actividad en una frase. Lo pueden cambiar mientras siga abierta.",
               "Al cabo de 4 o 5 minutos, mira lo que queda vacío: «¿nadie en Musical? ¿nadie en Crear?». Eso es lo que hay que variar.",
               "Pulsa una casilla para leer sus ideas en voz alta; ciérrala antes de «Manos a la obra»."],
        pie="Un paisaje rico **varía talentos y niveles**: fíjate en las columnas y filas que se quedan vacías."),
   dict(tipo="ejemplos", notas=["Abre Stranger chemistry con «Verlo aquí» y entra por dos sitios distintos: no hay orden.", "La plantilla de la matriz es la que enlaza el enunciado de la Actividad 2."], rot="Paisajes reales", kicker="Míralo hecho", titulo="Paisajes e itinerarios de verdad",
        ejemplos=[("Stranger chemistry", "Mónica Pareja · 3.º de ESO", "Un paisaje de Física y Química con la estética de una serie: "
                   "se entra por donde se quiera.", "https://view.genially.com/5ade0e73524a2d65b26ce156"),
                  ("(Math) Series niveladas", "Genially", "Varias actividades para un mismo objetivo: cada estudiante escoge su camino.",
                   "https://view.genially.com/673a886db3cebc087dcc971a"),
                  ("La plantilla de la matriz", "La de la Actividad 2", "Para planificar tu matriz 8×6 antes de montar el paisaje.",
                   "MATRIZ")]),
   dict(tipo="ia", notas=["Copia el prompt y pruébalo en directo con un tema que te digan.", "Recalca el criterio: la IA propone, el docente decide, y se cita."], rot="La IA y tu matriz", kicker="La IA, de ayudante", titulo="La IA te ayuda a llenar la matriz… y decide tú",
        prompt="Actúa como docente de [etapa y curso]. Mi unidad es «[tema]» y el objetivo es: [objetivo]. Propón una "
               "actividad para cada uno de estos cruces de la matriz de programación: [inteligencia × nivel de Bloom], "
               "[inteligencia × nivel de Bloom]… Para cada una: la tarea del alumnado, los recursos, cómo la evalúo, el "
               "tiempo y si es obligatoria, optativa o voluntaria. Que sean distintas entre sí y realistas para mi aula.",
        criterio=["¿Cada actividad **encaja en su cruce**?", "¿Trabaja **tu objetivo** y es realista?",
                  "La Actividad 2 lo pide: **herramienta, prompt** y **qué cambiaste** de la respuesta."]),
   dict(tipo="manos", reto="X2", notas=["Aquí entras en Genially y lo montas desde cero, en directo, mientras lo hacen.", "Pon el cronómetro al empezar; a los 25 minutos, que enseñen su enlace en el chat."], rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu paisaje en Genially, desde cero", minutos=25,
        pasos=[("Entra", "en **genially.com** con tu cuenta (la gratuita vale)."),
               ("Crea una imagen interactiva", "**no una presentación**: la Actividad 2 lo exige."),
               ("Elige el territorio", "un huerto, un mapa, una isla… Tuya, de un banco libre o hecha con IA: **cítala**."),
               ("Una actividad, un elemento", "un icono, un botón o un área invisible por actividad, repartidos por la imagen. "
                                              "**Sin flechas ni números**: se entra por donde se quiera."),
               ("Dale interactividad", "una **ventana** con la ficha de la actividad: objetivo, tarea, recursos, evaluación y tiempo."),
               ("El color dice el tipo", "uno para **obligatoria**, otro para **optativa**, otro para **voluntaria**, y una leyenda."),
               ("Publícalo", "en **público**, copia el enlace, ábrelo en una ventana de **incógnito** e incrústalo en tu Bitácora.")],
        consejo="Hoy basta con **tres actividades colocadas**: el resto, en casa, ya dentro de la Actividad 2."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».", "Abre dos o tres con «Verlo aquí» y comentadlos: qué funciona y qué cambiaríais."]),
   dict(tipo="lista", notas=["Es la lista de lo que pide el enunciado: que la usen antes de entregar.", "Después vienen la misión (vídeo) y la Actividad 2."], rot="¿Está listo?", kicker="Antes de entregar", titulo="¿Tu paisaje está listo?",
        items=["Es una **imagen interactiva**, no una presentación.",
               "Tiene **al menos 6 actividades** de tu matriz, variadas en talento y dificultad.",
               "Cada actividad: **objetivo, tarea, recursos citados, evaluación, tiempo y tipo**.",
               "**Sin un orden fijo**: el color dice si es obligatoria, optativa o voluntaria.",
               "El enlace es **público** y lo has probado en **incógnito**.",
               "Está **incrustado en tu Bitácora**, con la matriz y un párrafo sobre la atención a la diversidad."]),
 ]),
 # ── 15-nov · TEMA 4 · RELIAE (Norberto: «¿seguimos con el resto de sesiones? Tú coordinas»). Fuentes: el temario (Tema 4.pdf,
 # 4.2-4.6) y el Genially del tema (Tema 4. Reliae, Stargate 3.0), que lo partía igual: semana 7, organizar contenidos en una web
 # (unidireccional: Sites, Wix, Blogger, Canva); semana 8, el aula que conversa (bidireccional: Classroom, Moodle, síncrono y
 # asíncrono). Lo práctico manda: semana 7 = su web de aula en Sites (y lo que tengan, al relámpago «Abre el canal»);
 # semana 8 = su aula en Classroom, que es el reto principal «El entorno de aula». Los ejemplos de Genially son los que enlazaba
 # el suyo (su curso de Classroom y su Panel de control TIC1); Google Sites, Wix e Instagram no se dejan incrustar: «aparte».
 7: dict(tema=4, parte="Tema 4 · 1.ª parte", titulo="Tu aula, en el bolsillo", dias=[
   dict(tipo="tarjetas", rot="Del aula al bolsillo", kicker="Lo mínimo", titulo="Del aula a distancia al aula en el bolsillo",
        notas=["Un minuto: que digan en el chat cuál de las tres viven ellos como docentes.",
               "La idea fuerza: m-learning no es «usar el móvil», es que lo de clase **se pueda consultar desde cualquier sitio**."],
        tarjetas=[("E-learning", "Todo en línea: docente y estudiante **no comparten espacio**. Pide autonomía y competencia digital."),
                  ("B-learning", "Lo mixto: la clase presencial **más** los recursos digitales (blogs, documentos compartidos, aulas virtuales)."),
                  ("M-learning", "El aprendizaje **en el bolsillo**: en cualquier lugar y momento, desde el móvil, y en contacto con todos.")],
        pie="Cualquier plataforma de aula tiene tres piezas: **contenidos**, **comunicación** y **evaluación**. Hoy, la primera."),
   dict(tipo="tarjetas", rot="¿Dónde lo dejo?", kicker="Lo mínimo", titulo="¿Dónde dejo mis materiales?",
        notas=["Son herramientas **unidireccionales**: tú ordenas y publicas; el alumnado consulta. Conversar llega la semana que viene.",
               "Si alguien ya tiene blog o web, hoy la mejora: no hace falta empezar otra."],
        tarjetas=[("De todo", "Una **web o un blog**: Google Sites, Wix, Blogger o los sitios web de Canva. Sin programar."),
                  ("Solo vídeos", "Un **canal**: YouTube o Vimeo, con listas por unidad."),
                  ("Solo pódcast", "Ivoox, Spotify o SoundCloud… y mejor **incrustados en tu web**, junto a lo demás."),
                  ("Un banco", "De recursos: una **presentación interactiva** (Genially) o un tablero de enlaces que se navega por niveles.")],
        pie="La regla: **incrusta, no enlaces**. Que lo vean sin salir de tu web, también desde el móvil."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Webs y canales de docentes reales",
        notas=["Abre el Panel de control TIC1 con «Verlo aquí»: una clase entera ordenada en un Genially.",
               "Los demás, «Abrir aparte»: fijaos en el **menú** (cómo agrupan) y en qué está **incrustado**."],
        ejemplos=[("Panel de control TIC1", "Norberto Cuartero · Genially", "Presentaciones, retos, actividades y extras de una asignatura, en un solo panel.",
                   "https://view.genially.com/62167f35370e570012b12d18"),
                  ("Blog de un maestro", "Pedro Solís · Primaria", "Un blog para compartir experiencias, reflexiones y entrevistas a otros docentes.",
                   "https://www.blogdeunmaestro.com/", "aparte"),
                  ("Tu profesor online", "Ramón Besonías · Wix", "Su portafolio docente: proyectos, evidencias y pensamiento visual.",
                   "https://tuprofesoronline.wixsite.com/portafolio", "aparte"),
                  ("Los pódcast de Rosa Liarte", "Rosa Liarte · web propia", "Sus pódcast educativos, incrustados y ordenados en su web junto al resto.",
                   "https://rosaliarte.com/podcast/", "aparte")]),
   dict(tipo="ia", rot="La IA te ayuda", kicker="La IA, de ayudante", titulo="Ordena tu web con IA… y decide tú",
        notas=["Pruébalo en directo con los materiales de alguien de la clase.",
               "Hay generadores de webs con IA (Mixo, Wix, Canva): proponen un sitio entero a partir de un texto. Sirven de borrador, no de entrega."],
        prompt="Actúa como docente de [etapa y curso]. Tengo estos materiales de la unidad «[tema]»: [lista de materiales y su tipo: "
               "vídeo, documento, actividad…]. Propón la estructura de una web de aula para que mi alumnado los consulte desde el "
               "móvil: las páginas del menú, qué va en cada una y en qué orden, y unas instrucciones de dos líneas por página con "
               "un lenguaje adecuado a [edad].",
        criterio=["¿Se llega a cada material en **dos toques** desde el móvil?", "¿Las instrucciones las entiende tu alumnado **sin ti**?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="B4", rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu web de aula en Google Sites, desde cero", minutos=20,
        notas=["Comparte pantalla y móntala tú a la vez, en directo: un paso, y que lo repitan.",
               "Abre el tablero en sus móviles al empezar; a los 20 minutos, que peguen su enlace aunque esté a medias.",
               "Remata con Amara: lo que tengan, se publica hoy en sus redes con #mutecdstargate. Es el relámpago «Abre el canal»."],
        pasos=[("Entra", "en **sites.google.com** con tu cuenta de Google y crea un **sitio en blanco**."),
               ("Ponle nombre y portada", "el de tu clase («6.º B · Ciencias») y una imagen tuya o de un banco libre: **cítala**."),
               ("Tres páginas", "una por uso: **Materiales**, **Tareas** y **Familias** (o una por unidad). El menú se hace solo."),
               ("Incrusta, no enlaces", "Insertar → **YouTube**, **Drive** o **Insertar URL**: tu vídeo del Tema 2 o tu itinerario del Tema 3."),
               ("Instrucciones cortas", "dos líneas por página: qué hay y qué tienen que hacer con ello."),
               ("Míralo en el móvil", "en la vista previa, el icono del **teléfono**: si no se lee en el bolsillo, no es m-learning."),
               ("Publícalo", "**Publicar**, elige la dirección, ábrelo en **incógnito** y pega el enlace en el tablero.")],
        consejo="¿Wix, Blogger o Canva? También valen. A los 20 minutos, **publícalo en tus redes** con **#mutecdstargate**: "
                "es tu relámpago. A tiempo, mejor que perfecto."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Abre dos o tres «aparte» y miradlas en el móvil: ¿se encuentra cada cosa en dos toques?"]),
 ]),
 8: dict(tema=4, parte="Tema 4 · 2.ª parte", titulo="Un aula que conversa", dias=[
   dict(tipo="tarjetas", rot="De la web al aula", kicker="Lo mínimo", titulo="De la web que informa al aula que conversa",
        notas=["Enlaza con la semana pasada: su web ya ordena; ahora falta que el alumnado **responda** y que tú **evalúes**.",
               "Privacidad: con menores, el aula virtual; las redes, para la comunidad docente y las familias."],
        tarjetas=[("Web o blog", "**Unidireccional**: tú publicas y ellos leen. Como mucho, un comentario."),
                  ("Redes sociales", "Conversación **abierta** y en marcha, pero con poca privacidad: con menores, mejor no."),
                  ("Aula virtual", "**Bidireccional** y privada: materiales, tareas, entregas, comentarios y notas. Classroom, Moodle, ClassDojo.")],
        pie="El reto de esta semana es justo eso: **tu entorno de aula** en Classroom (o en Sites)."),
   dict(tipo="tarjetas", rot="A su hora o en directo", kicker="Lo mínimo", titulo="Comunicarse: a su hora o en directo",
        notas=["Pregunta rápida: ¿qué parte de tu clase necesita directo y cuál no?",
               "Las condiciones gratuitas cambian: cuéntalas como «hoy por hoy»."],
        tarjetas=[("Asíncrona", "Cada cual a su hora: **tablón**, foros, comentarios, correo. Classroom y Moodle la traen dentro."),
                  ("Síncrona", "Todos a la vez: **Meet** (gratis, hasta 100), **Zoom** (40 minutos en grupo) o un **directo de YouTube** con chat."),
                  ("En el móvil", "Con **BYOD** (cada cual trae su aparato), elige herramientas **multiplataforma**: Android, iPhone y web.")],
        pie="Una buena aula combina las dos: lo de siempre, a su hora; lo que pide conversación, en directo."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Aulas virtuales de verdad",
        notas=["El curso de Classroom es tuyo: ábrelo con «Verlo aquí» y enseña la creación de tareas y la rúbrica.",
               "El vídeo de MoodleCloud, para quien su centro trabaje con Moodle."],
        ejemplos=[("Google Classroom: exprime al máximo", "Norberto Cuartero · Genially", "Su curso: configurar la clase, crear y corregir tareas con rúbricas.",
                   "https://view.genially.com/6187a3bf4ce62f0de369da3d"),
                  ("MoodleCloud: crea un aula virtual", "Elísabet Siete · vídeo", "Los primeros pasos para montar un aula en Moodle gratis.",
                   "https://www.youtube.com/embed/h1LT37tlY6k"),
                  ("@lamagiadelaef", "Josune Rodríguez-Negro · Educación Física", "Una maestra que comparte sus experiencias con TIC, juegos y gamificación.",
                   "https://www.instagram.com/lamagiadelaef/", "aparte")]),
   dict(tipo="ia", rot="La IA te ayuda", kicker="La IA, de ayudante", titulo="La tarea y su rúbrica, con IA… y decide tú",
        notas=["Pruébalo con una tarea que te diga alguien de la clase y pegad el resultado en Classroom.",
               "Que se fijen en la rúbrica: la IA tiende a premiar la presentación y no el aprendizaje."],
        prompt="Actúa como docente de [etapa y curso]. Voy a publicar en Google Classroom esta tarea: [qué tienen que hacer y para "
               "qué]. Escribe: un título claro; las instrucciones en pasos numerados que se lean bien en el móvil (máximo 80 "
               "palabras); qué entregan y en qué formato; una rúbrica de 3 criterios con 3 niveles; y un aviso de bienvenida "
               "para el tablón, cercano y breve.",
        criterio=["¿Lo entiende tu alumnado **sin preguntarte**?", "¿La rúbrica mide **tu objetivo** y no solo la presentación?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="B4", rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu aula en Classroom, lista para el reto", minutos=25,
        notas=["Móntala tú en directo con una cuenta personal de Google; quien tenga la del centro, que use esa.",
               "A los 25 minutos, que peguen en el tablero el enlace del documento con sus dos capturas.",
               "Es el reto principal «El entorno de aula»: lo que acaben hoy, ya está hecho."],
        pasos=[("Crea la clase", "en **classroom.google.com**: «+» → **Crear clase**, con nombre, curso y grupo."),
               ("Ordénala por temas", "Trabajo de clase → Crear → **Tema**: uno por unidad o por semana."),
               ("Tres materiales", "Crear → **Material**: tu web de la semana pasada, un vídeo y un documento, cada uno con una línea de instrucciones."),
               ("Una tarea", "Crear → **Tarea**: instrucciones, fecha de entrega, puntos y una **rúbrica**."),
               ("Abre la conversación", "un **aviso de bienvenida** en el Tablón y, en Configuración, el **enlace de Meet** para los directos."),
               ("Míralo como estudiante", "en la app de Classroom del **móvil** o con una segunda cuenta."),
               ("Dos capturas", "del Trabajo de clase y de la tarea, en un documento compartido: pega su enlace en el tablero.")],
        consejo="¿Prefieres Sites? Sigue con tu web de la semana pasada y añade una página de **tarea** con un formulario de entrega."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los documentos de capturas (o los enlaces de quien lo hizo en Sites).",
               "Comenta dos: ¿la tarea se entiende sin preguntar? ¿Se ve dónde está cada cosa?"]),
   dict(tipo="lista", rot="¿Está listo?", kicker="Antes de entregar", titulo="¿Tu entorno de aula está listo?",
        notas=["Es lo que pide el reto principal «El entorno de aula»: que la repasen antes de entregarlo.",
               "Después, el test del Tema 4 y su entrada en la Bitácora."],
        items=["Tu aula en **Classroom** (puede ser cerrada) o en **Google Sites**, con nombre de clase.",
               "Ordenada por **temas** o páginas: se encuentra cada cosa a la primera.",
               "**Tres materiales** en su sitio, cada uno con su línea de instrucciones.",
               "**Una tarea** con instrucciones, fecha y cómo se evalúa.",
               "Un canal para **conversar**: aviso en el tablón, comentarios o Meet.",
               "La has mirado **como estudiante**, en el móvil.",
               "**Dos capturas** en un documento compartido (o el enlace, si es abierta), en el reto y en tu **Bitácora**."]),
 ]),
 # ── 15-nov · TEMA 5 · UMBRAL (semana 9) y TEMA 6 · LUDO (semana 10). Fuentes: el temario (🔴 los PDF van cambiados: evaluación =
 # «Tema 8.pdf», ABJ = «Tema 5.pdf»), el Genially de cada tema y sus retos. Semana 9: la rúbrica de autoevaluación en un
 # formulario (relámpago «Mide con método»); semana 10: adaptar un juego que ya existe y hacerlo digital (relámpago y reto «El juego»).

 9: dict(tema=5, parte="Tema 5 · Evaluación y ePortfolio", titulo="Medir con método", dias=[
   dict(tipo="tarjetas", rot="Evaluar con método", kicker="Lo mínimo", titulo="Evaluar con el móvil: cuándo, quién y con qué",
        notas=["Hoy también se resuelve la Actividad 1: si vas justo de tiempo, pasa rápido por aquí y ve a «Manos a la obra».",
               "Pregunta rápida: ¿quién ha hecho alguna vez una autoevaluación con sus estudiantes? ¿Con qué?",
               "Momento y propósito se confunden mucho: inicial no es lo mismo que diagnóstica, aunque coincidan."],
        tarjetas=[("Cuándo y para qué", "**Al empezar**, para saber de dónde parten; **durante**, para ajustar; **al final**, "
                                        "para comprobar. El momento y el propósito no son lo mismo."),
                  ("Quién evalúa", "**Autoevaluación**: cada cual se mira. **Coevaluación**: entre compañeros. "
                                   "**Heteroevaluación**: el docente. Una buena tarea combina las tres."),
                  ("Con qué se registra", "**Formularios** y **cuestionarios** (Google Forms, Wayground, Kahoot) guardan cada "
                                          "respuesta. Sin móviles en el aula: **Plickers**, con el móvil del docente."),
                  ("Dónde se guarda", "En un **portfolio**: tipo blog si importa el proceso, una web por secciones si importa "
                                      "el producto. Sites, Blogger, Padlet o Wakelet.")],
        pie="La herramienta importa menos que **cómo la configuras**: el mismo cuestionario sirve para diagnosticar o para poner nota."),
   dict(tipo="tarjetas", rot="La rúbrica", kicker="Lo mínimo", titulo="La rúbrica, por dentro",
        notas=["Es la pieza que van a construir ahora: dedícale poco tiempo y pasa a la práctica.",
               "Pon un ejemplo de descriptor malo («lo explica bien») y pide a la clase que lo reescriba en algo que se vea o se oiga."],
        tarjetas=[("Criterios", "Las **filas**: lo que vas a mirar. Tres o cuatro bastan, y cada uno mide **tu objetivo**, "
                                "no la decoración."),
                  ("Niveles", "Las **columnas**: cuatro niveles de logro, de «empezando» a «experto», cada uno con su "
                              "puntuación."),
                  ("Descriptores", "Lo que **se ve o se oye** en cada nivel: «cita dos fuentes», no «lo hace bien». Así "
                                   "cada estudiante sabe qué le falta."),
                  ("Peso", "Cuánto **vale** cada criterio en la nota. Digital, se comparte, se reutiliza y sirve para "
                           "**autoevaluarse**.")],
        pie="Ahora harás la tuya y la convertirás en un **formulario**: rúbrica y registro, en una sola pieza."),
   # 30-nov · Norberto: «¿puedes meter este vídeo en la sesión de hoy (tema 5)?», tras «La rúbrica» (GamificaPro sdk/leccion.js,
   # tipo «video»). Con `clave` propia: no corre la numeración de las demás (lo que cada docente ocultó sigue en su sitio)
   dict(tipo="video", clave="video-rubrica", rot="La rúbrica, en vídeo", kicker="En un minuto", titulo="La rúbrica, por dentro",
        src="media/video/rubrica_por_dentro.mp4",
        notas=["Un minuto: criterios, niveles, descriptores y peso, montados delante de ellos. Dale al play y no lo expliques encima.",
               "Al acabar, pregunta: ¿qué descriptor de tu rúbrica se podría ver o oír?"]),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Rúbricas y portfolios de verdad",
        notas=["Abre la rúbrica del CEDEC y señala un descriptor observable: así se escribe.",
               "Pon un minuto del vídeo de Manuel Vial: el portfolio, contado por estudiantes de 10 años.",
               "CoRubrics hace sola lo que van a hacer a mano: rúbrica → formulario → resultados. Es una opción, no una obligación."],
        ejemplos=[("Rúbrica «Yo soy influencer saludable»", "CEDEC · Secundaria",
                   "Rúbrica para evaluar un vídeo para redes sobre hábitos saludables: contenido, originalidad y mensaje.",
                   "https://cedec.intef.es/wp-content/uploads/2020/03/cedec-rubrica-elaboracion-de-video-yo-soy-influencer-saludable.pdf",
                   "aparte"),
                  ("CoRubrics", "Web para docentes · beta pública",
                   "Ya no va en una hoja de cálculo: rúbricas con IA o plantillas LOMLOE, formularios por enlace (el alumnado, "
                   "sin cuenta) y notas con su informe por correo.",
                   "https://www.corubrics.co/es-ES", "aparte"),
                  ("El portafolio digital", "Manuel Vial · 5.º de Primaria",
                   "Su alumnado explica con sus palabras qué es su portfolio y cómo recoge en él sus trabajos.",
                   "https://www.youtube.com/embed/zHtzdfd-98A"),
                  ("Evaluación formativa: 50 herramientas", "Luis Dávila · Genially",
                   "Recopilación de herramientas TIC para evaluar, de un Ambassador de Genially.",
                   "https://view.genially.com/5e9fce2a8695b90d874edfdf")]),
   dict(tipo="ia", rot="La IA te ayuda", kicker="La IA, de ayudante", titulo="La IA te ayuda con la rúbrica… y decides tú",
        notas=["Pruébalo en directo con una tarea que te diga alguien de la clase.",
               "Señala el descriptor más vago de la respuesta y reescribidlo juntos: eso es el criterio docente.",
               "Para cuestionarios, Wayground y Educaplay ya traen IA, y Conker crea cuestionarios a partir de un tema."],
        prompt="Actúa como docente de [etapa y curso]. Mi alumnado va a [tarea] y el objetivo es: [objetivo]. Crea una "
               "rúbrica de autoevaluación con [3 o 4] criterios y 4 niveles de logro, en una tabla. Cada descriptor tiene "
               "que describir algo que se vea o se oiga, con palabras que entienda mi alumnado, y cada criterio lleva su "
               "peso en la nota. Después, propón una pregunta abierta para que cada estudiante diga qué hará para subir "
               "de nivel.",
        criterio=["¿Cada descriptor se puede **observar**, sin «bien» ni «regular»?",
                  "¿Los criterios miden **tu objetivo** y son realistas para tu aula?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**."]),
   # 🔴 29-nov · Norberto: «realmente no entiendo este reto. ¿Es reto o es tarea de clase? […] esto en concreto debería ser mi
   # explicación en directo de cómo usar CoRubrics». Es las dos cosas: la demostración del docente, que la clase sigue paso a
   # paso, ES el relámpago «Mide con método» (L5). 8-dic-2026 · Norberto: «ahora tiene plataforma propia y no hace falta hoja de
   # cálculo». Pasos rehechos con corubrics.co/es-ES (la web nueva, en beta pública); el complemento de la hoja ya no se explica.
   dict(tipo="manos", reto="L5", rot="CoRubrics en directo", kicker="Manos a la obra · en directo", titulo="Tu rúbrica con CoRubrics, paso a paso",
        minutos=20,
        notas=["Compartes pantalla y lo haces tú, en tu cuenta, paso a paso; la clase te sigue en la suya. Es su reto relámpago «Mide con método».",
               "Pide una tarea a alguien de la clase y aprovecha la rúbrica que salió en «La IA te ayuda» (la diapositiva anterior): "
               "no se escribe desde cero, se corrige.",
               "CoRubrics ya es una web: sin hoja de cálculo ni complemento, y el alumnado evalúa con un enlace, sin cuenta. Quien no "
               "pueda entrar hace lo mismo en Google Forms con una pregunta de cuadrícula: vale igual para el reto.",
               "¿Alguien tenía rúbricas en el complemento antiguo? Se importan desde Drive o subiendo el archivo.",
               "A los 15 minutos, que peguen el enlace o la captura en el tablero."],
        pasos=[("Entra", "en **corubrics.co** → **Acceder**, con tu cuenta de **Google** o con tu **correo** (te llega un enlace "
                         "para entrar). Empezar es gratis."),
               ("Crea la clase", "importa a tu alumnado de un **CSV**, de **Excel** o de **Google Classroom**. Para probar, ponte tú."),
               ("Escribe la rúbrica", "desde cero, con una **plantilla LOMLOE** o **generada con IA** (y corregida): **3 o 4 criterios**, "
                                      "**4 niveles** y, en cada casilla, lo que **se ve o se oye**. Cada criterio, con su peso."),
               ("Crea el formulario", "elige la **clase** y la **rúbrica**, y quién evalúa: tú, **autoevaluación** o **coevaluación**, "
                                      "cada modo con su peso en la nota."),
               ("Compártelo", "por **enlace**, por **correo** o en **Google Classroom**. El alumnado lo abre **sin cuenta**."),
               ("Pruébalo y cierra", "respóndelo como si fueras estudiante; al cerrarlo, la **nota ponderada** sale sola y cada "
                                     "estudiante recibe su **informe por correo**."),
               ("Comparte", "pega el **enlace del formulario** en el tablero o, si no, una **captura** de la rúbrica y otra del "
                            "formulario. ¿Sin CoRubrics? Google Forms, pregunta de **cuadrícula**.")],
        consejo="Un descriptor está bien escrito si **dos docentes** pondrían el mismo nivel al mismo trabajo."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «CoRubrics en directo».",
               "Abre dos formularios con «Verlo aquí» y respóndelos en directo como si fueras su estudiante.",
               "Pregunta a la clase: ¿cada descriptor se puede observar? ¿Qué cambiaríais?"]),
   dict(tipo="lista", rot="¿Está listo?", kicker="Antes de entregar", titulo="¿Tu centro de recursos está listo?",
        notas=["Es lo que pide el reto principal de esta semana: que la repasen antes de entregarlo.",
               "Recuerda la Bitácora de la semana: el formulario que registra el progreso."],
        items=["Es una **web abierta**, hecha con una herramienta **distinta** a la del reto anterior (Google Sites, Genially…).",
               "Tiene **tres recursos tuyos**, organizados con criterio: por tema, por sesión o por nivel.",
               "Cada recurso dice **para qué** sirve y **cuánto** se tarda.",
               "Tu **rúbrica** está a la vista, con el **formulario** para que tu alumnado se autoevalúe.",
               "Se abre **sin tu cuenta**: lo has probado en una ventana de **incógnito**.",
               "El enlace está en tu **Bitácora**."]),
 ]),
 10: dict(tema=6, parte="Tema 6 · Aprendizaje basado en el juego", titulo="Que el juego enseñe", dias=[
   dict(tipo="tarjetas", rot="Juego, ABJ o gamificación", kicker="Lo mínimo", titulo="¿Juego, ABJ o gamificación?",
        notas=["Antes de enseñar las tarjetas, pregunta: ¿un Kahoot en clase es juego, ABJ o gamificación?",
               "La gamificación es lo que viven en STARGATE; en este tema, en cambio, se juega."],
        tarjetas=[("Juego", "El objetivo es **divertirse**: libre y voluntario, se gana o se pierde. Un parchís en casa "
                            "también enseña a contar, pero nadie lo busca."),
                  ("ABJ", "Un juego con **finalidad didáctica**, dirigido por el docente y breve. Se gana o se pierde, pero "
                          "**se aprende**: Hundir la flota para las coordenadas."),
                  ("Gamificación", "No hace falta jugar: se toman **elementos del juego** (misiones, puntos, una historia) "
                                   "y se llevan a la clase, a largo plazo.")],
        pie="En este tema **se juega**: el juego es la actividad. La gamificación llega en el Tema 7."),
   dict(tipo="tarjetas", rot="Adaptar un juego", kicker="Lo mínimo", titulo="No lo inventes: adapta un juego que ya existe",
        notas=["La oca sola ya trabaja motricidad, conteo, tolerancia a la frustración y respeto del turno: falta el objetivo.",
               "Pide ejemplos a la clase: ¿qué juego de mesa tenéis en el aula y qué cambiaríais para que enseñe?"],
        tarjetas=[("Las piezas", "Escribe en ellas: un **Jenga** con preguntas, palabras para traducir u operaciones. Si "
                                 "aciertas, sigues; si no, otra pieza."),
                  ("Las casillas", "Una **oca** con verbos irregulares o números en inglés: el dado y el tablero de "
                                   "siempre, lo que cambia es la casilla."),
                  ("Las reglas", "Para avanzar hay que **saber**: en **Carcassonne**, cada ciudad es un área "
                                 "(6 × 4 = 24); en Hundir la flota, cada disparo, una coordenada."),
                  ("El soporte", "Hazlo **digital** o imprímelo: sin comprar nada, para toda la clase y con versiones "
                                 "por nivel. Genially, Canva o Wordwall.")],
        pie="Un juego conocido con **una regla cambiada** ya es ABJ."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Juegos de aula, adaptados y digitales",
        notas=["Abre la oca con «Verlo aquí»: es una plantilla, solo cambian las preguntas de las casillas.",
               "Coordenadas está hecho desde cero en Genially, a partir de Hundir la flota.",
               "Jenga y Wordwall se abren aparte: no se dejan incrustar."],
        ejemplos=[("La oca de los verbos irregulares", "Genially · Inglés",
                   "La oca de siempre: para avanzar hay que acertar el pasado del verbo de la casilla.",
                   "https://view.genially.com/5f01a8e2e02bd20dab12ced8"),
                  ("Coordenadas: en busca de los cristales", "Genially · Matemáticas",
                   "Hundir la flota hecho juego en Genially para aprender a usar las coordenadas.",
                   "https://view.genially.com/5ddb910183e23a0faa51fd85"),
                  ("Jenga educativo en la ESO", "Cuadernos de Heródoto · ESO",
                   "Un Jenga para repasar un tema en equipo: el alumnado escribe las preguntas y se evalúa entre sí.",
                   "https://cuadernosdeherodoto.com/2019/03/19/jenga-educativo-en-la-eso/", "aparte"),
                  ("Países y capitales de Europa", "Wordwall · Geografía",
                   "Un concurso con tiempo, comodines y ronda extra, hecho con una plantilla de Wordwall.",
                   "https://wordwall.net/play/2372/517/963", "aparte")]),
   dict(tipo="ia", rot="La IA te ayuda", kicker="La IA, de ayudante", titulo="La IA te prepara el juego… y decides tú",
        notas=["Pruébalo en directo con el juego y el objetivo de alguien de la clase.",
               "Wayground, Educaplay y Gimkit ya generan preguntas con IA; lo que no deciden es si el juego enseña.",
               "Buscad juntos una pregunta mal planteada en la respuesta: suele haber alguna."],
        prompt="Actúa como docente de [etapa y curso]. Quiero adaptar el juego [juego conocido] para que mi alumnado "
               "[objetivo]. Propón qué regla, carta o casilla cambiar para que haya que saber para ganar, tres niveles de "
               "dificultad y [20] preguntas con su respuesta correcta para cargarlas en [Wordwall, Educaplay o Genially]. "
               "Dime también en qué cruce de mi matriz encaja: [inteligencia] × [nivel de Bloom].",
        criterio=["¿Para ganar hay que **saber**, o basta con la suerte?",
                  "Revisa **cada pregunta**: ¿es correcta y de tu nivel?",
                  "Cita la herramienta, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="L6", rot="Manos a la obra", kicker="Manos a la obra", titulo="Encuentra tu juego… y hazlo digital", minutos=25,
        notas=["Empieza tú: elige un juego que te digan (parchís, Uno, Pasapalabra) y cambia una regla en voz alta.",
               "Si lo prefieren, por equipos de etapa, como en el Genially: cada equipo pega un enlace con su nombre.",
               "A los 15 minutos tienen que tener el juego adaptado (el relámpago de Joran); el resto, la versión digital."],
        pasos=[("Elige el objetivo", "uno solo y concreto de tu unidad: «la tabla del 3», «el pasado de los verbos irregulares»…"),
               ("Busca un juego que ya exista", "de mesa o digital, que tu alumnado conozca. Ideas en el **CEL** (elcel.org) "
                                               "y en **Bebé a Mordor**."),
               ("Cambia una cosa", "una **regla**, una **carta** o una **casilla**, para que ganar exija usar lo que aprenden."),
               ("Hazlo digital", "en **Wordwall**, **Educaplay** o una plantilla de juego de **Genially**: mete tus preguntas "
                                 "o tus parejas."),
               ("Dale niveles", "en Wordwall, el mismo contenido cambia de juego con un clic; en Genially, una pantalla fácil "
                                "y otra difícil."),
               ("Juega una partida", "pruébalo tú o con quien tengas al lado: ¿se gana sabiendo o por suerte?"),
               ("Comparte", "publícalo y pega el enlace en el tablero. Si es de mesa, una **foto** en tu Bitácora y ese enlace.")],
        consejo="Hoy basta con **la primera versión jugable**: los niveles y el paisaje, en casa, dentro del reto principal."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Abre dos o tres juegos con «Verlo aquí» y jugad una ronda entre todos.",
               "Pregunta: ¿qué regla cambiaron y qué aprende quien gana?"]),
   dict(tipo="lista", rot="¿Está listo?", kicker="Antes de entregar", titulo="¿Tu juego está listo?",
        notas=["Es lo que pide el reto principal «El juego»: que la repasen antes de entregarlo.",
               "La quinta responde a la segunda pregunta de la semana: el juego es una actividad más de su paisaje."],
        items=["Sirve a **un objetivo concreto** de tu unidad, y se nota al jugar.",
               "Tiene **niveles** o **varias formas de jugarlo**.",
               "Para ganar hay que **saber**: la suerte no basta.",
               "Da **respuesta** al jugar: acierto, error o una pista.",
               "Está **dentro de tu paisaje**: un elemento de tu imagen interactiva lleva al juego.",
               "El enlace es **público**, lo has probado en **incógnito** y está en tu **Bitácora**."]),
 ]),
 # ── 15-nov · TEMA 7 · VÍNCULO (semanas 11 y 12) y TEMA 8 · LIMINAR (semanas 13 y 14). Fuentes: el temario (🔴 gamificación =
 # «Tema 6.pdf», RA y RV = «Tema 7.pdf»), el Genially de cada tema y sus retos. 11: el PBL y una insignia con porqué (relámpago);
 # 12: la microgamificación desde la tarea (reto principal); 13: la puerta QR (relámpago «El QR»); 14: la visita virtual guiada
 # y la Bitácora lista (reto «El último umbral»). Los vídeos de YouTube van en /embed/ para verlos dentro de la diapositiva.

 11: dict(tema=7, parte="Tema 7 · 1.ª parte", titulo="Elementos de juego sobre una tarea normal", dias=[
   dict(tipo="tarjetas", rot="Gamificar no es jugar", kicker="Lo mínimo", titulo="Gamificar no es jugar",
        notas=["Arranca enlazando con Ludo: allí el juego era la actividad; aquí no se juega, se toman piezas del juego.",
               "Pregunta rápida: «Cuando acaban la tarea cogen un juego de cálculo, ¿es ABJ o gamificación?». Es ABJ.",
               "Deja claro que hoy trabajamos el nivel más simple, el PBL, y la semana que viene la narrativa."],
        tarjetas=[("ABJ · Tema 6", "Se **juega** para aprender: el juego es la actividad. Un Wordwall o un Kahoot de "
                                   "repaso, un juego de mesa adaptado."),
                  ("Gamificación", "Se toman **elementos del juego** y se ponen sobre una tarea normal para cambiar un "
                                   "comportamiento: que repasen, participen o lean."),
                  ("PBL", "Lo más simple: **puntos, insignias y clasificación** (points, badges, leaderboards). "
                          "Engancha rápido y se gasta pronto."),
                  ("Micro y profunda", "Con **narrativa**: una sesión (microgamificación, como un escape room) o "
                                       "todo un curso (gamificación profunda, como STARGATE).")],
        pie="«Gamificar no es jugar, pero jugar ayuda a gamificar» (Pérez-López y Navarro-Mateos, 2022)."),
   dict(tipo="tarjetas", rot="Tres capas", kicker="Lo mínimo", titulo="Las tres capas de un proyecto gamificado",
        notas=["Es la pirámide de Werbach y Hunter: de lo abstracto (dinámicas) a lo concreto (componentes).",
               "Cuenta el cofre misterioso en treinta segundos y que ellos digan qué es dinámica, mecánica y componente.",
               "La trampa típica: «reto» es mecánica cuando es la regla y componente cuando es la actividad que creas."],
        tarjetas=[("Dinámicas", "Lo que quieres que **pase** en el grupo: curiosidad, progreso, compañerismo. No se "
                                "imponen: se crean las condiciones."),
                  ("Mecánicas", "Las **reglas**, iguales para todos: retos, tiempo, recompensas, feedback, "
                                "competición o cooperación."),
                  ("Componentes", "Lo que se **ve y se toca**: puntos, insignias, clasificación, cartas, avatares, "
                                  "un cofre con candado.")],
        pie="El cofre misterioso: **curiosidad** (dinámica) · una hora y el código es la suma de los impares "
            "(mecánicas) · cofre, candado y reloj (componentes)."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Un PBL de verdad, pieza a pieza",
        notas=["Abre el Opening con «Verlo aquí»: el problema era el miedo al inglés y las pocas producciones.",
               "En el panel de control señala las tres piezas: puntos por tarea, clasificación y cartas de ayuda.",
               "Las dos de Flippity se hacen desde una hoja de Google: es lo que pueden copiar mañana."],
        ejemplos=[("The Last Jedi: Opening", "Gamificación de Inglés", "La presentación que abre la experiencia: "
                   "roles en clase, misiones y un objetivo común.", "https://view.genially.com/5fdc9d1560e6a00cfc74bdd2"),
                  ("Panel de control The Last Jedi", "Gamificación de Inglés", "Puntos, clasificación y cartas de "
                   "ayuda en un mismo panel.", "https://view.genially.com/604a75d3ce9d3a0d7e26e745"),
                  ("La clasificación", "Flippity · Leaderboard", "Un tablero de puntos que se actualiza desde una "
                   "hoja de cálculo.", "https://www.flippity.net/lb.php?k=18fWdNqmjWvTstDHNNHjJY0gFZ_OmEgYg6W2KyZR06_I", "aparte"),
                  ("Las insignias", "Flippity · Badge Tracker", "Cada estudiante ve las insignias que ha ganado y "
                   "las que le faltan.", "https://www.flippity.net/bt.php?k=1fHDZKZXcFL703_NyxuTOO9joJEOSiim4UVy8dQ74mUc", "aparte"),
                  ("El reto: la tabla del 3", "Wordwall · Primaria", "El juego que da los puntos: el PBL va encima "
                   "de una actividad que ya tenías.", "https://wordwall.net/es/resource/62971818", "aparte")]),
   dict(tipo="ia", rot="La IA y tu insignia", kicker="La IA, de ayudante", titulo="La IA dibuja la insignia… y decides tú",
        notas=["Copia el prompt y pruébalo en directo con un comportamiento que te digan.",
               "Itera delante de ellos: «menos texto, un solo icono, letra grande». La primera versión rara vez sirve.",
               "Recuerda el criterio: la IA propone, el docente decide, y se cita."],
        prompt="Eres ilustrador/a de materiales escolares. Diseña una insignia circular para [etapa y curso] que "
               "reconozca este comportamiento: [acto concreto, p. ej., ayudar a un compañero a resolver un problema]. "
               "Estilo [ambientación de tu aula o de tu narrativa], con un único icono claro en el centro y la palabra "
               "«[nombre corto]» bien legible. Fondo liso, sin más texto.",
        criterio=["¿Reconoce **un comportamiento** que quieres afianzar, no la obediencia?",
                  "¿Se entiende **de lejos** y sin explicarla?",
                  "Cita la **herramienta**, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="L7", rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu PBL y una insignia con porqué",
        minutos=20,
        notas=["Es su reto relámpago: lo hacen aquí. Pon el cronómetro y monta tú una insignia en directo mientras tanto.",
               "Si alguien se bloquea con la tarea, propón una: leer en casa, traer el material, ayudar a un compañero.",
               "A los 15 minutos, que peguen el enlace (Canva o Genially, en público) en el tablero."],
        pasos=[("Elige una tarea gris", "la que tu alumnado no hace por sí solo: repasar, leer en casa, entregar a tiempo."),
               ("Di el porqué", "qué comportamiento quieres que aparezca. Eso es tu **dinámica**."),
               ("Pon las reglas", "cuántos puntos da cada acción y cuántos hacen falta para la **insignia** (se gana una vez)."),
               ("Crea la insignia o la carta", "con IA en **Canva** o **Genially**, o con **Clash Royale Card Maker** "
                                              "para una carta de recompensa."),
               ("Escribe lo que reconoce", "nombre corto, qué acto premia y qué da: un privilegio, no un caramelo."),
               ("Publica y pega", "enlace **público** o captura, y pégalo en el tablero de la práctica.")],
        consejo="Una insignia reconoce **un acto con sentido** (ayudar, superar tu marca), no la obediencia."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Abre dos o tres y pregunta: «¿Qué comportamiento premia? ¿Lo entendería tu alumnado sin explicarlo?»."]),
   dict(tipo="lista", rot="¿Aguanta tu PBL?", kicker="Antes de llevarlo a clase", titulo="¿Tu PBL aguanta un trimestre?",
        notas=["Es el PBL que diseñaron hoy: que lo repasen antes de llevarlo a su aula.",
               "Insiste en la clasificación: el último puesto que no puede remontar se desconecta.",
               "Lo de las familias sale del caso real: «Mi hijo dice que está jugando todo el día en clase»."],
        items=["Cada punto tiene una **regla clara**: por qué se gana y cuántos.",
               "La insignia premia **actos con sentido** y se consigue una sola vez.",
               "La clasificación **no hunde a los últimos**: por equipos, solo los primeros o se reinicia cada mes.",
               "Los puntos **sirven para algo**: privilegios o ventajas, mejor que premios materiales.",
               "La gestión te lleva **menos de cinco minutos** o la delegas en encargados.",
               "Has avisado a las **familias** de qué es y para qué sirve."]),
 ]),
 12: dict(tema=7, parte="Tema 7 · 2.ª parte", titulo="De los puntos a la causa", dias=[
   dict(tipo="tarjetas", rot="Qué les mueve", kicker="Lo mínimo", titulo="Qué mueve a tu alumnado: el modelo RAMP",
        notas=["Enlaza: el PBL tira de la motivación extrínseca, rápida y corta; para sostenerla hace falta la intrínseca.",
               "Pide que piensen en su último juego o hobby enganchado: ¿cuál de las cuatro les movía?",
               "Recuerda que STARGATE las usa todas: Tripulación (relación), rutas (autonomía), retos (maestría), historia (propósito)."],
        tarjetas=[("Relación", "Pertenecer a algo: **equipos**, casas o clanes, puntos que suman al grupo, ayudar."),
                  ("Autonomía", "Poder elegir: **rutas**, paisajes, plazos flexibles, tareas voluntarias o creativas."),
                  ("Maestría", "Mejorar y demostrarlo: **retos épicos**, niveles, un final boss que es el examen."),
                  ("Propósito", "Saber para qué: una **narrativa**, ayuda entre pares, aprendizaje-servicio.")],
        pie="Los premios arrancan; RAMP sostiene. Modelo de Marczewski (2018) sobre la motivación intrínseca."),
   dict(tipo="tarjetas", rot="Cuatro jugadores", kicker="Lo mínimo", titulo="Cuatro jugadores en cada aula (Bartle)",
        notas=["Nadie es un tipo puro: todos tenemos algo de los cuatro, en distinta medida.",
               "La clave práctica: si solo pones clasificación, solo enganchas a los que compiten.",
               "Pregunta: ¿qué tipo de jugador abunda en tu grupo? Que lo tengan en cuenta en la práctica."],
        tarjetas=[("Achievers", "Coleccionar y subir: **insignias**, rangos, logros concretos, retos difíciles."),
                  ("Explorers", "Descubrir: **secretos** y huevos de Pascua, pistas, actividades abiertas."),
                  ("Socializers", "Estar con otros: **equipos**, comercio de cartas, recompensas de grupo, ayudar."),
                  ("Killers", "Ganar: **torneos**, duelos rápidos, rankings, enfrentamientos.")],
        pie="Mezcla elementos para que **ningún tipo de jugador** se quede fuera."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Microgamificaciones (y una profunda)",
        notas=["El Everest es el cofre misterioso con narrativa: el mismo examen, ahora un ascenso por etapas.",
               "La Daily Routine y la presentación de Mario son de una sola sesión: eso es lo que piden en su reto.",
               "Super Mario E-School es gamificación profunda: enséñalo para ver la diferencia de escala, no para copiarla."],
        ejemplos=[("Operación Everest", "Mr. Cuarter · Matemáticas", "Un examen convertido en un ascenso: cada "
                   "problema resuelto es una etapa con su botella de oxígeno.", "https://www.youtube.com/embed/XX_LfJDiIoo"),
                  ("Daily Routine", "Genially · Inglés, 5.º de Primaria", "Una sesión de Inglés envuelta en una misión, "
                   "de principio a fin.", "https://view.genially.com/5e189fde3cf83c241e157b03"),
                  ("Presentación gamificada", "Ejemplo del temario", "Un tema explicado como los tres combates de "
                   "Mario: narrativa sin dejar de ser una presentación.", "https://view.genially.com/666eaade5c8b5a0013ff26e4"),
                  ("Candado digital GICODE", "@profevillamates", "Un candado reutilizable: sin el código, no se "
                   "pasa al siguiente reto.", "https://view.genially.com/5eede999728a240d8aa547c1"),
                  ("Super Mario E-School", "Carlos Díaz Negrín · Primaria", "Gamificación profunda: mundos de "
                   "Matemáticas y Lengua por los que se sube de nivel.", "https://view.genially.com/5e95daf1bdc66c0ddf03a187")]),
   dict(tipo="ia", rot="La IA y tu historia", kicker="La IA, de ayudante", titulo="La IA escribe el borrador… y decides tú",
        notas=["Copia el prompt y pruébalo con la tarea de alguien del grupo.",
               "Si quieren un tráiler, la narrativa que salga se puede convertir en vídeo con un personaje que habla "
               "(D-ID Studio, del temario) o con un mensaje falso de WhatsApp (Fakewhats).",
               "Recalca el criterio: la historia no puede comerse la clase."],
        prompt="Actúa como diseñador/a de experiencias gamificadas para [etapa y curso]. Quiero que mi alumnado "
               "[comportamiento u objetivo] con la tarea «[tarea]». Escribe: 1) un mensaje inicial de 80 palabras de un "
               "personaje que pide ayuda, en un mundo de [ambientación]; 2) tres retos en secuencia ligados a [contenido 1], "
               "[contenido 2] y [contenido 3], con lo que se gana al superar cada uno; 3) las reglas de tiempo y qué pasa "
               "si fallan. Lenguaje adecuado a su edad.",
        criterio=["¿Cada reto **trabaja tu contenido**, o solo decora la historia?",
                  "¿La narrativa **se cuenta en dos minutos** y no se come la clase?",
                  "Cita la **herramienta**, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", reto="B7", rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu microgamificación, desde la tarea",
        minutos=30,
        notas=["Es el esqueleto de su reto principal: hoy empiezan, en casa terminan.",
               "Quien no tenga tarea, que elija un caso: Infantil, los números; Primaria, el cuerpo humano; "
               "Secundaria, redactar un texto; adultos, las ecuaciones.",
               "Mientras trabajan, monta tú una en directo; a los 25 minutos, que peguen el enlace aunque esté a medias."],
        pasos=[("Elige la tarea", "una tarea **real** de tu unidad y qué quieres que cambie (el objetivo, en una frase)."),
               ("Decide la dinámica", "qué emoción buscas: curiosidad, progreso, equipo. Mira el RAMP y tus jugadores."),
               ("Escribe la narrativa", "cinco líneas: quién pide ayuda, qué está en juego y qué pasa si lo logran."),
               ("Tres retos en secuencia", "cada uno, una actividad de tu unidad; al superarlo se gana **un dígito o una pista**."),
               ("Fija las reglas", "tiempo, por equipos o no, y qué pasa si fallan (pueden volver a intentarlo)."),
               ("Corona con la recompensa", "la insignia o la carta del relámpago, para quien llega al final."),
               ("Móntalo y publícalo", "en **Genially** (plantilla de escape o presentación) con un candado; enlace "
                                       "**público** y probado en incógnito.")],
        consejo="Hoy basta con **la narrativa y el primer reto montados**: los otros dos, en casa."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Abre dos o tres y pregunta: «¿Los retos trabajan el contenido o solo decoran la historia?»."]),
   dict(tipo="lista", rot="¿Está lista?", kicker="Antes de entregar", titulo="¿Tu microgamificación está lista?",
        notas=["Es la lista de lo que pide el reto «La microgamificación»: que la usen antes de entregar.",
               "Recuerda que es una de las hazañas de la Bitácora: tiene que estar allí."],
        items=["Gamifica **una tarea real** de tu aula, con su objetivo dicho en una frase.",
               "Tiene una **narrativa** corta que la envuelve: un mensaje, una carta o un tráiler.",
               "**Tres retos en secuencia**, cada uno con su actividad y lo que se gana.",
               "Las **reglas** están claras: tiempo, equipos y qué pasa si se falla.",
               "Al final, la **recompensa** del relámpago: tu insignia o tu carta.",
               "El enlace es **público**, lo has probado en **incógnito** y está en tu **Bitácora**, con la IA citada."]),
 ]),
 13: dict(tema=8, parte="Tema 8 · 1.ª parte", titulo="Capas sobre el mundo real", dias=[
   dict(tipo="tarjetas", rot="Cómo funciona", kicker="Lo mínimo", titulo="Cómo funciona la realidad aumentada",
        notas=["Pide que saquen el móvil: todo lo de hoy se prueba con la cámara.",
               "La pareja clave es disparador y capa: si la entienden, entienden cualquier app de RA.",
               "Deja la RV para la semana que viene: hoy, solo capas sobre lo que ya existe."],
        tarjetas=[("Disparador", "El objeto **real** que la pone en marcha: un QR, un marcador, una imagen, un lugar."),
                  ("Capa", "Lo **digital** que aparece: una web, un vídeo, un audio o un modelo 3D."),
                  ("Dispositivo y app", "**Cámara y pantalla**, y la app que lo lee. A veces, también el GPS.")],
        pie="RA = el mundo real **más** una capa digital. RV = un mundo **entero** digital (la semana que viene)."),
   dict(tipo="tarjetas", rot="Cuatro disparadores", kicker="Lo mínimo", titulo="Cuatro disparadores, de fácil a difícil",
        notas=["Ve de arriba abajo: el QR lo hacen hoy; los demás, que sepan que existen y para qué valen.",
               "Plickers y el modo papel de Wayground son la solución cuando no hay un móvil por estudiante.",
               "La geolocalización falla por metros: sirve en salidas y patios, no dentro del aula."],
        tarjetas=[("QR o hiperenlace", "La cámara del móvil lo lee y **lleva a** una web, un vídeo o un documento."),
                  ("Marcador", "Una tarjeta impresa: con **Plickers** o Wayground en papel responden sin móvil."),
                  ("Imagen", "Una lámina que **cobra vida** en 3D: Quiver, colorear y escanear."),
                  ("Lugar o patrón", "Un sitio (gymkanas al aire libre) o algo que la app **reconoce**, como PlantNet.")],
        pie="Empieza por el QR: gratis, sin app y en cualquier móvil."),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Realidad aumentada en aulas de verdad",
        notas=["La gymkana literaria es el uso más rentable: pistas con QR repartidas por el centro.",
               "En Plickers, fíjate en que el alumnado solo gira una tarjeta: el único móvil es el del docente.",
               "Quiver tiene láminas gratuitas: si alguien da Infantil o Primaria, que imprima una esta semana."],
        ejemplos=[("Gymkana literaria con QR", "Arrigorriaga Telebista", "Pistas con códigos QR repartidas por el "
                   "centro: leer para avanzar.", "https://www.youtube.com/embed/AYHeoZh6VWQ"),
                  ("Plickers en el aula", "Jesús Fresno Núñez", "Toda la clase responde con una tarjeta impresa; el "
                   "móvil del docente las escanea.", "https://www.youtube.com/embed/nFybTSXaJ2U"),
                  ("Wayground en papel", "Wayground (antes Quizizz)", "El mismo truco de Plickers en una app que ya "
                   "conocen.", "https://quizizz.com/home/solutions/paper-mode-on-quizizz?lng=es-ES", "aparte"),
                  ("Láminas de Quiver", "QuiverVision", "Se imprimen, se colorean y se ven en 3D con el móvil.",
                   "https://quivervision.com/coloring-packs", "aparte"),
                  ("Merge Cube con Delightex", "Delightex Edu", "Un cubo que, en la mano, se convierte en un "
                   "holograma 3D.", "https://www.delightex.com/merge-cube", "aparte")]),
   dict(tipo="ia", rot="La IA y la RA", kicker="La IA, de ayudante", titulo="La IA propone usos de RA… y decides tú",
        notas=["Copia el prompt con una unidad que te digan y lee las respuestas en voz alta.",
               "Busca en directo una de las apps que proponga: a menudo no existe o ya es de pago.",
               "Recalca el criterio: la RA tiene que aportar algo que el papel no da."],
        prompt="Actúa como docente de [etapa y curso] que prepara la unidad «[tema]». Propón cinco usos de la realidad "
               "aumentada, de menos a más complejo: dos con códigos QR, uno con marcadores (tipo Plickers), uno con "
               "imagen y uno al aire libre. Para cada uno: el disparador, la capa (qué aparece), qué hace el alumnado "
               "y qué necesito (dispositivos, app y coste).",
        criterio=["¿La RA **aporta algo** que el papel o la pizarra no dan?",
                  "¿Funciona con **los dispositivos que tienes**, aunque no haya un móvil por estudiante?",
                  "Comprueba que **cada app existe** y es gratuita, y cita **herramienta y prompt**."]),
   dict(tipo="manos", reto="L8", rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu puerta QR (y una gymkana de tres)",
        minutos=20,
        notas=["Los primeros diez minutos son su reto relámpago: un QR que lleve a algo suyo y comprobado con el móvil.",
               "Haz tú uno en directo con QR Code Monkey y que lo escaneen desde sus casas, apuntando a la pantalla.",
               "Quien acabe, que monte la cadena de tres: así ven la gymkana del ejemplo desde dentro."],
        pasos=[("Elige el destino", "algo tuyo con enlace **público**: tu paisaje, tu microgamificación o un vídeo."),
               ("Genera el QR", "en **QR Code Monkey** o **códigos-qr.com**, gratis y sin registro. Mejor **estático**: "
                                "los dinámicos de prueba caducan."),
               ("Compruébalo", "con la cámara del móvil, sin hacer foto. Si no abre, el enlace no es público."),
               ("Dale un uso", "en una ficha: las soluciones para autocorregirse, las instrucciones de un aparato o una pista."),
               ("Haz la cadena", "dos QR más con una pregunta cada uno; la respuesta dice dónde está el siguiente."),
               ("Pega el enlace", "del destino en el tablero, y guarda la captura del QR para tu Bitácora.")],
        consejo="Imprime el QR **grande** (al menos 3 × 3 cm) y con buen contraste: si el móvil duda, el alumnado se rinde."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Abre dos o tres y pregunta: «¿Para qué usarías este QR en tu aula?»."]),
   dict(tipo="lista", rot="¿Funciona tu QR?", kicker="Antes de entregar", titulo="¿Tu QR funciona de verdad?",
        notas=["Es lo que falla siempre: que lo repasen antes de subir la captura.",
               "Que lo prueben con el móvil de otra persona: el suyo ya tiene la sesión iniciada."],
        items=["Lleva a algo **tuyo** con enlace **público**.",
               "Se abre **sin tu cuenta**: probado en incógnito o en el móvil de otra persona.",
               "Es un QR **estático**, que no caduca.",
               "Se lee **impreso**: tamaño suficiente y buen contraste.",
               "Al lado dice **qué abre**: nadie escanea a ciegas.",
               "La **captura** del QR y de adónde lleva está en tu **Bitácora**."]),
 ]),
 14: dict(tema=8, parte="Tema 8 · 2.ª parte", titulo="Entrar en otro mundo", dias=[
   dict(tipo="tarjetas", rot="RA, RV y más", kicker="Lo mínimo", titulo="RA, RV, mixta y metaverso",
        notas=["Enlaza con la semana pasada: la RA añade una capa; la RV sustituye el mundo entero.",
               "El metaverso no es una tecnología: es un concepto, mundos compartidos donde se habla con otras personas.",
               "La realidad mixta, hoy, es cara para un aula: que la conozcan, no que la persigan."],
        tarjetas=[("Realidad aumentada", "Una **capa** digital sobre el mundo real, con el móvil."),
                  ("Realidad virtual", "Un mundo **entero** digital: con visor o en pantalla, en 360."),
                  ("Realidad mixta", "**Gafas** que mezclan los dos mundos y dejan tocar ambos. Aún muy cara."),
                  ("Metaverso", "No es una tecnología: mundos virtuales **compartidos** donde se interactúa con otros.")],
        pie="Con el móvil y un visor de cartón ya se puede hacer realidad virtual en clase."),
   dict(tipo="tarjetas", rot="Para qué", kicker="Lo mínimo", titulo="Para qué sirve la RV en el aula",
        notas=["Pide un ejemplo de su materia para cada tarjeta, en el chat, en un minuto.",
               "La de la empatía es la que más sorprende: la RV no es solo para Ciencias."],
        tarjetas=[("Viajar en el tiempo", "Ver cómo vivían los **dinosaurios**, un poblado nómada o un hecho histórico."),
                  ("Ir por dentro", "Recorrer el **cuerpo humano** o una molécula como si fueras diminuto."),
                  ("Llegar a lo imposible", "La superficie de **Marte**, el fondo marino o un museo de otro continente."),
                  ("Ponerse en otra piel", "Caminar diez kilómetros para ir a la escuela: **empatía** y valores.")],
        pie="Pregunta siempre: ¿qué ven aquí que no verían en una foto o en un vídeo?"),
   dict(tipo="ejemplos", rot="Míralo hecho", kicker="Míralo hecho", titulo="Mundos virtuales para el aula",
        notas=["Abre el museo de Corea y muévete en 360 delante de ellos: así se entra sin gafas.",
               "El Museo Flamenco lo hizo alumnado de 3.º de ESO: la RV también se crea, no solo se visita.",
               "Objetivo Planeta es un vídeo 360: muévelo con el ratón; en la app de YouTube y con un visor de cartón, se ve en RV."],
        ejemplos=[("Expeditions", "Google Arts & Culture", "Los tours de Google Expeditions, ahora gratis en el "
                   "navegador.", "https://artsandculture.google.com/project/expeditions", "aparte"),
                  ("Un museo en 360", "Google Arts & Culture", "El Museo Nacional de Corea por dentro, sin salir "
                   "del aula.", "https://g.co/arts/jyKvoPp3fQfMdAZh8", "aparte"),
                  ("Museo Flamenco Interactivo", "IES Doñana · 3.º de ESO", "Un museo en RV creado por el alumnado "
                   "con Delightex Edu (antes CoSpaces).", "https://edu.delightex.com/WNJ-ZRA", "aparte"),
                  ("Científicas en el callejero de Sevilla", "Universidad de Sevilla · MEREVIA", "Las calles de "
                   "Sevilla en RV, de la mano de científicas.", "https://innova01.us.es/cientificasid/", "aparte"),
                  ("Objetivo Planeta en 360", "RTVE Lab · Oceanogràfic", "Un vídeo 360 para verlo con el móvil y un "
                   "visor de cartón.", "https://www.youtube.com/embed/KIFBCH18xUg")]),
   dict(tipo="ia", rot="La IA y tu visita", kicker="La IA, de ayudante", titulo="La IA traza la visita… y decides tú",
        notas=["Copia el prompt con un tema que te digan y busca en directo la primera parada que proponga.",
               "Si no existe, ese es el aprendizaje: la IA se inventa museos y obras con total seguridad."],
        prompt="Actúa como docente de [etapa y curso]. Diseña una visita virtual de tres paradas en Google Arts & "
               "Culture para trabajar [objetivo]. Para cada parada: el lugar u obra (con su nombre exacto para "
               "buscarlo), qué hace el alumnado allí y una pregunta que solo se responde mirando la imagen. Termina "
               "con una actividad de cierre de diez minutos.",
        criterio=["Busca **cada parada**: si no está en Google Arts & Culture, la IA se la ha inventado.",
                  "¿Las preguntas **obligan a mirar**, o se responden sin entrar?",
                  "Cita la **herramienta**, el **prompt** y **qué cambiaste**."]),
   dict(tipo="manos", rot="Manos a la obra", kicker="Manos a la obra", titulo="Tu visita virtual guiada", minutos=25,
        notas=["Monta tú una en directo: tres paradas en Google Arts & Culture y una tarea en cada una.",
               "Insiste en «una tarea por parada»: una visita sin tarea es un vídeo largo.",
               "A los 20 minutos, que peguen el enlace aunque falte el QR o Delightex."],
        pasos=[("Elige el lugar", "en **Google Arts & Culture**: Expeditions, un museo o Street View que sirva a tu unidad."),
               ("Marca tres paradas", "tres vistas concretas; copia el enlace de cada una con «Compartir»."),
               ("Una tarea por parada", "qué tienen que buscar, contar o responder: no «mira», sino **haz**."),
               ("Móntalo", "en un **Genially**, tu Bitácora o un documento: enlace y tarea de cada parada, y un cierre."),
               ("Ponle un QR", "que lleve a la visita, para proyectarlo o imprimirlo: la RA de la semana pasada."),
               ("Si te sobra tiempo", "recrea una parada en **Delightex Edu** con tres objetos y un texto."),
               ("Publica y pega", "enlace **público**, probado en incógnito, en el tablero de la práctica.")],
        consejo="Sin visor también vale: en pantalla, en 360 con el dedo. Con visor, por parejas y en turnos cortos."),
   dict(tipo="galeria", rot="La galería", kicker="La galería", titulo="Lo que habéis creado",
        notas=["Se llena con los enlaces que pegan en el tablero de «Manos a la obra».",
               "Entra en una visita como si fueras su estudiante y haz la tarea de la primera parada en voz alta."]),
   dict(tipo="lista", rot="¿Bitácora lista?", kicker="Antes de entregar", titulo="¿Tu Bitácora está lista para el mundo?",
        notas=["Es la lista del reto «El último umbral»: la Bitácora completa es el ePortfolio que se evalúa.",
               "Que la abran ahora en incógnito: lo que no se ve sin su cuenta, no lo ve quien corrige."],
        items=["Están las páginas de **las dos Actividades**, completas.",
               "Están tus experiencias del portfolio con **las tres hazañas**: el videotutorial, la microgamificación y "
               "una a tu elección.",
               "Está tu **QR**, con la captura de adónde lleva.",
               "Cada enlace se abre **sin tu cuenta**: probado en incógnito.",
               "Las herramientas, los prompts y lo que cambiaste de la IA están **citados**.",
               "Tienes **el enlace único** de la Bitácora publicada, listo para pegar."]),
 ]),
}

# 15-sep · UN EJEMPLO POR RETO (Norberto: «es lo que más les ayuda»).
# 17-sep · Y AHORA EN TODOS (Norberto: «me encantaría que cada reto fuera acompañado de un ejemplo: a veces una imagen,
# una descripción o algo más elaborado»). Cada uno es el caso de una docente o un docente concreto, con la herramienta,
# lo que hizo y dónde lo dejó; en las reflexiones, una respuesta modelo que supera el mínimo. `titulo` y `texto` siempre;
# `detalle` (los puntos clave) y `enlace` (un ejemplo público de verdad) cuando los hay. S7 no lleva: es secreto.
# En la Nave sale dentro del reto, plegado, como «💡 Ver un ejemplo».
EJEMPLOS_RETOS = {
 "A0": {
  "titulo": "Carmen se presenta en 55 segundos, grabada con el móvil",
  "texto": "Carmen, maestra de 4.º de Primaria en un colegio de Zaragoza, se grabó con el móvil en su casa, del tirón y sin guion: «Soy Carmen, llevo doce años con niños de 9 y 10 años y me conecto desde Zaragoza. Me metí en educación por mi maestra de 5.º. Me encanta Genially y sufro con las hojas de cálculo. Un dato curioso: toco la gaita». Duró 55 segundos. Lo publicó en la sección «Preséntate» del padlet de la clase, con su alias (Capella) como título y «Capitán:» más el nombre de su profe en la primera línea. Después copió el enlace de su publicación (⋮ → «Copiar el enlace a la publicación») y lo pegó en el reto."
 },
 "L0": {
  "titulo": "Andrés deja hecha en clase la programación de «La fotosíntesis» (2.º ESO)",
  "texto": "Andrés, profesor de Biología y Geología de 2.º de ESO, siguió en directo la herramienta que enseñó su Comandante y, en quince minutos, dejó hecha la programación de su unidad «La fotosíntesis»: el grupo y su nivel, tres objetivos, los contenidos, cinco actividades en orden y cómo las evalúa. No está terminada —le faltan los tiempos y la atención a la diversidad—, pero ya existe. Compartió el documento con permiso de lectura y pegó el enlace en el reto. De esa misma unidad saldrán sus dos Actividades.",
  "detalle": [
   "Lo mínimo: nivel, área, objetivos, contenidos, actividades y evaluación.",
   "No tiene que estar terminada: tiene que existir, y ser de una unidad real de tu aula.",
   "Si no pudiste venir, vale cualquier herramienta: un documento, una plantilla o una IA que te ayude a ordenarla."
  ]
 },
 "L1": {
  "titulo": "Pilar convierte su boceto del aparato circulatorio en una infografía con IA",
  "texto": "Pilar, maestra de 6.º de Primaria, trajo a clase el boceto a lápiz del recorrido de la sangre que dibuja cada año en la pizarra y se lo pidió a Microsoft Designer convertido en infografía con un prompt que dice contexto, tipo de imagen y finalidad. La primera versión traía etiquetas inventadas en inglés, así que iteró: «solo seis etiquetas, en español y con letra grande». Eligió la segunda y lo justificó en dos líneas: «Se lee desde el fondo del aula y distingue por color la sangre con y sin oxígeno, que es justo lo que evalúo». Después hizo en Canva un logo circular con un corazón y la palabra «PULSO» dentro. Subió el boceto y la versión elegida, el antes y el después, y pegó la captura en el reto.",
  "detalle": [
   "Partió de su boceto: no empezó de cero, empezó de lo que ya tenía a medias.",
   "Prompt: «Eres ilustrador de materiales escolares. Para una clase de 6.º de Primaria sobre el aparato circulatorio, crea una infografía vertical del recorrido de la sangre (corazón, pulmones y resto del cuerpo) con flechas rojas y azules. Finalidad: que el alumnado explique el recorrido con sus palabras».",
   "Iteración: «Solo seis etiquetas, en español, letra grande y fondo blanco».",
   "Criterio docente, en dos líneas: por qué esa versión y no la otra.",
   "Logo: hecho en Canva, con la palabra clave «PULSO» bien visible."
  ],
  "imagen": "L1.jpg",
  "imagen_alt": "Las dos versiones de la infografía del aparato circulatorio (la primera con etiquetas en inglés, la segunda elegida) y el logo circular «PULSO»."
 },
 "B1": {
  "titulo": "Lucía abre su Bitácora en Google Sites y publica sus recursos creados con IA",
  "texto": "Lucía, profesora de Biología y Geología de 3.º de ESO en un instituto de Murcia, creó su Bitácora en Google Sites y la llamó «Bitácora de Lucía · MUTECD». La personalizó con el verde de su departamento y una foto suya en el laboratorio, y dejó el menú preparado: Quién soy, Actividad 1, Actividad 2 y sus experiencias. Publicó la primera, «Recursos creados con IA»: la infografía de la célula de su relámpago y un audio de dos minutos para repasar sus partes, cada uno con su contexto, su reflexión y su autoevaluación. Pulsó «Publicar», abrió el enlace en una ventana de incógnito para comprobar que se veía sin su cuenta y lo pegó en el reto y en su BIO de la Nave.",
  "detalle": [
   "Alternativa rápida: duplicar la plantilla oficial de Genially y cambiar colores, foto y textos.",
   "No hace falta que esté llena: basta con la portada y la primera experiencia.",
   "Si la cuenta del centro no deja publicar en abierto, mejor crearla con una cuenta personal.",
   "Comprobación clave: el enlace se abre en incógnito sin pedir permiso."
  ],
  "imagen": "B1.jpg",
  "imagen_alt": "La portada de la Bitácora de Lucía en Google Sites: cabecera verde, menú de cinco páginas y la página «Quién soy» con su foto."
 },
 "X1": {
  "titulo": "Rosa entrega su Actividad 1 y la marca en la Nave al enviarla",
  "texto": "Rosa, profesora de Inglés de 1.º de Bachillerato, diseñó una actividad de expresión oral a partir de una imagen creada con IA: una calle de su ciudad en 2050 que el alumnado describe y compara con su barrio usando will y be going to. Su PDF (4 páginas) incluye la planificación (grupo, unidad y tarea), la actividad, la referencia a la IA usada, las capturas de la tabla técnica y de la reflexiva y el enlace a su Bitácora. En la Bitácora, la página «Actividad 1» muestra la imagen, la tarea, las dos tablas completas y las capturas del proceso. Subió el PDF a la plataforma de UNIR y, solo después de enviarlo, marcó «Lo he hecho» en la Nave y pegó el enlace de esa página de su Bitácora.",
  "detalle": [
   "Tabla técnica: función de la IA, prompt inicial, iteración, criterio docente, evidencia del proceso y cita de la herramienta.",
   "Tabla reflexiva: cómo integró la IA, qué cambió en la actividad, qué puso ella y qué aprendió.",
   "Con el «+» añadió un segundo enlace: el de la imagen publicada.",
   "Se marca al ENVIAR la actividad, no al empezarla."
  ]
 },
 # 24-sep · Ecos, intercambiado: el principal es GRABAR el videotutorial; el relámpago, meterle las preguntas
 "B2": {
  "titulo": "Marta (Tecnología, 3.º ESO): su videotutorial de Tinkercad",
  "texto": "Mi videotutorial enseña a diseñar un llavero en Tinkercad y a exportarlo en STL para imprimirlo en 3D. El objetivo didáctico es que mi alumnado de 3.º de ESO sepa agrupar formas, crear huecos y medir en milímetros antes de llegar al taller, para dedicar la clase a imprimir y corregir. Al hacerlo aprendí que el guion lo es todo: la primera grabación duraba nueve minutos y, al escribir antes lo que iba a decir, bajó a cuatro.",
  "detalle": [
   "Guion de una página, grabación de pantalla con Screencastify y edición en Clipchamp (cortes y zoom en los botones).",
   "Subido a YouTube en oculto: se lo enseñó a un compañero para ver si se entendía sin ella delante.",
   "Aula invertida: lo ven en casa y en clase se imprime.",
   "La semana siguiente, en clase, le metió las preguntas (el relámpago de Ecos)."
  ],
  "enlace": "https://youtu.be/ZE_JdQUmepk"
 },
 "L2": {
  "titulo": "Marta (Tecnología, 3.º ESO): tres preguntas dentro de su videotutorial",
  "texto": "En clase, Marta subió su videotutorial de Tinkercad a Edpuzzle y le metió tres preguntas, cada una justo después de un paso difícil: agrupar formas, crear huecos y medir en milímetros. Le pidió diez preguntas a una IA y se quedó con tres: las que comprueban un paso, no un detalle. Si alguien falla la segunda, sabe exactamente qué tiene que repetir en el taller.",
  "detalle": [
   "Importado desde YouTube en Edpuzzle, con 3 preguntas: en el 1:10, el 2:30 y el 3:40.",
   "Si no hubiera tenido vídeo propio, valía uno ya hecho con preguntas dentro, que le sirviera para su aula.",
   "El enlace de Edpuzzle va en el reto."
  ],
  "enlace": "https://edpuzzle.com/media/68ff9e1a400997c66a1f3eea"
 },
 "L3": {
  "titulo": "Irene (Inglés, 5.º de Primaria) diseña dos senderos hacia el mismo objetivo",
  "texto": "Irene eligió un objetivo: describir su rutina diaria en presente simple. Diseñó dos actividades distintas para llegar a él. «Hazlo»: ordenar viñetas de un día y grabar un audio contándolas. «Léelo»: leer un cómic corto y completar una tabla de horas y acciones. Las dos terminan en la misma tarea: escribir cinco frases sobre su propio día. Lo hizo en clase en una hoja, le hizo una foto y la pegó en el reto.",
  "detalle": [
   "Criterio: dos actividades distintas de verdad, no la misma con otro nombre.",
   "En el reto principal lo convierte en un itinerario de Genially, con refuerzo y ampliación."
  ]
 },
 "B3": {
  "titulo": "Irene lleva sus dos senderos a un itinerario de Genially, con refuerzo y ampliación",
  "texto": "Irene llevó a Genially los dos senderos de su relámpago (describir su rutina diaria en presente simple). La portada presenta el objetivo y dos puertas: «Hazlo» y «Léelo». Antes de la tarea final añadió una actividad de refuerzo —ordenar frases con las horas, para quien se atasca— y una de ampliación —comparar su rutina con la de un niño de otro país, para quien va por delante—, cada una con su botón. Lo publicó en abierto, lo comprobó en una ventana de incógnito y pegó el enlace en el reto y en su Bitácora.",
  "detalle": [
   "Refuerzo: para quien lo necesita, antes de la tarea final.",
   "Ampliación: para quien va por delante.",
   "Es el esqueleto del paisaje de la Actividad 2; la matriz 8×6 se hace dentro de la Actividad."
  ],
  "enlace": "https://view.genially.com/673a886db3cebc087dcc971a",
  "real": {
   "titulo": "(Math) Series niveladas",
   "donde": "Genially",
   "por_que": "Varias actividades para un mismo objetivo, y cada estudiante escoge su camino."
  }
 },
 "X2": {
  "titulo": "Patricia entrega su paisaje de aprendizaje y lo marca en la Nave",
  "texto": "Patricia, maestra de 3.º de Primaria, amplió la matriz de su unidad «Las plantas» a ocho actividades y las llevó a un paisaje: una imagen interactiva en Genially (no una presentación) con un huerto ilustrado en el que cada planta abre una actividad y se entra por la que se quiera, sin orden: el color solo dice si es obligatoria, optativa o voluntaria. Su PDF (11 páginas, dentro del límite para ocho actividades) recoge la contextualización, la matriz y la ficha completa de cada actividad. En la Bitácora añadió la página «Actividad 2» con la matriz, el paisaje incrustado y un párrafo sobre cómo ese diseño atiende a la diversidad. Subió el PDF a la plataforma de UNIR y, al enviarlo, marcó «Lo he hecho» en la Nave con el enlace del paisaje y, con el «+», el de su Bitácora.",
  "detalle": [
   "PDF (80 %): contextualización, matriz 8×6 y ficha de cada actividad (objetivo, tarea, recursos citados, evaluación, tiempo y tipo).",
   "ePortfolio (20 %): evidencias de la matriz y del paisaje, más la justificación del diseño y de la atención a la diversidad.",
   "Se marca al ENVIAR la actividad, no al empezarla."
  ]
 },
 "L4": {
  "titulo": "Álvaro publica en LinkedIn su primer videoquiz, sin esperar a pulirlo",
  "texto": "Álvaro, profesor de Educación Física de 1.º de Bachillerato, publicó en LinkedIn, en abierto, una captura de su primer videoquiz con dos líneas: «Esta semana he convertido la explicación del salto de altura en un vídeo con preguntas para verlo antes de clase. No es perfecto, pero mi grupo ya lo está usando. #mutecdstargate». Tardó cinco minutos. Abrió la publicación, copió su enlace directo y lo pegó en el reto. Esa misma publicación le sirve después como evidencia en otros retos."
 },
 "B4": {
  "titulo": "Daniel (Física y Química, 4.º ESO) monta su Classroom con tres recursos que ya existen",
  "texto": "Mi contenido llega al móvil a través de la app de Classroom: cada tarea y cada anuncio avisan con una notificación, y elijo recursos que se ven bien en pantalla pequeña (vídeos cortos y una simulación que funciona en el navegador del móvil). Las instrucciones caben en tres líneas, no en un PDF. La conversación la mantengo viva así: cada lunes publico en el tablón una pregunta de la semana, respondo a los comentarios de clase en menos de 24 horas y en cada práctica dejo un comentario privado a cada estudiante. Cuando una duda se repite, la respondo en el tablón para todos.",
  "detalle": [
   "Aula «Física y Química 4.º B» con una tarea publicada: «Práctica: densidad de sólidos irregulares», con fecha y rúbrica.",
   "Tablón abierto a comentarios y un anuncio de bienvenida.",
   "Tres recursos ajenos, cada uno con dos líneas de por qué ese y su fuente: la simulación «Densidad» de PhET (Universidad de Colorado, CC BY 4.0), un vídeo divulgativo de YouTube sobre el principio de Arquímedes (canal citado) y un juego de Educaplay de otro docente sobre unidades (autor citado).",
   "Google Doc con permiso de lectura y dos capturas (el tablón y la tarea): su enlace va en el reto."
  ]
 },
 "L5": {
  "titulo": "Laura (Inglés, 2.º ESO) hace una rúbrica de autoevaluación y un formulario para recogerla",
  "texto": "Laura eligió un objetivo que ya trabaja: «Presentar oralmente su ciudad durante dos minutos». Hizo una rúbrica de autoevaluación con 4 criterios (contenido, vocabulario, fluidez y pronunciación) y 4 niveles (Inicial, En proceso, Conseguido y Destacado). En cada casilla escribió lo que se ve o se oye, no un adjetivo: en vez de «buen vocabulario», «usa 8 o más palabras de la unidad sin repetir». Después la pasó a un Google Forms, una pregunta por criterio con los cuatro niveles como opciones, para que cada estudiante se autoevalúe al terminar su exposición. Pegó en el reto el enlace del formulario y una captura de la rúbrica.",
  "detalle": [
   "Contenido · Destacado: nombra 4 o más lugares y da un dato de cada uno. Inicial: nombra 1 lugar, sin datos.",
   "Fluidez · Destacado: habla dos minutos con 2 pausas largas como máximo. Inicial: lee casi todo del papel.",
   "Sin adjetivos sueltos («bien», «adecuado»): si no se puede observar, no se puede medir.",
   "Opción que se ve en clase: CoRubrics, que convierte la rúbrica en el formulario solo."
  ],
  "vivo": [
   {
    "tipo": "tabla",
    "titulo": "Rúbrica · Presentar oralmente su ciudad durante dos minutos (Inglés, 2.º ESO)",
    "cab": [
     "Criterio",
     "Inicial",
     "En proceso",
     "Conseguido",
     "Destacado"
    ],
    "filas": [
     [
      "Contenido",
      "Nombra 1 lugar, sin datos",
      "Nombra 2 lugares y da un dato de uno",
      "Nombra 3 lugares y da un dato de cada uno",
      "Nombra 4 o más lugares y da un dato de cada uno"
     ],
     [
      "Vocabulario",
      "Usa menos de 4 palabras de la unidad",
      "Usa de 4 a 7 palabras de la unidad",
      "Usa 8 o más palabras de la unidad sin repetir",
      "Usa 8 o más y 2 expresiones nuevas de la unidad"
     ],
     [
      "Fluidez",
      "Lee casi todo del papel",
      "No llega a 2 minutos o para muchas veces",
      "Habla 2 minutos con 3 o 4 pausas largas",
      "Habla 2 minutos con 2 pausas largas como máximo"
     ],
     [
      "Pronunciación",
      "No se entiende más de la mitad",
      "Se entiende con esfuerzo en varias frases",
      "Se entiende todo, con algún error",
      "Se entiende todo y cuida la entonación de las preguntas"
     ]
    ],
    "nota": "Cada casilla dice lo que se ve o se oye, no un adjetivo: «usa 8 o más palabras», no «buen vocabulario»."
   }
  ]
 },
 "B5": {
  "titulo": "Laura monta en Google Sites el centro de recursos de Inglés de 2.º ESO",
  "texto": "Laura creó en Google Sites «English Hub · 2.º ESO» con un menú de cinco páginas: Inicio, Unidad 1, Unidad 2, Unidad 3 y «Cómo se evalúa». Cada unidad tiene sus recursos (un vídeo con preguntas, un juego de Wordwall, una ficha de vocabulario), cada uno con una línea que dice para qué sirve. En «Cómo se evalúa» incrustó la rúbrica de la exposición oral que hizo en el reto anterior. Comprobó el enlace en incógnito y lo pegó en el reto. En su Bitácora añadió la entrada «Centro de recursos»: evidencia (el enlace), contexto (grupo y uso) y reflexión (qué cambia al tenerlo todo en un sitio). Esa misma semana cerró allí su página de la Actividad 1.",
  "detalle": [
   "Web no es aula virtual: aquí no se entregan tareas; el alumnado encuentra los recursos sin pedirlos.",
   "Organizada con criterio: por unidad (también valdría por tipo de recurso).",
   "La rúbrica, a la vista en su propia página, no escondida tras un enlace."
  ],
 },
 "L6": {
  "titulo": "Sergio (Matemáticas, 1.º ESO) adapta el Uno para practicar fracciones",
  "texto": "Sergio cogió el Uno de toda la vida y le cambió una regla: sobre cada carta pegó una fracción, y solo se puede echar una carta si es equivalente a la de la mesa (1/2 sobre 2/4) o si es del mismo color. Las cartas de «roba dos» obligan a simplificar en voz alta la fracción que te toca. Lo probó en clase con un grupo, hizo una foto de la mesa con las cartas y la pegó en el reto.",
  "detalle": [
   "No inventa un juego: adapta uno que todos conocen.",
   "La regla nueva es la que enseña: sin fracciones equivalentes, no se juega.",
   "Vale igual uno digital: la URL de un Kahoot, un Wordwall o un Genially que ya exista, y lo que le cambias."
  ]
 },
 "B6": {
  "titulo": "Carlos (Química, 1.º Bachillerato): escape de formulación en tres fases",
  "texto": "Mi juego cubre este objetivo: nombrar y formular compuestos inorgánicos binarios y ternarios según la IUPAC. Es un escape en Genially con tres fases, y cada una sube la dificultad: en la primera se reconocen óxidos e hidruros; en la segunda hay que nombrar sales binarias; en la tercera, formular oxoácidos a partir de su nombre. Cada fase da un dígito del candado final, así que no se avanza sin acertar. Lo evalúo con un Google Forms al final, donde cada equipo escribe el código y cuántos intentos le costó cada fase, y con una lista de cotejo mientras juegan: así veo en qué fase se atascan y qué tengo que repasar.",
  "detalle": [
   "Hecho en Genially con una plantilla de escape: portada, tres salas y candado final.",
   "Cada mecánica sirve a un aprendizaje: sin nombrar bien el compuesto, la puerta no se abre.",
   "Enlace público del Genially en el reto; la reflexión, en su Bitácora."
  ]
 },
 "L7": {
  "titulo": "Rocío (5.º de Primaria) crea la insignia «Guardianes de la biblioteca»",
  "texto": "Se llama «Guardianes de la biblioteca». Reconoce al equipo que cada viernes deja la biblioteca de aula ordenada, con los libros revisados y las fichas de préstamo al día. En nuestra historia de clase, esos libros son el archivo de todas las aventuras que hemos leído: si se pierden o se rompen, el lunes nadie puede seguir la suya. No premia obedecer: recuerda que cuidar lo que es de todos es cuidar a los compañeros.",
  "detalle": [
   "Diseñada con la IA de Canva a partir de una descripción: escudo azul con un libro abierto y una llave.",
   "Compartida con el enlace de solo lectura de Canva."
  ],
  "imagen": "A7.jpg",
  "imagen_alt": "La insignia «Guardianes de la biblioteca»: un escudo azul y dorado con un libro abierto y una llave."
 },
 "B7": {
  "titulo": "Ana (FP de Cuidados Auxiliares de Enfermería) convierte el registro diario en un turno de guardia",
  "texto": "Mi microgamificación refuerza una conducta concreta: rellenar cada día, completa y sin errores, la hoja de registro de las prácticas. Nadie juega: la tarea es la de siempre. La envuelve una historia: mi grupo es el equipo de guardia del «Hospital Aurora» y cada registro bien hecho es un paciente atendido a tiempo. En un tablero de Genially cada equipo tiene la barra de progreso de su turno, y con cinco días seguidos sin errores gana la insignia «Turno impecable». Lo hago así porque en su trabajo real un registro incompleto tiene consecuencias, y la historia les ayuda a verlo antes de salir a las prácticas.",
  "detalle": [
   "Tablero en Genially: una barra por equipo que avanza con cada registro que valida la profesora.",
   "Insignia «Turno impecable» al quinto día seguido sin errores.",
   "No es ABJ: no hay un juego que jugar, solo elementos de juego (historia, progreso e insignia) sobre una tarea real."
  ]
 },
 "L8": {
  "titulo": "Víctor mete en una diapositiva el QR de su juego sobre la orquesta",
  "texto": "Víctor, profesor de Música de 2.º de ESO, abrió en Chrome el enlace público de su juego de Wordwall sobre las familias de instrumentos y generó el QR con el botón derecho → «Crear código QR para esta página». Lo pegó en una diapositiva de Google Slides titulada «Escanea y juega: la orquesta», lo escaneó con su móvil para comprobar que abría el juego y, con la pantalla partida, hizo una captura con la diapositiva a la izquierda y el juego abierto a la derecha, con su dirección visible. La pegó en el reto. Ocho minutos."
 },
 "B8": {
  "titulo": "Lucía publica su Bitácora completa antes del examen",
  "texto": "Lucía, la profesora de Biología y Geología de 3.º de ESO que abrió su Bitácora en la semana 2, la cerró antes del examen: la página de la Actividad 1, la de la Actividad 2 con su paisaje incrustado, sus experiencias del portfolio con las tres hazañas —el videotutorial, la microgamificación y, a su elección, su juego digital— y la lámina con el QR de su relámpago. Lo abrió todo en una ventana de incógnito y pegó el enlace único en el reto.",
  "detalle": [
   "Cada página sigue el mismo patrón: evidencia, contexto, reflexión y autoevaluación.",
   "Un solo enlace, el de la Bitácora, que lleva a todo lo demás."
  ]
 },
 "XS": {
  "titulo": "Isabel monta su plataforma «EXPLORA» en 90 minutos",
  "texto": "Isabel, maestra de 6.º de Primaria, recibió un caso: una plataforma para preparar una salida al entorno natural. Minutos 0-15: un Google Sites con portada, el logo hecho en Canva con la palabra clave que pedía el caso, «EXPLORA», y cinco líneas que explican el enfoque. Minutos 15-40: Módulo 1 (antes de la salida), con su videoquiz reutilizado del tema 2 y un cuestionario de autoevaluación de tres preguntas creado en el momento. Minutos 40-65: Módulo 2 (durante la salida), con un juego de Wordwall creado en directo y su QR dentro de una lámina. Minutos 65-78: justificación de diez líneas según el ABP. Minutos 78-90: todos los enlaces abiertos en incógnito, capturas y repaso de ortografía. Al terminar, pegó el enlace público y subió las capturas.",
  "detalle": [
   "¿El logo lleva la palabra clave?",
   "¿Se abre todo en una ventana de incógnito?",
   "¿Hay dos módulos y tres productos?",
   "¿La justificación cabe en diez líneas?",
   "¿Hay capturas y se ha repasado la ortografía?"
  ]
 }
}

# 17-sep · IMÁGENES Y EJEMPLOS «VIVOS» (Norberto: «haz imágenes para retos» y «igual algún ejemplo se muestra mejor
# con HTML o algo que crees con código»). Se añaden a EJEMPLOS_RETOS sin tocar sus textos:
# - `imagen` (+ `imagen_alt`): una captura verosímil del caso (Magnific · GPT 2), en assets/img/ejemplos/.
# - `vivo`: lo que se lee mejor escrito en la propia web que en una foto: tablas (la rúbrica, la matriz, las de la
#   Actividad 1, los pares que se confunden), el cuestionario que se puede contestar y la línea de tiempo del vídeo
#   con sus preguntas. Lo pinta la Nave (recluta.js, `ejemploVivo`) con los colores de STARGATE.
EJEMPLOS_EXTRA = {
 "X2": {"imagen": "X2_paisaje.jpg", "imagen_alt": "El paisaje de aprendizaje de Patricia: un huerto ilustrado con ocho plantas marcadas por colores, sin números ni orden, y la ficha de la zanahoria abierta."},
 "B4": {"imagen": "B4.jpg", "imagen_alt": "El tablón de Classroom «Física y Química 4.º B» con la pregunta de la semana y una tarea con tres recursos citados."},
 "B5": {"imagen": "B5.jpg", "imagen_alt": "El sitio «English Hub · 2.º ESO» con su menú de cinco páginas y la rúbrica incrustada en «Cómo se evalúa»."},
 "B6": {"imagen": "B6.jpg", "imagen_alt": "La fase 3 del escape de formulación de Carlos: un laboratorio con un candado de tres dígitos y la consigna «Formula el ácido sulfúrico»."},
 "B7": {"imagen": "B7.jpg", "imagen_alt": "El tablero «Hospital Aurora · Equipo de guardia» con la barra de cada equipo y la insignia «Turno impecable»."},
 "L8": {"imagen": "L8.jpg", "imagen_alt": "A la izquierda, la diapositiva «Escanea y juega: la orquesta» con su QR; a la derecha, el juego de Wordwall abierto con su dirección."},
 "XS": {"imagen": "XS.jpg", "imagen_alt": "La portada de «EXPLORA» en Google Sites: el logo, cinco líneas de presentación y los botones «Módulo 1 · Antes» y «Módulo 2 · Durante»."},

 "X1": {"vivo": [
   {"tipo": "tabla", "titulo": "Tabla técnica (lo que puso Rosa)", "cab": ["Campo", "Rosa"],
    "filas": [
     ["Función de la IA", "Crear la imagen de partida: la calle mayor de su ciudad en 2050, para describirla y compararla con su barrio."],
     ["Prompt inicial", "«Ilustración realista de la calle mayor de una ciudad española en 2050, con tranvía, placas solares y gente paseando, sin texto»."],
     ["Iteración", "Salían coches voladores y rótulos inventados: pidió «tecnología creíble, la calle reconocible y ningún texto»."],
     ["Criterio docente", "Eligió la versión con más cosas que se pueden predecir con will y be going to (obras, carteles de próximas aperturas)."],
     ["Evidencia del proceso", "Capturas de las tres versiones y del prompt final, en su Bitácora."],
     ["Cita de la herramienta", "Imagen generada con Microsoft Designer (12-oct-2026). Prompt y versiones en la Bitácora."]]},
   {"tipo": "tabla", "titulo": "Tabla reflexiva", "cab": ["Pregunta", "Rosa"],
    "filas": [
     ["¿Cómo integró la IA?", "Solo para el material de partida: la tarea, las preguntas y la evaluación son suyas."],
     ["¿Qué cambió en la actividad?", "Antes describían una foto de hoy; ahora predicen, y eso obliga a usar el futuro con sentido."],
     ["¿Qué puso ella?", "La elección de la imagen, las preguntas guía y la rúbrica de la exposición."],
     ["¿Qué aprendió?", "A iterar el prompt con criterios didácticos, no estéticos."]]}]},

 "L2": {"vivo": [{"tipo": "linea", "titulo": "Su vídeo en Edpuzzle: 4:00 y tres preguntas, justo después de cada paso difícil", "dura": "4:00",
   "marcas": [
    {"t": "1:10", "paso": "Agrupar formas", "q": "Para unir el aro y el cuerpo del llavero en una sola pieza, ¿qué botón usas?",
     "opciones": ["Agrupar", "Alinear", "Duplicar"], "bien": 0, "explica": "Agrupar une las formas en una sola pieza que se mueve y se exporta junta."},
    {"t": "2:30", "paso": "Crear huecos", "q": "¿Cómo haces el agujero para la anilla?",
     "opciones": ["Pongo un cilindro en modo «Hueco» y agrupo", "Borro un trozo con la goma", "Bajo la opacidad del aro"], "bien": 0,
     "explica": "Una forma en modo «Hueco» agrupada con la pieza la agujerea."},
    {"t": "3:40", "paso": "Medir en milímetros", "q": "El llavero tiene que medir 5 cm de largo. ¿Qué escribes en Tinkercad?",
     "opciones": ["5", "50", "500"], "bien": 1, "explica": "Tinkercad mide en milímetros: 5 cm son 50 mm."}]}]},
}
 # 17-sep · «Hay algunos que ya te di ejemplo antes, usa esos cuando sea posible» (Norberto, revisión de retos del 15-sep):
 # L2 y B2 (antes A2, A3, B2 y B3; B3 lleva ya el suyo dentro). Su `enlace` es el de siempre; `real` dice qué es para el pie, y la página lo pone el PRIMERO, incrustado.
for _k, _real in {
    "B2": {"titulo": "Publicar y compartir un Genially", "autor": "Mr. Cuarter", "donde": "YouTube",
           "por_que": "Un tutorial corto que explica un procedimiento paso a paso: justo lo que pide el reto."},
    "L2": {"titulo": "Taxonomía de Bloom: qué es y ejemplos de aplicación", "donde": "Edpuzzle",
           "por_que": "Un vídeo con preguntas insertadas que comprueban la comprensión mientras se ve."},
}.items():
    EJEMPLOS_EXTRA.setdefault(_k, {})["real"] = _real
for _k, _v in EJEMPLOS_EXTRA.items():
    EJEMPLOS_RETOS[_k].update(_v)
# 15-sep · EL RETO SECRETO (S7) ES EL ESCAPE UNI (Norberto). En la Nave, su botón de entrada; al final del escape, el
# botón lleva a validar.html?reto=S7&llave=… (la llave, PALABRA_HUEVO de Datos.gs; la web solo lleva su huella).
ESCAPE_UNI = "https://view.genially.com/6aa82499d7530bb39dea3d85"   # 3-dic · la copia del equipo MUTECD: su final lleva el botón que registra el S7 (la de antes era la plantilla del equipo de Genially, sin botón)

GANCHO_RETOS = {
 "A0": "Un vídeo de 60 s presentándote, al padlet de la clase, y el enlace de tu publicación.",
 # 23-sep · los relámpago: prácticos, en clase, y cada uno recupera a su tripulante. La línea dice el gesto.
 "L0": "En clase: la programación de una unidad de tu aula, con la herramienta que enseña tu Comandante.",
 "L1": "En clase: un boceto o una idea a medias, hecha realidad con IA (con una iteración). El antes y el después.",
 "L2": "En clase: mete dos o tres preguntas dentro de un vídeo (el tuyo o uno ya hecho) con Edpuzzle.",
 "L3": "En clase: un objetivo y dos actividades distintas para llegar a él.",
 "L4": "En clase: publica algo tuyo del curso en tus redes con #mutecdstargate.",
 "L5": "En clase: una rúbrica de autoevaluación y un formulario para recoger lo que respondan.",
 "L6": "En clase: busca un juego que ya exista y adáptalo a un objetivo tuyo.",
 "L7": "En clase: una insignia o una carta de recompensa diseñada con IA.",
 "L8": "En clase: un QR que lleve a una actividad o un recurso tuyo, comprobado con el móvil.",
 "XS": "El ensayo general: 90 minutos de reloj para resolver un caso como el del examen.",
 "X1": "Pulsa «Lo he hecho» cuando hayas ENVIADO la Actividad 1, con su enlace (obligatorio).",
 "X2": "Pulsa «Lo he hecho» cuando hayas ENVIADO la Actividad 2, con su enlace (obligatorio).",
 # los retos principales: la experiencia del portfolio que marca el calendario oficial para cada tema
 "B1": "Abre tu ePortfolio y publica su primera experiencia: tus recursos creados con IA.",
 "B2": "Graba tu videotutorial: un procedimiento de tu área que se entienda sin ti delante.",
 "B3": "Tu itinerario en Genially: tus dos senderos, con refuerzo y ampliación.",
 "B4": "Tu aula en Classroom o Sites: una tarea y tres materiales organizados.",
 "B5": "Una web abierta, con otra herramienta: tres recursos tuyos y tu rúbrica a la vista.",
 "B6": "Un juego digital con niveles, al servicio de un objetivo y metido en tu paisaje.",
 "B7": "Gamifica una tarea real: una historia, tres retos y la recompensa del relámpago.",
 "S7": "Escápate del Escape UNI: el botón del final registra el reto.",
 "B8": "Publica tu Bitácora completa: las dos Actividades, tus experiencias y tu QR.",
}

CREDITOS = {"reclutamiento": 20, "retoA": 20, "retoB": 50, "retoB_pua": 50,   # 23-sep · PUA = REGULAR
            "actividad": 100, "final": 100, "derivada": 60,
 # 16-sep · el relámpago pagaba poco a propósito (10 ◈). 🔴 23-sep · ahora recupera al tripulante (lo que antes hacía el
 # Reto A), así que paga lo que pagaba el Reto A: 20 ◈. El simulacro sí paga más: son 90 minutos.
 "relampago": 20, "simulacro": 60,}
# ---------- calendario del PER (v3.14) ----------
# Decisión del usuario (25-ago): los formularios NO se abren y cierran a ojo. Por defecto:
#   · abren UNA SEMANA ANTES de la semana 1 (para que el alumnado se aliste con margen),
#   · el registro de misiones (Bitácora) y el ticket cierran al ACABAR la última semana,
#   · y el CANJE aguanta UNA SEMANA MÁS: se reclama lo ganado cuando ya no se gana nada.
SEMANAS_PER = {"REGULAR": 15, "PUA": 8}   # duración del viaje, en semanas
# 🔴 La semana en que se abre el ARSENAL DE BATALLA (las recompensas de nota). Va aquí y no
# suelta en el catálogo para que el aviso del formulario y el bloqueo del servidor no puedan
# decir cosas distintas. Ver la nota larga en RECOMPENSAS.
SEMANA_ARSENAL = 15

# ─────────────────────────── LA NAVE POR CAPÍTULOS (13-sep) ───────────────────────────
# Norberto: «de primeras no quiero que puedan hacer mil cosas, esto puede agobiar. Me gustaría ir poco
# a poco y que se desbloquearan las opciones cada semana». Cada capítulo abre una pieza de la Nave en
# su semana y NEBULA la presenta en dos o tres pasos. Quien llega tarde ve los que le faltan, EN ORDEN.
#
# 🔴 UN SOLO SITIO. Lo leen la Nave (qué pestañas hay y qué cuenta NEBULA), la sesión que proyecta el
# docente (las diapositivas de «se abre esta semana» y la Nave del Comandante) y la consola (quién ha
# visto cada capítulo). Las recompensas del Mercado que abre cada capítulo llevan su semana en
# `apps-script/Datos.gs` (el catálogo del motor) y aquí en RECOMPENSAS: la batería 72 comprueba que
# las tres cosas coinciden.
#
# 🔴 PUA: las cinco primeras semanas son LAS MISMAS que en REGULAR (se aprende a jugar igual de
# despacio), y lo de después se comprime como el resto del curso. Es la misma regla que aplica
# `motor/paquete.js → semanaTienda()` a la tienda.
#
# `abre`: lo que aparece —pestañas (mercado, rankings, zoco) y piezas (heroes, adornos, arsenal)—.
# `listo: False` = aún no existe en la Nave (el Zoco): no se enseña ni se cuenta.
def semana_capitulo(semana_regular, tipo):
    if tipo != "PUA" or semana_regular <= 5:
        return semana_regular
    # 🔴 14-sep · lo de DESPUÉS de la semana 5 se reparte en las semanas que le quedan al PUA (6…8),
    # nunca antes de la 5: con la cuenta de antes (escalar todo el curso) la semana 6 caía en la 3,
    # antes que el Zoco. Misma regla en motor/paquete.js → semanaTienda (la batería 72 lo vigila).
    import math
    total, suyas = SEMANAS_PER["REGULAR"], SEMANAS_PER["PUA"]
    return max(min(6, suyas), min(suyas, 5 + math.ceil((semana_regular - 5) * (suyas - 5) / (total - 5))))

CAPITULOS = [
    {"n": 1, "clave": "c1", "titulo": "Canal abierto", "icono": "<img class=ico src=assets/img/iconos/p/envivo.png alt>", "semana": 1,
     "abre": ["nave", "retos", "botin", "archivo"], "mercado": [],
     "cabecera": "Tu Nave, ya en marcha",
     "puedes": ["Tu personaje, tu nivel y tus créditos, siempre a la vista",
                "Los retos de la semana: se hacen y se marcan con «Lo he hecho» (con el enlace de tu evidencia)",
  "Tu Bitácora, desde hoy: el viaje entero termina en ella, y el primer reto principal es abrirla",
  "Los retos relámpago: quince minutos EN CLASE, y cada uno recupera a un tripulante — quien no pudo venir, lo hace esa semana",
                "Presente en la llamada a filas: créditos y un sobre de regalo",
                "Mi botín: tus insignias y tu álbum de cromos"],
     "imagen": "assets/img/canje/sobre.jpg"},
    {"n": 2, "clave": "c2", "titulo": "El Mercado Estelar", "icono": "<img class=ico src=assets/img/iconos/p/mercado.png alt>", "semana": 2,
     "abre": ["mercado", "rankings"], "mercado": ["cromo"],
     "cabecera": "Ya puedes gastar tus créditos",
     "puedes": [f"Comprar sobres de cromos: tres cartas al azar por {PRECIO_SOBRE} ◈",
                # 2-dic · «Cambiar 3 repetidos por un sobre» se retira (Norberto: «Retirarlo»): con vender y fundir, rendía más que fundir
                # 2-dic · las repetidas con salida (functions/modRepes.js del motor; plan ECONOMIA_CROMOS_2026-12.md)
                "Vender las cartas repetidas al Bazar (nunca la última copia) o fundir 5 en una cápsula al azar",
                "Los rankings: tu clase de seis maneras distintas, y tu duelo con quien tienes cerca"],
     "imagen": "assets/img/canje/sobre.jpg"},
    {"n": 3, "clave": "c3", "titulo": "La Rebelión", "icono": "<img class=ico src=assets/img/iconos/p/escudo.png alt>", "semana": 3,
     "abre": ["heroes"], "mercado": ["heroe"],
     "cabecera": "Llegan los Héroes de la Rebelión",
     "puedes": ["La cápsula de rescate del Mercado: un héroe al azar de 30 por 60 ◈",
                "Ponértelos (y quitártelos) gratis en tu vestuario",
                "Cambiar 2 héroes repetidos por uno nuevo al azar"],
     "imagen": "assets/img/canje/capsula_rescate.jpg"},
    {"n": 4, "clave": "c4", "titulo": "Tu insignia de mando", "icono": "<img class=ico src=assets/img/iconos/p/estrella.png alt>", "semana": 4,
     "abre": ["adornos"], "mercado": ["titulo", "fondo", "marco", "sobre_grande"],
     "cabecera": "Tu ficha, a tu gusto",
     "puedes": ["Un título bajo tu alias", "El fondo de tu ficha: el planeta que elijas",
                "El marco dorado de tu avatar", "Se ven en tu ficha y en el tablero de la clase",
                "Y en el Mercado, el sobre grande: cinco cartas en vez de tres"],
     "imagen": "assets/img/canje/marco.jpg"},
    # 16-sep · DE MENOS A MÁS COMPLEJO. Norberto: «revisa lo que se presenta cada semana… debería ir de menos complejo a
    # más complejo». Eligió mi propuesta: comprar (2) → comprar y vestirse (3) → personalizar (4) → comprar con prisa (5,
    # las ofertas) → apostar (6, el Sorteo) → ahorrar para lo caro (7, el Hangar) → negociar con personas (8, el Zoco) →
    # dominarlo todo (9, los logros) → la nota (15). En PUA (8 semanas, 10 capítulos) se juntan: 6 Sorteo y Hangar,
    # 7 Zoco y logros, 8 Arsenal. El servidor abre el Zoco (ZOCO.SEMANA), las ofertas (OFERTAS.SEMANA_MIN) y paga los
    # logros (CAPITULO) en estas mismas semanas: la batería 79 lo compara.
    #
    # LA OFERTA DE LA SEMANA: empezaba en la 3, a la vez que los héroes y sin que nadie la explicara. Ahora tiene su capítulo.
    {"n": 5, "clave": "c10", "titulo": "La oferta de la semana", "icono": "<img class=ico src=assets/img/iconos/p/rayo.png alt>", "semana": 5,
     "abre": ["ofertas"], "mercado": [],
     "cabecera": "Cada semana, algo rebajado… por poco tiempo",
     "puedes": ["Cada semana sale una oferta en el Mercado: un sobre, una cápsula, un héroe o una carta concretos",
                "Rebajada entre un 20 y un 40 %, y solo hasta que acaba la semana: verás la cuenta atrás",
                "Si es algo raro, hay pocas unidades: cuando se acaban, se acabó",
                "Una por persona. Y tu docente también puede preparar las suyas"],
     "imagen": "assets/img/canje/oferta.jpg"},
    # 16-sep · en PUA NO hay Gran Sorteo (Norberto: «nooo hay sorteo»): son 8 semanas y el premio es de la convocatoria larga.
    {"n": 6, "clave": "c6", "titulo": "El Gran Sorteo", "icono": "<img class=ico src=assets/img/iconos/p/ticket.png alt>", "semana": 6, "sin_pua": True,
     "abre": ["sorteo"], "mercado": ["sorteo", "sobre_raro"],
     "cabecera": "El Gran Sorteo de la tripulación",
     "puedes": ["Se sortean dos licencias de Genially de un año completo",
                "Cada participación es una papeleta: cuantas más tengas, más posibilidades",
                "Se compran en el Mercado, y tu docente también las regala (o las esconde en un enlace)",
                "Se sortea solo en la semana 16: ese día, al entrar en tu Nave, verás el resultado",
                "Como en una lotería, lo que pagas no se devuelve… y nadie gana dos",
                "Y en el Mercado, el sobre de raras: casi sin comunes, para cerrar las series difíciles"],
     "imagen": "assets/img/canje/sorteo.jpg"},
    # 14-sep · EL HANGAR (Norberto: «que hubiera un cofre legendario, donde siempre toca un avatar
    # legendario; obviamente caro… y para la 10 debería estar todo descubierto»). 16-sep: de la 8 a la 7, antes que el
    # Zoco: al llegar a él ya se sabe lo que vale cada pieza (y hay legendarias que cambiar).
    # 16-sep · tampoco el Hangar: con 4.350 xp y menos créditos, la cápsula legendaria (320 ◈) es un escaparate que nadie alcanza.
    {"n": 7, "clave": "c8", "titulo": "El Hangar de las Leyendas", "icono": "<img class=ico src=assets/img/iconos/p/corona.png alt>", "semana": 7, "sin_pua": True,
     "abre": [], "mercado": ["sobre_epico", "capsula_elite", "capsula_legendaria"],
     "cabecera": "Las cápsulas de élite, la legendaria y el sobre épico",
     "puedes": ["La cápsula de élite: un héroe de la Vanguardia o un Mito, sin la Resistencia",
                "La cápsula legendaria: un Mito seguro. La más cara del hangar",
                "El sobre épico: tres cartas sin comunes, con muchas más legendarias",
                "Tu docente también puede esconder una cápsula legendaria en una presentación… o dártela de premio"],
     "imagen": "assets/img/canje/capsula_legendaria.jpg"},
    # 16-sep · EL ZOCO, de la 5 a la 8 (en PUA, la 7): lo más complejo de la Nave —negociar con otras personas en 3 pasos,
    # con lo ofrecido apartado, topes y caducidad—, cuando ya hay repetidas (y legendarias) que cambiar.
    # 16-sep · y el Zoco se queda fuera de PUA: negociar en tres pasos, con lo apartado y 7 días de caducidad, no cabe en 8 semanas.
    {"n": 8, "clave": "c5", "titulo": "El Zoco Estelar", "icono": "<img class=ico src=assets/img/iconos/p/zoco.png alt>", "semana": 8, "sin_pua": True,
     "abre": ["zoco"], "mercado": [],
     "cabecera": "El trueque entre reclutas",
     "puedes": ["Poner tus héroes y cromos en el Zoco (repetidos o no)",
                "Ofrecer lo tuyo por lo de otro recluta: créditos, cartas o héroes",
                "Aceptar, rechazar con un mensaje o contraofertar: 3 pasos y trato cerrado",
                "Lo que ofreces queda apartado hasta que te respondan",
                "Y las participaciones del Gran Sorteo: si te ofrecen buen precio, se revenden aquí"],
     "imagen": "assets/img/canje/heroe.jpg"},
    # 15-sep (noche) · LOS LOGROS DE A BORDO. Hasta que se presentan, la Nave los apunta en silencio (y los días a bordo
    # cuentan desde el primero): ese día NEBULA los presenta con lo que cada cual ya lleva, y el servidor paga entonces las
    # cubiertas que ya estuvieran completas. 16-sep: los últimos, en la 9 (en PUA, la 7, con el Zoco): piden haberlo
    # usado todo, y así todo lo que piden ya está abierto.
    {"n": 9, "clave": "c9", "titulo": "Los logros de a bordo", "icono": "<img class=ico src=assets/img/iconos/p/medalla.png alt>", "semana": 9, "semana_pua": 6,
     "abre": ["logros"], "mercado": [],
     "cabecera": "Lo que ya sabes hacer en la Nave, con premio",
     "puedes": ["16 logros: la primera vez que haces cada cosa en la Nave. Se apuntan solos, y los que ya hiciste también cuentan",
                "5 cubiertas: el puente, el Mercado, el camarote, el Zoco y la constancia. Cada una completa trae su premio",
                "La constancia son tus días a bordo: tres seguidos, siete seguidos y veinte en total",
                "Las cinco: el Contramaestre de la Nave, un héroe legendario (él y ella) y una carta con tu alias",
                "No se compra, no se regala y no se cambia en el Zoco: solo se gana"],
     "imagen": "assets/img/canje/logros.jpg"},
    # 16-sep · EL SIMULADOR DE JORAN (hasta el 23-sep, el reto A6; ahora, un juego de repaso de la Nave). Norberto: «la misma semana 10 les puedo dejar hacer la actividad en
    # clase y la semana siguiente mostramos el emulador desbloqueado (aunque algunos ya lo tendrán desbloqueado)». La
    # batalla se abre con el planeta Ludo (tema 6, semana 10); este capítulo la presenta a la clase entera la semana
    # siguiente. En PUA el tema 6 cae en la 5, así que el capítulo va con el Arsenal, en la 8.
    # 🔴 24-sep · Norberto: «debe estar desbloqueado en la semana que toca el reto de Joran para poder verlo» (y el docente,
    # «la misma semana que empieza el tema 6»). El capítulo pasa a la semana de Ludo (10; en PUA, la 6): es la misma en que
    # el servidor abre la batalla (`stargateBatalla`, TEMA_RETO 6) y la del relámpago de Joran. En PUA se queda en la 7:
    # allí va un capítulo por semana y la 6 es la de los logros de a bordo (también fijada en el servidor, stargateABordo).
    {"n": 10, "clave": "c11", "titulo": "El Simulador de Joran", "icono": "<img class=ico src=assets/img/iconos/p/diana.png alt>", "semana": 10, "semana_pua": 7,
     "abre": ["simulador"], "mercado": [],
     # 28-sep · la batalla se retiró: el capítulo abre la SALA de Joran, con su propia pestaña en la Nave
     "cabecera": "La sala de juegos que dejó encendida Joran",
     "puedes": ["Juega a sus cinco máquinas arcade: cada una tiene bronce, plata y oro, y los hitos dan créditos una vez",
                "La plata de una máquina enciende la siguiente (o la enciendes con créditos)",
                "Repasa los temas en el Simulador de vuelo, en fácil, media o difícil, o todo el viaje a la vez",
                "Arcade o Desafío: en desafío, acertar preguntas te recarga para seguir jugando",
                "Tu récord va al ranking de la clase y al Salón de la fama; y en la Galería, los juegos de la tripulación"],
     "imagen": "assets/img/canje/simulador.jpg"},
    {"n": 11, "clave": "c7", "titulo": "El Arsenal de batalla", "icono": "<img class=ico src=assets/img/iconos/p/diana.png alt>", "semana": 15,
     "abre": ["arsenal"], "mercado": ["nota"],
     "cabecera": "El Arsenal: créditos por nota",
     "puedes": ["Subir 0,5 o 1 punto en un entregable, o que se recalifique un trabajo",
                "Queda pendiente hasta que tu docente lo apruebe",
                "Ojo: si ya tienes la nota máxima, no te sube nada"],
     "imagen": "assets/img/canje/nota_1punto.jpg"},
]

# 2-dic · LAS NOVEDADES DE LA SESIÓN: lo que cambia a mitad de curso para los grupos que ya pasaron su capítulo. La sesión proyectable
# (sesion.js → diapositivasNuevas) las enseña como una diapositiva más de «Novedades» mientras la fecha de hoy esté entre `desde` y
# `hasta` (las dos incluidas, AAAA-MM-DD). Plan: stargate/ECONOMIA_CROMOS_2026-12.md.
NOVEDADES_SESION = [
    {"desde": "2026-12-02", "hasta": "2026-12-23", "clave": "economia-cromos",
     "titulo": "Novedad en el Bazar", "icono": "<img class=ico src=assets/img/iconos/p/mercado.png alt>",
     "cabecera": "Tus repetidas ya valen algo",
     "puedes": ["En la llamada a filas, una cápsula al azar: créditos casi siempre y, a veces, un sobre, una carta rara o épica o una participación del sorteo",
                "Vender las cartas repetidas al Bazar: común 2 ◈, rara 4, épica 8, legendaria 20 (nunca la última copia)",
                "O fundir 5 repetidas en una cápsula al azar",
                f"El sobre de cromos pasa a {PRECIO_SOBRE} ◈ (el grande, 40; el de raras, 55; el épico, 95)"],
     "imagen": "assets/img/canje/sobre.jpg"},
    # 5-dic · LA ENCUESTA BITÁCORA DE LA UNIR. Norberto: «no están respondiendo a la encuesta… la he tenido que poner en un
    # lateral porque ocultaba documentación». Es la encuesta del campus, NO la Bitácora de STARGATE (el ePortfolio): la diapositiva
    # lo dice para que nadie se confunda. Imagen: su captura del campus, recortada.
    # 9-dic · Y AHORA ES UNA MISIÓN CON RECOMPENSA. Norberto: «añade una recompensa épica, un personaje legendario por ejemplo,
    # añade la misión en la propia diapositiva de recordatorio y la recompensa». La encuesta cierra el 14-dic, va para todos los
    # grupos y se cobra por palabra de honor (sin captura ni palabra secreta; nunca nota ni ver respuestas). El premio es un premio
    # por enlace de la consola (cápsula legendaria, una vez por persona, se cierra solo el 14-dic a las 23:59), creado con
    # motor/premio_encuesta_bitacora.js en per-16450, per-16457 y la demo; `mision` lo pinta sesion.js (diapositivasNuevas).
    {"desde": "2026-12-05", "hasta": "2026-12-14", "clave": "encuesta-bitacora",
     "kicker": "Misión especial · hasta el 14 de diciembre", "rot": "Encuesta",
     "titulo": "La Encuesta Bitácora", "icono": "<img class=ico src=assets/img/iconos/p/tiempo.png alt>",
     "cabecera": "Tu voz cambia la asignatura: respóndela ahora, en clase",
     "puedes": ["Dónde: en el campus, «Programación semanal» → a la derecha, «Otros accesos» → «Encuesta Bitácora»",
                "No es tu Bitácora de STARGATE (tu ePortfolio): es la encuesta de la UNIR sobre la asignatura",
                "Son 3 minutos: dinos con sinceridad qué te sirve y qué cambiarías"],
     "imagen": "assets/img/novedades/encuesta-bitacora.jpg",
     "mision": {"premio": "Una cápsula legendaria", "detalle": "Un héroe legendario seguro para tu colección",
                "imagen": "assets/img/canje/capsula_legendaria.jpg",
                "como": "¿Ya la has respondido? Escanea el código o pulsa el botón y reclámala con tu cuenta. Va por tu palabra de honor.",
                "boton": "Ya la he respondido",
                "url": "https://stargate.mistercuarter.es/huevo.html?h=9tn4da9pe5&c=VraYS842xyJDzGEgVg&t=r",
                "qr": "assets/img/novedades/encuesta-bitacora-qr.png",
                # 11-dic · los grupos que tienen el premio (motor/premio_encuesta_bitacora.js → GRUPOS): solo allí avisa la Nave
                "grupos": ["per-16450", "per-16457", "demo-stargate"],
                # 11-dic · Norberto: «que les aparezca a los estudiantes cuando se metan un aviso… Solo ahora puedes conseguir…»
                "aviso": "Solo hasta el 14 de diciembre: responde la Encuesta Bitácora del campus y llévate una cápsula legendaria."}},
]
# 11-dic · las que llevan misión, para la Nave del recluta (recluta.js → misionAlEntrar y la tarjeta de Mi nave): el mismo dato
MISIONES_ESPECIALES = [n for n in NOVEDADES_SESION if n.get("mision")]
for _c in CAPITULOS:
    _c["semanas"] = {"REGULAR": _c["semana"], "PUA": _c.get("semana_pua") or semana_capitulo(_c["semana"], "PUA")}
    # 16-sep · lo que un PUA no tiene (decidido por Norberto): el Gran Sorteo, el Zoco y el Hangar. En 8 semanas hay
    # que aprender a jugar, no a hacerlo todo: se quedan comprar, vestirse, personalizar, las ofertas, los logros, el
    # simulador y el Arsenal. La web, el servidor y el paquete del grupo miran esta misma marca.
    if _c.get("sin_pua"): _c["semanas"]["PUA"] = None
CAPITULOS_PUA = [c for c in CAPITULOS if not c.get("sin_pua")]

# 🔴 LO QUE UN GRUPO PUA NO TIENE (16-sep). Norberto: «en PUA podríamos capar ciertas opciones: nooo hay sorteo,
# podemos quitar zoco…». Sale de los capítulos marcados `sin_pua`, para que no haya una segunda lista que mantener:
#   · la tienda: lo que vendían esos capítulos (participaciones del sorteo, sobre de raras y el Hangar entero);
#   · el sorteo: no se crea con el grupo;
#   · los logros de a bordo: los cuatro que piden Zoco o sorteo, y con ellos su cubierta. En PUA son 12 en 4 cubiertas,
#     y el Contramaestre llega al completar las cuatro (el premio es el mismo: nadie se queda sin poder ganarlo).
# Lo miran igual la web (la Nave, la consola, la sesión), el paquete del grupo (motor/paquete.js) y el servidor
# (GamificaPro: stargateABordo.js y stargateZoco.js). La batería 81 los compara.
# 2-dic · LO QUE SE HA RETIRADO DE LA TIENDA (por tipo). Los grupos nuevos no lo tienen (motor/paquete.js, como lo que un PUA no tiene:
# sin renumerar) y en los que están en marcha se marca `stargateRetirado` con un lote (GamificaPro scripts/retirar-tienda.mjs).
# «Cambiar 3 repetidos por un sobre»: Norberto, 2-dic, «Retirarlo» (con vender y fundir, rendía más que fundir).
TIENDA_RETIRADA = ["cromo_repes"]

SIN_PUA = {
    "capitulos": [c["clave"] for c in CAPITULOS if c.get("sin_pua")],
    "tienda": sorted({t for c in CAPITULOS if c.get("sin_pua") for t in c["mercado"]}),
    "sorteo": True,
    "cubiertas": ["zoco"],
    "hitos": sorted({h[0] for h in HITOS_A_BORDO if h[1] == "zoco"} | {"sorteo"}),
}
assert [c["n"] for c in CAPITULOS] == list(range(1, len(CAPITULOS) + 1)), "los capítulos van en orden"
assert all(CAPITULOS[i]["semana"] <= CAPITULOS[i + 1]["semana"] for i in range(len(CAPITULOS) - 1)), \
    "un capítulo no puede abrirse antes que el anterior"

# ─────────────────── EL SIMULADOR DE JORAN · la batalla de repaso (16-sep; hasta el 23-sep, el reto A6) ───────────────────
# Norberto: «Reto A6: vamos a hacer algo más épico… se van a enfrentar a un juego de preguntas contra Joran… GamificaPro
# tiene un motor de peleas, revísalo y lo usamos… si el usuario gana desbloquea algo nuevo en su nave: el Simulador de
# Joran… habrá un ranking de cada tema y un modo en que entren todas las preguntas».
#
# 🔴 LAS PREGUNTAS NO ESTÁN AQUÍ. El banco (con sus respuestas) vive en GamificaPro —repositorio privado—, en
# `functions/stargateBanco.js`, y solo sale de allí pregunta a pregunta. Esta web es PÚBLICA: lo que hay aquí son los
# números que se le enseñan al alumnado, y tienen que ser los mismos que en `functions/stargateBatalla.js → BATALLA`
# (la batería 80 los compara).
# ────────────────────────── 🔴 27-sep · LA RUTA DE LA ESTÁTICA (borrador, rama sin publicar) ──────────────────────────
# Norberto: «vamos a dejar estos simuladores como parte de las misiones. Al terminar cada tema los estudiantes juegan en
# directo o diferido para llegar al otro planeta. No es obligatorio hacerlo para llegar al otro planeta, pero hacerlo
# debería otorgar puntos, o una insignia de planeta… La partida debe durar máximo 3/4 minutos, breve, pero intenso. Mete
# el simulador al final de las sesiones en directo y diferido (docente y alumno): la primera después de la presentación,
# después de cada tema y al final de la última sesión».
# Diez misiones: m0 sale de la Cero tras la presentación (preguntas de la asignatura); mN, al cerrar el tema N, es el
# viaje al planeta siguiente (preguntas del tema N); m9, Vaeon, al final de la última sesión (de todos los temas). La
# jugabilidad (qué oleadas trae cada ruta) vive en el juego (juegos/ruta/juego.js); lo que se cuenta, AQUÍ.
# 🔴 El banco de preguntas NO viaja a la web (el repositorio es público): las da el servidor, sin la respuesta.
RUTA = {
    "juego": "juegos/ruta/",
    # cada escalón se cobra UNA vez por misión: [xp, créditos]. 🔴 27-sep · aprobado por Norberto: el SABER da xp y la
    # PERICIA da créditos. 30 xp y 20 ◈ por misión como mucho → 300 xp y 200 ◈ el curso (con 600 xp se llegaba a Leyenda
    # saltándose casi medio viaje: entre XP_VIAJE y el nivel 10 solo hay 610 de margen). Espejo: juegos/ruta/servidor-local.js
    "premios": {"bronce": [15, 5], "plata": [10, 5], "oro": [5, 10]},
    "misiones": [
        {"id": "m0", "n": 0, "de": "La Constancia", "a": "Fôrge", "tema": 0, "cuando": "Tras la presentación", "titulo": "Primer vuelo",
         "lema": "NEBULA te enseña a pilotar camino de Fôrge. Las preguntas son de la asignatura."},
        {"id": "m1", "n": 1, "de": "Fôrge", "a": "Ecos", "tema": 1, "cuando": "Al cerrar el tema 1", "titulo": "La tormenta de chatarra",
         "lema": "Los restos de las fundiciones de Fôrge flotan en la ruta a Ecos."},
        {"id": "m2", "n": 2, "de": "Ecos", "a": "Sendara", "tema": 2, "cuando": "Al cerrar el tema 2", "titulo": "Los ecos que vuelven",
         "lema": "Las señales de Ecos rebotan: escuadrillas que vuelven una y otra vez."},
        {"id": "m3", "n": 3, "de": "Sendara", "a": "Reliae", "tema": 3, "cuando": "Al cerrar el tema 3", "titulo": "Los 48 senderos",
         "lema": "Muros de roca: siempre hay un hueco, pero nunca en el mismo sitio."},
        {"id": "m4", "n": 4, "de": "Reliae", "a": "Umbral", "tema": 4, "cuando": "Al cerrar el tema 4", "titulo": "Los anillos de Reliae",
         "lema": "Hielo y anillos: vuela limpio y recarga el escudo."},
        {"id": "m5", "n": 5, "de": "Umbral", "a": "Ludo", "tema": 5, "cuando": "Al cerrar el tema 5", "titulo": "La niebla de Umbral",
         "lema": "Casi no se ve nada. Y hay minas."},
        {"id": "m6", "n": 6, "de": "Ludo", "a": "Vínculo", "tema": 6, "cuando": "Al cerrar el tema 6", "titulo": "El parque de Joran",
         "lema": "Joran dejó su parque de pruebas encendido: anillos y escuadrillas."},
        {"id": "m7", "n": 7, "de": "Vínculo", "a": "Liminar", "tema": 7, "cuando": "Al cerrar el tema 7", "titulo": "La formación de Vínculo",
         "lema": "La Estática ha aprendido a volar en escuadrilla."},
        {"id": "m8", "n": 8, "de": "Liminar", "a": "La Estática", "tema": 8, "cuando": "Al cerrar el tema 8", "titulo": "Las capas de Liminar",
         "lema": "La realidad parpadea: nada está donde parece."},
        {"id": "m9", "n": 9, "de": "La Estática", "a": "La Estática", "tema": 0, "cuando": "Al final de la última sesión", "titulo": "Vaeon",
         "lema": "La batalla final: sus manos, su núcleo y su cabeza.", "final": True},
    ],
}

# ────────────────────────── 🔴 27-sep · LA SALA DE JORAN (borrador) ──────────────────────────
# Norberto: «para mantener el simulador de Joran, piensa otra propuesta, no tiene por qué ser de naves espaciales, pero
# debe estar relacionado con la narrativa… puede ser arcade puro y duro, diversión a tope, velocidad y reflejos… podría
# ser una serie de minijuegos: empieza con uno, y el resto se desbloquean al llegar a cierta puntuación o pagando
# créditos». Sustituye a la batalla de preguntas (batalla.html): se abre con el capítulo c11 (Ludo, tema 6).
# 🔴 EL EQUILIBRIO (aprobado): la sala NO da xp (pilotar bien no es aprender). Da créditos solo con los HITOS de cada
# máquina (bronce, plata, oro de marca), UNA vez cada uno: 5 + 10 + 15 = 30 ◈ por máquina, 150 ◈ las cinco. Encender las
# cuatro cerradas cuesta 280 ◈. 28-sep: hitos recalibrados (a la primera se pasaba el oro) y La conquista de Fôrge. La siguiente máquina se enciende con la PLATA de la anterior. El Simulador de vuelo (la Ruta
# para repasar, con niveles) está abierto siempre y no paga: solo su ranking.
# [clave, nombre, lema, abre (marca en otra máquina) o None, precio ◈, hitos [bronce, plata, oro]]
# (juegos/joran/comun.js → JUEGOS manda en la jugabilidad; lo que se cuenta, AQUÍ: el build lo lleva a juegos/joran/datos.js)
SALA_JORAN = {"juego": "juegos/joran/", "hito_cr": {"bronce": 5, "plata": 10, "oro": 15}, "maquinas": [
    ["evacuacion", "La Evacuación", "Corre por los pasillos de La Constancia antes de que la Estática te alcance.", None, 0, [3000, 7500, 18000]],
    ["laberinto", "El Laberinto de La Constancia", "La nave se ha apagado: tres llaves y la cápsula… a oscuras.", ["evacuacion", 7500], 40, [2000, 4500, 12000]],
    ["ruta-azul", "RUTA AZUL", "El arcade que Joran programó para entrenar pilotos: oleadas de la Estática y el jefe final.", ["laberinto", 4500], 60, [8000, 18000, 38000]],
    ["descenso", "El Descenso", "Posa el Módulo Lunar planeta a planeta: cada uno con su gravedad, su viento y su truco, y el siguiente un poco más difícil.", ["ruta-azul", 18000], 80, [2000, 4000, 10000]],
    ["conquista", "La conquista de Fôrge", "Trepa por la chimenea de Fôrge mientras la lava sube cada vez más rápido. ¿Hasta dónde aguantas?", ["descenso", 4000], 100, [3000, 12000, 40000]],
    ["vuelo", "Simulador de vuelo", "La Ruta de la Estática para repasar: cualquier tramo, en tres niveles, o todo el viaje de una vez.", None, 0, [2000, 4000, 7000]],
],
    # EL CUADERNO DE VUELO: 11 hitos entre la Ruta y la sala; con todos, un premio de ADORNO. 🔴 Fuera de los Logros de a
    # bordo a propósito: un juego opcional no puede cerrar el paso al Contramaestre. [clave, título, qué hay que hacer]
    "cuaderno": [
        ["despegue", "Primer vuelo", "Termina tu primera misión de la Ruta de la Estática."],
        ["ruta", "La Ruta entera", "Medalla en las diez misiones de la Ruta."],
        ["oros", "Piloto de oro", "Oro en las diez misiones de la Ruta."],
        ["probador", "Probador de la sala", "Juega a las cinco máquinas arcade."],
        ["marcador", "En el marcador", "Tu primer hito (bronce) en una máquina."],
        ["oro1", "Récord de Joran", "Oro en una máquina arcade."],
        ["oro4", "Maestro de la sala", "Oro en las cinco máquinas arcade."],
        ["intocable", "Intocable", "Vence a RUTA AZUL sin perder una vida."],
        ["perfecto", "Ocho mundos, cero golpes", "Pósate en Liminar, el octavo planeta de El Descenso, sin perder un módulo."],
        ["repasoOro", "Repaso de oro", "Oro en el Simulador de vuelo en nivel difícil."],
        ["critico", "Crítico de Ludo", "Valora cinco juegos de la Galería de la tripulación."],
    ],
    "premio_cuaderno": "el título «As de Joran» y el marco holográfico para tu avatar",
    # LA GALERÍA: el reto principal del tema 6 («El juego», B6) que cada recluta decide enseñar; 1-5 estrellas, nunca el
    # propio; valorar no da créditos. Rankings: el de tu clase por máquina y el Salón de la fama (10 mejores del curso, alias).
    "galeria_reto": "B6", "fama": 10,
}

# ────────────────────────── 🔴 27-sep · EL INTERRUPTOR DE LOS JUEGOS ──────────────────────────
# La Ruta, la sala de Joran, el directo y el Asedio necesitan sus funciones de GamificaPro (stargateRuta, stargateSala,
# stargateDirecto, stargateAsedio) para contar de verdad (medallas, créditos, móviles conectados con el proyector). Hasta
# que Norberto las despliegue, los grupos REALES no los ven; los de prueba (y la sesión sin grupo), sí, para probarlos en la
# web de verdad. 🔴 28-sep: ENCENDIDO (las funciones, desplegadas con `desplegar_stargate.sh juegos`). Para apagarlo, False.
JUEGOS = {"listos": True, "prueba": [PER_ESCUELA, PER_DEMO]}

# ────────────────────────── 🔴 27-sep · EN DIRECTO: el juego del final de la clase (borrador) ──────────────────────────
# Norberto: «una diapositiva… si eres docente te permite configurar el juego y lanzarlo; si eres estudiante entra en sala de
# espera», «cooperativo… contra diferentes enemigos 3D a modo de simulacro (por no quemar a Vaeon)», «un modo por equipos»
# (🔴 NO por escuadrones: en directo toda la clase es del mismo) y «formas de configurar el juego». Va DESPUÉS del ticket:
# la sala de espera trae el ticket dentro y se entra al marcar «Ya he hecho mi ticket». Se puede entrar tarde y reconectar.
# La jugabilidad y las cifras finas viven en juegos/directo/canal.js; aquí, lo que se cuenta.
DIRECTO = {"juego": "juegos/directo/", "modos": [
    ["defensa", "Simulacro de defensa", "Cooperativa", "Toda la clase contra la Estática: se gana o se pierde junta."],
    ["carrera", "La carrera al planeta", "Individual", "El primero en llegar al planeta."],
    ["caza", "La caza", "Individual", "Todos contra todos, a por puntos."],
    ["duelo", "Duelo de escuadrillas", "Por equipos", "Dos escuadrones invitados, al azar: tirad de la baliza."],
], "heroes": ["El Muro", "Ojo de halcón", "El Fantasma", "El Ingeniero"],
    "premio": {"jugar": 5, "ganar_clase": 10, "podio": 10, "equipo": 10}}

# ────────────────────────── 🔴 27-sep · EL ASEDIO: reto asíncrono entre escuadrones (borrador) ──────────────────────────
# Norberto: «¿nos queda alguna semana sin novedad? Podríamos lanzar un reto asíncrono entre escuadrones… se lanza el lunes
# y se cierra el siguiente lunes. A los estudiantes les aparece un mensaje en su Nave. En la sesión de la semana que se
# abre aparece el desafío; en la siguiente, el resultado a modo de cierre. El escuadrón ganador recibe xp y créditos extra
# (todos los participantes)». Y el salón de héroes y heroínas. REGULAR: de la 11 a la 14 no se abre nada → la 11 (tema 7,
# gamificación). PUA: ninguna semana libre → no hay Asedio (como el sorteo). Cada ataque: la Defensa en solitario, 2 min;
# cuenta el mejor de cada día; escuadrón = suma / TODOS sus reclutas. Premios: [puesto, xp, ◈] a cada recluta que atacó.
ASEDIO = {"juego": "juegos/asedio/", "semana": 11, "semana_pua": None, "minutos": 2,
    "premios": [["1.º", 60, 30], ["2.º", 0, 15], ["3.º", 0, 10], ["Todo el que ataque", 0, 5]],
    "salon": ["Terror de la nodriza", "Cazanaves", "Ojo de halcón", "Golpe maestro", "Fantasma", "Constancia"]}

BATALLA = {
    # 🔴 23-sep · el Simulador deja de ser un reto (el relámpago de Ludo pasa a ser «Encuentra el juego»): se queda en la
    # Nave como juego de repaso. Ganar a RUTA AZUL sigue abriendo el entrenamiento, pero no registra ningún reto.
    "reto": None, "clave": "joran", "rival": "RUTA AZUL", "creador": "Joran Pike", "capitulo": "c11",
    "tema_reto": 6, "temas_reto": [1, 2, 3, 4, 5],
    "vida": 100, "vida_rival": 180, "golpe": 20, "golpe_rival": 10,
    "cadencia": 25, "preguntas": 14, "cura": 35, "lentitud": 12,
    # 16-sep · Norberto: «sería fantástico poder escoger el nivel de dificultad en el juego». El nivel cambia las
    # preguntas que salen, lo que aguanta el rival, cada cuánto pega y lo que vale la marca. La primera victoria (la que
    # abre el entrenamiento) va siempre en media: cuesta lo mismo para todo el mundo.
    "nivel_reto": "media",
    "niveles": [["facil", "Fácil", "Sobre todo preguntas fáciles. Aguanta menos y pega más despacio.", "×0,85"],
                ["media", "Media", "El equilibrio del reto de Joran.", "×1"],
                ["dificil", "Difícil", "Medias y difíciles, aguanta más, pega antes y sin pistas.", "×1,35"]],
    # y los reconocimientos del grupo, que salen del historial de cada recluta
    "medallas": [["rapido", "<img class=ico src=assets/img/iconos/p/rayo.png alt>", "El más rápido", "menos segundos por acierto"],
                 ["certero", "<img class=ico src=assets/img/iconos/p/diana.png alt>", "El más certero", "más aciertos por respuesta"],
                 ["sabio", "<img class=ico src=assets/img/iconos/p/libro.png alt>", "Quien más sabe", "más respuestas correctas en total"]],
    # 16-sep · el mínimo para optar a «rápido» y «certero» (el espejo de BATALLA.MEDALLAS en GamificaPro): una buena
    # tarde no puede valer por un curso. Lo usan también los rankings de la Nave y de la consola.
    "medallas_min": {"aciertos": 20, "respondidas": 30},
    "objetos": [["cura", "<img class=ico src=assets/img/iconos/p/ajustes.png alt>", "Reparación", "Recupera 35 de escudo"],
                ["furia", "<img class=ico src=assets/img/iconos/p/rayo.png alt>", "Sobrecarga", "Tu próximo golpe hace el doble"],
                ["lentitud", "<img class=ico src=assets/img/iconos/p/envivo.png alt>", "Interferencia", "Retrasa su ataque 12 segundos"]],
}

# ─────────────────── LAS VOTACIONES DEL AULA (16-sep) ───────────────────
# Norberto: «las votaciones en vivo deberían vivir también en el mismo sitio que has puesto los cronómetros, es gestión de
# aula. También cada docente puede publicar una votación para que respondan, la próxima semana se resuelve. Ejemplo:
# ¿qué herramienta prefieres que aprendamos la próxima semana? GamificaPro tiene algo divertido, compra voto extra:
# impleméntalo también».
#
# 🔴 No hace falta servidor nuevo: el motor ya trae `castVote` (con voto gratis y voto de PAGO, que es el «voto extra») y
# las reglas ya dejan a cada docente del grupo crear y cerrar sus votaciones. Aquí solo están los números.
VOTACION = {
    "min_opciones": 2, "max_opciones": 5,
    "voto_extra": 15,        # ◈ por cada voto de más (el servidor los cobra al votar)
    "max_extra": 2,          # cuántos votos de pago como mucho por persona
    "pregunta_max": 120, "opcion_max": 60,
    "ejemplos": ["¿Qué herramienta prefieres que veamos la semana que viene?",
                 "¿Qué reto principal enseñamos en clase?",
                 "¿Con qué planeta empezamos el repaso?"],
}

# ─────────────────────────── EL GRAN SORTEO (14-sep) ───────────────────────────
# Norberto: «el sorteo de dos licencias de Genially de año completo, a partir de la semana 6: que los
# estudiantes puedan comprar participaciones y el profe regalarlas, o que el referente embeba
# participaciones». Cada grupo nuevo nace con estos sorteos (motor/paquete.js); el referente puede
# cambiarlos o crear más desde la consola (pestaña «Sorteos»). Lo decide el servidor
# (GamificaPro, functions/stargateSorteo.js): una papeleta por participación y nadie gana dos veces.
#   [id, premio, descripción, ganadores, coste de la participación ◈, máx por persona,
#    desde semana (venta), semana del sorteo, imagen]
SORTEOS = [
    ("sorteo1", "Licencia de Genially (un año completo)",
     "Se sortean dos licencias de Genially de un año completo entre toda la tripulación. Cada "
     "participación es una papeleta: cuantas más tengas, más posibilidades. Como en una lotería, lo "
     "que pagas no se devuelve: si te toca, enhorabuena. Se sortea SOLO en la semana 16 (la del "
     "canje); ese día, al entrar en tu Nave, verás el resultado. Nadie gana dos.",
     # 0 = sin tope por persona (Norberto, 14-sep: «igual alguien apuesta todo su dinero»); a la venta
     # desde la 6 y se resuelve SOLO en la 16 (Norberto: «es como una lotería… se resuelve la semana 16»)
     2, 20, 0, 6, 16, "sorteo.jpg"),
]

SEMANAS_CANJE_EXTRA = 1                    # semanas de propina para reclamar recompensas
DIAS_APERTURA_ANTES = 0                    # los formularios abren el primer día de la semana 1

# Catálogo oficial de recompensas — [nombre, coste ◈, máx por alumno, descripción, desde semana, tipo]
# tipo: cromo · titulo · fondo · avatar · marco · avatar_exclusivo · avatar_url · nota
# Imagen de ejemplo que enseña el formulario de canje ANTES de confirmar cada recompensa.
# 🔴 Va aquí y NO en la pestaña RECOMPENSAS de la hoja: esa la edita el profesorado (coste, máximo,
# semana) y un nombre de fichero solo sería ruido para ellos. Se empareja por NOMBRE, y _build_site.py
# comprueba que las dos listas coinciden — si alguien renombra una recompensa y se olvida de esto, el
# build falla en vez de dejar la recompensa muda.
# Las montadas con arte propio y las generadas en Magnific salen de _build_img_formularios.py.
# ─────────────────────────── SOBRES Y CÁPSULAS (14-sep) ───────────────────────────
# Norberto: «para dar más vida a los cromos, ¿diferentes tipos de sobres? como los cofres del Clash
# Royale… jugando con los precios y la semana de desbloqueo (para la 10 debería estar todo
# descubierto)». Y para los héroes, un concepto distinto de «sobre» —«un avatar es una persona»—:
# la CÁPSULA DE RESCATE (llega a la Nave con alguien dentro), con una LEGENDARIA que siempre trae un
# Mito. Cada tipo: cuántas piezas trae (`usos`) y cuánto pesa cada rareza (×; 0 = no sale). Lo usan
# el motor (motor/paquete.js, cofres de GamificaPro) y las descripciones del Mercado (porcentajes).
COFRES = {
    "cromo":              {"piezas": "cromos", "usos": 3},
    "sobre_grande":       {"piezas": "cromos", "usos": 5},
    "sobre_raro":         {"piezas": "cromos", "usos": 3, "pesos": {"común": 0.25, "rara": 2, "épica": 2, "legendaria": 1.5}},
    "sobre_epico":        {"piezas": "cromos", "usos": 3, "pesos": {"común": 0, "rara": 1, "épica": 3, "legendaria": 3}},
    "heroe":              {"piezas": "heroes", "usos": 1},
    "capsula_elite":      {"piezas": "heroes", "usos": 1, "pesos": {"rara": 0, "épica": 1, "legendaria": 2}},
    "capsula_legendaria": {"piezas": "heroes", "usos": 1, "pesos": {"rara": 0, "épica": 0, "legendaria": 1}},
}
def _pct_cofre(tipo):
    """El porcentaje de cada rareza en una tirada de ese cofre, con los pesos reales del catálogo."""
    c = COFRES[tipo]; f = c.get("pesos", {})
    filas = [(x[3], x[4]) for x in CROMOS] if c["piezas"] == "cromos" else [(x[2], x[3]) for x in HEROES]
    w = {}
    for rz, peso in filas:
        k = rz.lower(); w[k] = w.get(k, 0) + peso * f.get(k, 1)
    t = sum(w.values()) or 1
    return {k: round(100 * v / t) for k, v in w.items() if v > 0}

IMG_RECOMPENSA = {
 "Sobre de cromos":                                "sobre.jpg",
 "Cambiar 3 repetidos por un sobre":               "repetidos.jpg",
 "Título de recluta":                              "titulo.jpg",
 "Fondo de ficha: tu planeta":                     "planeta.jpg",
 "Marco dorado del avatar":                        "marco.jpg",
 "Cápsula de rescate":                             "capsula_rescate.jpg",
 "Sobre grande":                                   "sobre_grande.jpg",
 "Sobre de raras":                                 "sobre_raro.jpg",
 "Sobre épico":                                    "sobre_epico.jpg",
 "Cápsula de élite":                               "capsula_elite.jpg",
 "Cápsula legendaria":                             "capsula_legendaria.jpg",
 "Subir 0,5 en un entregable":                     "nota_05.jpg",
 "Subir 1 punto en un entregable":                 "nota_1punto.jpg",
 "Recalificar un trabajo entregado fuera de plazo": "nota_plazo.jpg",
 "Recalificar un suspenso":                        "nota_suspenso.jpg",
}

RECOMPENSAS = [
 ("Sobre de cromos", PRECIO_SOBRE, 99,
  "TRES cartas al azar de las %d del álbum (%d series). La rareza de cada una está escrita debajo de su carta en el álbum. %s La serie V cuenta la caída de Vaeon, de niño a general." % (len(CROMOS), len(set(c[2] for c in CROMOS)), rarezas_cromos_texto()), 2, "cromo"),
 # 2-dic · RETIRADA (TIENDA_RETIRADA, abajo): las repetidas se venden o se funden desde el álbum. 🔴 La fila se queda: el id de cada
 # recompensa es su posición (rec1, rec2…; motor/paquete.js) y quitarla correría las de debajo en todos los grupos.
 ("Cambiar 3 repetidos por un sobre", 0, 99,
  "¿Cartas repetidas? Cámbialas. Por cada 3 repetidas te llevas un sobre nuevo, gratis. No cuesta créditos y se comprueba solo: si no llegas a 3, se te avisa y no pierdes nada.", 2, "cromo_repes"),
 ("Título de recluta", 40, 3,
  "Un título narrativo bajo tu alias en el tablero y la Nave. Lo eliges tú en Mi botín.", 4, "titulo"),
 ("Fondo de ficha: tu planeta", 35, 1,
  "Tu ficha de la Nave con el planeta que elijas de fondo. Eliges cuál de los ocho en Mi botín.", 4, "fondo"),
 ("Marco dorado del avatar", 60, 1,
  "Tu avatar con marco y brillo dorados en el ranking y la Nave. Te lo pones (y te lo quitas) en Mi botín.", 4, "marco"),
 ("Cápsula de rescate", 60, 99,
  "Una cápsula de rescate llega a tu Nave con UN héroe de la Rebelión dentro, al azar: 30 figuras en tres rangos. La Resistencia (%d%%): el grueso del ejército. La Vanguardia (%d%%): van por delante, cuesta alcanzarlas. Los MITOS (%d%%, ni uno de cada doce): ni siquiera se dejan ver hasta que caen. Se acumulan —cuantos más tengas, más donde elegir— y te los pones gratis desde tu Nave. ¿Repetido? Con 2 repetidos, uno nuevo al azar." % (_pct_cofre("heroe")["rara"], _pct_cofre("heroe")["épica"], _pct_cofre("heroe")["legendaria"]), 3, "heroe"),
 ("Sobre grande", 40, 99,
  "CINCO cartas al azar del álbum (en vez de tres), con las mismas probabilidades que el sobre de siempre: más cartas por cada crédito.", 4, "sobre_grande"),
 ("Sobre de raras", 55, 99,
  "TRES cartas donde las comunes casi desaparecen: rara %d%%, épica %d%%, legendaria %d%% (y común solo %d%%). Para cerrar las series difíciles." % (_pct_cofre("sobre_raro")["rara"], _pct_cofre("sobre_raro")["épica"], _pct_cofre("sobre_raro")["legendaria"], _pct_cofre("sobre_raro")["común"]), 6, "sobre_raro"),
 ("Sobre épico", 95, 99,
  "TRES cartas y ninguna común: rara %d%%, épica %d%% y LEGENDARIA %d%% en cada carta, cuatro veces más que en el sobre de siempre." % (_pct_cofre("sobre_epico")["rara"], _pct_cofre("sobre_epico")["épica"], _pct_cofre("sobre_epico")["legendaria"]), 7, "sobre_epico"),
 ("Cápsula de élite", 140, 99,
  "En esta cápsula no viaja la Resistencia: un héroe de la Vanguardia (%d%%) o un MITO (%d%%, casi cuatro veces más que en la de rescate)." % (_pct_cofre("capsula_elite")["épica"], _pct_cofre("capsula_elite")["legendaria"]), 7, "capsula_elite"),
 ("Cápsula legendaria", 320, 99,
  "Un MITO seguro: uno de los héroes legendarios de la Rebelión, siempre. La cápsula más cara del hangar, y también la que tu docente puede esconder en una presentación o darte de premio.", 7, "capsula_legendaria"),
 ("Subir 0,5 en un entregable", 550, 1,
  "ARSENAL DE BATALLA · Medio punto más en una actividad ya entregada y corregida. "
  "LEE ESTO ANTES: si ya tienes la nota máxima de evaluación continua, esto NO te sube nada — "
  "estarías tirando 550 créditos a la basura. Comprueba tu nota primero. Con esos créditos cierras "
  "media docena de sobres o te llevas nueve héroes.", 15, "nota"),
 ("Subir 1 punto en un entregable", 850, 1,
  "ARSENAL DE BATALLA · Un punto entero en una actividad ya entregada y corregida. "
  "LEE ESTO ANTES: si ya tienes la nota máxima de evaluación continua, no te sube nada y pierdes "
  "los 850 créditos. Es la recompensa más cara del catálogo a propósito: elegirla significa "
  "renunciar a casi todo lo demás.", 15, "nota"),
 ("Recalificar un trabajo entregado fuera de plazo", 700, 1,
  "ARSENAL DE BATALLA · Que se te corrija un trabajo que entregaste tarde. No es un aprobado "
  "automático: es que se mire y se puntúe como si hubiera llegado a tiempo.", 15, "nota"),
 ("Recalificar un suspenso", 950, 1,
  "ARSENAL DE BATALLA · Una segunda oportunidad sobre un trabajo suspenso: lo rehaces y se "
  "vuelve a corregir. Pensada para quien ha trabajado y se le atragantó una entrega.", 15, "nota"),
]
assert [n[0] for n in NIVELES] == list(range(1, 11)), "los niveles van del 1 al 10"
assert all(NIVELES[i][1] < NIVELES[i+1][1] for i in range(9)), "los umbrales de nivel deben crecer"


# ─────────────────────────── CÓMO SE HIZO · portada pública (11-sep) ───────────────────────────
# Petición de Norberto: contar en la web abierta cómo se ha hecho esto de verdad, y para qué sirvió
# cada herramienta. Los datos salen de KIT_PROYECTO.json, no de memoria:
#   · las imágenes de la serie v2 → OpenArt (nano-banana-2)
#   · el audio y el vídeo → Magnific/Freepik, donde viven además las ANCLAS de personaje
# 🔴 NO se nombra Genially aquí: la regla del proyecto es que en comunicación pública no se citan
# las herramientas del aula. Estas tres son de producción, no de aula, y las cita él a propósito.
#
# Los enlaces de referido los pasa Norberto cuando los tenga. Mientras el url esté vacío, la
# tarjeta se pinta igual pero SIN botón: mejor no enseñar un enlace que no lleva a ningún sitio.
# ─── EL DIRECTOR DE ORQUESTA Y LOS BRAZOS ───
# 🔴 Esta estructura NO es decorativa: es como funciona de verdad. OpenArt, Magnific y Hostinger no
# se hablan entre ellas — cada una habla con el centro. Una imagen no viaja de OpenArt a Magnific:
# vuelve a la conversacion y sale otra vez. Por eso el centro no es «una herramienta mas» y dibujarlo
# en fila, como si fueran cuatro iguales, contaba mal el proceso.
DIRECTOR = dict(
  clave="claude", logo="claude.png", titulo="Claude", papel="El director de orquesta",
  url="https://claude.ai/referral/pp8xmqpz3Q",
  entradilla="Todo pasa por aquí. No es un paso más de la cadena: es la cadena.",
  parrafos=[
    "Aquí se escribió <b>todo lo que no es una imagen</b>: la narrativa de los ocho planetas, quién "
    "es cada tripulante, los retos de cada tema, los mensajes semanales para el foro de la plataforma de UNIR, esta web entera, "
    "el sistema que lleva las cuentas del alumnado y el banco de pruebas que lo vigila.",
    "Pero lo que de verdad cambia las cosas es que <b>también dirige a las demás</b>. El prompt de "
    "cada imagen se escribe aquí, se envía a OpenArt sin salir de la conversación, vuelve la imagen, "
    "se mira, se dice «el casco más oscuro» y sale corregida. Lo mismo con las voces. Y el código "
    "que después junta esas imágenes y ese audio en un vídeo también se escribe aquí.",
    "<b>Por eso no es un paso que se pueda saltar.</b> OpenArt, Magnific y Hostinger no se hablan "
    "entre ellas: cada una habla con el centro. Una imagen no viaja sola de una a otra — vuelve a la "
    "conversación, se decide qué hacer con ella, y sale otra vez.",
  ],
  # 🔴 El contrapeso, y va DENTRO del bloque del director a proposito: si la pagina presume de
  # orquesta sin decir quien escribe la partitura, se convierte en publicidad.
  humano="Con una condición que conviene decir alto: <b>la partitura la escribe el docente</b>. Qué "
         "se cuenta, qué se evalúa, qué se tira a la basura porque no funcionaba. La orquesta toca; "
         "no decide qué obra se interpreta.",
)

# Los tres brazos. Salen del centro, no van en fila con él.
BRAZOS = [
  dict(clave="openart", icono="<img class=ico src=assets/img/iconos/p/editar.png alt>", logo="openart.png", titulo="OpenArt", papel="El mundo dibujado",
       url="",
       texto="De aquí salieron <b>las imágenes</b>: los ocho planetas, la Tripulación Cero, las "
             "portadas de cada tema, las 24 insignias y las 26 cartas del álbum. Con "
             "<b>nano-banana</b>, elegido por una razón práctica: acepta una imagen de "
             "referencia y respeta el encuadre 16:9 sin recortar por su cuenta — que es lo que "
             "hace falta cuando el plano tiene que encajar en un montaje."),
  dict(clave="magnific", icono="<img class=ico src=assets/img/iconos/p/video.png alt>", logo="magnific.svg", titulo="Magnific", papel="La voz y el movimiento",
       url="https://referral.magnific.com/mzW6daB",
       texto="Puso <b>las voces</b> de los personajes y <b>los clips de vídeo</b>. Y algo que no se "
             "ve pero se nota: las <b>anclas</b> de personaje, que son las que hacen que NEBULA sea "
             "la misma en los diecisiete vídeos y no una parecida en cada plano."),
  # 🔴 El cuarto pilar. No es una herramienta de creación como las otras tres —no habla por MCP con
  # nadie— pero sin ella no habría web: es donde vive todo. Comprobado en la cabecera HTTP del
  # propio sitio (`platform: hostinger`), no supuesto.
  dict(clave="hostinger", icono="<img class=ico src=assets/img/iconos/p/varios.png alt>", logo="hostinger.png", titulo="Hostinger", papel="Donde vive todo",
       url="https://www.hostinger.com/es?REFERRALCODE=TH1MRCUARNEM",
       texto="La web que estás leyendo, la Nave del Comandante (la del profesorado) y la Nave del alumnado están "
             "alojadas aquí. Es la pieza menos vistosa de las cuatro y la única sin la que nada de "
             "esto existiría: sin un sitio donde vivir, un proyecto así se queda en una carpeta del "
             "ordenador."),
]

# ─────────────────────────── EL PROCESO, PASO A PASO (11-sep) ───────────────────────────
# 🔴 TODO ESTO SALE DE LOS FICHEROS DE PRODUCCIÓN, no de la memoria ni de una version bonita:
#   · CASTING_CERO.md ......... las 9 voces con su id de ElevenLabs, y los DOS recasts
#   · NARRATIVA_STARGARTE §8 .. el sufijo de estilo literal y el reparto de herramientas
#   · KIT_PROYECTO.json ....... las anclas y de donde salieron
#   · Videos Narrativa/ ....... 42 carpetas de montaje, 92 masters, 587 planos, 64 pistas de voz
#   · kenburns.py ............. el motor de imagen→video (Ken Burns 8K, grado, glitch de Vaeon)
# Si algun dia cambian, se actualiza AQUI y la web sola. Nada de numeros a mano en el HTML.
PROCESO = [
  dict(n="1", t="Una idea dicha en voz alta",
       x="No empezó con un guion: empezó con «quiero que la asignatura sea un viaje por ocho "
         "planetas». A partir de ahí, conversando: quién narra, quién es el enemigo, por qué el "
         "portfolio es el arma. Lo que no funcionaba se tiraba y se volvía a empezar — y eso pasó "
         "más de una vez."),
  dict(n="2", t="El casting: nueve voces con nombre y apellidos",
       x="Cada tripulante tiene una voz elegida a mano en <b>ElevenLabs</b> (dentro de Magnific), "
         "con acentos de varios países <b>a propósito</b>: la Tripulación Cero se reclutó por todo "
         "el mundo. Y hubo <b>recasts</b>: Amara Sol se rehízo entera con una voz colombiana nativa "
         "porque la primera no sonaba de allí, y para Noa Lieth se descartaron dos antes de dar "
         "con la buena."),
  dict(n="3", t="Las anclas: que el personaje sea el mismo en todos los planos",
       x="Este es el problema que hunde la mayoría de los intentos: pides dos imágenes del mismo "
         "personaje y salen dos personas distintas. Se resuelve con <b>anclas</b> en Magnific — "
         "NEBULA, Vaeon, la nave y los ocho planetas—, creadas <b>subiendo los originales</b>, no "
         "regenerándolos. Y una regla aprendida a base de fallos: si en un plano hay varios "
         "personajes, hay que pasar <b>todas</b> las anclas, o el modelo se inventa al otro."),
  dict(n="4", t="Las imágenes",
       x="Generadas en <b>OpenArt</b> con un sufijo de estilo fijo, palabra por palabra, en todas: "
         "<i>«cinematic sci-fi, dark teal and electric blue palette, amber accents, volumetric "
         "light, full-frame no letterbox, 16:9»</i>. Esa repetición es la que hace que ocho "
         "planetas distintos parezcan la misma galaxia."),
  dict(n="5", t="De imagen quieta a vídeo",
       x="Las imágenes no se quedan quietas: un motor propio les da <b>paneo real</b> —no solo "
         "zoom— sobre un lienzo enorme para que no tiemblen, más grado de color teal y ámbar, "
         "viñeta de cine y fundidos encadenados. Los planos de Vaeon llevan además un "
         "<b>glitch</b>: no es decoración, es la Estática comiéndose la imagen."),
  dict(n="6", t="La voz manda sobre el montaje",
       x="Primero la narración, después las imágenes. Cada plano dura lo que dura la frase que lo "
         "acompaña, y los subtítulos se cuadran con los tiempos que detecta <b>Whisper</b> — pero "
         "el texto que se lee es el del guion, no lo que la máquina creyó oír."),
  dict(n="7", t="Y muchos borradores",
       x="Esta es la parte que no se enseña nunca: para las piezas publicadas hay <b>{piezas} "
         "carpetas de montaje</b> en el disco. Hay un «opening» y un «opening-v2» uno al lado del "
         "otro. La serie entera se rehízo una vez, de v1 a v2, cuando quedó claro que cada planeta "
         "necesitaba entrada y cierre por separado en vez de un vídeo único."),
]
# Los numeros se leen del disco al construir la web (ver _build_site.py): si manaña hay mas planos,
# la cifra cambia sola. Un dato, un sitio.
PROCESO_CIFRAS = [
  ("{piezas}", "carpetas de montaje", "para 17 piezas publicadas"),
  ("{masters}", "imágenes master", "los originales de personajes y lugares"),
  ("{planos}", "planos", "repartidos por todas las piezas"),
  ("{voces}", "pistas de voz", "narración y fragmentos de la Cero"),
]

# El casting, tal cual está en CASTING_CERO.md. Se publican los NOMBRES de las voces y su acento,
# no los ids internos de ElevenLabs: al lector le dicen algo los primeros y nada los segundos, y los
# ids cambian si algún día hay recast. (nombre, papel, voz, acento/nota)
CASTING = [
  ("NEBULA",        "La IA de la nave · narradora",  "Voz fija de la serie", "narra los diecisiete vídeos"),
  ("Bran Okafor",   "El Forjador",                   "Pablo Ortega",   "grave, lento, suave"),
  ("Tomás Reyer",   "El Cronista",                   "Javier Olmedo",  "medio-grave, íntimo"),
  ("Sylla Bren",    "La Rastreadora",                "Martina Rossi",  "firme sin perder suavidad"),
  ("Amara Sol",     "La Operadora",                  "Sofía Ramírez",  "colombiana nativa · <b>recast</b>: la primera no sonaba de allí"),
  ("Vera Khal",     "La Médica",                     "Emilia Álvarez", "serena, culta"),
  ("Joran Pike",    "El Ingeniero-jugador",          "Iván Mendoza",   "joven, con chispa"),
  ("Cap. Mara Voss","El Mando",                      "Isabel Ríos",    "autoridad sincera"),
  ("Noa Lieth",     "La Arquitecta",                 "Ana Beltrán",    "castellana dulce · se descartaron <b>dos</b> antes"),
  ("Vaeon",         "El antagonista",                "Manuel Ferrer",  "la misma voz desde el primer día"),
]

# ─────────────────────────── PASOS · «Cómo se hace» (v3.43) ───────────────────────────
# La sección de la web que sustituye a los tres vídeos de onboarding. Idea de Norberto
# (9-sep): en vez de grabar vídeos que envejecen con cada cambio de pantalla, una sección
# con capturas + la voz del Capitán, que se regenera con un `python3 _build_site.py`.
#
# 🔴 UN DATO, UN SITIO. El texto de `voz` es a la vez:
#   · lo que se LEE en la página,
#   · lo que se NARRA en el audio del Capitán (voz 562, la misma de la serie),
#   · y el guion si algún día se graba en vídeo.
# Cambiar el texto aquí cambia las tres cosas. El audio se regenera solo para los pasos
# cuyo texto haya cambiado (`_audio_pasos.py` guarda el hash de cada uno).
#
# 🔴 Al escribir `voz`: NADA de etiquetas tipo «Capitán:» — la voz las lee en alto.
#    Lección cara de la serie: costó regenerar siete cierres.
#
# `img`  = nombre del PNG en assets/img/pasos/ (lo genera `_capturas_pasos.py`).
#          None = captura que necesita una sesión de Google que el script no tiene;
#          la página lo marca en ámbar y el build avisa.
# `pose` = pose del Capitán: saluda · pensativo · tablet · brazos · senala · pulgar

PASOS = [
 dict(
  id="referente", icono="<img class=ico src=assets/img/iconos/p/envivo.png alt>", titulo="Si creas el grupo",
  quien="El profe <b>referente</b>: una persona por curso. Crea el grupo y reparte las llaves.",
  cuanto="Siete pasos · se hacen UNA vez por grupo",
  porque="Desde el 12-sep esto ya no vive en una hoja de cálculo: es una página más de la web, y se "
         "entra con tu cuenta de Google. Lo de la hoja está en <a href='legacy.html'>el archivo</a>.",
  pasos=[
   dict(cod="R1", t="Gestionar grupos", pose="saluda", img="r1_consola.png",
    hacer="Entra con tu cuenta de Google → en el menú, <b>Gestionar grupos</b> → <b>«+ Crear un grupo»</b>.",
    voz="Esto es la sala de máquinas de STARGATE. Antes era una hoja de cálculo con un menú; ahora "
        "es Gestionar grupos, arriba en el menú, y solo la ve el profe referente. Entras con tu cuenta "
        "de Google, la misma con la que llevas tus cosas de la asignatura, y no hay ningún PIN que "
        "recordar. Pulsa Crear un grupo: son siete pasos, y luego casi no vuelves por aquí."),

   dict(cod="R2", t="Cinco datos y ya", pose="pensativo", img="r2_grupo.png",
    hacer="Bloque <b>1 · El grupo</b>: nombre, tipo y el primer día de la semana 1.",
    voz="Un grupo es un curso concreto con su gente y su calendario. El nombre es para ti, y de él "
        "sale solo el identificador. El tipo cambia el ritmo, porque REGULAR son quince semanas y "
        "PUA va comprimido. Y la fecha de la semana uno es la pieza importante: de ella dependen el "
        "foro, los desbloqueos de la Nave y las recompensas. Ponla bien y olvídate."),

   dict(cod="R3", t="Los enlaces de la clase", pose="senala", img="r3_enlaces.png",
    hacer="Bloque <b>2 · Los enlaces</b>: el Padlet y el panel de control. El ticket de salida ya va solo.",
    voz="Aquí van el Padlet de la clase y tu panel de control. El ticket de salida ya no se pregunta: "
        "es el mismo para todos los grupos y para todos los años, y la Nave le dice "
        "sola de qué grupo y de qué Comandante viene cada respuesta. Va dentro de STARGATE y no "
        "lleva el nombre de nadie, y eso es innegociable."),

   dict(cod="R4", t="El equipo docente", pose="tablet", img="r4_equipo.png",
    hacer="Bloque <b>3 · El equipo</b>: un nombre y un correo por persona. Marca quién es referente.",
    voz="Esta lista es la llave. Quien esté aquí con su correo entra en su nave simplemente iniciando "
        "sesión, sin que le tengas que dar nada. Ya no hay dos PIN que repartir ni que cambiar antes "
        "del estreno: si alguien se va del equipo, lo borras de la lista y deja de entrar. Y cada "
        "docente se lleva su escuadrón, con su nombre y su emblema."),

   dict(cod="R5", t="Lo que aparece solo", pose="brazos", img=None,
    hacer="Pulsa <b>Crear el grupo</b> y espera. Verás el avance paso a paso.",
    voz="Un minuto de paciencia. En ese minuto el sistema siembra el grupo entero: los veinte "
        "retos con sus insignias, los ocho planetas con su bonus, las diez recompensas con sus "
        "precios y sus fechas, los escuadrones con sus emblemas y los personajes del álbum. No hay "
        "que configurar nada más: ya está funcionando."),

   dict(cod="R6", t="Lo único que tienes que repartir", pose="senala", img=None,
    hacer="El <b>código de clase</b>: en el <b>Puente</b> de tu Nave las tres primeras semanas (después, en <b>Reclutas</b>), con el botón <b>«Copiar invitación»</b>. Y en la sesión de las semanas 1 y 2, en grande, en la diapositiva <b>«Únete a la clase»</b>.",
    voz="Un código. Uno solo, de seis caracteres. Las tres primeras semanas lo tienes en el Puente de "
        "tu nave, y después en Reclutas. Y en la sesión de las dos primeras semanas sale en grande, en "
        "su propia diapositiva, para que lo copien de la pantalla. Tu alumnado entra por la portada con su cuenta de Google, escribe "
        "el código y se alista. Y si prefieres mandarlo por escrito, el botón Copiar invitación te da "
        "un mensaje listo para el foro de la plataforma de UNIR, con el enlace directo dentro. Ya no hay "
        "tres formularios que repartir ni un documento con candado: esto se lo puedes dar a una clase sin pensarlo."),

   dict(cod="R7", t="Tu Nave del Comandante", pose="pulgar", img="r7_consola.png",
    hacer="<b>Mi nave</b>: la clase de cada semana, tu gente y la cola de nota. Lo de una o dos veces por curso, en <b>Gestionar grupos</b>.",
    voz="Y aquí vives a partir de ahora: en tu nave, que te deja directamente dentro de tu grupo. Tu "
        "gente con su nombre y su correo, otorgar o anular un reto cuando algo se tuerza y la cola de "
        "subidas de nota que apruebas tú. Lo que se hace una o dos veces por curso, como pasar a todo "
        "el alumnado de un docente a otro si alguien se va a mitad de curso, o los ajustes del grupo, "
        "se queda en Gestionar grupos. A partir de aquí esto funciona solo. Nos vemos arriba."),
  ]),

 dict(
  id="imparte", icono="<img class=ico src=assets/img/iconos/p/medalla.png alt>", titulo="Si das las clases",
  quien="Quien <b>imparte</b>. Tu referente te pone en el equipo docente con tu correo: con eso entras.",
  cuanto="Seis pasos · cuatro de ellos son lo que harás cada semana",
  porque="Corto a propósito. La <b>visita guiada</b> del Capitán ya te cuenta tus botones, la narrativa, "
         "los retos y las insignias — te la ofrece la primera vez que entras en tu Nave, y luego está "
         "arriba a la derecha. Aquí está solo lo que se hace cada semana.",
  pasos=[
   dict(cod="D1", t="El atajo que deberías usar primero", pose="saluda", img="d1_portada.png",
    hacer="Portada → <b>Iniciar sesión con Google</b> → en <b>tu Nave</b>, la visita guiada del Capitán (o el botón <b>▶ Visita guiada</b>, arriba a la derecha).",
    voz="Bienvenido a tu nave. Entras por la portada con tu cuenta de Google y aterrizas dentro de tu "
        "grupo. La primera vez te ofrezco una visita de dos minutos: tu ficha, los tres pasos de cada "
        "clase, lo que toca esta semana y las secciones de tu grupo, y después el método. Si eres referente, te "
        "enseño también lo tuyo. Aquí voy a enseñarte solo las cuatro cosas que harás cada semana."),

   # 🔴 3-oct · Norberto: «antes de clase los docentes no tienen que hacer NADA, está todo montado. Aunque estaría genial
   # que echasen un vistazo a la sesión de la semana, enlazasen su Genially si quieren y escojan las diapositivas». Este paso
   # decía «copias el mensaje del foro y lo pegas en la UNIR»: no hace falta, a su alumnado le sale solo en su Nave.
   dict(cod="D2", t="Uno: un vistazo a la sesión de la semana", pose="senala", img="r7_consola.png",
    hacer="Tu Nave → <b>Puente</b> → <b>Empezar la clase</b>; la <b>rueda</b> de al lado escoge qué diapositivas proyectas.",
    voz="En principio, antes de clase no tienes que hacer nada: la sesión de cada semana ya está montada, "
        "con su vídeo, sus retos y su cierre, y el mensaje del foro le sale solo a tu alumnado en su Nave. "
        "Pero viene genial echarle un vistazo: con la rueda, junto a «Empezar la clase», escoges qué "
        "diapositivas vas a mostrar; y si quieres que tu alumnado abra tu propio Genially, lo enlazas en "
        "Tu panel de control → Cambiar el enlace."),

   dict(cod="D3", t="Dos: tu gente", pose="tablet", img="d3_sala.png",
    hacer="Tu Nave → <b>Reclutas</b> → pulsa cualquier fila.",
    voz="Esta es tu gente, y entras con tu cuenta de Google: ni PIN, ni escribir tu correo, ni elegir "
        "tu nombre de una lista. Si pulsas a cualquiera se abre su ficha: lo que lleva hecho, sus "
        "insignias, sus créditos, su correo y el enlace de cada evidencia. El aviso sin enlace te dice "
        "dónde falta una. Desde aquí también puedes darle o quitarle un reto a mano cuando algo se tuerza, "
        "con el mando manual puesto."),

   dict(cod="D4", t="Tres: el aula, dentro del Genially", pose="brazos", img="d7_aula.png",
    hacer="Tu Nave → en el Puente, <b>3 · El aula</b>. O dentro del <b>Genially de clase</b> que te da tu referente.",
    voz="Esto es lo que más te va a cambiar la clase. Es tu puesto de mando y vive dentro del "
        "Genially, así que no tienes que salir de la presentación para nada. Desde aquí tocas "
        "llamada a filas y ves quién va fichando en directo; miras a quién felicitar por lo que ha "
        "hecho esta semana y a quién dar la bienvenida porque acaba de llegar; y, con el mando manual, repartes premios a "
        "mano: experiencia, créditos o una carta de regalo. Incluso puede elegir a alguien al azar "
        "por ti. Se monta una vez y vale para todos tus grupos, siempre."),

   dict(cod="D5", t="Cuatro: los tickets", pose="pensativo", img="d5_tickets.png",
    hacer="Portada → <b>Tickets de salida</b> → pulsa cualquier valoración.",
    voz="El ticket de salida es tu termómetro, y no lleva el nombre de nadie, así que la gente dice lo que piensa de "
        "verdad. Pulsa cualquier resultado y se ve en grande. Y hay una versión apaisada pensada "
        "para proyectarla en clase: enseñar lo que ha votado el grupo genera más conversación que "
        "preguntarlo en voz alta."),

   dict(cod="D6", t="Lo único que el sistema no hace por ti", pose="pulgar", img="d6_tablero.png",
    hacer="El tablero en vivo, con sus ocho rankings.",
    voz="Y una cosa más, que no está en ninguna pantalla. Los puntos los da el sistema; la ceremonia "
        "la haces tú. Nombra en voz alta a quien recupera un personaje. Enseña el ranking en clase de "
        "vez en cuando. Eso es lo que convierte una tabla en un juego."),
  ]),

 dict(
  id="estudiante", icono="<img class=ico src=assets/img/iconos/p/cohete.png alt>", titulo="Si eres recluta",
  quien="El <b>alumnado</b>. Dales el código de clase (o pega la invitación en el foro de la plataforma de UNIR de la semana 1).",
  cuanto="Siete pasos · el segundo es el que importa de verdad",
  porque="Corto porque nadie lee instrucciones largas. Tiene un objetivo por encima de todos: que se "
         "alisten con la cuenta correcta. Es <b>el fallo más caro del sistema</b> — quien un día entra "
         "con otra cuenta desaparece de su Nave con media misión hecha.",
  pasos=[
   dict(cod="E1", t="Una sola puerta", pose="saluda", img="e1_nave.png",
    hacer="La portada de STARGATE → <b>Iniciar sesión con Google</b>.",
    voz="Esta es la puerta, y es la única. Pulsas Iniciar sesión con Google y el sistema sabe quién "
        "eres. Si ya te has alistado, vas directo a tu nave. Si todavía no, te pide el código de "
        "clase que te ha dado tu docente. En dos minutos vas a tener tu personaje, tus puntos y tus "
        "insignias. Sígueme."),

   dict(cod="E2", t="La cuenta. Lo único que puede salir mal", pose="senala", img="e2_cuenta.png",
    aviso=True,
    hacer="Pulsa <b>Iniciar sesión con Google</b> y mira con qué cuenta entras. Si te lo pide, escribe el <b>código de clase</b>.",
    voz="Para. Esto es lo único importante de toda la página. Tu progreso se guarda en la cuenta de "
        "Google con la que entres, y en ninguna otra. Si un día entras con otra, la nave no te "
        "encontrará y habrás perdido lo que llevabas. Usa siempre la misma. Míralo ahora, antes de "
        "seguir. Ya no hay ningún correo que escribir a mano: quien entra eres tú, y el sistema lo "
        "sabe sin preguntártelo."),

   dict(cod="E3", t="Alistarse", pose="tablet", img="e3_alistarse.png",
    hacer="Cuatro bloques: quién eres, tu Comandante, tu personaje y tu Bitácora.",
    voz="Cuatro cosas y estás dentro. El alias es tu nombre público: es el que sale en el tablero, "
        "tu nombre real solo lo ve el profesorado. Eliges a tu Comandante, que es quien te da clase, "
        "y con él te toca su escuadrón y su emblema. Eliges personaje. Y pegas el enlace de tu "
        "Bitácora con dos líneas sobre ti, que las va a leer tu clase cuando pulse tu nombre en el "
        "ranking, así que dedícales diez segundos."),

   dict(cod="E4", t="Tu primer reto", pose="brazos", img="e4_reto.png",
    hacer="En <b>Mi nave</b>, el bloque <b>«Lo que puedes conseguir esta semana»</b> → pulsa el reto "
          "y dentro, <b>Lo he hecho</b>.",
    voz="Nada más alistarte ya estás en la nave, con tu primera insignia. Y lo primero que ves es lo "
        "que puedes conseguir esta semana, con lo que da cada cosa. Pulsa un reto y se abre lo que "
        "hay que hacer, paso a paso. Cuando lo tengas hecho de verdad, Lo he hecho y pegas el "
        "enlace. Verás subir los puntos y el dinero arriba, en el momento, sin recargar nada y sin "
        "enviar ningún formulario."),

   dict(cod="E5", t="La barra de arriba", pose="senala", img="e6_pestanas.png",
    hacer="Siempre contigo: tu nombre, las cinco pestañas y tus <b>xp</b> y <b>créditos</b>.",
    voz="Arriba tienes una barra que no se va nunca. A la izquierda estás tú; a la derecha, tus "
        "puntos y tu dinero, para que los veas subir estés donde estés. Y en medio, cinco sitios. "
        "Mi nave es donde aterrizas: quién eres, lo que toca esta semana y los planetas. Mis retos "
        "es el viaje entero. Mi botín es todo lo que llevas ganado: insignias, cartas y personajes. "
        "El Mercado Estelar es donde gastas. Y Rankings es la clase entera, de seis maneras "
        "distintas. Los tres puntos de la derecha guardan lo que se usa de vez en cuando."),

   dict(cod="E6", t="Dos marcadores, no uno", pose="tablet", img="e7_premios.png",
    hacer="Pestaña <b>Mercado Estelar</b>: el catálogo con sus precios.",
    voz="Y una cosa que confunde a todo el mundo: hay dos marcadores. Los xp suben de nivel y no se "
        "gastan nunca. Los créditos son dinero, y sí se gastan. Aquí eliges en qué. Hay cosas de "
        "adorno y cosas que tocan tu nota, así que piensa antes de fundirte el sueldo en un marco dorado."),

   dict(cod="E7", t="Ocho formas de ir primero", pose="pulgar", img="e8_tablero.png",
    hacer="Pestaña <b>Rankings</b>: pulsa a cualquiera para ver su ficha.",
    voz="Y una última cosa, que es la que más me gusta. No hay un ranking, hay ocho. El de siempre, "
        "el de esta semana, el de tu escuadrón, el de los escuadrones entre sí, el de quien no falla "
        "ni una semana, el de quien colecciona, el de las insignias y el de quien termina los "
        "planetas enteros. Si no destacas en uno, destacas en otro. Siempre la misma cuenta de "
        "Google, y bienvenido a bordo, recluta."),
  ]),
]

assert len({p["id"] for p in PASOS}) == 3, "los tres caminos deben tener id distinto"
assert all(len({s["cod"] for s in c["pasos"]}) == len(c["pasos"]) for c in PASOS), "codigos repetidos"

# ---------- escuadrones ----------
# Un escuadrón por docente. 🔴 El estudiante NO elige escuadrón: elige COMANDANTE, que es lo único
# que conoce el primer día —el nombre de quien le da clase—. El escuadrón viene detrás, con su
# nombre, su lema y su emblema, y así enterarse de a qué bando perteneces es una recompensa en vez
# de un formulario. Todos salen de la Tripulación Cero: quien elige comandante, hereda un legado.
# [clave, nombre, lema, de quién sale]
ESCUADRONES = [
 ("esc_yunques",     "Los Yunques",     "Lo que se forja, aguanta.",                          "Bran Okafor · Fôrge"),
 ("esc_eco_largo",   "Eco Largo",       "Si ves esto, es que hoy no llegué a contártelo yo.",  "Tomás Reyer · Ecos"),
 ("esc_cartografos", "Los Cartógrafos", "Dos senderos, una misma cima.",                       "Sylla Bren · Sendara"),
 ("esc_senal",       "Señal Abierta",   "A tiempo por encima de perfecto.",                    "Amara Sol · Reliae"),
 ("esc_faro",        "Faro Umbral",     "Medir es mirar con método a alguien que te importa.", "Vera Khal · Umbral"),
 ("esc_ruta_azul",   "Ruta Azul",       "Esta ya la hemos ganado cien veces.",                 "Joran Pike · Ludo"),
 ("esc_porques",     "Los Porqués",     "Una orden mueve cuerpos. Un porqué mueve personas.",  "Mara Voss · Vínculo"),
 ("esc_capa",        "Capa Liminar",    "Un aula que aprende a hablar de sí misma.",           "Noa Lieth · Liminar"),
 ("esc_copistas",    "Los Copistas",    "Cuarenta manos, un mismo trazo.",                     "Los Copistas de Fôrge"),
 ("esc_guardia",     "Guardia Cero",    "Que conste que nadie nos obligó. Elegimos.",          "La Tripulación Cero"),
]

# ---------- ticket de salida ----------
# 🔴 UNO para todos los grupos y para siempre. Se crea una sola vez desde el menú de la hoja
# maestra («Crear el ticket de salida COMPARTIDO») y esa función escribe esta dirección con los dos
# huecos ya puestos: {GRUPO} lo rellena el tablero y {COMANDANTE} la Nave.
#
# No puede vivir en el motor nuevo porque tiene que ser ANÓNIMO, y el motor guarda quién responde
# cada formulario suyo. Las respuestas caen en la hoja «STARGATE · Tickets de salida», que es la
# única cosa para la que sigue existiendo una hoja de cálculo.
#
# Para rellenarlo: menú STARGATE → «Ver los datos del ticket compartido» → copiar la línea de
# DIRECCIÓN CON HUECOS y pegarla aquí.
# ─────────────────────────── ALIAS SUGERIDOS ───────────────────────────
# El banco de nombres del botón «Sugiéreme uno» del alistamiento. Existe por una razón concreta y
# observada: el alias es lo PRIMERO que se pide y hay quien se queda en blanco ahí mismo, con la
# página abierta, sin alistarse. Un botón que propone quita ese atasco en un segundo.
#
# De dónde salen: estrellas y constelaciones reales, lunas y cuerpos del sistema solar, mitología
# de las constelaciones, fenómenos y partículas, y un puñado de inventados eufónicos. Todos se
# pronuncian en español y ninguno pisa un nombre que STARGATE ya usa para otra cosa — un planeta o
# un escuadrón de alias confundiría el tablero.
#
# 🔴 No son obligatorios: el campo se sigue pudiendo escribir a mano. Los alias son ÚNICOS en cada grupo (stargate_alias).
# 17-sep · el dado propone DOS nombres combinados («Vega Altair»), no uno (alistarse.js).
ALIAS_SUGERIDOS = [
    "Vega", "Rigel", "Altair", "Sirio", "Antares", "Deneb", "Mizar", "Alcor", "Arturo", "Capella",
    "Bellatrix", "Aldebarán", "Procyon", "Canopus", "Spica", "Pollux", "Castor", "Regulus",
    "Achernar", "Hadar", "Atria", "Alnair", "Alphard", "Algol", "Alcyone", "Merak", "Dubhe",
    "Phecda", "Megrez", "Alioth", "Thuban", "Kochab", "Polaris", "Elnath", "Saiph", "Alnitak",
    "Alnilam", "Mintaka", "Meissa", "Nihal", "Arneb", "Wezen", "Adhara", "Mirzam", "Furud", "Naos",
    "Avior", "Miaplacidus", "Almach", "Mirach", "Hamal", "Menkar", "Mira", "Diphda", "Fomalhaut",
    "Enif", "Sadalsuud", "Sadalmelik", "Markab", "Scheat", "Algenib", "Alderamin", "Errai", "Caph",
    "Ruchbah", "Segin", "Navi", "Izar", "Muphrid", "Zubeneschamali", "Unukalhai", "Rasalhague",
    "Rasalgethi", "Sabik", "Shaula", "Sargas", "Kaus", "Nunki", "Ascella", "Albaldah", "Altais",
    "Eltanin", "Rastaban", "Grumium", "Vindemiatrix", "Porrima", "Zavijava", "Denebola", "Zosma",
    "Chertan", "Algieba", "Adhafera", "Rasalas", "Subra", "Alterf", "Tegmine", "Acubens", "Asellus",
    "Talitha", "Tania", "Alula", "Muscida", "Europa", "Ío", "Calisto", "Ganímedes", "Titán",
    "Encélado", "Mimas", "Tetis", "Dione", "Rea", "Japeto", "Febe", "Tritón", "Nereida", "Caronte",
    "Hidra", "Nix", "Cerbero", "Estigia", "Deimos", "Fobos", "Ceres", "Palas", "Juno", "Vesta",
    "Quirón", "Ixión", "Orco", "Sedna", "Haumea", "Makemake", "Eris", "Disnomia", "Amaltea", "Tebe",
    "Metis", "Adrastea", "Himalia", "Elara", "Pasífae", "Sinope", "Lisitea", "Carme", "Ananké",
    "Leda", "Calírroe", "Temisto", "Jano", "Epimeteo", "Prometeo", "Pandora", "Atlas", "Pan",
    "Dafne", "Telesto", "Calipso", "Helena", "Polideuces", "Hiperión", "Kiviuq", "Ymir", "Ariel",
    "Umbriel", "Titania", "Oberon", "Miranda", "Puck", "Cordelia", "Ofelia", "Bianca", "Cressida",
    "Desdémona", "Julieta", "Porcia", "Rosalinda", "Belinda", "Perdita", "Cupido", "Mab", "Larisa",
    "Proteo", "Talasa", "Despina", "Galatea", "Sao", "Laomedeia", "Neso", "Halimede", "Orion",
    "Lyra", "Perseo", "Andrómeda", "Casiopea", "Cefeo", "Pegaso", "Draco", "Hércules", "Boyero",
    "Corona", "Cisne", "Águila", "Delfín", "Lira", "Flecha", "Zorra", "Lagarto", "Jirafa", "Lince",
    "Osa", "Dragón", "Fénix", "Grulla", "Tucán", "Pavo", "Indio", "Quilla", "Popa", "Vela",
    "Brújula", "Reloj", "Cincel", "Buril", "Retícula", "Altar", "Lobo", "Centauro", "Cruz", "Mosca",
    "Camaleón", "Tucana", "Hidro", "Dorado", "Volante", "Pintor", "Mesa", "Octante", "Ave",
    "Triángulo", "Escudo", "Serpiente", "Ofiuco", "Sagita", "Auriga", "Cochero", "Cabra", "Toro",
    "Carnero", "Balanza", "Copa", "Cuervo", "Sextante", "Unicornio", "Can", "Liebre", "Río",
    "Horno", "Escultor", "Ballena", "Quásar", "Púlsar", "Magnetar", "Cuásar", "Nebul", "Cénit",
    "Nadir", "Eclipse", "Cometa", "Aurora", "Boreal", "Austral", "Perihelio", "Afelio", "Cuanto",
    "Fotón", "Neutrino", "Plasma", "Quark", "Bosón", "Fermión", "Gravitón", "Taquión", "Leptón",
    "Muón", "Gluón", "Hadrón", "Protón", "Neutrón", "Isótopo", "Espectro", "Prisma", "Refracción",
    "Paralaje", "Cefeida", "Supernova", "Kilonova", "Hipernova", "Blázar", "Halo", "Cromosfera",
    "Fotosfera", "Heliopausa", "Termosfera", "Magnetosfera", "Ionosfera", "Exosfera", "Tránsito",
    "Ocultación", "Conjunción", "Oposición", "Cuadratura", "Sicigia", "Apogeo", "Perigeo",
    "Absidal", "Nodo", "Eclíptica", "Cenital", "Azimut", "Declinación", "Efeméride", "Meridiano",
    "Vórtice", "Singularidad", "Horizonte", "Ergosfera", "Acreción", "Jet", "Bólido", "Meteoro",
    "Aerolito", "Condrita", "Tectita", "Kaelen", "Soren", "Rhiane", "Tavek", "Nyra", "Orrin",
    "Sable", "Vexa", "Corvid", "Lumen", "Arken", "Sylas", "Thaen", "Iskra", "Vireo", "Nael",
    "Ordan", "Ravel", "Sidra", "Tarn", "Ulmo", "Varek", "Wrenn", "Xandra", "Yara", "Zephir",
    "Aluen", "Brask", "Caldon", "Draven", "Elyra", "Faelan", "Gorran", "Halcyon", "Ilvar", "Jorah",
    "Kyra", "Lirien", "Maren", "Noctis", "Oryx", "Perrin", "Qadir", "Rhea", "Sorrel", "Tyrian",
    "Ulric", "Vaela", "Wulf", "Xeris", "Ylva", "Zorin", "Amaris", "Bryn", "Calen", "Dorne",
    "Eirlys", "Fenn", "Galen", "Haleth", "Ione", "Jaro", "Kestra", "Loren", "Mirren", "Nevin",
    "Oriel", "Pryce", "Quen", "Rune", "Serel", "Torin", "Ulva", "Vandra", "Wynn", "Yorik", "Zaira",
    "Aethon", "Brannoc", "Cyrion", "Dalen", "Eskel", "Fyren", "Grimm", "Hespera", "Ithel", "Kaida",
    "Lysander", "Morvan", "Niamh", "Ondine", "Peregrin", "Riven", "Sylvane", "Teryn", "Uriel",
    "Veyra", "Wystan", "Ysolde", "Zarek", "Anwen", "Belen", "Cinder", "Doran", "Ember", "Falke",
    "Gwyn", "Haven", "Indris", "Jarek", "Kelric", "Lark", "Merida", "Nyssa", "Orien", "Perla",
    "Quirin", "Ronan", "Seren", "Thane", "Ulla", "Varen", "Wilder", "Yael", "Zima",
]

assert len(ALIAS_SUGERIDOS) == len(set(ALIAS_SUGERIDOS)), "hay alias repetidos en el banco"
assert all(1 <= len(a) <= 24 for a in ALIAS_SUGERIDOS), "un alias no cabe en el campo (24)"

# La hoja donde caen TODAS las respuestas del ticket, de todos los grupos y todos los años. Se
# creó a la vez que el formulario y se deja a mano porque es la materia prima: si algún día el
# panel no estuviera disponible, las respuestas se leen aquí.
TICKETS_HOJA = "https://docs.google.com/spreadsheets/d/1x_5lztVydAttUvAdvuVM0AiC8zseUrXbMmBu4e9uOdM/edit"

# 🔴 El lector de esa hoja. Vive DENTRO de ella (apps-script/LectorTickets.gs) y hay que desplegarlo
# una vez: Extensiones → Apps Script → pegar → Implementar como aplicación web (ejecutar como Yo,
# acceso Cualquier usuario) → pegar aquí la URL que acaba en /exec.
#
# Mientras esté vacío, el panel de tickets de los grupos del motor nuevo lo dice y manda a la hoja,
# en vez de quedarse en blanco o inventarse que no hay respuestas.
TICKETS_API = ("https://script.google.com/macros/s/"
               "AKfycbw_xmo_3DLONvYxkPYem-uL70M0yLj-4gmhWwla7hoqlfjYkeAeexEqITNGM49H8CpoHQ"
               "/exec")

# 14-sep · EL PANEL DE CONTROL DE CLASE POR DEFECTO (el Genially del referente). Norberto: «por
# defecto este es el panel de control para todos los grupos (aunque los docentes pueden configurar el
# suyo propio)… ellos solo pondrán el link». Orden: el propio del docente («Tu panel de control» / «Enlaces», en su Nave) → el
# oficial del grupo («Ajustes del grupo», en Gestionar grupos) → este. Se enseña en un iframe: basta el enlace.
PANEL_MAESTRO = "https://view.genially.com/6a8bfc4f5068ad5903fc39e3"
# 17-sep · Norberto: «por defecto, el panel de control de Genially quiero que sea siempre el mismo, que salga ya escrito» (tanto
# el de edición como el de visualización). Al crear un grupo y en sus Ajustes, estos dos van ya puestos.
PANEL_MAESTRO_EDICION = "https://app.genially.com/editor/6a8bfc4f5068ad5903fc39e3"

# 🔴 5-oct · EL TICKET YA NO ES UN GOOGLE FORM: es la página ticket.html, que envía a GamificaPro (`modTicket`). Mismos
# huecos que antes ({GRUPO}, {COMANDANTE}, {TEMA}) para que la sesión, la Nave y En directo no cambien. Con «/» delante:
# la sala de En directo la incrusta desde juegos/directo/. El formulario de antes (por si hay que mirar ediciones viejas):
# docs.google.com/forms/d/e/1FAIpQLScqkZRCiUqKkq24s7_yzy2d2ldHXlWz8GoHCqXXmHbQlgKhIQ/viewform
TICKET_URL = "/ticket.html?per={GRUPO}&c={COMANDANTE}&tema={TEMA}"

# 🔴 20-sep · EL TEMA, YA ELEGIDO. El ticket se rellena AL ACABAR CADA TEMA (no cada semana), y la sesión
# que lo cierra lo incrusta en su última diapositiva. Si el tema va ya marcado, las respuestas se pueden
# agrupar por tema y la sesión que abre el siguiente proyecta «cómo os fue» sin que nadie ordene nada.
#
# Son los textos EXACTOS de las opciones del formulario (Google ignora en silencio cualquier otro): la clave
# es el número de tema —`tema_n` de cada semana— y «p» para la presentación de la asignatura.
# Si algún día se tocan las opciones del formulario, se tocan aquí.
# 🔴 23-sep · Norberto: «en el ticket de salida elimina las actividades. Solo presentación, 8 temas y final». Fuera «a1» y
# «a2» (la semana que lanzaba una actividad preseleccionaba la actividad en vez de su tema). «p» es la presentación de la
# asignatura: ya existía en el formulario —el constructor de Apps Script la creó la primera, con su propia página de
# preguntas («¿Qué vibraciones te ha transmitido la presentación?»)— y la usa la sesión especial de la semana 1.
TICKET_TEMAS = {
    "p": "Presentación de la asignatura",
    "0": "Repaso / balance final",
    "1": "Tema 1: Creación de contenido multimedia (Fôrge)",
    "2": "Tema 2: El vídeo como recurso (Ecos)",
    "3": "Tema 3: Contenidos interactivos (Sendara)",
    "4": "Tema 4: M-learning (Reliae)",
    "5": "Tema 5: Evaluación y ePortfolio (Umbral)",
    "6": "Tema 6: Aprendizaje Basado en el Juego (Ludo)",
    "7": "Tema 7: Gamificación (Vínculo)",
    "8": "Tema 8: Realidad Aumentada y Virtual (Liminar)",
}

# ────────────── 21-sep · LOS ENLACES DE INTERÉS (la última diapositiva de la presentación al equipo) ──────────────
# Norberto: «añade una diapo con enlaces de interés (Drive compartido, carpeta de geniallys actualizados y
# plataforma STARGATE). ¿Me dejo alguno?». Sí, cinco: el **panel de control** que se proyecta en clase, los
# **enunciados y rúbricas** oficiales, la **plantilla de la Bitácora** que reutiliza el alumnado, los **vídeos** de
# la serie y —lo primero que necesita quien empieza— la **consola de ensayo** (30-sep: sustituye a la Nave Escuela), el grupo de mentira para trastear.
#
# 🔴 Ni una dirección escrita aquí: cada una se coge de donde ya vive. Si mañana cambia el Drive del equipo o el
# panel maestro, esta diapositiva lo dice bien sin que nadie se acuerde de ella.
#   (icono, título, para qué sirve, dirección)
ENLACES_EQUIPO = [
    ("nave",      "La plataforma STARGATE",      "Tu Nave del Comandante, la de tu alumnado y todo lo demás. Se entra con la cuenta de Google de la universidad.", "https://stargate.mistercuarter.es"),
    ("gente",     "La consola de ensayo",        "Tu Nave de Comandante con un grupo de mentira de 30 reclutas: pulsa todo, nada sale de tu navegador.", "ensayo.html"),
    ("medalla",   "La Academia de la Cero",      "El curso del profesorado, planeta a planeta y sin calendario: la herramienta con misiones y minijuegos.", "academia.html"),
    ("notas",     "Actividades y evaluación",    "Las dos misiones mayores paso a paso, el ePortfolio, el examen y los documentos oficiales para descargar.", "actividades.html"),
    ("clase",     "El panel de control de la clase", "El Genially maestro: la teoría y la práctica guiada, ya montadas. Es el segundo tiempo de cada sesión.", PANEL_MAESTRO),
    ("varios",    "La carpeta de Geniallys",     "Los Geniallys del curso, actualizados: de aquí sale el panel de cada grupo.", GENIALLY_CARPETA),
    ("libro",     "El Drive del equipo",         "Fondos, personajes, insignias, cartas, el pack de audio y la guía del profesorado en PDF.", DRIVE_EQUIPO),
    ("video",     "Los vídeos de la serie",      "Los 33 vídeos, en orden: la sinopsis, los ocho planetas, las misiones y los cierres.", PLAYLIST),
    ("estrella",  "La plantilla de la Bitácora", "El ePortfolio ya montado en Genially, para que el alumnado lo reutilice como base.", PLANTILLA_EPORTFOLIO),
]


# ─────────────────────────── 5-oct · LA ACADEMIA, SIN CIFRAS A MANO ───────────────────────────
# Los textos de las paradas llevan marcadores ({{SEM_ARSENAL}}, {{ARSENAL}}, {{CAPITULOS}}…) que se rellenan AQUÍ, al final,
# cuando ya existen el calendario, la tienda y los capítulos: la web, la biblia del buzón y las baterías leen el texto ya
# resuelto. Un paso que es solo «{{ARSENAL}}» o «{{CAPITULOS}}» se convierte en una lista entera.
_ABRE_LLANO = {"nave": "su web, los retos y lo que ganan", "mercado": "la tienda y la clasificación", "heroes": "la colección de héroes",
               "adornos": "adornos para su ficha", "ofertas": "la oferta de la semana", "sorteo": "el Gran Sorteo",
               "zoco": "el intercambio entre estudiantes", "logros": "los logros", "simulador": "el simulador de repaso",
               "arsenal": "las subidas de nota"}
_PESO_EP = 20
assert all("ePortfolio (%d%%)" % _PESO_EP in str(a) for a in ACTIVIDADES), "la rúbrica ya no dice ePortfolio (20%)"
_ACD_VALORES = {
    "SEM_TOTAL": SEMANAS_PER["REGULAR"], "SEM_CANJE": SEMANAS_PER["REGULAR"] + SEMANAS_CANJE_EXTRA, "SEM_ARSENAL": SEMANA_ARSENAL,
    "PLANETAS_NOTA": NOTA_MIN_PLANETAS, "PESO_EP": _PESO_EP, "CIERRE_MIN": CIERRE_CLASE_MIN, "N_VIA": len(VIA_RAPIDA["REGULAR"]["elige"]) + 1,
    "SEM_MERCADO": next(int(c["semana"]) for c in CAPITULOS if "mercado" in (c.get("abre") or [])),
}
_ACD_LISTAS = {
    "ARSENAL": ["<b>%s</b>: %d %s" % (n, coste, MONEDA) for n, coste, mx, d, desde, t in RECOMPENSAS if t == "nota"],
    "CAPITULOS": [(lambda llano: "<b>Semana %s</b>: %s%s" % (c["semana"], llano, "" if llano.lower() == c["titulo"].lower() else " (%s)" % c["titulo"]))(
                      " y ".join(_ABRE_LLANO[a] for a in c["abre"] if a in _ABRE_LLANO))
                  for c in CAPITULOS if any(a in _ABRE_LLANO for a in (c.get("abre") or []))],
}
def _acd_resolver(x):
    if isinstance(x, str):
        for k, v in _ACD_VALORES.items(): x = x.replace("{{%s}}" % k, str(v))
        return x
    if isinstance(x, list):
        out = []
        for y in x:
            m = isinstance(y, str) and y.strip("{}") in _ACD_LISTAS and y.startswith("{{")
            out.extend(_ACD_LISTAS[y.strip("{}")] if m else [_acd_resolver(y)])
        return out
    if isinstance(x, dict): return {k: _acd_resolver(v) for k, v in x.items()}
    return x
ACADEMIA = _acd_resolver(ACADEMIA)
import json as _json_acd
assert "{{" not in _json_acd.dumps(ACADEMIA, ensure_ascii=False), "la Academia lleva un marcador sin rellenar"
