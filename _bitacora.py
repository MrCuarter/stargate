# -*- coding: utf-8 -*-
"""LA BITÁCORA, EXPLICADA UNA VEZ Y BIEN (bitacora.html) · 22-dic-2026.

Uno de cada cinco mensajes de la primera promoción era sobre la Bitácora: qué es, si es lo mismo que el ePortfolio, qué lleva, qué va en
el PDF y qué en ella, dónde se pega el enlace… Esta página lo contesta todo en un sitio y enseña una TERMINADA: la de Lucía, la misma
docente inventada de los ejemplos de B1 y B8 (_site_data.py → EJEMPLOS_RETOS). Lo que se pide sale de los documentos oficiales
(assets/docs: Pautas_ePortfolio, Actividad_1 y Actividad_2): si cambian, se cambia aquí. La nota y los nombres de los retos se derivan.

Se enlaza desde la guía del recluta, NEBULA, la Nave (junto a «Añadir mi Bitácora» y en cada reto: `BITACORA_DE_RETO`) y la clase.
Pública para el alumnado: sin puerta. Mismo estilo de papel que ejemplo.html (assets/css/ejemplo.css) y lo suyo en bitacora.css.
"""

# a qué página de la Bitácora va cada reto; los que no están aquí pueden ser «el reto que elijas»
BITACORA_DE_RETO = {"B1": "quien", "X1": "a1", "X2": "a2", "B2": "video", "B7": "micro", "B8": "", "A0": None, "S7": None, "XS": None}


def _tabla(num, pie, cab, filas, clase=""):
    return ('<figure class="ej-tabla %s"><figcaption><b>Tabla %s.</b> %s</figcaption><div class="ej-scroll"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div></figure>'
            % (clase, num, pie, "".join("<th scope=col>%s</th>" % c for c in cab),
               "".join("<tr><th scope=row>%s</th>%s</tr>" % (f[0], "".join("<td>%s</td>" % x for x in f[1:])) for f in filas)))


_CELULA = '''<svg viewBox="0 0 670 360" role="img" aria-label="Dibujo de una célula animal con cuatro partes señaladas: membrana, citoplasma, núcleo y mitocondria">
<rect width="670" height="360" fill="#eef4ee"/>
<ellipse cx="300" cy="184" rx="216" ry="144" fill="#cfe5d0" stroke="#4f7f45" stroke-width="8"/>
<circle cx="272" cy="176" r="62" fill="#8d79b8" stroke="#5f4b8b" stroke-width="5"/><circle cx="288" cy="164" r="18" fill="#5f4b8b"/>
<g fill="#e08b5a" stroke="#a9562a" stroke-width="4"><ellipse cx="410" cy="128" rx="38" ry="19" transform="rotate(-24 410 128)"/><ellipse cx="392" cy="250" rx="38" ry="19" transform="rotate(18 392 250)"/><ellipse cx="166" cy="246" rx="34" ry="17" transform="rotate(-38 166 246)"/></g>
<g stroke="#a9562a" stroke-width="3" fill="none"><path d="M388 138l12-20 8 18 12-20 10 14"/><path d="M370 244l14 14 6-16 14 18 8-12"/></g>
<g stroke="#1d2126" stroke-width="2"><path d="M446 116L528 74"/><path d="M322 150L528 146"/><path d="M352 205L528 218"/><path d="M500 236L528 290"/></g>
<g font-family="system-ui,Arial,sans-serif" font-size="19" font-weight="700" fill="#1d2126"><text x="534" y="72">Mitocondria</text><text x="534" y="151">Núcleo</text><text x="534" y="223">Citoplasma</text><text x="534" y="300">Membrana</text></g>
</svg>'''


