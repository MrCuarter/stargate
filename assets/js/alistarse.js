/**
 * STARGATE · ALISTARSE
 *
 * Lo que hasta hoy hacía el formulario de Google, en una página. Se entra con la cuenta, se
 * rellenan los datos una vez y ya está: no hay tres formularios, ni enlaces distintos, ni un correo
 * escrito a mano que luego no coincide con el de la Nave.
 *
 * 🔴 Dos decisiones que no son estéticas:
 *
 * 1. El correo NO se escribe: lo dice Google. El fallo más repetido del sistema viejo era teclear
 *    un correo distinto al de la sesión y quedarse con dos fichas, o con ninguna.
 *
 * 2. Se elige COMANDANTE, no escuadrón. El primer día lo único que conoce el alumnado es el nombre
 *    de quien le da clase; preguntarle por un escuadrón del que no ha oído hablar sería pedirle que
 *    adivine. El escuadrón viene detrás, con su nombre y su lema, y enterarse es una recompensa.
 */
(function () {
  "use strict";
  var app = document.querySelector("#alistarse-app");
  if (!app) return;
  var PER = new URLSearchParams(location.search).get("per") || "";
  var MOTOR = null, YO = null, PROY = null, sel = { n: 1, v: "f" }, DEMO = false;
  /**
   * 5-oct-2026 · EL CONSENTIMIENTO (con el sí de Norberto). El texto y la versión vienen del build (_site_data.py →
   * PRIVACIDAD_V y CONSENTIMIENTO_TEXTO): son los de la política publicada. Sin marcar la casilla, «Embarcar» no se
   * enciende; y lo firmado se guarda con la ficha, en privado/datos.consentimiento = { v, t }.
   */
  var CONS = window.SG_CONSENTIMIENTO || { v: "", texto: "" };
  function textoConsentimiento() {
    return esc(CONS.texto).replace("política de privacidad",
      '<a href="privacidad.html" target="_blank" rel="noopener">política de privacidad</a>');
  }

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function tarjeta(h) { app.innerHTML = '<div class="card">' + h + "</div>"; }
  function fallo(t) { tarjeta("<h3>No ha podido ser</h3><p class='malo'>" + esc(t) + "</p>"); }

  function puerta() {
    // 🔴 Primero la cuenta, después el grupo. Firestore no deja leer NADA sin sesión —ni el nombre
    // del grupo—, así que preguntar por el grupo antes de entrar devolvía «permisos insuficientes»
    // y la página se moría con un error que no era culpa de nadie. Se entra y luego se mira.
    tarjeta('<h3>Alístate en tu grupo</h3>' +
      '<p>Entra con tu cuenta de Google. Puede ser cualquiera —no hace falta que sea la de la ' +
      'universidad—, pero <b>usa siempre la misma</b>: es la que te reconoce la Nave.</p>' +
      '<p><button class="btn primary grande btn-google" id="a-entrar">' +
      ((window.SG && window.SG.LOGO_G) || "") +
      '<span>Iniciar sesión con Google</span></button></p>' +
      '<p class="small muted">Participar es voluntario. Antes de alistarte, puedes leer qué datos se guardan en la ' +
      '<a href="privacidad.html" target="_blank" rel="noopener">política de privacidad</a>.</p>');
    document.querySelector("#a-entrar").onclick = function () {
      MOTOR.entrar().catch(function (e) { fallo(e.message); });
    };
  }

  // Los Comandantes que se ofrecen: quien IMPARTE. Un referente que solo coordina no tiene escuadrón,
  // y elegirle dejaba al estudiante sin escuadrón (los grupos viejos no traen el dato: salen todos).
  // 🔴 28-sep · y salen de los ESCUADRONES (su Comandante), no de la lista que se guardó al crear el grupo: así un relevo
  // por baja, un docente que llega tarde o un escuadrón nuevo aparecen aquí al momento (Norberto: «cuando un estudiante se
  // aliste deberán aparecer los cambios»). Sin escuadrones (grupos viejos), la lista de siempre.
  function docentes() {
    var vistos = {}, deEsc = (PROY.factions || []).filter(function (f) { return f.teacherName && !vistos[f.teacherName] && (vistos[f.teacherName] = 1); })
      .map(function (f) { return { nombre: f.teacherName, imparte: true }; });
    return deEsc.length ? deEsc : ((PROY.stargate || {}).docentes || []).filter(function (d) { return d.imparte !== false; });
  }

  // 🔴 El interruptor de motor tiene que sobrevivir al salto a la Nave. Sin él, quien se alista con
  // ?motor=firestore aterriza en la Nave del motor VIEJO y se encuentra un «PER no encontrado»
  // después de haberlo hecho todo bien.
  function naveUrl() {
    var q = new URLSearchParams(location.search);
    // 29-sep · quien se alista desde la Academia de la Cero vuelve a ella, a por la siguiente misión
    if (q.get("volver") === "academia") return "academia.html";
    var m = q.get("motor");
    return "recluta.html?per=" + encodeURIComponent(PER) + (m ? "&motor=" + encodeURIComponent(m) : "");
  }

  /**
   * EL CÓDIGO DE ACCESO.
   *
   * 🔴 Lo que esto protege, dicho sin adornos: que alguien que se tropiece con el enlace —o a quien
   * se lo reenvíen— se aliste sin más. NO es seguridad: el código vive en el documento del grupo y
   * quien sepa buscarlo lo encuentra. Es una puerta con pestillo, no una caja fuerte, y para lo que
   * pasa de verdad en un máster es exactamente lo que hace falta.
   *
   * 🔴 Y si el grupo NO tiene código, se entra como siempre. Los grupos creados antes de esto no
   * pueden quedarse sin poder alistar a nadie por una función que no existía cuando se sembraron.
   */
  function codigoDelGrupo() { return String((PROY && PROY.joinCode) || "").trim().toUpperCase(); }
  function normaliza(c) { return String(c || "").trim().toUpperCase().replace(/[^A-Z0-9]/g, ""); }
  /*
   * 🔴 10-oct (noche) · «TODO ES TODO» (GamificaPro): quien se alista ya no lee el grupo entero, sino su tarjeta, que no lleva el
   * código (ni los correos del profesorado): solo si lo tiene (`modConCodigo`). El código que trae se comprueba contra el servidor
   * sin saber el bueno (MOTOR.codigoEs → `mod_codigos/{CÓDIGO}`). Su profesorado sí lee el grupo entero: como siempre.
   */
  function tieneCodigo() { return !!codigoDelGrupo() || !!(PROY && PROY.modConCodigo === true); }
  function codigoCorrecto(dado) {
    if (!tieneCodigo()) return Promise.resolve(true);
    var c = normaliza(dado);
    if (!c) return Promise.resolve(false);
    if (codigoDelGrupo()) return Promise.resolve(c === codigoDelGrupo());
    return MOTOR.codigoEs(PER, c).catch(function () { return false; });
  }

  /**
   * 16-nov · ¿YA TE ALISTASTE Y NO VES TU CLASE? (PER 16450, en plena clase: reclutas con ficha que entraban con otra cuenta). La
   * línea fija y la ayuda del motor (GamificaPro sdk/otraCuenta.js, piel en assets/js/otra-cuenta-sg.js), con el grupo ya puesto.
   * Elegida la otra cuenta, esta misma página vuelve a mirar: si con ella ya estaba, va derecho a su Nave.
   */
  function otraCuentaAyuda(id) {
    if (DEMO || !window.SG || !window.SG.ayudaOtraCuenta) return;
    window.SG.ayudaOtraCuenta(document.getElementById(id), { per: PER, nombreGrupo: (PROY && PROY.name) || PER,
      correo: YO && YO.correo, alEntrar: function () { location.reload(); } });
  }

  function pedirCodigo(aviso) {
    tarjeta('<h3>El código de tu clase</h3>'
      + '<p>Para alistarte en <b>' + esc(PROY.name || PER) + '</b> hace falta el código de seis '
      + 'caracteres que te ha dado tu profesorado. Suele estar en el enlace que te pasaron, o lo '
      + 'dicen en clase.</p>'
      + (aviso ? '<p class="aviso malo">' + esc(aviso) + "</p>" : "")
      + '<label>Código<input id="a-codigo" maxlength="8" autocomplete="off" spellcheck="false" '
      + 'placeholder="ABC123" style="text-transform:uppercase;letter-spacing:.18em;font-size:1.2rem"></label>'
      + '<p><button class="btn grande" id="a-codigo-ok">Entrar</button></p>'
      // 16-nov · quien ya se alistó con otra cuenta no debe escribir el código: la ayuda para encontrarla (assets/js/otra-cuenta-sg.js)
      + '<div class="sg-otra-cuenta" id="a-otra-ayuda"><p class="gpo-linea"><b>¿Ya te habías alistado y no ves tu clase o tu personaje?</b> '
      + 'Hay un 99 % de probabilidades de que estés en otra cuenta: entra con la de siempre.</p></div>');
    otraCuentaAyuda("a-otra-ayuda");
    var inp = document.querySelector("#a-codigo");
    var mete = function () {
      var dado = inp.value;
      codigoCorrecto(dado).then(function (ok) {
        if (!ok) return pedirCodigo("Ese código no es el de este grupo.");
        // Se mete en la dirección para que un F5 no vuelva a preguntarlo.
        try {
          var u = new URL(location.href); u.searchParams.set("codigo", normaliza(dado));
          history.replaceState(null, "", u);
        } catch (e) {}
        formulario();
      });
    };
    document.querySelector("#a-codigo-ok").onclick = mete;
    inp.addEventListener("keydown", function (e) { if (e.key === "Enter") mete(); });
    inp.focus();
  }

  function formulario() {
    var S = PROY.stargate || {};
    /**
     * 5-oct-2026 · EL MODO FANTASMA. Quien es del equipo docente de este grupo y se alista en él, se alista como
     * fantasma (lo decide motor.js → esDelEquipoDe, y las reglas solo se lo dejan al equipo). Se le dice antes de
     * empezar, en llano, y el botón final lo repite: no es un recluta más y no hay vuelta atrás.
     */
    var fantasma = !!(MOTOR.esDelEquipoDe && MOTOR.esDelEquipoDe(PROY, YO));
    app.innerHTML =
      '<div class="card cuenta"><p>Entras como <b>' + esc(YO.nombre || YO.correo) + '</b> · ' +
      esc(YO.correo) + ' <button class="btn min" id="a-salir">No soy yo</button></p></div>' +
      (fantasma ? '<div class="card a-fantasma"><h3><img class=ico src=assets/img/iconos/p/ojo.png alt> Entras en modo fantasma</h3>' +
        '<p>Eres del <b>equipo docente</b> de este grupo, así que te alistas como fantasma: un recluta como cualquier otro, ' +
        'pero invisible para tu clase.</p><ul>' +
        '<li><b>Lo ves todo como un recluta:</b> tu Nave, los retos, el Mercado y los juegos. Puedes hacer los retos antes que tu alumnado y avisar si algo falla.</li>' +
        '<li><b>Tu progreso cuenta solo para ti:</b> ganas xp, créditos e insignias, pero no sales en los rankings, ni en la sesión, ni en los sorteos, ni en las medias del grupo.</li>' +
        '<li><b>Nadie de la clase te ve.</b> Lo que compras no gasta existencias y no entras en el Zoco.</li>' +
        '</ul><p class="small muted">El modo fantasma no se quita: esta ficha será siempre de fantasma. ' +
        'Tu nombre real lo ve solo el equipo docente, como el de cualquier recluta.</p></div>' : '') +
      // 16-nov · quien llega con el enlace (código incluido) y ya se alistó con otra cuenta haría aquí una ficha nueva y vacía
      (fantasma ? '' : '<div class="sg-otra-cuenta" id="a-otra-ayuda"><p class="gpo-linea"><b>¿Ya te habías alistado y no ves tu clase o tu personaje?</b> ' +
        'Hay un 99 % de probabilidades de que estés en otra cuenta: no te alistes otra vez, entra con la de siempre.</p></div>') +
      '<div id="a-aviso" class="aviso" hidden></div>' +

      '<div class="card"><h3>1 · Quién eres</h3>' +
      // 🔴 Aquí se pide el nombre DE VERDAD, y se dice bien claro. Si alguien pone un apodo aquí, el
      // profesorado no puede ponerle la nota: la lista de clase lleva nombres reales y esta ficha es
      // lo único que las ata. Decir «solo lo ve tu profesorado» en la misma frase es lo que hace que
      // se escriba el real en vez del gracioso.
      '<p class="aclara"><b>Tu nombre real</b>, el de la lista de clase — no un apodo. ' +
      'Lo necesita tu profesorado para saber que ese avance es tuyo y ponerte la nota.<br>' +
      '<b>Solo lo ve tu profesorado.</b> Tu clase nunca ve tu nombre ni tu correo: te ve con tu alias.</p>' +
      // Nombre y apellidos POR SEPARADO. Partirlos a máquina en español es imposible («José Luis
      // García de la Torre»: ¿dónde acaba el nombre?), así que se pregunta dos veces.
      '<label>Nombre <i>(real)</i><input id="a-nombre" autocomplete="given-name" value="' +
        esc((YO.nombre || "").split(" ")[0]) + '"></label>' +
      '<label>Apellidos <i>(reales)</i><input id="a-apellidos" autocomplete="family-name" value="' +
        esc((YO.nombre || "").split(" ").slice(1).join(" ")) + '"></label>' +
      // 🔴 El botón de sugerir no es un adorno. El alias es lo primero que se pide y hay quien se
      // queda en blanco ahí mismo, con la página abierta, sin llegar a alistarse.
      '<label>Alias de recluta <i>(el que verá la clase)</i>' +
        '<span class="con-boton"><input id="a-alias" maxlength="24" autocomplete="off" ' +
          'placeholder="Vega, Orion, Nix…">' +
        '<button type="button" class="btn min" id="a-dado" title="Proponme un alias"><img class=ico src=assets/img/iconos/p/dados.png alt> Sugiéreme uno</button>' +
      '</span></label>' +
      '<p class="small muted">¿Sin ideas? Pulsa el dado las veces que quieras hasta que suene bien.</p></div>' +

      '<div class="card"><h3>2 · Tu Comandante</h3>' +
      // 30-nov · el fantasma va a SU escuadrón: queda marcado él mismo (Norberto: «aparezco en el escuadrón de los Yunques…
      // debería verme a mí»). Se puede cambiar, pero se dice.
      (fantasma ? '<p class="small">Eres tú: ya está marcado tu nombre, para que te veas en <b>tu escuadrón</b>, con tu alumnado.</p>'
                : '<p class="small">Quien te da clase. Con esto sabrá seguirte, y además te llevará a tu escuadrón.</p>') +
      (docentes().length
        ? '<div class="comandantes">' + docentes().map(function (d, i) {
            return '<label class="comandante"><input type="radio" name="cmd" value="' + i + '">' +
                   '<b>' + esc(d.nombre) + '</b></label>'; }).join("") + "</div>"
        : '<p class="muted">Este grupo aún no tiene profesorado asignado. Puedes seguir y elegirlo después.</p>') +
      '</div>' +

      '<div class="card"><h3>3 · Tu personaje</h3>' +
      '<p class="small">Evoluciona contigo: cambia de aspecto al subir de rango. Se elige una vez.</p>' +
      // 🔴 La rejilla sola no vale: las caras salen a 94 píxeles y no se distingue lo que se está
      // eligiendo. Al lado va el elegido EN GRANDE. Es una decisión que se toma una vez y para todo
      // el curso, así que hay que poder verla.
      '<div class="elegir-avatar">' +
        '<div class="avatares" id="a-avatares"></div>' +
        '<figure class="avatar-grande"><img id="a-avatar-grande" alt="El personaje que has elegido">' +
        '<figcaption id="a-avatar-pie">Personaje 1</figcaption></figure>' +
      '</div></div>' +

      '<div class="card"><h3>4 · Tu Bitácora</h3>' +
      '<p class="small">El enlace a tu cuaderno de bitácora (tu ePortfolio). Si todavía no lo tienes, ' +
      'déjalo en blanco y lo añades cuando quieras desde tu Nave.</p>' +
      '<label>Enlace de tu Bitácora<input id="a-bitacora" placeholder="https://…" autocomplete="off"></label>' +
      // 25-sep · la plantilla, a mano: en la sesión 1 se enseña justo antes de alistarse, para duplicarla y pegar su enlace aquí
      (window.SG_PLANTILLA_EP ? '<p class="small"><a href="' + window.SG_PLANTILLA_EP.replace(/"/g, "&quot;") + '" target="_blank" rel="noopener">¿Aún no la tienes? Parte de la plantilla de la Bitácora ↗</a></p>' : '') +
      '<p class="aclara epica">Todo personaje tiene su historia. ¿Cuál es la tuya?<br>' +
      '<span>Dos líneas que leerá tu tripulación cuando pulse tu nombre en el tablero. ' +
      'Puedes dejarlo para más adelante: se cambia cuando quieras desde tu Nave.</span></p>' +
      '<label>Dos líneas sobre tu personaje <i>(opcional, las ve la clase)</i>' +
        '<textarea id="a-bio" maxlength="280" rows="3" ' +
        'placeholder="Antes de embarcar, yo…"></textarea></label></div>' +

      // 5-oct · la casilla del consentimiento: obligatoria y SIN marcar de serie (lo que se marca solo no es consentir)
      '<div class="card a-consiento"><label class="a-acepto"><input type="checkbox" id="a-acepto">' +
      '<span>' + textoConsentimiento() + '</span></label></div>' +

      /**
       * 🔴 EL ÚLTIMO BOTÓN DEL ALISTAMIENTO. Era un botón gris pequeño perdido en una caja medio
       * vacía, y es el momento en que alguien entra en el juego para todo el curso. Si el sistema
       * pide épica en algún sitio, es aquí: se firma una vez y no se repite.
       */
      '<div class="card a-firmar"><p class="a-firmar-lema">' + (fantasma ? 'Todo listo, fantasma.' : 'Todo listo, recluta.') + '</p>' +
      // 5-oct · con la casilla sin marcar el botón está apagado: se dice por qué (si no, en el móvil se pulsa y no pasa nada)
      '<p id="a-pista" class="a-firmar-pista" hidden>☝️ Marca la casilla de arriba para poder embarcar.</p>' +
      '<button class="btn epico" id="a-enviar"><span class="ep-luz"></span>' +
      '<span class="ep-txt"><img class=ico src=assets/img/iconos/p/' + (fantasma ? 'ojo.png alt> Entrar como fantasma' : 'rayo.png alt> Embarcar') + '</span></button>' +
      '<p class="a-firmar-pie">' + (fantasma ? 'Se hace una sola vez. A partir de aquí, tu Nave, sin que tu clase te vea.' : 'Se hace una sola vez. A partir de aquí, tu Nave.') + '</p>' +
      '<div id="a-paso" class="small muted"></div></div>';

    document.querySelector("#a-salir").onclick = function () { MOTOR.salir(); };
    if (!fantasma) otraCuentaAyuda("a-otra-ayuda");
    // El dado no repite el que ya está puesto: pulsarlo y que no cambie nada parece que está roto.
    var dado = document.querySelector("#a-dado"), campo = document.querySelector("#a-alias");
    // 🔴 13-sep · y no propone uno que ya lleve alguien del grupo (el alta lo rechazaría: dos alias
    // iguales no pueden existir). Los que hay se leen una vez, al pulsar por primera vez.
    var ocupados = null;
    var plano = function (t) { return String(t || "").trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); };
    if (dado) dado.onclick = function () {
      var banco = window.SG_ALIAS || [];
      if (!banco.length) return;
      // 17-sep · DOBLES (Norberto: «que sean dobles, no solo uno; combínalos entre sí»): dos nombres del banco, distintos y
      // que quepan en el campo (24). Con ~400 nombres salen más de 150.000 combinaciones: casi imposible repetir en un grupo.
      var uno = function () { return banco[Math.floor(Math.random() * banco.length)]; };
      var doble = function () { var a, b, k = 0; do { a = uno(); b = uno(); } while ((a === b || (a + " " + b).length > 24) && ++k < 30); return a + " " + b; };
      var elegir = function () {
        var n = campo.value.trim(), intento = 0;
        do { n = doble(); }
        while ((n === campo.value.trim() || (ocupados && ocupados[plano(n)])) && ++intento < 40);
        campo.value = n;
        campo.focus();
      };
      if (ocupados) return elegir();
      MOTOR.getDocs(MOTOR.query(MOTOR.collection(MOTOR.db, "student_profiles"), MOTOR.where("projectId", "==", PER)))
        .then(function (r) { ocupados = {}; r.forEach(function (d) { ocupados[plano(d.data().displayName)] = 1; }); })
        .catch(function () { ocupados = {}; })
        .then(elegir);
    };
    pintarAvatares();
    document.querySelector("#a-enviar").onclick = alistar;
    var acepto = document.querySelector("#a-acepto"), enviar = document.querySelector("#a-enviar");
    var pista = document.querySelector("#a-pista");
    var repasa = function () { enviar.disabled = DEMO || !acepto.checked; if (pista) pista.hidden = DEMO || acepto.checked; };
    acepto.onchange = repasa; repasa();
    // 🔴 13-sep · Marcado de antemano SOLO si hay un Comandante. Con varios, marcar el primero hacía
    // que quien no mirara acabara en el escuadrón de otro docente sin enterarse: se elige a mano.
    var rs = app.querySelectorAll('input[name="cmd"]'); if (rs.length === 1) rs[0].checked = true;
    // 30-nov · EL FANTASMA, CON SU COMANDANTE: él mismo (su nombre en la lista privada del equipo de este grupo)
    if (fantasma && rs.length > 1 && MOTOR.miNombreDeComandante) MOTOR.miNombreDeComandante((PROY && PROY.id) || PER).then(function (yo) {
      var i = docentes().map(function (d) { return d.nombre; }).indexOf(yo);
      var r = i >= 0 ? app.querySelector('input[name="cmd"][value="' + i + '"]') : null;
      if (r && !app.querySelector('input[name="cmd"]:checked')) r.checked = true;
    });
  }

  function pintarAvatares() {
    var h = "";
    for (var n = 1; n <= 7; n++) {
      ["f", "m"].forEach(function (v) {
        h += '<button type="button" class="av" data-n="' + n + '" data-v="' + v + '">' +
             '<img loading="lazy" alt="Personaje ' + n + '" src="assets/img/avatares/evo/p' + n + v + '_r1.jpg"></button>';
      });
    }
    var caja = document.querySelector("#a-avatares");
    caja.innerHTML = h;
    // 🔴 El grande enseña el rango 1, el mismo que la miniatura. Enseñar el rango 4 sería más
    // vistoso y mentiría: nadie empieza pareciéndose a eso.
    var grande = document.querySelector("#a-avatar-grande"), pie = document.querySelector("#a-avatar-pie");
    function verEnGrande(n, v) {
      if (!grande) return;
      grande.src = "assets/img/avatares/evo/p" + n + v + "_r1.jpg";
      grande.alt = "Personaje " + n + (v === "f" ? " (ella)" : " (él)");
      if (pie) pie.textContent = "Personaje " + n + " · " + (v === "f" ? "ella" : "él");
    }
    Array.prototype.forEach.call(caja.children, function (b) {
      b.onclick = function () {
        sel = { n: Number(b.getAttribute("data-n")), v: b.getAttribute("data-v") };
        Array.prototype.forEach.call(caja.children, function (x) { x.classList.remove("elegido"); });
        b.classList.add("elegido");
        verEnGrande(sel.n, sel.v);
      };
    });
    caja.children[0].classList.add("elegido");
    verEnGrande(1, "f");
  }

  function aviso(t) {
    var d = document.querySelector("#a-aviso");
    d.innerHTML = esc(t); d.className = "aviso malo"; d.hidden = !t;
    if (t) d.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  async function alistar() {
    var nombre = document.querySelector("#a-nombre").value.trim();
    var apellidos = document.querySelector("#a-apellidos").value.trim();
    var alias = document.querySelector("#a-alias").value.trim();
    if (!nombre || !apellidos) return aviso("Faltan tu nombre y tus apellidos.");
    if (!alias) return aviso("Te falta el alias: es con lo que sales en el tablero.");
    var elegido = app.querySelector('input[name="cmd"]:checked');
    var comandante = elegido ? docentes()[Number(elegido.value)] : null;
    if (!elegido && docentes().length > 1)
      return aviso("Elige a tu Comandante: es quien te da clase, y con él te toca su escuadrón.");
    var acepto = document.querySelector("#a-acepto");
    if (!acepto || !acepto.checked)
      return aviso("Para embarcar, marca la casilla de la política de privacidad: participar es voluntario y se hace con tu permiso.");
    aviso("");
    var boton = document.querySelector("#a-enviar"); boton.disabled = true;
    var paso = document.querySelector("#a-paso");
    try {
      paso.textContent = "Abriendo tu ficha…";
      var escuadron = await MOTOR.alistar(PER, {
        alias: alias, nombre: nombre, apellidos: apellidos, correo: YO.correo,
        comandante: comandante ? comandante.nombre : "",
        avatar: { tipo: "evo", n: sel.n, v: sel.v, url: "" },
        bitacora: document.querySelector("#a-bitacora").value.trim(),
        bio: document.querySelector("#a-bio").value.trim(),
        consentimiento: { v: CONS.v || "", t: Date.now() }
      }, function (t) { paso.textContent = t; });
      bienvenida(alias, comandante, escuadron);
    } catch (e) {
      boton.disabled = !(acepto && acepto.checked); paso.textContent = "";
      aviso(e.message || "El servidor no ha aceptado el alta.");
    }
  }

  /**
   * EL MOMENTO QUE JUSTIFICA TODO LO ANTERIOR: enterarte de a qué escuadrón perteneces.
   *
   * 🔴 Estaba resuelto como un aviso: título a la izquierda, el emblema flotando solo en medio de
   * un hueco enorme y el resto del texto debajo, desalineado con todo. Es la ÚNICA vez que alguien
   * ve esta pantalla en todo el curso, y es la que decide si esto parece un juego o un trámite.
   * Ahora: NEBULA fundida en el fondo, el Capitán dando la bienvenida en primer plano, el emblema
   * como protagonista, el texto apretado y confeti.
   */
  function bienvenida(alias, comandante, escuadron) {
    // ya no es «Únete a la tripulación»: ya está dentro. Fuera el titular de la página.
    document.body.classList.add("alistado");
    try { window.scrollTo(0, 0); } catch (e) {}
    tarjeta('<div class="bv">' +
      '<img class="bv-nebula" src="assets/img/personajes/nebula.png" alt="" aria-hidden="true">' +
      '<div class="bv-fila">' +
        '<img class="bv-cap" src="assets/img/capitan/saluda.png" alt="" aria-hidden="true">' +
        '<div class="bv-txt">' +
          '<div class="eyebrow teal">Bienvenido a bordo</div>' +
          '<h3 class="bv-tit">Estás dentro, ' + esc(alias) + '</h3>' +
          (escuadron
            ? '<p class="bv-lead">Tu Comandante es <b>' + esc(comandante ? comandante.nombre : "") +
              '</b>, así que te unes a <b>' + esc(escuadron.name) + '</b>.</p>' +
              '<p class="bv-lema">«' + esc(escuadron.lema || "") + '»</p>' +
              '<p class="bv-origen">' + esc(escuadron.origen || "") + '</p>'
            : '<p class="bv-lead">Tu ficha está abierta.</p>') +
        '</div>' +
        (escuadron && escuadron.imageUrl
          ? '<img class="bv-emblema" src="' + esc(escuadron.imageUrl) + '" alt="Emblema de ' +
            esc(escuadron.name) + '">'
          : '') +
      '</div>' +
      // 2-oct · Norberto, tras el lío de cuentas de Adriana: que sepa con qué cuenta se ha alistado, y que entre siempre con esa
      '<p class="bv-cuenta"><img class=ico src=assets/img/iconos/p/aviso.png alt> Te has alistado con <b>' + esc(YO.correo || "") + '</b>. ' +
        'Entra siempre con esta cuenta de Google: con otra, la web no te reconoce. Te llega también un correo para que lo guardes.</p>' +
      '<div class="bv-premios"><span><img class=ico src=assets/img/iconos/p/medalla.png alt> Insignia de <b>Reclutamiento</b></span>' +
        '<span>+100 xp</span><span>+20 ◈</span></div>' +
      '<p class="bv-ir"><a class="btn epico" href="' + naveUrl() + '">' +
        '<span class="ep-luz"></span><span class="ep-txt"><img class=ico src=assets/img/iconos/p/cohete.png alt> Entrar en mi Nave</span></a></p>' +
      '</div>');
    confeti();
  }

  /**
   * CONFETI. Propio y en un canvas, sin librería: esta página no carga `fiesta.js` y añadírselo
   * entero por catorce segundos de papelillos sería pagar peso en cada visita por el último paso.
   * Se quita solo al terminar, y no hace nada si el navegador pide menos movimiento.
   */
  function confeti() {
    try {
      if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      var c = document.createElement("canvas");
      c.className = "bv-confeti";
      document.body.appendChild(c);
      var g = c.getContext("2d"), W = 0, H = 0;
      var medir = function () { W = c.width = innerWidth; H = c.height = innerHeight; };
      medir(); addEventListener("resize", medir);
      var COL = ["#37e0ec", "#ffd166", "#7ef0c8", "#ffffff", "#c79be6"];
      var P = [];
      for (var i = 0; i < 110; i++) {
        P.push({ x: Math.random() * W, y: -20 - Math.random() * H * .5,
                 vx: (Math.random() - .5) * 1.8, vy: 2 + Math.random() * 3.2,
                 w: 5 + Math.random() * 6, h: 8 + Math.random() * 8,
                 a: Math.random() * Math.PI, va: (Math.random() - .5) * .22,
                 col: COL[(Math.random() * COL.length) | 0] });
      }
      var t0 = performance.now();
      (function paso(t) {
        var vida = t - t0;
        g.clearRect(0, 0, W, H);
        var vivos = 0;
        P.forEach(function (p) {
          p.x += p.vx; p.y += p.vy; p.a += p.va; p.vy += .028;
          if (p.y < H + 40) vivos++;
          g.save(); g.translate(p.x, p.y); g.rotate(p.a);
          g.globalAlpha = Math.max(0, 1 - vida / 4200);
          g.fillStyle = p.col; g.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
          g.restore();
        });
        if (vivos && vida < 4200) requestAnimationFrame(paso);
        else { removeEventListener("resize", medir); c.remove(); }
      })(t0);
    } catch (e) {}
  }

  async function arrancar() {
    MOTOR = window.SG.MOTOR;
    if (!PER) return fallo("A este enlace le falta el grupo. Debería acabar en «?per=…».");

    /**
     * 🔴 13-sep · UNA VEZ POR CUENTA. `sesion()` y el aviso `sg:sesion` llegan los dos al cargar, y
     * cada uno pintaba el formulario: el segundo borraba lo que el estudiante ya hubiera empezado a
     * escribir (visto con una cuenta real: el primer clic en «Sugiéreme uno» se perdía). Solo se
     * repinta si cambia la cuenta.
     */
    var vista;
    var mirar = async function (u) {
      var quien_ = u ? u.uid : null;
      if (quien_ === vista) return;
      vista = quien_;
      YO = u;
      if (!YO) return puerta();
      tarjeta("<h3>Un momento…</h3><p>Buscando tu grupo.</p>");
      try {
        var p = await MOTOR.leerGrupo(PER);
        if (!p.exists()) return fallo("No existe el grupo «" + PER + "». Comprueba el enlace que te dieron.");
        PROY = Object.assign({ id: p.id }, p.data());
      } catch (e) { return fallo("No he podido leer tu grupo. Prueba a recargar la página."); }
      // Si ya se alistó, no se le vuelve a preguntar: derecho a su Nave. Alistarse dos veces era el
      // camino más corto a tener dos fichas con la misma persona dentro.
      var mias = await MOTOR.getDocs(MOTOR.query(MOTOR.collection(MOTOR.db, "student_profiles"),
        MOTOR.where("projectId", "==", PER), MOTOR.where("userId", "==", YO.uid)));
      if (!mias.empty) return location.replace(naveUrl());
      if (!(await codigoCorrecto(new URLSearchParams(location.search).get("codigo")))) return pedirCodigo();
      formulario();
    };
    /**
     * MODO DEMO (?demo=1). El mismo formulario, con un grupo de mentira y sin escribir nada.
     *
     * 🔴 Existe por las capturas de «Cómo se hace». Una captura que no se puede rehacer con un
     * comando acaba mintiendo el día que cambie la pantalla — ya pasó con las de la hoja de cálculo.
     * Y de paso sirve para enseñarle el alistamiento a una clase sin que nadie se aliste de verdad.
     */
    if (new URLSearchParams(location.search).get("demo") === "1") {
      DEMO = true;
      YO = { correo: "recluta@ejemplo.es", nombre: "Recluta" };
      PROY = { id: PER, name: "CLASE DEMO", stargate: { docentes: [
        { nombre: "Mr Cuarter", rol: "referente" },
        { nombre: "Capitana Vega", rol: "docente" },
        { nombre: "Comandante Orion", rol: "docente" } ] } };
      formulario();
      var env = document.getElementById("a-enviar");
      if (env) { env.disabled = true; env.innerHTML = "<span class=\"ep-txt\">Apagado en la demostración</span>"; }
      return;
    }
    MOTOR.sesion().then(mirar);
    document.addEventListener("sg:sesion", function (e) { mirar(e.detail); });
  }
  if (window.SG && window.SG.MOTOR) arrancar();
  else document.addEventListener("sg:motor", arrancar);
})();