def _paginas(puntos_bit):
    """La Bitácora de Lucía: [(ancla, menú, título, qué se pide, html)]."""
    return [
        ("quien", "Quién soy", "Hola, soy Lucía",
         "Una presentación corta: quién eres, a quién das clase y qué va a encontrar aquí quien entre.",
         '<div class="bt-quien"><img src="assets/img/ejemplos/lucia.jpg" width="365" height="334" alt="Lucía, sonriente, en su aula de Biología">'
         '<div><p>Doy Biología y Geología en 3.º de ESO, en un instituto de Murcia. Esta es la Bitácora de mi curso en el Máster en Tecnología Educativa.</p>'
         '<p>Todo lo que hay aquí está pensado para el mismo grupo y el mismo bloque: <b>la vida, de la célula al ecosistema</b>.</p></div></div>'),

        ("a1", "Actividad 1", "Actividad 1 · Un viaje por la célula",
         "La imagen creada con IA, la tarea para tu alumnado, las dos tablas completas y la prueba de tu conversación con la IA.",
         '<h4>La imagen</h4><figure>' + _CELULA + '<figcaption><b>Figura 1.</b> La célula animal, versión final. Aquí va tu imagen creada con IA (esta es un dibujo de muestra).</figcaption></figure>'
         '<h4>La tarea para mi alumnado</h4><p>«Sois una nave diminuta que acaba de cruzar la membrana. Por parejas, elegid tres partes de la célula y escribid el cuaderno de viaje: '
         'qué veis, para qué sirve y qué pasaría si dejara de funcionar.» Una sesión, 3.º de ESO.</p>'
         + _tabla(1, "Tabla técnica: cómo usé la IA.", ["Aspecto", "Lo que hice"], [
             ["Para qué la usé", "Para crear la imagen de partida: una célula animal sin textos."],
             ["Primer prompt", "«Ilustración de una célula animal para 3.º de ESO, corte lateral, colores planos, sin texto.»"],
             ["Qué cambié", "La primera traía pared celular, que es de célula vegetal. Pedí: «sin pared celular, con membrana fina y tres mitocondrias visibles»."],
             ["Mi criterio", "Elegí la segunda: es correcta y se distinguen las partes desde el fondo del aula. Las etiquetas las puse yo."],
             ["Prueba del proceso", "Enlace a la conversación y dos capturas: la versión descartada y la elegida."],
             ["Cita", "La herramienta, su versión y la fecha, en APA."]])
         + _tabla(2, "Tabla reflexiva: qué he aprendido. Son las cinco preguntas del enunciado.", ["Pregunta", "Mi respuesta"], [
             ["¿Cómo la usaste de forma crítica?", "Revisé cada imagen con el libro delante. El error de la pared celular lo vi yo, no la IA."],
             ["¿Transformó la actividad?", "Sí. Antes copiaban un esquema; ahora lo recorren y lo explican."],
             ["¿Qué pusiste tú?", "La historia del viaje, las etiquetas y la pregunta «¿y si dejara de funcionar?»."],
             ["¿Por qué es relevante?", "La imagen es la única del aula sin nombres puestos: obliga a pensar, no a copiar."],
             ["¿Qué has aprendido?", "A pedir menos cosas y más concretas. Y a no dar por buena una imagen porque sea bonita."]])),

        ("a2", "Actividad 2", "Actividad 2 · Los ecosistemas de mi región",
         "La matriz de programación y el paisaje de aprendizaje, a la vista (mejor incrustado que en un enlace), y un párrafo que justifique el diseño.",
         '<h4>El paisaje</h4><div class="bt-hueco"><b>Aquí va tu paisaje, incrustado</b><span>En Google Sites: Insertar → Incrustar → pega el enlace de tu genially.</span></div>'
         + _tabla(3, "Un trozo de la matriz. En la tuya va entera.", ["Inteligencia", "Comprender", "Aplicar", "Crear"], [
             ["Naturalista", "Clasifica seis seres vivos de la huerta", "Dibuja su cadena alimentaria", "—"],
             ["Lingüística", "—", "Entrevista a un agricultor", "Guion de un pódcast de dos minutos"],
             ["Visual", "Lee un mapa de ecosistemas", "—", "Infografía de una especie en peligro"]])
         + '<h4>Por qué lo he diseñado así</h4><p>Cada estudiante entra por donde quiere y elige cómo demostrar lo que sabe: hablando, dibujando o en el campo. Hay tres actividades obligatorias, '
         'dos para reforzar y dos para ir más lejos, así que nadie espera a nadie. Usé IA solo para reunir ideas de actividades: le di el curso y el objetivo, me propuso doce y me quedé con cuatro, después de adaptarlas.</p>'),

        ("video", "Videotutorial", "Mi videotutorial · El microscopio en cuatro pasos",
         "El vídeo y tu reflexión. Es el primero de los tres retos que piden las pautas.",
         '<h4>La evidencia</h4><div class="bt-hueco"><b>Aquí va tu vídeo, incrustado</b><span>Tres minutos y medio, con dos preguntas dentro.</span></div>'
         '<h4>El contexto</h4><p>Para 3.º de ESO, antes de la primera práctica. Lo ven en casa y llegan sabiendo enfocar.</p>'
         '<h4>La reflexión</h4><p>Mi primera grabación duraba nueve minutos. Al escribir el guion se quedó en menos de la mitad y se entendía mejor. He aprendido que un tutorial enseña una sola cosa.</p>'
         '<h4>La autoevaluación</h4><p>Lo mejor: se ve la mano en el tornillo mientras lo explico. Lo que cambiaría: el sonido, que tiene eco.</p>'),

        ("micro", "Microgamificación", "Mi microgamificación · Guardianes del laboratorio",
         "La experiencia y tu reflexión. Es el segundo de los tres retos.",
         '<h4>La evidencia</h4><div class="bt-hueco"><b>Aquí van el tablero y las normas</b><span>El enlace, o una captura si es de papel.</span></div>'
         '<h4>El contexto</h4><p>Para que recojan el laboratorio al acabar, que era nuestro problema. Cada mesa recogida suma una pieza al escudo del grupo.</p>'
         '<h4>La reflexión</h4><p>Empecé premiando a la mejor mesa y las demás se rindieron. Al cambiarlo por un escudo de todo el grupo, se ayudaron. He aprendido que el premio también enseña.</p>'
         '<h4>La autoevaluación</h4><p>Lo mejor: funciona sin pantallas. Lo que cambiaría: ponerle final; a la sexta semana ya no sorprendía.</p>'),

        ("reto", "El reto que elijo", "El reto que elijo · Mi juego de la cadena alimentaria",
         "Cualquier otro reto del curso, el que mejor te haya salido. Es el tercero.",
         '<h4>La evidencia</h4><div class="bt-hueco"><b>Aquí va tu juego, incrustado o enlazado</b><span>Comprueba que se abre sin tu cuenta.</span></div>'
         '<h4>El contexto</h4><p>Repaso de diez minutos antes del examen del bloque.</p>'
         '<h4>La reflexión</h4><p>Lo elegí porque fue el que más usaron por su cuenta. Los fallos me dijeron qué explicar otra vez: confundían productores y consumidores.</p>'
         '<h4>La autoevaluación</h4><p>Lo mejor: explica cada fallo. Lo que cambiaría: añadir un nivel para quien ya lo domina.</p>'),
    ]


def _dudas(plantilla, puntos_bit):
    return [
        ("¿Es lo mismo que el ePortfolio?", "Sí. En los documentos de la UNIR se llama <b>ePortfolio</b>; en STARGATE la llamamos <b>Bitácora</b>. Es una sola web, y la usas todo el curso."),
        ("¿Es obligatoria?", "Vale el <b>20 %% de cada Actividad</b>: hasta <b>%s puntos en cada una</b>. Puedes entregar sin ella, pero esos puntos se pierden." % puntos_bit),
        ("¿Qué va en el PDF y qué va en la Bitácora?", "En el <b>PDF</b> va el trabajo resumido, con capturas de las tablas y el enlace a tu Bitácora. En la <b>Bitácora</b> va todo entero: la imagen, la tarea, las dos tablas completas y la prueba del proceso. "
         "La tabla técnica cuenta cómo usaste la IA; la reflexión personal va en la Bitácora."),
        ("¿Tengo que usar la plantilla de Genially?", "No. Puedes hacerla en Google Sites, Genially, Wix, un blog… Puntúa igual. Lo que sí hace falta es que el enlace sea <b>público</b>."),
        ("Quiero la plantilla y no consigo modificarla", "La <a href=\"%s\" target=\"_blank\" rel=\"noopener\">plantilla</a> se copia a tu cuenta: entra antes en Genially con tu usuario, ábrela y elige reutilizarla. "
         "Si no te deja, en Genially busca en <b>Plantillas → Plantillas de equipo</b>. Y si tampoco, empieza en Google Sites: en diez minutos la tienes." % plantilla),
        ("¿Cómo la hago en Google Sites?", "Entra en <b>sites.google.com</b>, pulsa «+», pon tu título y crea una página por cada apartado del ejemplo. Para meter algo de tu Drive: <b>Insertar → Drive</b>, y comparte ese archivo con «Cualquier persona con el enlace». Al acabar, <b>Publicar</b>."),
        ("¿Dónde pego el enlace?", "En tres sitios, siempre el mismo enlace: en tu <b>Nave</b> (botón «Añadir mi Bitácora»), en los <b>retos</b> que lo piden y en el <b>PDF</b> de cada Actividad."),
        ("¿Puedo cambiar de herramienta más adelante?", "Sí. Pasa lo que tengas a la nueva y cambia el enlace en tu Nave. Si ya habías entregado una Actividad con el enlace viejo, no borres la antigua: tu docente entrará por ahí."),
        ("¿Los retos y las Actividades van en la misma?", "Sí, todo en la misma, cada cosa en su página. No hace falta una web para cada entrega."),
        ("¿Tienen que ser todos del mismo curso y asignatura?", "Las pautas piden reunir evidencias del nivel, el área y el tema que elijas, así que lo más claro es seguir un hilo, como Lucía. Si alguna es de otro grupo, dilo en «El contexto»."),
        ("¿Tengo que subir todos los retos?", "Solo tres: el videotutorial, la microgamificación y uno que elijas. Puedes subir más si quieres."),
        ("¿Y si aún no tengo nada que poner?", "Ábrela igual, con «Quién soy» y las páginas vacías. Luego solo tienes que rellenar: es mucho más fácil que empezar la víspera de la entrega."),
    ]


def pagina(v, plantilla, puntos, url_pautas):
    """El HTML entero. `v` = ruta con huella; `puntos` = lo que vale cada Actividad («4,3»). """
    bit = ("%.2f" % (float(puntos.replace(",", ".")) * 0.2)).replace(".", ",")
    P = _paginas(bit)
    lleva = [("Quién soy", "Tu presentación, en unas líneas", "quien"),
             ("Actividad 1", "Imagen, tarea, las dos tablas y la prueba del proceso", "a1"),
             ("Actividad 2", "Matriz, paisaje y por qué lo has diseñado así", "a2"),
             ("Tres retos", "Videotutorial, microgamificación y uno que elijas", "video")]
    pasos = [("Ábrela", "En Google Sites o con la <a href=\"%s\" target=\"_blank\" rel=\"noopener\">plantilla de Genially</a>. Elige la que ya conozcas." % plantilla),
             ("Crea las páginas vacías", "Las seis del ejemplo, con esos mismos nombres. Escribe solo «Quién soy»."),
             ("Publícala", "Y abre el enlace en una ventana de incógnito. Si pide permiso, aún no es pública."),
             ("Pega el enlace en tu Nave", "Botón «Añadir mi Bitácora». <a href=\"assets/video/tutoriales/alumno-bitacora.mp4\" target=\"_blank\" rel=\"noopener\">Míralo en 20 segundos</a>."),
             ("Añade cada cosa al terminarla", "Con cada Actividad y cada reto, su página. Al final no te queda nada por montar.")]
    menu = "".join('<button type="button" role="tab" id="t-%s" aria-controls="%s" aria-selected="%s"%s>%s</button>' % (a, a, "true" if i == 0 else "false", "" if i == 0 else ' tabindex="-1"', m) for i, (a, m, _t, _q, _h) in enumerate(P))
    hojas = "".join('<section class="bt-hoja" role="tabpanel" id="%s" aria-labelledby="t-%s"><p class="bt-pide"><b>Qué se pide aquí:</b> %s</p><h3>%s</h3>%s</section>' % (a, a, q, t, h) for a, _m, t, q, h in P)
    return ('<!DOCTYPE html>\n<html lang="es"><head>\n<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
      '<title>STARGATE · Tu Bitácora, con un ejemplo terminado</title>\n'
      '<meta name="description" content="Qué es la Bitácora (tu ePortfolio), qué tiene que llevar, cómo empezarla y un ejemplo terminado.">\n'
      '<meta name="robots" content="noindex">\n<meta name="theme-color" content="#fbfaf7">\n'
      '<link rel="stylesheet" href="' + v("assets/css/ejemplo.css") + '">\n<link rel="stylesheet" href="' + v("assets/css/bitacora.css") + '">\n</head><body>\n'
      '<div class="ej-barra"><span><b>STARGATE</b> · Máster en Tecnología Educativa · UNIR</span>\n<a class="ej-cerrar" href="recluta.html">Ir a mi Nave</a></div>\n'
      '<main>\n<p class="ej-eyebrow">Tu ePortfolio</p>\n<h1>Tu Bitácora: qué es, qué lleva y cómo queda</h1>\n'
      '<p class="bt-entrada">Es una web tuya donde guardas lo que haces en el curso y cuentas qué has aprendido. Vale el <b>20 % de cada Actividad</b>: hasta ' + bit + ' puntos en cada una.</p>\n'
      '<h2>Qué tiene que llevar</h2>\n<div class="bt-lleva">' + "".join('<a href="#%s"><b>%s</b><span>%s</span><em>Ver cómo queda</em></a>' % (h, a, b) for a, b, h in lleva) + '</div>\n'
      '<p class="ej-nota">Sale de las <a href="' + url_pautas + '" download>pautas oficiales del ePortfolio</a>. Cada reto sigue el mismo orden: la evidencia, el contexto, la reflexión y la autoevaluación.</p>\n'
      '<h2 id="ejemplo">Un ejemplo terminado</h2>\n<p>La Bitácora de Lucía. Es una docente inventada: fíjate en el orden y en cuánto escribe, no en el tema.</p>\n'
      '<div class="bt-sitio"><div class="bt-cab"><b>Bitácora de Lucía</b><span>MUTECD · Biología y Geología</span></div><div class="bt-menu" role="tablist" aria-label="Las páginas de la Bitácora de Lucía">' + menu + '</div>' + hojas + '</div>\n'
      '<h2 id="empezar">Cómo empezarla hoy</h2>\n<ol class="bt-pasos">' + "".join("<li><b>%s</b><span>%s</span></li>" % x for x in pasos) + '</ol>\n'
      '<h2 id="dudas">Dudas frecuentes</h2>\n' + "".join('<details class="bt-duda"><summary>%s</summary><p>%s</p></details>' % x for x in _dudas(plantilla, bit)) + '\n'
      '<p class="ej-aviso">¿Te queda alguna duda? Pregunta a NEBULA en tu Nave, en «Dudas y ayuda».</p>\n</main>\n'
      '<footer>STARGATE · La Bitácora Estelar — Proyecto Gamificado del Máster en Tecnología Educativa de la UNIR.</footer>\n'
      '<script src="' + v("assets/js/bitacora.js") + '" defer></script>\n</body></html>\n')
